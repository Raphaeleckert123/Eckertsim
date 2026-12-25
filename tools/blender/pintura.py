"""Pintura e pavimento das ruas de Long Beach. Posicoes lidas na foto aerea NAIP (30 cm) esticada ao longo da pista: s em metros, l para a esquerda.
Largura das faixas: padrao de rua dos EUA (10 a 15 cm; faixa de pedestre 30 cm). O que a foto nao deixa ver com clareza (reta de concreto) esta marcado (E)."""
from rua import *

CONCRETO = ((2476, 3231), (0, 441), (873, 1297))                     # Shoreline Drive: placas de concreto claro
ESCURO = ((441, 873), (1297, 1612))                                  # asfalto novo
B_, A_ = "branca", "amarela"
# (cor, largura, traco ou None, vao, pontos (s, l))
LINHAS = [
    # reta de largada e chegada da Shoreline (E: tracejado apagado pela borracha)
    (B_, .12, 3, 9, ((2560, .3), (2700, .3))), (B_, .12, 3, 9, ((2735, -1.4), (2905, -.6), (3100, -.4))), (B_, .12, 3, 9, ((3142, -.6), (3229, -.8))), (B_, .12, 3, 9, ((2, -.9), (114, -.9))), (B_, .12, 3, 9, ((140, .5), (214, .5))),
    (B_, .12, 3, 9, ((268, 1.9), (404, .6))), (B_, .12, 3, 9, ((268, -2.9), (404, -3.2))), (B_, .15, None, 0, ((266, 7.2), (290, 6.2), (322, 3.6))),
    # Aquarium Way, depois da curva 1
    (B_, .13, None, 0, ((433, -3.6), (445, -1.6), (457, -.1), (472, .6))), (B_, .13, None, 0, ((452, 4.), (472, 4.1))), (A_, .12, None, 0, ((434, -7.4), (442, -5.4), (452, -3.7), (462, -3.), (475, -2.8))), (A_, .12, None, 0, ((434, -7.65), (442, -5.65), (452, -3.95), (462, -3.25), (475, -3.05))),
    (A_, .12, 3, 9, ((480, -2.7), (522, -1.7))), (A_, .12, None, 0, ((524, -1.4), (548, -1.6))), (B_, .30, None, 0, ((548, -1.6), (548.2, -8.))),
    # vagas em diagonal depois do chafariz
    (B_, .12, None, 0, ((699, -1.4), (716, -1.4))), (B_, .12, None, 0, ((722.5, -1.4), (728, -1.4))), *[(B_, .12, None, 0, ((a, -1.3), (a+4.5, 4.))) for a in (700, 704.5, 709, 713.5)],
    # Shoreline, entre as curvas 5 e 6 (E)
    (B_, .12, 3, 9, ((925, -.6), (1080, -1.2))), (B_, .12, 3, 9, ((1103, -1.6), (1146, -1.8))), (B_, .12, 3, 9, ((1156, -1.8), (1290, -3.4))), (B_, .12, None, 0, ((1153, -7.), (1200, -7.6))),
    # Pine Avenue
    (B_, .13, None, 0, ((1330, 6.6), (1340, 5.4), (1351, 3.5))), (B_, .13, None, 0, ((1330, 4.), (1340, 2.4), (1348, .4))), (B_, .12, 2.2, 5.4, ((1358, 2.3), (1398, 3.4), (1436, 2.9))), (B_, .15, None, 0, ((1438, 2.6), (1452, 2.3))),
    *[(A_, .12, None, 0, ((1330, -.4+d), (1342, -1.6+d), (1352, -3.6+d), (1368, -5.4+d), (1380, -5.)) ) for d in (0, -.25)], (A_, .12, None, 0, ((1354, -3.2), (1368, -2.7), (1380, -4.8))),
    *[(A_, .12, None, 0, ((1404, -3.4+d), (1427, -3.5+d), (1434, -1.4+d), (1452, -1.+d))) for d in (0, -.25)], (B_, .13, None, 0, ((1404, .1), (1421, .1))),
    (B_, .15, None, 0, ((1475, .7), (1492, .5))), (B_, .12, 2.2, 5.4, ((1496, .4), (1600, -2.4))), (B_, .15, None, 0, ((1588, -2.5), (1602, -2.8))),
    *[(A_, .12, None, 0, ((1475, -2.2+d), (1499, -2.5+d), (1510, -4.2+d), (1518, -6.6+d))) for d in (0, -.25)], (A_, .12, None, 0, ((1475, -5.4), (1519, -6.6))), *[(A_, .12, None, 0, ((1531, -7.5+d), (1561, -7.8+d), (1569, -5.7+d), (1601, -5.8+d))) for d in (0, -.25)],
    # Seaside Way
    *[(A_, .12, None, 0, ((1640, -1.+d), (1724, .4+d))) for d in (0, -.25)], (A_, .12, None, 0, ((1690, 1.4), (1710, .9), (1724, .6))), (B_, .12, None, 0, ((1692, 6.4), (1735, 6.))), (B_, .30, None, 0, ((1948.4, -1.), (1948.4, -9.))),
    (A_, .12, None, 0, ((1975, -.2), (2160, -.3))), (A_, .12, None, 0, ((1975, -.45), (2160, -.55))), (B_, .12, None, 0, ((1978, 5.7), (2158, 5.6))), (B_, .30, None, 0, ((2162.4, -.4), (2162.4, -6.8))),
]
PEDESTRE = (218.6, 223.7, 260., 264., 408., 413., 429., 431.4, 649.8, 654.1, 876., 881., 917., 921., 1149.5, 1153., 1300.5, 1304., 1452.6, 1458., 1470., 1475.3, 1631.8, 1635.5, 1950.5, 1954., 1968., 1971.7, 2723.7, 2729., 3109.3, 3115.2, 3134.2, 3138.)
ZEBRADA = (2163.6, 2167.2)                                           # faixa de barras grossas antes da curva 9
SETAS = ((466, 2.4, 1), (820, 5.2, 1), (866, 5.0, 1), (1408, 1.6, -1), (1419, 1.6, -1), (1638, 7., 1), (1657, 7., 1), (1638, 1.2, -1), (1657, 1.2, -1), (1944, -3.4, 1), (2158, -4.6, 1), (3074, 2., 1), (2694, -3.6, 1))
REMENDOS = ((1806, 1829, 1.7, 7.2), (1732, 1736, 2.6, 4.6), (1588, 1601, -2.4, 1.6))


