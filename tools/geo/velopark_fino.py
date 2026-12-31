"""Ajuste fino, abaixo do pixel, das bordas da pista e dos muros claros: em cada meio metro procura a linha branca (crista de brilho) perto da linha lida a mao e escolhe o caminho mais continuo (programacao dinamica).
So muda onde a linha aparece com nitidez; no resto fica a leitura a mao. Saida: data/velopark/fino.npz. Precisa da foto (velopark_foto.py)."""
import os, numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates as mc, gaussian_filter1d as g1, median_filter
from scipy.interpolate import splprep, splev
import velopark_tracado as V
F = None
def brilho(X):
    global F
    if F is None: F = np.asarray(Image.open(os.path.join(V.R, 'data/raw/velopark/foto.png'))).astype(float).mean(-1)
    return mc(F, [(480 - X[..., 1]) / .2 - .5, (X[..., 0] + 160) / .2 - .5], order=3, mode='nearest')
def segue(P, n, alcance, larg=.35, fecha=False, rig=6., zeb=None):
    """Afastamento da crista clara em relacao a P e a nitidez (contraste com os dois lados), por ponto."""
    l = np.arange(-alcance - 1.2, alcance + 1.21, .05); B = brilho(P[:, None] + n[:, None] * l[None, :, None]); B = g1(B, 3., axis=0, mode='wrap' if fecha else 'nearest'); w = int(round(larg / .05)); c = g1(B, w / 2.5, axis=1); lado = int(round((larg + .25) / .05)); R = c - np.maximum(np.roll(c, lado, 1), np.roll(c, -lado, 1))
    if zeb is not None and zeb.any(): B2 = g1(g1(brilho(P[:, None] + n[:, None] * l[None, :, None]), 7., axis=0, mode='wrap'), 3., axis=1); R[zeb] = (np.roll(B2, -8, 1) - np.roll(B2, 8, 1))[zeb] * .8      # n aponta para fora: a borda e onde comeca a parte clara
    ok = abs(l) <= alcance + 1e-6; R, x = R[:, ok], l[ok]; q = np.clip(R, -5, 40) - 3. * (x / alcance) ** 2
    m = len(x); D = q[0].copy(); T = np.zeros((len(P), m), int); k = 4; pen = rig * (np.arange(-k, k + 1) / k) ** 2      # no maximo 20 cm de desvio a cada meio metro
    for i in range(1, len(P)):
        Z = np.stack([np.concatenate([np.full(max(0, j), -1e9), D[max(0, -j):m - max(0, j)], np.full(max(0, -j), -1e9)]) for j in range(-k, k + 1)]) - pen[:, None]; b = Z.argmax(0); D = Z[b, np.arange(m)] + q[i]; T[i] = np.arange(m) - (b - k)
    j = np.zeros(len(P), int); j[-1] = D.argmax()
    for i in range(len(P) - 1, 0, -1): j[i - 1] = np.clip(T[i, j[i]], 0, m - 1)
    i = np.arange(len(P)); a, b_, d = R[i, np.clip(j - 1, 0, m - 1)], R[i, j], R[i, np.clip(j + 1, 0, m - 1)]; sub = np.where(abs(a - 2 * b_ + d) > 1e-6, .5 * (a - d) / (a - 2 * b_ + d + 1e-12), 0); return x[j] + np.clip(sub, -.5, .5) * .05, R[i, j]
def aplica(P, n, o, nit, minimo, fecha, s=3.):      # mistura: onde ha nitidez vale o medido; nos vaos, passa suave de um para o outro
    p = (median_filter(nit, 9, mode='wrap' if fecha else 'nearest') > minimo).astype(float); md = 'wrap' if fecha else 'nearest'; W = g1(p, 4., mode=md) + 1e-3; e = g1(p * o, 4., mode=md) / W; e = g1(median_filter(e, 41, mode=md), 11., mode=md); c = np.clip(W * 1.6, 0, 1); return P + n * (e * c)[:, None], p
def main():
    os.environ['VELO_BRUTO'] = '1'; P, n, l, r = V.eixo(); out = {}
    for nome, sg, w in (('esq', 1, l), ('dir', -1, r)):
        Q = V.reamostra(V.ESQ if sg > 0 else V.DIR, 3.); tk = splprep(np.vstack([Q, Q[:1]]).T, s=len(Q) * .04, per=True, k=3)[0]; Q = V.reamostra(np.array(splev(np.linspace(0, 1, 20000)[:-1], tk)).T, .5)      # curva continua no lugar da linha quebrada
        m = V.quadro(Q)[1] * sg; ze = np.zeros(len(Q), bool)
        for z in V.ZEBRAS:
            if z[2] == sg: a, b = (int(np.argmin(np.hypot(*(Q - x).T))) for x in z[:2]); ze[(a + np.arange((b - a) % len(Q) + 1)) % len(Q)] = True
        o, nit = segue(Q, m, .9, .22, True, zeb=ze); nit = np.where(((Q[:, 0] > 90) & (Q[:, 0] < 198) & (Q[:, 1] > 398)) | ((Q[:, 0] > 71) & (Q[:, 0] < 80) & (Q[:, 1] > 296) & (Q[:, 1] < 336)), -9, nit)      # sombra de arvore e muro enganam a busca: vale a leitura a mao
        X, p = aplica(Q, m, o, nit, 5., True); X = V.alinha(X, V.RETAS[nome]); out[nome] = X; out[nome + '_ok'] = p; print('%s: medido em %.0f%%, correcao mediana %.2f m, p95 %.2f m' % (nome, 100 * p.mean(), np.median(abs(o[p > 0])), np.percentile(abs(o[p > 0]), 95)))
    np.savez_compressed(os.path.join(V.D, 'fino.npz'), **out)
if __name__ == '__main__': main()
