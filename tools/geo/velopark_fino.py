"""Ajuste fino, abaixo do pixel, das bordas da pista e dos muros claros: em cada meio metro procura a linha branca (crista de brilho) perto da linha lida a mao e escolhe o caminho mais continuo (programacao dinamica).
So muda onde a linha aparece com nitidez; no resto fica a leitura a mao. Saida: data/velopark/fino.npz. Precisa da foto (velopark_foto.py)."""
import os, numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates as mc, gaussian_filter1d as g1, median_filter
from scipy.interpolate import splprep, splev
from borda_suave import suave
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
def curva(Q): t = V.quadro(Q)[0]; return g1(np.gradient(np.unwrap(np.arctan2(t[:, 1], t[:, 0]))), 5) / .5
def mede(nome, sg, Q, alc):
    m = V.quadro(Q)[1] * sg; ze = np.zeros(len(Q), bool)
    for z in V.ZEBRAS:
        if z[2] == sg: a, b = (int(np.argmin(np.hypot(*(Q - x).T))) for x in z[:2]); ze[(a + np.arange((b - a) % len(Q) + 1)) % len(Q)] = True
    o, nit = segue(Q, m, alc, .22, True, zeb=ze); fora = ((Q[:, 0] > 306) & (Q[:, 1] > 250) & (Q[:, 1] < 354)) | ((Q[:, 0] < 80) & (Q[:, 1] > 165) & (Q[:, 1] < 312)) | ((Q[:, 0] > 90) & (Q[:, 0] < 198) & (Q[:, 1] > 398)) | ((Q[:, 0] > 71) & (Q[:, 0] < 80) & (Q[:, 1] > 296) & (Q[:, 1] < 336))      # sombra de arvore e muro enganam a busca
    p = np.clip((median_filter(nit, 9, mode='wrap') - 3.) / 6, 0, 1); p[(abs(o) > alc - .06) | fora] = 0; kq = abs(curva(Q)); solto = np.clip((kq - .035) / .03, 0, 1); p = np.maximum(p, .15 * solto); o = np.where(p > .15, o, 0); return m, o, p, 1 - .97 * solto      # curva fechada: a borda acompanha o apice
def main():
    """Linha achada na foto -> curva suave (borda_suave.py) -> retas medidas."""
    os.environ['VELO_BRUTO'] = '1'; out = {}
    for nome, sg in (('esq', 1), ('dir', -1)):
        Q = V.reamostra(V.ESQ if sg > 0 else V.DIR, 3.); tk = splprep(np.vstack([Q, Q[:1]]).T, s=len(Q) * .04, per=True, k=3)[0]; Q = V.reamostra(np.array(splev(np.linspace(0, 1, 20000)[:-1], tk)).T, .5)
        for alc, on in ((.9, 45.), (.7, 55.), (.5, 60.)): m, o, p, sr = mede(nome, sg, Q, alc); Q = V.reamostra(Q + m * suave(Q, m, np.where(p > 0, o, 0), np.where(p > 0, p, .02), on, rig=sr)[:, None], .5)
        m, o, p, sr = mede(nome, sg, Q, .5); ok = p > .3; print('%s: linha nitida em %.0f%%; distancia ate ela: media %.2f, p95 %.2f m' % (nome, 100 * ok.mean(), abs(o[ok]).mean(), np.percentile(abs(o[ok]), 95)))
        X = V.reamostra(V.alinha(Q, V.RETAS[nome], 40.), .5)
        if sg > 0:      # reta principal: o asfalto vai ate o muro, sem pintura; a borda e paralela ao muro (0,47 m)
            from velopark_muros import MUROS; w = MUROS[0][2]; w = w[np.argsort(w[:, 1])]; na = (X[:, 0] > 30) & (X[:, 0] < 100); f = np.clip(np.minimum(290 - X[:, 1], X[:, 1] + 292) / 30, 0, 1) * na; f = f * f * (3 - 2 * f); X[:, 0] += f * (np.interp(X[:, 1], w[:, 1], w[:, 0]) - .47 - X[:, 0])
        m = V.quadro(X)[1]; X = V.reamostra(X + m * suave(X, m, np.zeros(len(X)), np.full(len(X), .3), 35., rig=1 - .97 * np.clip((abs(curva(X)) - .035) / .03, 0, 1))[:, None], .5)      # emenda da reta com a curva sem quina
        out[nome] = X; out[nome + '_ok'] = ok
    np.savez_compressed(os.path.join(V.D, 'fino.npz'), **out)
if __name__ == '__main__': main()
