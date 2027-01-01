"""Tracado de Santa Cruz do Sul lido na imagem de satelite de 10/09/2025 (Esri/Vantor, 0,34 m; fica fora do repositorio), ja com o asfalto novo. Metros a partir de LA0, LO0: x leste, y norte. Sentido anti-horario, box a esquerda.
As bordas foram lidas na foto esticada ao longo da pista (data/santacruz/bruto.npz) e ajustadas na linha branca (santacruz_fino.py). Eixo inicial: OSM (ODbL). Nada vem de outro jogo."""
import os, json, numpy as np
from scipy.ndimage import gaussian_filter1d as g1
from velopark_tracado import reamostra, quadro, raio, alinha
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); D = os.path.join(R, 'data/santacruz'); LA0, LO0 = -29.8015, -52.4350; KX, KY = np.cos(np.radians(LA0)) * 111320, 110850.
LARGADA = (60.5, 14.6)      # linha branca no fim do concreto, sob o portico
REF = np.load(os.path.join(D, 'ref.npy')).astype(float); _n = quadro(np.c_[g1(REF[:, 0], 3, mode='wrap'), g1(REF[:, 1], 3, mode='wrap')])[1]
def em(s, l=0.):      # ponto a s metros do inicio da faixa lida e l para a esquerda
    i = int(round(s)) % len(REF); return tuple(REF[i] + _n[i] * l)
# Zebras: s inicial, s final, lado (+1 esquerda), altura (ESTIMADA), largura, tipo ('b' = as largas, quase brancas, do S)
_Z = [(712, 772, 1, .05, 1.), (897, 941, 1, .07, 2., 'b'), (988, 1041, 1, .04, .9), (1337, 1537, 1, .05, 1.), (1657, 1721, 1, .05, .9), (1962, 2008, 1, .06, 1.1), (2113, 2161, 1, .05, 1.), (2251, 2320, 1, .05, .9), (2629, 2669, 1, .05, 1.), (2932, 3125, 1, .05, 1.1), (3335, 3406, 1, .05, 1.),
      (3414, 3460.75 + 82, -1, .05, 1.1), (774, 826, -1, .05, 1.), (936, 981, -1, .07, 2., 'b'), (1261, 1306, -1, .05, .9), (1553, 1624, -1, .05, 1.1), (2032, 2110, -1, .05, 1.1), (2190, 2237, -1, .05, 1.1), (2691, 2869, -1, .05, 1.1), (3130, 3203, -1, .05, 1.)]
