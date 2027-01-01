"""Muros, pneus e cercas do Velopark, relidos em 30/12/2026 na foto esticada ao longo de cada um (0,1 m por ponto). Reta e reta ajustada; curva e spline continua. A fisica e a malha usam a mesma linha.
Cada peca: (lado da pista +1 esquerda, 0 fora do alcance da pista, tipo, pontos x y a cada 0,5 m)."""
import os
import numpy as np
from scipy.interpolate import splprep, splev
import velopark_tracado as V
_t = {}
def _em(W, L):      # (metros ao longo da linha antiga, desvio lido; + = esquerda dela)
    k = id(W)
    if k not in _t: P = V.reamostra(W, .5, False); T = np.gradient(P, axis=0); T /= np.hypot(*T.T)[:, None]; T = np.c_[np.convolve(np.pad(T[:, 0], 4, 'edge'), np.ones(9) / 9, 'valid'), np.convolve(np.pad(T[:, 1], 4, 'edge'), np.ones(9) / 9, 'valid')]; _t[k] = P, np.c_[-T[:, 1], T[:, 0]] / np.hypot(*T.T)[:, None]
    P, n = _t[k]; return [tuple(P[min(int(round(s * 2)), len(P) - 1)] + n[min(int(round(s * 2)), len(P) - 1)] * o) for s, o in L]
def reta(p, g=1):      # ajuste de reta (g=1) ou de arco bem aberto (g=2) por minimos quadrados
    p = np.array(p); c = p.mean(0); d = np.linalg.svd(p - c, full_matrices=False)[2][0]; d = d if (p[-1] - p[0]) @ d > 0 else -d; n = np.array([-d[1], d[0]]); u, v = (p - c) @ d, (p - c) @ n; f = np.polyfit(u, v, g); reta.erro = float(abs(np.polyval(f, u) - v).max()); x = np.arange(u.min(), u.max() + .01, .5); return c + np.outer(x, d) + np.outer(np.polyval(f, x), n)
def curva(p, e=.30):
    p = np.array(p, float); s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; tck, _ = splprep(p.T, u=s, s=len(p) * e * e, k=min(3, len(p) - 1)); return V.reamostra(np.array(splev(np.arange(0, s[-1] + .01, .25), tck)).T, .5, False)
