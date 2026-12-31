"""Ajuste fino das bordas de Santa Cruz na linha branca, com a mesma busca de velopark_fino.py. Saida: data/santacruz/fino.npz. Precisa da foto (santacruz_foto.py)."""
import os, numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates as mc
import velopark_fino as F, santacruz_tracado as V
I = np.asarray(Image.open(os.path.join(V.R, 'data/raw/santacruz/foto.png'))).astype(float).mean(-1)
F.brilho = lambda X: mc(I, [(850 - X[..., 1]) / .2 - .5, (X[..., 0] + 650) / .2 - .5], order=3, mode='nearest')
def main():
    os.environ['SCS_BRUTO'] = '1'; out = {}
    for nome, sg, W in (('esq', 1, V.bordas()[0]), ('dir', -1, V.bordas()[1])):
        Q = V.reamostra(np.c_[V.g1(W[:, 0], 5, mode='wrap'), V.g1(W[:, 1], 5, mode='wrap')], .5); m = V.quadro(Q)[1] * sg; ze = np.zeros(len(Q), bool)
        for z in V.ZEBRAS:
            if z[2] == sg: a, b = (int(np.argmin(np.hypot(*(Q - x).T))) for x in z[:2]); ze[(a + np.arange((b - a) % len(Q) + 1)) % len(Q)] = True
        o, nit = F.segue(Q, m, .8, .3, True, zeb=ze); s = V.REF; i = V.cKDTree(s).query(Q)[1]; lado = (i > 3225) | (i < 380) if sg > 0 else (i > 3405) | (i < 95) | ((i > 715) & (i < 780)); nit = np.where(lado, -9, nit)      # box, muro branco e escape asfaltada enganam a busca
        X, p = F.aplica(Q, m, o, nit, 4., True)
        if sg < 0: X = X + m * (.85 * np.clip(1 - abs(i - 735) / 34, 0, 1) ** .7)[:, None]      # saida larga da curva 1, conferida na foto
        X = np.c_[V.g1(X[:, 0], 7, mode='wrap'), V.g1(X[:, 1], 7, mode='wrap')]; i = V.cKDTree(s).query(X)[1]; R = []
        for a, b in V.RETAS:      # reta e reta: ajuste por minimos quadrados na linha medida
            w = X[(i > a) & (i < b)]; c = w.mean(0); d = np.linalg.svd(w - c, full_matrices=False)[2][0]; u = (w - c) @ d; e = (w - c) @ np.array([-d[1], d[0]]); print('  reta %d-%d: desvio medio %.2f m, maximo %.2f m' % (a, b, np.sqrt((e ** 2).mean()), abs(e).max())); R.append((tuple(c + d * u.min()), tuple(c + d * u.max())))
        X = V.alinha(X, R, 30.); out[nome] = X; print('%s: medido em %.0f%%, correcao mediana %.2f m, p95 %.2f m' % (nome, 100 * p.mean(), np.median(abs(o[p > 0])), np.percentile(abs(o[p > 0]), 95)))
    np.savez_compressed(os.path.join(V.D, 'fino.npz'), **out)
if __name__ == '__main__': main()