ZEBRAS = [(em(a), em(b), *r) for a, b, *r in _Z]; _zf = os.path.join(D, 'zebras.json'); ZEB = json.load(open(_zf)) if os.path.exists(_zf) else []      # ZEB: as mesmas, medidas na foto por santacruz_zebras.py
ZEBRAS_M = [(z['ini'], z['fim'], z['lado'], .05 if z['larga'] else z['alt'], 2. if z['larga'] else 1.1 if z['larg'] > 1.6 else round(min(max(z['larg'], .8), 1.4), 2), *(('b',) if z['larga'] else ())) for z in ZEB]
# Box: entra pela esquerda antes do tunel, passa entre o muro e os boxes, volta depois da torre
BOX = [em(3135, 1.5), em(3165, 2.4), em(3195, 3.6), em(3220, 4.6), (-170, -260.7), (-150, -258.7), (-130, -256.4), (-110, -253.2), (-92, -248.8), (-76, -243.2), (-62, -234.8), (-51.5, -223.5), (-45.8, -211), (-41.7, -199), (-37.7, -188), (-33.7, -178), (-15, -131.), (0, -93.2), (15, -55.5), (30.3, -17), (37.2, 1), (44, 17.8), (50, 32.6), (56.2, 47.5), (62.6, 62.5), (69, 77.4), em(296, 9.2), em(316, 7.2), em(338, 5.4), em(362, 4.2), em(390, 3.3), em(420, 2.6)]
RETAS = [(0, 420), (830, 890), (1095, 1230), (1740, 1925)]      # trechos retos, em metros da faixa lida
BOXES = ((-38, -177), (28, -16))      # face dos boxes; 21 de 8 m (vistoria de 2009)
from scipy.spatial import cKDTree
from shapely.geometry import Polygon, LineString
from shapely.ops import unary_union
import shapely
_rua = lambda W, l: LineString(W).buffer(l / 2, join_style=1)
ACESSO = [(-161, -500), (-161, -357), (-160.5, -310), (-161, -280), (-161.5, -255), (-161, -235), (-160, -215), (-156, -195), (-149, -178), (-139, -166), (-125, -160.5), (-108, -161), (-90, -167)]
# Vias: (nome, eixo, largura, se escura: o eixo e centrado na faixa escura da foto por santacruz_chao.py)
VIAS = [('acesso', ACESSO, 7.5, 0), ('patio', [(-119, -150), (-100, -112), (-80, -70), (-62, -34), (-45, -10), (-28, 6), (-12, 20)], 8, 0), ('ligacao', [(203, 519), (202, 495), (199, 470), (194, 445), (187, 425), (178, 395), (168, 366), (157, 336), (146, 308), (135, 283)], 5.6, 1), ('ligacao2', [(134, 281), (147, 288), (159, 294)], 4, 0),
    ('anel_ne', [(180, 589), (188, 598), (199, 607), (216, 619), (238, 624), (255, 631), (266, 651)], 6, 1), ('anel_oeste', [(180, 589), (160, 583), (135, 576), (90, 566), (42, 555), (0, 544), (-59, 539), (-100, 541), (-135, 547), (-200, 558), (-215, 562), (-240, 575), (-262, 592), (-278, 612), (-290, 635), (-303, 655), (-318, 668), (-335, 675), (-355, 677), (-375, 673), (-400, 664), (-425, 653), (-445, 642), (-460, 625), (-474, 606), (-481, 590), (-483, 570), (-481, 545), (-474, 522), (-466, 508), (-455, 492), (-440, 480), (-420, 470), (-400, 461), (-380, 452), (-360, 446), (-335, 433), (-308, 415), (-292, 390), (-283, 358), (-292, 330), (-318, 300), (-371, 255), (-412, 209), (-432, 150), (-428, 100), (-418, 60), (-413, 20), (-418, -20), (-422, -60), (-430, -100), (-440, -130), (-447, -165), (-450, -190), (-443, -225), (-437, -245), (-425, -272), (-410, -290), (-385, -305), (-360, -318), (-330, -325), (-300, -323), (-270, -318), (-240, -313), (-222, -313), (-205, -320), (-190, -331), (-169, -352)], 4.6, 1),
    ('dupla_o', [(-160, -354), (-120, -360), (-59, -364), (-20, -367), (-12, -364), (-2.5, -352), (2.5, -327), (10, -297), (27, -262), (40, -227), (50, -200), (62, -175), (80, -156), (105, -146), (132, -135), (142, -112), (140, -82), (135, -52), (134, -20), (139, 9), (150, 37), (159, 70), (173, 112), (187, 151), (201, 187), (212, 217), (226, 253), (237, 287), (248, 320), (259, 348), (268, 370), (279, 398), (288, 420), (293, 445), (292.5, 498), (290.5, 539), (294, 573), (291, 600), (284, 628), (272, 653), (265, 664)], 6.6, 1),
    ('dupla_l', [(-150, -366), (-100, -374), (-59, -377), (-20, -378), (-2, -372), (9, -357), (12, -332), (20, -302), (37, -265), (50, -230), (60, -205), (72, -180), (90, -164), (115, -155), (142, -145), (151, -127), (150, -95), (146, -65), (142, -32), (144, 0), (155, 37), (166, 70), (182, 114), (196, 151), (209, 181), (223, 214), (234, 248), (244, 278), (257, 309), (268, 339), (279, 370), (291, 406), (301, 428), (303, 459), (299, 509), (299, 553), (302, 581), (297, 612), (287, 645), (279, 669)], 6.6, 1),
    ('ramo1', [(223, 216), (240, 232), (254, 253), (257, 273), (268, 292), (276, 303)], 4, 1), ('ramo2', [(246, 278), (257, 286), (268, 291)], 4, 1), ('leste', [(291, 395), (302, 381), (319, 369), (347, 371), (388, 377), (424, 380)], 6, 1), ('ne1', [(283, 692), (360, 694), (442, 695)], 8, 0), ('ne2', [(291, 707), (360, 710), (442, 712)], 8, 0),
    ('sul_box', [(29, -217), (17, -245), (2, -270), (-20, -290), (-60, -298), (-95, -300)], 5, 1), ('velha', [(114, 6), (97, -20), (85, -70), (75, -115), (60, -150), (42, -190), (30, -217)], 7, 0), ('rodovia', [(-640, -192), (-574, -236), (-498, -292), (-438, -334), (-347, -406), (-250, -482)], 9, 0)]
