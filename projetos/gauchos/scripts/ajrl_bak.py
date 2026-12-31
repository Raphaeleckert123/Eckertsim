"""Metalmoro JLM AJR, passos 1 e 2: casca do Tripo limpa, levada para a medida das fotos, com vidros, farois, grades e cores. Uso: ajr_limpa.py <pasta com enc.npz (abre + encaixa, pneu de 320) e ba.npz (tools/tripo/medida.py)>
Metodo: a chapa do Tripo ja vem boa, entao nada de alisar o carro todo. So derrete o que esta pregado nela (parafuso, grade, aleta, relevo do farol), dobra a casca inteira para os pontos medidos em tres fotos e assenta por cima vidro, farol e grade novos."""
import os, sys, numpy as np; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import bpy, tintas as T
from lataria import *; from medida import Foto, dobra; from varrida import *; from shapely.geometry import LineString, Point
D = sys.argv[1].rstrip('/')+'/'; g = np.load(D+'enc.npz'); V, F = g['P'], g['F']; WB = 2698.; ESC = 1.02          # ESC: aro de 18 pol. e largura de 2,00 m nas placas da asa
V, F = metade(V, F, 1); C = {}
# roda e pneu do bruto, laje solta embaixo, asa, placas e o que sobrou em cima da barbatana
B = ((0, 333, 470), (-WB, 331, 560))
for x, r, l0 in B: V, F = risca(V, F, np.maximum(np.hypot(V[:, 0]-x, V[:, 2]-322)-r, l0+V[:, 1]))
m = V[F].mean(1); k = np.zeros(len(F), bool)
for x, r, l0 in B: k |= (np.hypot(m[:, 0]-x, m[:, 2]-322) < r) & (-m[:, 1] > l0)
V, F = usa(V, F[~k]); V, F = risca(V, F, np.maximum(V[:, 2]-54, V[:, 0]-420)); m = V[F].mean(1); V, F = usa(V, F[~((m[:, 2] < 54) & (m[:, 0] < 420))])
V, F = apaga(V, F, (-2230, -1850, 0, 260, 1012, 1100), (-4200, -3575, 900, 1100, 300, 1100), (-4200, -3560, 0, 1100, 700, 1100), (-3900, -3330, 0, 330, 648, 1100)); V, F = ilhas(V, F, 1500)
# relevos do para-lama
v1 = ((0, 0, 0), (.87, .5, 0), (0, 0, 1)); V, F = derrete(V, F, v1, leva(V, F, LADO, [(455, 150), (455, 330), (620, 330), (790, 290), (830, 235), (830, 150)], v1), 140, 20, 'aleta')
v2 = ((0, 0, 0), (.12, 1, 0), (-.6, 0, .8)); f0 = [(-700, 214), (-688, 330), (-690, 440), (-722, 520), (-790, 572), (-850, 586), (-893, 560), (-902, 480), (-890, 360), (-862, 250), (-845, 212)]; V, F = derrete(V, F, v2, Polygon(leva(V, F, FRENTE, f0, v2)).buffer(22).exterior.coords, 60, 15, 'farol')
V, F = derrete(V, F, CIMA, [(650, -345), (650, 320), (955, 320), (955, -345)], 60, 30, 'grade da frente'); V, F = derrete(V, F, CIMA, [(615, -3020), (615, -2465), (945, -2465), (945, -3020)], 60, 30, 'grade de tras')
V, F = risca(V, F, np.maximum(np.maximum(V[:, 0]+3548, 860-abs(V[:, 1])), V[:, 2]-575)); m = V[F].mean(1); V, F = usa(V, F[~((m[:, 0] < -3548) & (abs(m[:, 1]) > 860) & (m[:, 2] < 575))]); V, F = ilhas(V, F, 1500)
V, F = T.espelha(V, F)[:2]
# parafusos e degraus dos vidros; dobra atras da tomada de ar do teto
V, F = derrete(V, F, CIMA, [(-165, -1790), (-165, -1560), (165, -1560), (165, -1790)], 70, 20, 'teto')
ip = ((0, 0, 0), (0, 1, 0), (-.602, 0, .799)); pb = [(0, 598), (120, 605), (205, 648), (268, 715), (318, 785), (352, 855), (388, 925), (410, 970), (402, 1030), (378, 1068), (345, 1130), (325, 1165), (255, 1182), (190, 1130), (115, 1075), (0, 1048)]; pb = pb+[(-a, b) for a, b in pb[-2:0:-1]]; V, F = derrete(V, F, ip, LineString(pb+pb[:1]).buffer(24), 60, nome='para-brisa')
jl = [(-1405, 704), (-1100, 702), (-870, 700), (-768, 708), (-760, 740), (-790, 800), (-835, 870), (-880, 925), (-960, 935), (-1200, 915), (-1440, 875), (-1468, 830), (-1455, 760)]
for s in (1, -1):
    L = ((0, 0, 0), (s, 0, 0), (0, 0, 1)); e = lambda P: [(s*a, b) for a, b in P]
    V, F = derrete(V, F, L, LineString(e(jl+jl[:1])).buffer(26), 60, nome='janela'); V, F = derrete(V, F, L, e([(-960, 985), (-960, 1022), (-880, 1022), (-880, 985)]), 60, nome='pino')
    for a, b, r in ((-612, 600, 28), (-1745, 935, 85)): V, F = derrete(V, F, L, Point(s*a, b).buffer(r), 40, nome='pino')
    V, F = derrete(V, F, ip, Point(s*112, -125).buffer(26), 40, nome='pino do bico')
