"""Ajuste fino das bordas de Santa Cruz. 1) procura a linha branca na foto (busca de velopark_fino.py); 2) passa por ela a curva cuja curvatura varia com mais suavidade (transicoes de projeto), sem ondulacao lateral.
O passo 2 minimiza a distancia ate a linha medida mais a variacao da curvatura; pontos fora da curva perdem peso. Saida: data/santacruz/fino.npz. Precisa da foto (santacruz_foto.py)."""
import os, numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates as mc, median_filter
from borda_suave import suave
import velopark_fino as F, santacruz_tracado as V
I = np.asarray(Image.open(os.path.join(V.R, 'data/raw/santacruz/foto.png'))).astype(float).mean(-1)
F.brilho = lambda X: mc(I, [(850 - X[..., 1]) / .2 - .5, (X[..., 0] + 650) / .2 - .5], order=3, mode='nearest')
def face(Q, m, ze, alc=1.9):
    """Nas zebras a borda da pista e a face de dentro dos blocos brancos: afastamento onde o brilho sobe do asfalto para o branco."""
    l = np.arange(-3., 2.61, .05); j = np.flatnonzero(ze); B = V.g1(F.brilho(Q[j][:, None] + m[j][:, None] * l[None, :, None]), 2., axis=1); o, p = np.zeros(len(Q)), np.zeros(len(Q))
    for a, r in zip(j, B):
        base = np.median(r[l < -2.1]); jan = (l > -alc) & (l < 1.6); cand = np.flatnonzero(jan[1:-1] & (r[1:-1] >= r[:-2]) & (r[1:-1] > r[2:]) & (r[1:-1] > base + 28)) + 1
        if not len(cand): continue
        pk = int(cand[0]); q = r[pk]      # o primeiro pico depois do asfalto: na largada ha outra faixa branca por fora
        c = pk
        while c > 0 and r[c] > (q + base) / 2: c -= 1
        if l[c] > -alc and l[pk] - l[c] < 1.7: o[a], p[a] = l[c], 2.5
    return o, p
def mede(nome, sg, Q, alc):
    m = V.quadro(Q)[1] * sg; ze = np.zeros(len(Q), bool)
    for z in V.ZEBRAS:
        if z[2] == sg: a, b = (int(np.argmin(np.hypot(*(Q - x).T))) for x in z[:2]); ze[(a + np.arange((b - a) % len(Q) + 1)) % len(Q)] = True
    o, nit = F.segue(Q, m, alc, .3, True, zeb=ze); i = V.cKDTree(V.REF).query(Q)[1]; fora = (i > 3225) | (i < 380) if sg > 0 else (i > 3405) | (i < 95); p = np.clip((median_filter(nit, 9, mode='wrap') - 3.) / 6, 0, 1); p[(abs(o) > alc - .06) | fora] = 0 # box e muro branco enganam a busca
    fo, fp = face(Q, m, ze); o = np.where(ze, fo, o); p = np.where(ze, fp, p); return m, o, p, i
RETA = (V.em(5, 8.7), V.em(262, 8.8))      # muro do box: a reta principal e paralela a ele. Distancias da borda ate ele medidas na foto
RELIDO = [(735, 34, -.85, -1), (880, 36, .9, -1), (1522, 24, -1., -1)]      # (s da faixa, meia largura, metros para a esquerda, borda): leitura a mao corrigida depois de sobrepor na foto
def main():
    os.environ['SCS_BRUTO'] = '1'; out = {}
    for nome, sg, W in (('esq', 1, V.bordas()[0]), ('dir', -1, V.bordas()[1])):
        Q = V.reamostra(np.c_[V.g1(W[:, 0], 5, mode='wrap'), V.g1(W[:, 1], 5, mode='wrap')], .5)
        for c, larg, d, lado in RELIDO:
            if lado == sg: i = V.cKDTree(V.REF).query(Q)[1]; Q = V.reamostra(Q + V.quadro(Q)[1] * (d * np.clip(1 - abs(i - c) / larg, 0, 1) ** .7)[:, None], .5)
        for alc, on in ((.9, 50.), (.6, 55.)): m, o, p, i = mede(nome, sg, Q, alc); x = suave(Q, m, np.where(p > 0, o, 0), np.where(p > 0, p, .12), on); Q = V.reamostra(Q + m * x[:, None], .5)
        m, o, p, i = mede(nome, sg, Q, .6); ok = p > .3; print('%s: linha nitida em %.0f%%; distancia ate ela: media %.2f, p95 %.2f m' % (nome, 100 * ok.mean(), abs(o[ok]).mean(), np.percentile(abs(o[ok]), 95))); out[nome] = Q; out[nome + '_ok'] = ok; out[nome + '_o'] = o
        for a, b in V.RETAS: w = Q[(i > a) & (i < b)]; c = w.mean(0); d = np.linalg.svd(w - c, full_matrices=False)[2][0]; e = (w - c) @ np.array([-d[1], d[0]]); print('  reta %d-%d: desvio medio %.2f m' % (a, b, np.sqrt((e ** 2).mean())))
        a, b = (np.array(x) for x in RETA); d = (b - a) / np.hypot(*(b - a)); nn = np.array([-d[1], d[0]]); u0, u1, off = (-14., 400., -1.5) if sg > 0 else (112., 405., -15.9); out[nome] = V.reamostra(V.alinha(Q, [(tuple(a + d * u0 + nn * off), tuple(a + d * u1 + nn * off))], 30.), .5)
    np.savez_compressed(os.path.join(V.D, 'fino.npz'), **out)
if __name__ == '__main__': main()
