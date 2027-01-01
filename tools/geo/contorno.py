"""Poligonos (com furos) onde f > nivel numa grade x, y: quadrados marchantes e shapely, sem depender do contourpy."""
import numpy as np
from shapely import linestrings, contains_xy
from shapely.ops import polygonize
def poligonos(x, y, f, nivel=.5):
    x, y, f = np.asarray(x, float), np.asarray(y, float), np.asarray(f, float); f = np.pad(f, 1, constant_values=min(0., nivel - .5)); f = np.where(f == nivel, nivel + 1e-9, f)      # a moldura fecha o que toca a borda
    e = lambda a: np.r_[2 * a[0] - a[1], a, 2 * a[-1] - a[-2]]; x, y = e(x), e(y); a, b, c, d = f[:-1, :-1], f[:-1, 1:], f[1:, 1:], f[1:, :-1]; k = (a > nivel) * 1 + (b > nivel) * 2 + (c > nivel) * 4 + (d > nivel) * 8
    T = {1: [(3, 0)], 2: [(0, 1)], 3: [(3, 1)], 4: [(1, 2)], 5: [(3, 0), (1, 2)], 6: [(0, 2)], 7: [(3, 2)], 8: [(2, 3)], 9: [(2, 0)], 10: [(0, 1), (2, 3)], 11: [(2, 1)], 12: [(1, 3)], 13: [(1, 0)], 14: [(0, 3)]}; S = []
    def ponto(l, i, j):      # cruzamento no lado l; conta sempre no mesmo sentido, para celulas vizinhas darem o mesmo numero
        i0, j0, i1, j1 = ((i, j, i, j + 1), (i, j + 1, i + 1, j + 1), (i + 1, j, i + 1, j + 1), (i, j, i + 1, j))[l]; p, q = f[i0, j0], f[i1, j1]; w = (nivel - p) / (q - p); return np.c_[x[j0] + (x[j1] - x[j0]) * w, y[i0] + (y[i1] - y[i0]) * w]
    for v, L in T.items():
        i, j = np.nonzero(k == v)
        if len(i): S += [np.stack([ponto(p, i, j), ponto(q, i, j)], 1) for p, q in L]
    if not S: return []
    S = np.round(np.concatenate(S), 7); S = S[(S[:, 0] != S[:, 1]).any(1)]; R = []
    for p in polygonize(list(linestrings(S))):
        r = p.representative_point(); j = np.clip(np.searchsorted(x, r.x) - 1, 0, len(x) - 2) if x[1] > x[0] else np.clip(np.searchsorted(-x, -r.x) - 1, 0, len(x) - 2); i = np.clip(np.searchsorted(y, r.y) - 1, 0, len(y) - 2) if y[1] > y[0] else np.clip(np.searchsorted(-y, -r.y) - 1, 0, len(y) - 2)
        u, w = (r.x - x[j]) / (x[j + 1] - x[j]), (r.y - y[i]) / (y[i + 1] - y[i])
        if (f[i, j] * (1 - u) + f[i, j + 1] * u) * (1 - w) + (f[i + 1, j] * (1 - u) + f[i + 1, j + 1] * u) * w > nivel: R.append(p)
    return R
if __name__ == '__main__':      # anel: area e furo conhecidos
    g = np.arange(-30, 30.1, .5); X, Y = np.meshgrid(g, g); r = np.hypot(X, Y); P = poligonos(g, g, .5 + np.minimum(20 - r, r - 8) * .1); print(len(P), [round(p.area, 1) for p in P], 'esperado', round(np.pi * (400 - 64), 1), 'furos', [len(p.interiors) for p in P])