# medida das fotos: pontos do bruto -> pontos resolvidos; os sem foto ficam onde estao
b = np.load(D+'ba.npz'); I, X = [dict(zip(b['nm'], b[k])) for k in 'IX']; q = ['sc', 'sc_t', 'j_ft', 'j_fb', 'jr_t', 'cx_t', 'cx_b', 'h_t', 'h_bi', 'h_bo', 'nz', 'rf', 'ta_b', 'wb']
fixo = [((-1160, 819, 70), (-1128, 800, 60)), ((0, 950, 322), (0, 930, 322)), ((0, 950, 60), (0, 930, 60)), ((-2698, 950, 322), (-2698, 922, 322)), ((-2698, 950, 60), (-2698, 922, 60)), ((-1500, 0, 60),)*2, ((-3400, 0, 60),)*2, ((500, 0, 60), (560, 0, 60)), ((1080, 0, 130), (1240, 0, 130)), ((0, 600, 60), (0, 590, 60)), ((-2698, 0, 700),)*2, ((-3280, 0, 860),)*2]
V = dobra(V, [I[k] for k in q]+[a for a, _ in fixo], [X[k] for k in q]+[a for _, a in fixo])
# segunda passada: largura de para-lamas e capota na foto de frente (deslocamento em l, z)
L2 = [((0, 600, 720), 55), ((0, 600, 450), 45), ((300, 612, 450), 35), ((700, 640, 300), 12), ((0, 905, 690), 30), ((0, 945, 500), 8), ((0, 935, 200), 0), ((-900, 860, 300), 0), ((-2698, 640, 740), 58), ((-2698, 640, 600), 45), ((-2698, 860, 720), 60), ((-2698, 915, 560), 15), ((-2698, 925, 300), 0), ((-3250, 900, 600), 20), ((-3250, 640, 640), 40), ((-2200, 840, 520), 10), ((-1000, 400, 670), 2), ((-1000, 340, 820), -14), ((-1300, 400, 690), -5), ((-1000, 200, 1010), -30), ((-600, 330, 670), 10), ((0, 300, 500), 0), ((0, 0, 600), 0), ((-1000, 0, 1160), 0), ((-2000, 0, 900), 0), ((-1700, 820, 350), 0), ((-500, 440, 560), 10), ((600, 150, 400), 0), ((900, 900, 100), 0), ((-3400, 900, 200), 0), ((-2200, 300, 800), 0), ((-1000, 440, 560), 10)]
V = dobra(V, [a for a, _ in L2], [np.array(a)+[0, d, 0] for a, d in L2])
# para-brisa mais em pe embaixo: contorno do alto na foto de lado (deslocamento em f)
L3 = [((-40, 0, 690), 95), ((-101, 0, 710), 100), ((-162, 0, 749), 95), ((-238, 0, 798), 85), ((-310, 0, 847), 65), ((-393, 0, 900), 42), ((-465, 0, 957), 10), ((-684, 0, 1053), -12), ((-1000, 0, 1160), 0), ((-150, 230, 670), 45), ((-300, 270, 720), 35), ((-420, 250, 850), 15), ((-660, 254, 931), 0), ((-600, 350, 720), 0), ((-1000, 420, 700), 0), ((-1000, 340, 900), 0), ((250, 0, 590), 20), ((600, 0, 430), 0), ((250, 250, 520), 5), ((0, 330, 560), 5), ((1080, 0, 230), 0), ((0, 800, 700), 0), ((-2700, 0, 700), 0), ((-2700, 900, 300), 0), ((0, 0, 60), 0), ((0, 930, 60), 0), ((900, 800, 200), 0)]
V = dobra(V, [a for a, _ in L3], [np.array(a)+[d, 0, 0] for a, d in L3])
for fx, ra, dr in ((-2705, 346, 8),): d = V[:, [0, 2]]-[fx, 322]; r = np.hypot(*d.T); w = np.exp(-((r-ra)/48)**2)*(abs(V[:, 1]) > 560)*np.clip((abs(V[:, 1])-560)/60, 0, 1); V[:, [0, 2]] -= d/np.maximum(r, 1)[:, None]*((dr+(24*np.clip(d[:, 0]/300, 0, 1) if fx == 0 else 0))*w)[:, None]
# relevos que ainda sobravam na casca ja na medida: vinco do teto, luzes do numero, trinco, pino da janela
V, F = derrete(V, F, CIMA, [(182, -1440), (182, -930), (285, -930), (285, -1440)], 60, 30, 'vinco do teto')
for s in (1, -1):
    L = ((0, 0, 0), (s, 0, 0), (0, 0, 1))
    for q, a, b, r in (('luz do numero', -1641, 890, 135), ('pino', -1470, 835, 38)): V, F = derrete(V, F, L, Point(s*a, b).buffer(r), 50, nome=q)
    V, F = derrete(V, F, L, [(s*a, b) for a, b in ((-1820, 650), (-1820, 745), (-1625, 745), (-1625, 650))], 50, 25, 'trinco')
