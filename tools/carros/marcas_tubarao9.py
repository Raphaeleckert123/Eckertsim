# Tubarao IX: pontos marcados a mao em 8 fotos -> posicao de cada foto e dos pontos em metros.
# Eixos do carro: x para a esquerda do piloto, y para cima, z para tras; origem no chao, no meio do eixo dianteiro. Escala: entre-eixos do MRX, 2,76 m (E)
# Nome com _L/_R: par simetrico, resolvido como um ponto so
import numpy as np, json, sys
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Q
M = {
 '236': dict(tam=(1600,1066), WF_L=(486,716), WR_L=(1230,672), fin=(1316,452), finf=(905,462), hoop=(852,431), eTF_L=(1391,500), eTR_L=(1469,496), eBR_L=(1469,540), eBF_L=(1391,544), pTF_L=(1314,602), pTR_L=(1366,600), pBF_L=(1316,655), pBR_L=(1368,652), H_L=(313,705), H_R=(198,670), sf_L=(570,780), sr_L=(1172,737), mi_R=(473,562)),
 '214': dict(tam=(1600,1200), WF_L=(685,770), WR_L=(1240,688), fin=(1212,460), hoop=(886,458), eTF_L=(1341,507), eTR_L=(1393,502), eBR_L=(1393,541), eBF_L=(1341,550), pTF_L=(1301,616), pTR_L=(1333,612), pBF_L=(1302,663), pBR_L=(1334,657), H_L=(545,745), H_R=(262,695), sf_L=(745,832), sr_L=(1198,755), mi_R=(486,588)),
 '233': dict(tam=(1600,1066), WF_L=(1040,760), WR_L=(1408,665), fin=(1214,436), hoop=(995,443), eTF_L=(1447,437), eTR_L=(1480,428), eBR_L=(1483,485), eBF_L=(1449,494), pTF_L=(1438,572), pTR_L=(1460,568), pBF_L=(1444,630), pBR_L=(1464,625), H_L=(912,750), H_R=(468,822), sf_L=(1080,825), sr_L=(1388,738), mi_R=(594,677), nT_R=(663,768), nT_L=(744,757), nB_L=(722,800), nB_R=(645,810)),
 '216': dict(tam=(1600,1200), WF_R=(672,800), WR_R=(212,717), fin=(441,393), hoop=(852,392), eTF_R=(140,432), eTR_R=(92,417), eBR_R=(90,490), eBF_R=(137,504), pTF_R=(165,600), pTR_R=(135,605), pBF_R=(160,683), pBR_R=(132,680), H_R=(845,803), H_L=(1438,838), sf_R=(622,895), sr_R=(240,812), mi_L=(1248,630), nT_R=(1050,758), nT_L=(1162,765), nB_L=(1186,803), nB_R=(1072,797)),
 '225': dict(tam=(1600,1200), WF_R=(483,640), WR_R=(283,565), fin=(608,200), hoop=(855,188), eTF_R=(250,252), eTR_R=(227,247), eBF_R=(250,338), H_R=(607,650), H_L=(1297,652), sf_R=(470,755), sr_R=(290,680), mi_R=(510,437), mi_L=(1195,430), nT_R=(873,590), nT_L=(997,590), nB_L=(1002,627), nB_R=(890,627), eTF_L=(1003,262), eBF_L=(1003,338)),
 '261': dict(tam=(1600,1200), H_R=(532,790), H_L=(1028,790), mi_R=(537,565), mi_L=(1008,552), fin=(770,200), hoop=(830,318), eTF_R=(513,245), eTF_L=(1023,240)),
 '235': dict(tam=(1600,1066), WF_R=(962,875), WR_R=(487,772), fin=(270,528), hoop=(588,567), eTF_R=(418,608), eTR_R=(361,601), eBR_R=(357,641), eBF_R=(414,647), eTR_L=(105,510), eTF_L=(163,518), eBF_L=(153,562), eBR_L=(95,547), pTR_R=(400,700), pTF_R=(445,700), pBR_R=(394,745), pBF_R=(440,750), sf_R=(897,915), sr_R=(525,832), mi_R=(882,760)),
}
WB = 2.76; CHUTE = dict(WF=(.86,.25,0), WR=(.86,.253,WB), fin=(0,1.0,3.05), finf=(0,1.0,1.55), hoop=(.25,1.08,1.35), eTF=(.85,.85,3.35), eTR=(.85,.85,3.65), eBR=(.85,.7,3.65), eBF=(.85,.7,3.35), pTF=(.9,.55,3.05), pTR=(.9,.55,3.25), pBF=(.9,.33,3.05), pBR=(.9,.33,3.25), H=(.7,.4,-.5), sf=(.9,.06,.35), sr=(.9,.06,2.4), mi=(.7,.8,-.05), nT=(.12,.5,-.5), nB=(.12,.42,-.62))
nomes = sorted(CHUTE); fotos = list(M); Y0 = {'236': -1.0, '214': -.7, '233': -.45, '216': .55, '225': .25, '261': 0., '235': 2.0}
SO = {'fin', 'finf'}
def monta(p):
    n = len(nomes); P = dict(zip(nomes, p[:3*n].reshape(-1, 3))); C = p[3*n:].reshape(-1, 7); return P, C
