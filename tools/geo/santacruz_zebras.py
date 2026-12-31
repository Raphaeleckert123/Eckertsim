"""Mede na foto cada zebra de Santa Cruz ao longo da borda ja ajustada: comeco, fim, largura e a posicao de cada bloco branco. Saida: data/santacruz/zebras.json. Rodar depois de santacruz_fino.py."""
import os, json, numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates as mc, gaussian_filter1d as g1
import santacruz_tracado as V
I = np.asarray(Image.open(os.path.join(V.R, 'data/raw/santacruz/foto.png'))).astype(float); am = lambda X, k: mc(I[..., k], [(850 - X[..., 1]) / .2 - .5, (X[..., 0] + 650) / .2 - .5], order=1, mode='nearest')
def main(ver=False):
    out = []; E, D = V.bordas(); fig = []
    for a, b, sg, h, wd, *t in V.ZEBRAS:
        X = E if sg > 0 else D; n = len(X); i0, i1 = (int(np.argmin(np.hypot(*(X - p).T))) for p in (a, b)); m = (i1 - i0) % n; ix = (i0 - 30 + np.arange(m + 60)) % n; nn = V.quadro(X)[1][ix] * sg; l = np.arange(-1.5, 4.01, .1); P = X[ix][:, None] + nn[:, None] * l[None, :, None]; B = np.stack([am(P, k) for k in range(3)], -1); lu = B.mean(-1)
        f = lu[:, (l > .3) & (l < (2.0 if t else 1.2))].mean(1); fs = g1(f, 1.); base = np.percentile(lu[:, l > 1.4], 30); br = fs > base + (30 if not t else 45)
        j = np.flatnonzero(br); j = j[(j > 12) & (j < m + 48)]; s0, s1 = j[0], j[-1]; pf = lu[j].mean(0); topo = pf[(l > 0) & (l < 2.5)].max(); meio = (topo + base) / 2; ac = l[(pf > meio) & (l > -.6) & (l < 3.4)]; w = float(ac[-1] - max(ac[0], 0.))
        blocos = []; r = g1(lu[:, (l > .2) & (l < w)].mean(1), 1.2); loc = np.convolve(np.pad(r, 14, 'edge'), np.ones(29) / 29, 'valid'); q = r > loc; q &= (np.arange(len(r)) >= s0 - 1) & (np.arange(len(r)) <= s1 + 1); d = np.diff(np.r_[0, q.astype(int), 0]); ini, fim = np.flatnonzero(d == 1), np.flatnonzero(d == -1); bl = [(x * .5, y * .5) for x, y in zip(ini, fim) if y - x >= 2]; pa = float(np.median(np.diff([(x + y) / 2 for x, y in bl]))) if len(bl) > 3 else 0.
        p0, p1 = X[ix[max(s0 - 1, 0)]], X[ix[min(s1 + 1, len(ix) - 1)]]; centros = [X[ix[int(x + y)]].round(2).tolist() for x, y in bl]
        out.append(dict(ini=p0.round(2).tolist(), fim=p1.round(2).tolist(), lado=sg, alt=h, larg=round(min(max(w, .7), 2.6), 2), larga=bool(t), passo=round(pa, 2), blocos=centros if not t else [])); print('lado %+d  s %4d  comprimento %.0f m (lido %.0f)  largura %.2f (lida %.2f)  blocos %d, passo %.1f m' % (sg, V.cKDTree(V.REF).query(p0)[1], (s1 - s0) / 2, m / 2, w, wd, len(bl), pa))
        fig.append(np.clip(np.repeat(np.repeat(B[:, ::-1].transpose(1, 0, 2), 3, 0), 3, 1), 0, 255).astype('u1'))
    json.dump(out, open(os.path.join(V.D, 'zebras.json'), 'w'))
    W = max(f.shape[1] for f in fig); H = sum(f.shape[0] + 4 for f in fig); S = np.zeros((H, W, 3), 'u1'); y = 0
    for f in fig: S[y:y + f.shape[0], :f.shape[1]] = f; y += f.shape[0] + 4
    if os.environ.get('VER'): Image.fromarray(S).save(os.environ['VER'])
if __name__ == '__main__': main()