# para-lama dianteiro novo: perfil da foto de lado, larguras da foto de frente; o do Tripo, a asa da frente e o rabo saem
for x in (-3395, -1185): V, F = risca(V, F, V[:, 0]-x)
V, F = risca(V, F, np.maximum(-1185-V[:, 0], V[:, 2]-62))
k = V[F].mean(1); a = abs(k[:, 1]); hw = np.interp(k[:, 0], [300, 400, 600, 900, 1000], [262, 238, 192, 132, 128]); sai = ((k[:, 0] > -1185) & ((a > 630) | (k[:, 2] < 62) | ((a > 500) & (k[:, 2] < 110)))) | ((k[:, 0] > 300) & ((a > hw) | (k[:, 2] < 150))) | (k[:, 0] < -3395) | ((a > 118) & (k[:, 0] > 880) & (k[:, 2] < 178)) | ((k[:, 0] < -3150) & (a < 930) & (k[:, 2] < 520)) | ((a < 62) & (k[:, 0] < -1735) & (k[:, 2] > np.interp(k[:, 0], [-3385, -3275, -2700, -2200, -1650], [580, 850, 895, 940, 995])))
V, F = usa(V, F[~sai]); V, F = ilhas(V, F, 1500)
C_ = suave([(862, 42), (858, 100), (843, 152), (803, 224), (748, 297), (673, 372), (558, 467), (436, 536), (290, 596), (157, 638), (36, 662), (-62, 666), (-158, 654), (-238, 635), (-390, 603), (-573, 543), (-732, 459), (-880, 367), (-1003, 263), (-1087, 160), (-1125, 88), (-1142, 42)], 190, 4.); C_[[0, -1], 1] = 42
lo = lambda f, z: np.interp(f, [-1150, -1000, -800, -600, -400, -200, 0, 200, 300, 500, 750, 870], [816, 858, 906, 938, 960, 973, 977, 972, 965, 942, 899, 876])-6*np.clip((z-450)/200, 0, 1)**2
li = lambda f, z: np.interp(f, [-1150, -900, -600, -300, 0, 860], [704, 676, 650, 628, 614, 614])
boca = oval((0, 306), 369, 308, 2.35, 42); Vp, Fp = paralama(C_, lo, li, boca, 42., lambda f: np.interp(f, [-1100, 100, 500, 850], [34, 33, 60, 62]), lambda f: np.interp(f, [-1100, 100, 500, 850], [30, 32, 50, 52]))
for s in (1, -1): V, F = np.r_[V, Vp*[1, s, 1]], np.r_[F, (Fp if s > 0 else Fp[:, ::-1])+len(V)]
np.savez(D+'forma.npz', V=V, F=F)
# contornos lidos nas fotos (pixels) e jogados na lataria pela camera de cada foto
R = raios(V, F); lado, frente = [Foto(D+'ba.npz', i) for i in (0, 1)]; pega = lambda ft, P, s=1: np.array([ft.acerta(R, *p)*[1, s, 1] for p in P]); liso = lambda P, n=3: P if n == 0 else liso(np.stack([.75*P+.25*np.roll(P, -1, 0), .25*P+.75*np.roll(P, -1, 0)], 1).reshape(-1, 2), n-1); em = lambda P, v: np.c_[(P-eixos(v)[0])@eixos(v)[1], (P-eixos(v)[0])@eixos(v)[2]]
meio = pega(frente, [(692, 405), (728, 405), (756, 404), (775, 400.8)]); cant = pega(frente, [(790, 396.5), (801, 392.5), (810, 388.5), (814.5, 383), (812.5, 374), (806, 362.5), (797, 349.5), (787, 336.5), (777, 326.5), (766, 320)]); topo = pega(frente, [(750, 318.3), (725, 320), (692, 320.8)]); print('para-brisa', meio.round(), cant.round(), topo.round(), sep='\n')
P = em(np.r_[meio, cant, topo], ip); P[0, 0] = P[-1, 0] = 0; pb = np.r_[P, P[-2:0:-1]*[-1, 1]]; fo = molde(V, F, ip, pb, 8, 5, True, 'para-brisa'); C['frente'] = chapa(ip, fo, liso(pb), 3., 30, 22.); vaos = [(ip, liso(pb), 30)]
W = pega(lado, [(579, 388), (575.5, 382.5), (578, 376), (587, 365), (595, 353.5), (601, 352.8), (640, 357.5), (684, 363.5), (686, 367), (685, 374), (680, 383), (672, 387.6), (640, 388.5), (605, 388.7)]); print('janela', W.round())
H = pega(frente, [(1002, 453), (985, 460), (966, 478), (958, 502), (958, 545), (965, 585), (974, 602), (1000, 606), (1010, 598), (1019, 560), (1024, 510), (1019, 468), (1010, 455)]); print('farol', H.round())
for s, n in ((1, 'e'), (-1, 'd')):
    L = ((0, 0, 0), (-s, 0, 0), (0, 0, 1)); P = em(W*[1, s, 1], L); fo = molde(V, F, L, P, 5, 5, nome='janela'); C['lado_'+n] = chapa(L, fo, liso(P), 3., 18, 14.); vaos.append((L, liso(P), 18))
    N = np.array([.52, .50*s, .69]); N /= np.linalg.norm(N); u = np.array([-.77, .22*s, .60]); u -= N*(u@N); u /= np.linalg.norm(u); L = ((0, 0, 0), np.cross(u, N), u); P = em(H*[1, s, 1], L); fo = molde(V, F, L, P, 6, 4, nome='farol'); C['farol_'+n] = chapa(L, fo, liso(P), 2.5, 14, 7.); vaos.append((L, liso(P), 14))