E, D = V.MURO_E, V.MURO_D; e0, e1, e3, e4, e5, e6 = E[0], E[1], E[3], E[4], E[5], E[6]; d0, d1 = D[0], D[1]
MUROS = [
    (1, 'concreto', reta(_em(e0, [(20, .12), (50, .1), (100, -1.4), (150, -2.7), (200, -3.8), (245, -4.5), (300, -2.4), (350, .4), (380, 2.), (396, 2.8), (450, 1.35), (495, .7), (560, .9), (620, .85), (690, 1.1), (728, 1.6), (758, .85)]), 2)),
    (1, 'concreto', curva(_em(e1, [(5, -.2), (18, .7), (32, 1.5), (46, .55), (59, -.35), (66, -2.25), (72, -2.45), (78, -1.35), (86, -2.45), (94, -1.45), (101, -2.45), (110, -.95), (118, .1)]))),
    (1, 'concreto', reta([(48.7, -325), (46.8, -350), (45.3, -370), (44.45, -389)])), (1, 'concreto', reta([(43.7, -400.6), (42.1, -425), (41.1, -438.5)])),
    (0, 'concreto', reta([(114.1, 372.4), (109.8, 299.6), (105.7, 240), (102.6, 192), (97.9, 123), (91.4, 25.7), (88.3, -22), (81.3, -120), (81.1, -127.8)], 2)), (0, 'concreto', np.vstack([curva([(87.2, -130.8), (84.5, -132.5), (82.7, -135), (81.3, -138.5), (80.4, -143), (79.4, -150), (78.6, -157)], .06), reta([(78.2, -164), (73.6, -240), (69.4, -300), (66.4, -345), (61.8, -408), (59.7, -440)], 2)])), (0, 'pneus', curva([(24, -405), (26.6, -402.5), (27.3, -395), (28.2, -390.6), (30, -389), (36.5, -385.8)], .15)), (0, 'pneus', reta([(35.5, -396.3), (41, -392.3), (43.6, -389.5)])), (0, 'pneus', reta([(14, -421), (25.5, -412.6)])), (0, 'pneus', reta([(26, -412.6), (25.6, -441)])), (1, 'muro', curva([(60, -441), (62, -443.8), (70, -444.8), (80, -444.6), (88, -444)], .15)),
    (1, 'pneus', curva(_em(e3, [(44, 0), (60, .1), (80, -.05), (100, -.25), (110, -.6)]))),
    (1, 'muro', curva(_em(e3, [(111, 0), (120, .85), (135, .4), (142, -1.), (155, -1.25), (169, -2.6), (185, -1.), (200, -1.75), (215, -1.), (230, -1.85), (245, -1.), (260, -1.7), (275, -2.), (285, 0), (300, -.65), (320, -.35), (337, 1.5)]), .8)),
    (1, 'muro', curva(_em(e4, [(0, -.9), (20, -.1), (40, -.7), (60, -1.45), (90, -3.45), (110, -3.55), (130, -2.7), (143, -3.25), (151, -.7)]), .45)),
    (1, 'concreto', curva(_em(e5, [(8, -.15), (15, 1.35), (22, 1.85), (31, 2.6), (45, 2.45), (55, 2.7), (65, 4.25), (80, 3.1), (96, 1.25), (114, 1.75), (128, -.55)]), .5)),
    (1, 'concreto', np.vstack([reta([(102, 403.), (120, 402.4), (145, 401.7), (153, 401.5)]), curva([(154, 401.4), (160, 400.4), (166, 398.2), (172, 394.3), (178, 387.7), (182.6, 379.8), (185.2, 370.5), (186.2, 361), (185.8, 351.5)], .2)])),
    (-1, 'concreto', reta(_em(d0, [(2, .15), (30, .15), (60, .15), (100, .1), (150, 0), (200, 0), (250, .05), (300, .1), (350, .15), (411, .15)]), 2)), (-1, 'concreto', reta(_em(d0, [(428, .25), (480, .3), (540, .4), (600, .45), (624, .45)]), 1)),
    (-1, 'concreto', reta([(31.45, -298.8), (30.95, -306), (30.5, -312.6)])), (-1, 'muro', curva([(30, -298.4), (13, -309), (-3, -316.4), (-19, -322.4), (-35, -328.4), (-59, -336.6)], .3)), (-1, 'muro', curva([(-59, -337), (-62, -366), (-69, -406), (-76, -450), (-83, -488), (-86.6, -509)], .5)), (-1, 'muro', curva([(-86, -509.5), (-61, -517), (-42, -528), (-31, -536), (5, -549), (60, -551)], .5)), (-1, 'muro', reta([(61, -550), (71, -534), (86, -509)])),
    (-1, 'pneus', reta([(88.6, -463.8), (84, -471), (79.2, -478.4)])), (-1, 'pneus', curva([(79.2, -479.2), (80.9, -488), (83.4, -499), (86, -509)], .1)),
    (-1, 'muro', curva(_em(d1, [(5, .9), (10, .3), (18, 0), (30, -1.2), (42, -1.1), (52, -1.6)]), .3)), (-1, 'pneus', curva(_em(d1, [(55, -1.9), (62, -.1), (80, 1.2), (100, 2.45), (125, 3.45), (143, 3.35), (152, 1.7), (160, -1.8), (167, -3.4)]), .5)), (-1, 'muro', curva(_em(d1, [(168, -3.6), (175, -4.3), (183, -5.3), (195, -4.3), (210, -2.6), (224, -.7), (243, 0)]), .5)),
    (-1, 'pneus', curva([(227, -316), (247, -308), (267, -296), (285, -280), (297, -262), (309, -240), (317, -218), (324, -192), (327.4, -166), (326.6, -140), (323, -128), (315, -119.6)], .5)), (-1, 'muro', curva([(321, -113), (319, -96), (316.2, -78), (316.4, -60)] + _em(d1, [(600, -1.8), (640, -1.3), (700, -.15), (740, 0), (780, -.75), (840, -.5), (900, -.2), (920, 1.), (945, 3.3)]), .6)),
    (-1, 'muro', reta([(335.9, 331), (342, 346)])), (-1, 'muro', reta([(342.4, 346), (343.5, 408)])), (-1, 'muro', reta([(343.5, 408), (325, 422.5)])), (-1, 'muro', curva([(325, 422.5), (291, 425), (260, 423.5), (225, 421.4)], .3)), (-1, 'muro', reta([(224, 421.4), (180, 421.8), (140, 421.7), (100, 421.6), (62, 421.3), (14, 421)], 1)), (-1, 'muro', reta([(13, 420), (12.5, 400), (12, 380)], 1)),
    (-1, 'pneus', curva([(13, 379), (25, 374), (40, 368.6), (50, 365.2), (60, 362), (66.5, 358.6), (71, 353.6), (73.6, 347), (74.4, 341), (74.2, 333)], .25)),
]
MUROS = [(a, b, np.asarray(c)) for a, b, c in MUROS]
# Vistoria do Nobres do Grid (03/2016, fotos de cada curva): muro de concreto com tela e pneus aparafusados na frente nas areas de escape
_comp = lambda c, x, y: np.hypot(*(np.asarray(c) - (x, y)).T).min() < 3
for _i, (_l, _t, _c) in enumerate(MUROS):
    if _l == -1 and _t == 'muro' and any(_comp(_c, *q) for q in ((-72, -420), (0, -547), (75, -528), (125, -453), (165, -307), (339, 338), (343, 380), (335, 415), (270, 424), (12.5, 400))): MUROS[_i] = (_l, 'pneus', _c)
