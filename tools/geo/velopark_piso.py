"""Separa na foto o que e pavimentado (asfalto) e o que e chao batido/brita em todo o autodromo e arredores: patios, infield, estacionamento, estradas de acesso. Saida: data/velopark/piso.npz com contornos em metros (nada da imagem vai junto).
Por cor: asfalto e cinza-pardo, chao batido e mais claro e avermelhado, mato e verde; a leitura de cada ponto e a media de ~1 m."""
import os, numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as gf, median_filter, label, binary_opening, binary_closing, binary_fill_holes
import velopark_tracado as V
FORA = [[(334, 480), (330, 300), (331, 60), (329, -100), (334, -190), (322, -240), (300, -275), (262, -310), (200, -325), (150, -345), (141, -420), (112, -480), (108, -600), (400, -600), (400, 480)],      # campo e mata do lado leste
        [(-160, 420), (-30, 418), (-30, 395), (-120, 350), (-160, 365)],
        [(312, 145), (321, 145), (333.5, 325), (320.5, 325)], [(292, -95), (316, -95), (318, 120), (308, 120)]]      # grama entre a pista e o muro na oposta: manchas secas nao sao asfalto
def mascara():
    F = np.asarray(Image.open(os.path.join(V.R, 'data/raw/velopark/foto.png')).convert('RGB').resize((1120, 2160), Image.BOX)).astype(float); r, g, b = (gf(F[..., k], 1.2) for k in range(3)); lu = (r + g + b) / 3; vd = g - (r + b) / 2      # 0,5 m por ponto
    pav = (vd < 8.6) & (lu > 60) & (r >= g - 1.5); ver = r - b; soja = gf(ver, 4); terra = pav & (soja > 33)
    y, x = np.mgrid[:2160, :1120]; p = np.c_[-160 + (x.ravel() + .5) * .5, 480 - (y.ravel() + .5) * .5]
    from bake_velopark import dentro
    f = np.zeros(p.shape[0], bool)
    for W in FORA: f |= dentro(p, W)
    f = f.reshape(pav.shape); return pav & ~f, terra & ~f, F
def limpa(m, a, furo):
    m = binary_opening(binary_closing(m, iterations=2), iterations=2); l, n = label(m); c = np.bincount(l.ravel()); c[0] = 0; m = (c >= a * 4)[l]; l, n = label(~m); c = np.bincount(l.ravel()); return m | ((c < furo * 4)[l] & ~m)
if __name__ == '__main__':
    p, t, F = mascara(); p = limpa(p, 60, 25); t = limpa(t & p, 150, 60) & p
    from scipy.spatial import cKDTree
    y, x = np.mgrid[:p.shape[0], :p.shape[1]]; q = np.c_[-160 + (x.ravel() + .5) * .5, 480 - (y.ravel() + .5) * .5]; tr = cKDTree(np.vstack([V.reamostra(W, .5, False) for W in V.TRILHAS])).query(q, distance_upper_bound=1.5)[0].reshape(p.shape) < 1.5; t |= tr & ~p; p |= tr; np.savez_compressed(os.path.join(V.D, 'piso.npz'), pav=np.packbits(p), terra=np.packbits(t), forma=np.array(p.shape)); print('asfalto %.0f m2, chao batido %.0f m2' % ((p & ~t).sum() / 4, t.sum() / 4))
    o = F * .55; o[p & ~t] += (0, 40, 110); o[t] += (110, 60, 0); Image.fromarray(np.clip(o, 0, 255).astype('u1')).save('/home/claude/velo/piso.png')