for v, P, c in vaos: V, F = vao(V, F, v, contorno(P, c).buffer(-9), 60)
# suspensao derretida do bruto sai (tubos novos em ajr.py)
# cores: 0 preto (aerofolio da frente, assoalho, suspensao, pe do para-lama, difusor, boca da tomada de ar), 1 lataria
# lado do bico: folha reta entre a quina de cima e a de baixo (lidas nas secoes limpas), por cima dos cotos dos bracos
qf = [-420, -330, -200, -100, 0, 100, 200, 300, 380]; zt = lambda f: np.interp(f, qf, [534, 539, 541, 533, 528, 521, 506, 483, 466]); lt = lambda f: np.interp(f, qf, [364, 359, 346, 335, 313, 286, 260, 230, 212]); lb = lambda f: np.interp(f, qf, [276, 266, 245, 215, 180, 158, 142, 134, 128]); FA, FB, ZB = -330., 296., 172.
reta = lambda f, z: lb(f)+(lt(f)-lb(f))*(z-ZB)/(zt(f)-ZB); R = raios(V, F); zz = np.arange(150., 545., 8.); ponta = []
for f0 in (FA-3, FB+3): O = np.c_[np.full(len(zz), f0), np.full(len(zz), 540.), zz]; q, ir, _ = R.intersects_location(O, np.broadcast_to([0, -1., 0], O.shape), multiple_hits=False); d = np.interp(zz, zz[ir], q[:, 1])-reta(f0, zz); ponta.append(np.clip(d, -25, 25)); print('ponta do bico', f0, d.round()[::6])
L_ = lambda f, z: reta(f, z)+np.interp(z, zz, ponta[0])*np.clip((FA+90-f)/90, 0, 1)**2+np.interp(z, zz, ponta[1])*np.clip((f-FB+90)/90, 0, 1)**2
mx = lambda *a: np.maximum.reduce(a); bico = lambda V: mx(V[:, 0]-FB, FA-V[:, 0], V[:, 2]-zt(V[:, 0])+9, ZB-V[:, 2], abs(V[:, 1])-560, 110-abs(V[:, 1])); V, F = risca(V, F, bico(V)); m = V[F].mean(1); V, F = usa(V, F[bico(m) > 0]); V, F = ilhas(V, F, 2500)
Y, U = np.linspace(FA, FB, 80), np.linspace(0, 1, 46); a, b = np.meshgrid(Y, U); z = ZB+(zt(a)-9-ZB)*b; P = np.c_[a.ravel(), L_(a.ravel(), z.ravel()), z.ravel()]; nc = len(Y); t = np.array([x for i in range(len(U)-1) for j in range(nc-1) for k in [i*nc+j] for x in ((k, k+nc, k+1), (k+1, k+nc, k+nc+1))])
for s in (1, -1): V, F = np.r_[V, P*[1, s, 1]], np.r_[F, (t if s > 0 else t[:, ::-1])+len(V)]
f_, l_, z_ = [lambda V, k=k: abs(V[:, k]) if k == 1 else V[:, k] for k in range(3)]
preto = [lambda V: mx(z_(V)-152, 690-f_(V), 560-l_(V)), lambda V: mx(z_(V)-74, f_(V)+1185), lambda V: mx(l_(V)-111, 1056-z_(V), z_(V)-1118, f_(V)+870, -1030-f_(V))]
for s in preto: V, F = risca(V, F, s(V))
m = V[F].mean(1); cl = np.ones(len(F), int); cl[np.logical_or.reduce([s(m) < 0 for s in preto])] = 0; M = dict(wb=WB*ESC, rf=306*ESC, rr=321*ESC, lado=1, bf={1: np.array([655, 935])*ESC}, br={1: np.array([615, 925])*ESC})
C = {k: (v[0]*ESC, v[1], v[2]) for k, v in C.items()}; salva(D, V*ESC, F, cl, M, C)