def _fino():      # concreto: topo claro achado na foto, abaixo do pixel, e realinhado
    from velopark_fino import segue
    for i, (l, t, p) in enumerate(MUROS):
        if t != 'concreto': continue
        T = np.gradient(p, axis=0); n = np.c_[-T[:, 1], T[:, 0]] / np.hypot(*T.T)[:, None]; o, q = segue(p, n, 1.3, .6, rig=30.); ok = q > 12; m = np.convolve(np.pad(ok.astype(float), 15, 'edge'), np.ones(31) / 31, 'valid'); u = np.arange(len(p))
        if ok.mean() > .25:
            g_ = lambda a: np.convolve(np.pad(a, 12, 'edge'), np.hanning(27)[1:-1] / np.hanning(27).sum(), 'valid'); o = g_(np.interp(u, u[ok], o[ok]))
        if len(p) > 300 and ok.mean() > .25:      # muro comprido: so desvio de grau baixo; o resto e ruido da foto, nao muro torto
            x_ = u / len(u) * 2 - 1; w_ = ok.astype(float)
            for _ in range(8): f_ = np.polyfit(x_, o, 3, w=w_ + 1e-6); w_ = ok / (1 + ((o - np.polyval(f_, x_)) / .15) ** 2)
            o = np.polyval(f_, x_)
        if ok.mean() > .25: MUROS[i] = (l, t, p + n * o[:, None]); print('  muro %d: topo visto em %.0f%%, ajuste mediano %.2f m, max %.2f' % (i, 100 * ok.mean(), np.median(abs(o)), abs(o).max()))
_f = os.path.join(V.D, 'muros.npz')
if __name__ == '__main__': _fino(); np.savez_compressed(_f, **{'m%d' % i: p for i, (_, _, p) in enumerate(MUROS)})
elif os.path.exists(_f):
    _z = np.load(_f); MUROS = [(l, t, _z['m%d' % i]) for i, (l, t, _) in enumerate(MUROS)] if len(_z.files) == len(MUROS) else MUROS
def _vitoria():      # trackwalk do Nobres do Grid (foto '17 vitoria'): a direita, pneus ate antes da placa de 50, depois muro branco limpo ate a curva, depois pneus de novo; a esquerda, pneus no trecho reto
    o = []
    for l, t, p in MUROS:
        if l == -1 and t in ('muro', 'concreto') and abs(p[:, 1] - 421.5).max() < 2.5 and len(p) > 200:
            x = p[:, 0]; c = [0, int(np.argmin(abs(x - 145))), int(np.argmin(abs(x - 62))), len(p) - 1]; o += [(l, t_, p[a:b + 1]) for t_, a, b in zip(('pneus', 'branco', 'pneus'), c[:-1], c[1:]) if b - a > 4]
        elif l == 1 and t == 'concreto' and np.hypot(*(p[0] - (102, 403)).T) < 3: k = int(np.argmin(abs(p[:, 0] - 152) + 9 * (p[:, 1] < 400))); o += [(l, 'pneus', p[:k + 1]), (l, t, p[k:])]
        else: o.append((l, t, p))
    return o
MUROS = _vitoria(); assert sum(t == 'branco' for _, t, _ in MUROS) == 1
if __name__ == '__main__':
    import sys; sys.path.insert(0, '/home/claude/velo'); from vcorte import c as corte
    for i, (l, t, p) in enumerate(MUROS): T = np.diff(p, axis=0); h = np.unwrap(np.arctan2(T[:, 1], T[:, 0])); print(i, l, t, '%.0f m, maior quina %.1f graus' % (len(p) / 2, np.degrees(abs(np.diff(h)).max())))
    A = [([tuple(q) for q in p], {'concreto': (255, 60, 255), 'pneus': (255, 220, 0), 'muro': (0, 255, 255), 'branco': (255, 255, 255)}[t]) for l, t, p in MUROS]; corte(-95, 200, -550, -270, 5, '/home/claude/velo/w1.png', A, g=0); corte(0, 345, 230, 430, 4.6, '/home/claude/velo/w2.png', A, g=0, br=1.4); corte(95, 335, -330, -60, 5, '/home/claude/velo/w3.png', A, g=0); corte(30, 120, -130, 240, 4.2, '/home/claude/velo/w4.png', A, g=0)