_rf = os.path.join(D, 'vias.json'); _r = json.load(open(_rf)) if os.path.exists(_rf) and not os.environ.get('SCS_BRUTO') else {}; RUAS = [(_r.get(n, W), l) for n, W, l, _ in VIAS]
_ESC = [[(156, 537), (176, 559), (190, 569), (212, 576), (232, 580), (250, 578), (271, 571), (273.4, 558), (271, 540), (268, 528), (260, 510), (252, 496), (247, 488), (225, 505), (200, 525), (160, 528)]]      # escape asfaltada da curva 1
_PAT = [[(-150, -177), (-139, -170), (-108, -165), (-60, -175), (-56, -166), (-92, -154), (-104, -136), (-124, -146), (-141, -160)], [(-95, -160), (-58, -170), (-50, -173), (-38, -177), (28, -16), (40, 10), (57, 70), (57, 76), (44, 84), (30, 80), (20, 72), (15, 55), (0, 45), (-14, 25), (-22, 16), (-32, 0), (-48, -20), (-62, -60), (-78, -100), (-88, -135)], [(88, 188), (106, 272), (131, 276), (96, 190)], [(134, 76), (147, 120), (165, 170), (184, 214), (201, 259), (223, 320), (241, 345), (248, 334), (240, 314), (223, 278), (207, 237), (182, 181), (159, 120), (145.5, 78)], [(249, 687), (274, 703), (292, 700), (283, 670), (263, 656)], [(128, 8), (146, 6), (175, 95), (163, 98)]]
FAIXA = [(8.2, -128.5), (11.2, -129.5), (-14.6, -205.8), (-17.4, -204.6)]      # faixa branca de apoio por fora da zebra, na entrada da reta
_BRI = [[(190, 569), (212, 576), (232, 580), (250, 578), (271, 571), (268, 584), (258, 591.5), (244, 594), (224, 593.5), (205, 583)], [(193, 470), (192, 486), (180, 497), (160, 501), (130, 503), (100, 503), (80, 499), (60, 500), (48, 494), (30, 488), (10, 484), (-30, 487), (-80, 490), (-125, 486), (-150, 490), (-150, 487.5), (-120, 481), (-60, 468.5), (0, 455.5), (40, 445), (48, 455), (52, 468), (62, 476), (80, 480), (120, 481), (150, 482), (175, 478)],
    [(-442, 592), (-430, 604), (-410, 618), (-390, 625), (-372, 624), (-365, 616), (-385, 611), (-405, 605), (-420, 592), (-432, 580), (-441, 560), (-450, 562), (-450, 578)], [(-332, 586), (-345, 597), (-365, 600.5), (-385, 598), (-400, 588), (-411, 572), (-415, 555), (-411, 538), (-402, 524), (-394, 516), (-394, 530), (-396, 545), (-392, 560), (-385, 575), (-370, 585), (-350, 590)],
    [(-258, 283), (-270, 280), (-285, 277), (-310, 268), (-335, 251), (-355, 229), (-368, 208), (-376, 196), (-383, 197), (-380, 212), (-366, 235), (-348, 256), (-325, 274), (-305, 283), (-280, 286), (-258, 286)], [(-411, -160), (-405, -165), (-403, -190), (-396, -225), (-392, -240), (-399, -240), (-408, -215), (-413, -190), (-413, -165)], [(-48, 171), (-30, 172), (0, 190), (0, 199), (-8, 198), (-30, 184), (-45, 176)]]