def mundo(P, k):
    b, l = (k[:-2], k[-1]) if k[-2:] in ('_L', '_R') else (k, 'L'); q = P[b].copy(); q[0] *= -1 if l == 'R' else 1; return q
def proj(c, X, tam):      # c: rotvec, alvo (px), log(px por metro), log f
    Y = Q.from_rotvec(c[:3]).apply(X - np.array([0, .4, 1.4])); s = np.exp(c[5]); f = np.exp(c[6]); d = f / s; w = d + Y[..., 2]; return np.stack([c[3] + f * Y[..., 0] / w, c[4] - f * Y[..., 1] / w], -1)
def res(p):
    P, C = monta(p); r = []
    for k, c in zip(fotos, C):
        for m, uv in M[k].items():
            if m == 'tam': continue
            r += list((proj(c, mundo(P, m), M[k]['tam']) - uv) / 3.)
        r.append((c[6] - np.log(6500)) / .5)
    for m in SO: r.append(P[m][0] / .01)
    r += [(P['WF'][1] - .25) / .002, (P['WR'][1] - P['WF'][1]) / .004, P['WF'][2] / .001]      # escala provisoria pelo raio; no fim tudo e escalado para o entre-eixos do MRX
    for m, a in CHUTE.items(): r += list((P[m] - np.array(a)) / 1.5)
    return np.array(r)
def olha(yaw):      # camera em volta do carro: yaw 0 de frente, negativo pelo lado esquerdo, positivo pelo direito
    fr = np.array([np.sin(yaw), .12, np.cos(yaw)]); fr[1] = -.12; fr /= np.linalg.norm(fr); rt = np.cross([0, 1, 0], fr); rt /= np.linalg.norm(rt); up = np.cross(fr, rt); R = np.stack([rt, up, fr]); return R
def resolve():
    c0 = []
    for k in fotos:
        R = olha(Y0[k]); c0 += list(Q.from_matrix(R).as_rotvec()) + [np.mean([v[0] for m, v in M[k].items() if m != 'tam']), np.mean([v[1] for m, v in M[k].items() if m != 'tam']), np.log(270), np.log(6500)]
    p = np.concatenate([np.array([CHUTE[n] for n in nomes]).ravel(), c0]); return least_squares(res, p, loss='soft_l1', f_scale=2, max_nfev=400).x
if __name__ == '__main__':
    x = resolve(); P, C = monta(x); e = WB / P['WR'][2]; print('escala', round(e, 3))
    for k, c in zip(fotos, C):
        q = {m: np.linalg.norm(proj(c, mundo(P, m), 0) - uv) for m, uv in M[k].items() if m != 'tam'}; print(k, 'erro mediano %.1f px, %.1f px/m, f %.0f' % (np.median(list(q.values())), np.exp(c[5]), np.exp(c[6])), 'piores', sorted(((round(v), m) for m, v in q.items()), reverse=True)[:4])
    for n in nomes: P[n] = P[n] * e; print(n, P[n].round(3))
    json.dump(dict(escala=e, P={n: P[n].tolist() for n in nomes}, C={k: c.tolist() for k, c in zip(fotos, C)}), open(sys.argv[1] if len(sys.argv) > 1 else 'cam.json', 'w'))