def pinta(M, HW):
    V = {B_: [], A_: []}; F = {B_: [], A_: []}; U = {B_: [], A_: []}; rp = np.random.default_rng(5)
    def pt(s, l, dz=.012):
        i = int(np.floor(s/DS)) % N; f = s/DS-np.floor(s/DS); j = (i+1) % N; q = (P[i]+NN[i]*l)*(1-f)+(P[j]+NN[j]*l)*f; z = float(h_at(np.array([i]), np.array([l]))[0]*(1-f)+h_at(np.array([j]), np.array([l]))[0]*f); return (*q, z+dz)
    dentro = lambda s, l: -float(np.interp(s, S, HW))-.4 < l < float(np.interp(s, S, HW))+.4
    def quad(c, a, b, w):                                            # trecho reto de a para b, largura w
        d = np.subtract(b, a); g = np.hypot(*d)
        if g < .05: return
        n = np.array([-d[1], d[0]])/g*w/2; k = max(1, int(np.ceil(g/1.))); o = len(V[c]); r = rp.random()
        for t in range(k+1): p = np.add(a, d*t/k); V[c] += [pt(*(p-n)), pt(*(p+n))]; U[c] += [((g*t/k)/2.+r, r), ((g*t/k)/2.+r, r+w/2.)]
        F[c] += [(o+2*t, o+2*t+2, o+2*t+3, o+2*t+1) for t in range(k)]
    for c, w, tr, vao, pts in LINHAS:
        pts = np.array(pts, float); g = np.r_[0, np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]; at = lambda x: np.array([np.interp(x, g, pts[:, 0]), np.interp(x, g, pts[:, 1])])
        u = np.arange(0, g[-1], tr+vao) if tr else np.array([0.])
        for a in u:
            b = min(g[-1], a+(tr or g[-1])); e = np.unique(np.r_[np.arange(a, b, 2.), g[(g > a) & (g < b)], b])
            for x, y in zip(e[:-1], e[1:]):
                if all(dentro(*at(k)) for k in (x, y)): quad(c, at(x), at(y), w)
    for s in PEDESTRE: h = float(np.interp(s, S, HW))+.25; quad(B_, (s, -h), (s, h), .30)
    a, b = ZEBRADA; h = float(np.interp(a, S, HW))
    for l in np.arange(-h+.4, h-.3, 1.2): quad(B_, (a, l), (b, l), .55)
    for s, l, d in SETAS:                                            # haste e ponta, 3 m
        if not (dentro(s, l-.6) and dentro(s, l+.6)): continue
        quad(B_, (s-d*1.5, l), (s+d*.5, l), .16); o = len(V[B_]); V[B_] += [pt(s+d*.5, l-.42*d), pt(s+d*1.6, l), pt(s+d*.5, l+.42*d), pt(s+d*.5, l)]; U[B_] += [(0, 0), (.5, .2), (0, .4), (0, .2)]; F[B_].append((o, o+1, o+2, o+3))
    for c in V: mesh("tinta_"+c, V[c], F[c], M["tinta_"+c], U[c])
    for i, (a, b, l0, l1) in enumerate(REMENDOS): ribbon(f"remendo{i}", [np.full(N, x) for x in np.linspace(l0, l1, 6)], .007, M["asf_escuro"], (12, 12), (S >= a) & (S <= b), line=True)
    lb = np.interp(S, (2230, 2262, 2300, 2360, 2400, 2450, 2476), (6., -.4, -1.1, -1.2, -3., -4.6, -5.5)); ribbon("recapado", [HW+(lb-HW)*f for f in np.linspace(1, 0, 9)], .006, M["asf_escuro"], (12, 12), (S > 2232) & (S < 2476), line=True)      # recapeamento largo da curva 9 a 10
    return len(V[B_])+len(V[A_])


def pavimento(M, HW):
    lat = [HW*f for f in np.linspace(-1, 1, 13)]; q = {"asphalt": np.ones(N, bool), "concreto_rua": np.zeros(N, bool), "asf_escuro": np.zeros(N, bool)}
    for nome, tr in (("concreto_rua", CONCRETO), ("asf_escuro", ESCURO)):
        for a, b in tr: q[nome] |= (S >= a) & (S < b)
    q["asphalt"] = ~(q["concreto_rua"] | q["asf_escuro"])
    for nome, m in q.items(): ribbon("road_"+nome, lat, 0, M[nome], (12, 12), m | np.roll(m, 1), line=True)      # um passo a mais: encosta no trecho seguinte