CASCALHO = unary_union([Polygon(W).buffer(0) for W in ([(-107, 49.5), (-51, 49.5), (-47, 8), (-60, -8), (-85, -53), (-104, -83), (-119, -136), (-126, -129), (-107, -45), (-119, -7)],)])      # estacionamento de cascalho do lado de dentro
def _liso(W, v=3):      # arredonda os bicos do poligono lido a mao (Chaikin)
    W = np.asarray(W, float)
    for _ in range(v): B = np.roll(W, -1, 0); W = np.stack([.78 * W + .22 * B, .22 * W + .78 * B], 1).reshape(-1, 2)
    return Polygon(W).buffer(0)
PAV = unary_union([Polygon(W).buffer(0) for W in _ESC + _PAT] + [_rua(W, l) for W, l in RUAS]); BRITA = unary_union([_liso(W) for W in _BRI]).difference(PAV); CASCALHO = CASCALHO.difference(PAV)
# Entrada e saida do box: cada linha lida na foto ampliada (31/12/2026); antes saiam por afastamento do eixo e entortavam
SAIDA_FORA = np.array([(60, 14.9), (66, 13.42), (78, 11.21), (88, 10.85), (99, 10.6), (113, 10.05), (127, 9.5), (139, 8.95), (151, 8.35), (165, 7.6), (174, 7.15)])      # linha de fora da saida do box (s, lado), lida na foto; dela ate a pista e asfalto corrido
LINHAS = [[(-190, -265.1), (-180, -264.95), (-173.5, -264.45)], [(-129, -264.15), (-120, -264.05), (-110, -263.2), (-100, -261.6), (-97.5, -261.1)],
          [(-129.2, -259.95), (-120, -258.1), (-110, -255.6), (-100, -253.4), (-90, -251.2)], [(-129.4, -254.7), (-120, -253.1), (-110, -251.1), (-100, -248.8), (-90, -245.8)],
          [(45, 62.3), (52, 61.3), (55.6, 61.1), (58.1, 62.9), (61.6, 69.75), (63.75, 74.1), (70, 82.25), (76.25, 92.25)]]
ZEB_ENT = ([(-173.2, -264.7), (-150, -264.5), (-129.2, -264.2)], [(-173.2, -264.2), (-162, -263.2), (-150, -261.5), (-140, -260.6), (-129.2, -259.9)], 19, -1)      # setas: linha de baixo, linha de cima, quantas, rumo
HACH = [((-175 + 1.45 * k, -258.5 - .004 * k), (-173.8 + 1.45 * k, -260.5 + .14 * k)) for k in range(13)]      # riscos ao pe do muro da entrada
APOIO = [(-34, -15.6, -15.7), (-26, -15.4, -17.2), (-12, -15.1, -17.35), (20, -15., -17.25), (52, -14.9, -17.0), (66, -15.0, -16.9), (76, -15.3, -16.4), (82, -15.2, -15.3)]      # asfalto entre a zebra de fora da entrada da reta e a faixa de concreto: (metros ao longo do muro do box, de, ate)
def _da_regua(u, l): a, b = (np.array(em(*x)) for x in ((5, 8.7), (262, 8.8))); d = (b - a) / np.hypot(*(b - a)); return a + d * u + np.array([-d[1], d[0]]) * l
TOL_S, TOL_PONTA = 2.5, 8.      # asfalto de tolerancia atras da salsicha das curvas 2 e 3 (Raphael, 31/12/2026; nao aparece na foto de 09/2025): largura e sobra na saida ESTIMADAS (m)
def _tolerancia():
    r = []
    for z in ZEB:
        if not z['larga']: continue
        X = reamostra(bordas()[0 if z['lado'] > 0 else 1], .5); n = quadro(X)[1] * z['lado']; a, b = (int(np.argmin(np.hypot(*(X - np.array(z[k])).T))) for k in ('ini', 'fim')); m = (b - a) % len(X); u = np.arange(-6, m + int(2 * TOL_PONTA) + 1); i = (a + u) % len(X)
        f = np.clip(np.minimum((u + 6) / 16, (u[-1] - u) / 20), 0, 1); f = f * f * (3 - 2 * f); r.append(Polygon(np.vstack([X[i] - n[i] * .3, (X[i] + n[i] * ((2. + TOL_S) * f)[:, None])[::-1]])).buffer(0))
    r.append(Polygon([_da_regua(u, a) for u, a, b in APOIO] + [_da_regua(u, b) for u, a, b in APOIO[::-1]]).buffer(0)); return unary_union(r)
CONC = [(-55, -186), (-30, -194), (-14, -188), (68, 13), (54, 19)]      # reta em concreto: a malha usa so o que cai dentro da pista
def piso(p, m='pav'): p = np.asarray(p, float); return shapely.contains_xy({'pav': _PF, 'brita': BRITA, 'cascalho': CASCALHO}[m], p[:, 0], p[:, 1])
# Borda direita relida em 31/12/2026 com o muro reto do box como regua: (metros ao longo dele, afastamento). Na saida da zebra de fora da entrada da reta o concreto segue quase reto; em 550 nao ha estreitamento
RELIDO_DIR = [[(-30, -14.95), (-10, -14.55), (20, -14.4), (55, -14.25), (72, -14.4), (90, -14.75), (110, -15.12), (130, -15.47), (150, -15.75), (172, -15.9)], [(500, -17.28), (520, -17.42), (540, -17.4), (560, -17.22), (580, -16.85), (600, -16.38)]]
def _regua(W):
    from scipy.interpolate import PchipInterpolator as Pch
    a, b = (np.array(em(*x)) for x in ((5, 8.7), (262, 8.8))); d = (b - a) / np.hypot(*(b - a)); m = np.array([-d[1], d[0]]); W = W.copy(); w = W - a; u, l = w @ d, w @ m; l0 = l.copy()
    for T in RELIDO_DIR:
        T = np.array(T, float); k = (u > T[0, 0]) & (u < T[-1, 0]) & (abs(l + 15) < 6); f = np.clip(np.minimum(u - T[0, 0], T[-1, 0] - u) / 12, 0, 1); f = f * f * (3 - 2 * f); l[k] = (l + (Pch(*T.T)(np.clip(u, T[0, 0], T[-1, 0])) - l) * f)[k]
    return W + m * (l - l0)[:, None]
def bordas():
    f = os.path.join(D, 'fino.npz')
    if os.path.exists(f) and not os.environ.get('SCS_BRUTO'): z = np.load(f); return z['esq'], _regua(z['dir'])
    z = np.load(os.path.join(D, 'bruto.npz')); c = z['c'].astype(float); n = quadro(c)[1]; return c + n * z['e'][:, None], c + n * z['d'][:, None]
PAV = PAV.union(_tolerancia()); _PF = PAV.union(Polygon(FAIXA))
def eixo():
    """Centro do asfalto (passo ~1 m, s = 0 na largada) e distancia ate cada borda."""
    E, Q = bordas(); s_ = lambda a, k: np.c_[g1(a[:, 0], k, mode='wrap'), g1(a[:, 1], k, mode='wrap')]; P = reamostra(REF, 1.)
    for v in range(14): n = quadro(s_(P, 5))[1]; l, r = raio(P, n, E, 25, True, -14.), raio(P, -n, Q, 25, True, -14.); P = P + n * (.7 * np.clip((l - r) / 2, -5, 5))[:, None]; P = reamostra(s_(P, 7), 1.)
    i = int(np.argmin(np.hypot(*(P - LARGADA).T))); P = np.roll(P, -i, 0); n = quadro(P)[1]; return P, n, raio(P, n, E, 25, True), raio(P, -n, Q, 25, True)
if __name__ == '__main__':
    P, n, l, r = eixo(); L = np.hypot(*(np.roll(P, -1, 0) - P).T).sum(); print('volta %.0f m (publicada 3.531), largura %s' % (L, np.percentile(l + r, [0, 5, 50, 95, 100]).round(1)), 'descentro max %.1f' % abs(l - r).max())
    t = quadro(P)[0]; h = np.unwrap(np.arctan2(t[:, 1], t[:, 0])); k = g1(np.gradient(h), 4); print('raio min %.1f' % (1 / abs(k).max())); i = 0; g = np.where(k > .004, 1, np.where(k < -.004, -1, 0))
    while i < len(g):
        j = i
        while j < len(g) and g[j] == g[i]: j += 1
        a = np.degrees(k[i:j].sum())
        if g[i] and abs(a) > 6: print('  s %4d-%4d %s %4.0f graus, raio min %.0f, largura %.0f' % (i, j, 'esq' if a > 0 else 'dir', abs(a), 1 / abs(k[i:j]).max(), (l + r)[i:j].mean()))
        i = j
