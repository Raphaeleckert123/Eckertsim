"""Eixo e largura de Guapore medidos na foto (asfalto = cinza de pouca cor perto do eixo do OSM). s = 0 na largada, ~600 m antes da curva 1 (Nobres do Grid). Saida: data/guapore/eixo.npz e a faixa retificada em data/raw/guapore/faixa_*.jpg"""
import os, numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter1d as g1, gaussian_filter as g2, map_coordinates as mc, median_filter
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); D = os.path.join(R, 'data/guapore'); O = os.path.join(R, 'data/raw/guapore'); S0 = 1695.
F = np.asarray(Image.open(os.path.join(O, 'foto.jpg'))).astype(float); d = np.load(os.path.join(D, 'relevo.npz')); E = d['eixo']; i0 = int(round(S0 / 5)); E = np.roll(E, -i0, 0)
def reamostra(p, h):
    q = np.vstack([p, p[:1]]); s = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; n = int(round(s[-1] / h)); u = np.arange(n) * s[-1] / n; return np.c_[np.interp(u, s, q[:, 0]), np.interp(u, s, q[:, 1])], s[-1]
def normal(p): t = np.roll(p, -1, 0) - np.roll(p, 1, 0); t /= np.hypot(*t.T)[:, None]; return np.c_[-t[:, 1], t[:, 0]]
def faixa(p, l): n = normal(p); X = p[:, None] + n[:, None] * l[None, :, None]; return np.stack([mc(F[:, :, c], [1600 - X[..., 1] / .4, 1600 + X[..., 0] / .4], order=1, mode='nearest') for c in range(3)], -1)
l = np.arange(-20, 20.01, .25); P, L = reamostra(E, 1.)
for volta in range(4):
    C = faixa(P, l); Y = C.mean(-1); G = C[..., 1] - C[..., 0]; sat = C.max(-1) - C.min(-1); asf = np.exp(-(sat / 22) ** 2) * (Y > 55) * (Y < 175) * (G < 9); asf = g2(asf, (6, 1), mode=('wrap', 'nearest'))
    cs = np.cumsum(asf - .42, 1); bw = np.full(len(P), -1e9); a = np.zeros(len(P)); w = np.zeros(len(P))      # janela de 11 a 17 m com mais asfalto, perto do eixo atual
    for W in np.arange(11, 17.1, .5):
        k = int(W / .25)
        for j in range(0, len(l) - k):
            c = l[j] + W / 2
            if abs(c) > 9 / (volta + 1) + 1: continue
            v = cs[:, j + k] - cs[:, j] - .04 * c * c; m = v > bw; bw[m] = v[m]; a[m] = c; w[m] = W
    a = median_filter(a, 41, mode='wrap'); a = g1(a, 12, mode='wrap'); P = P + normal(P) * a[:, None]; P = np.c_[g1(P[:, 0], 6, mode='wrap'), g1(P[:, 1], 6, mode='wrap')]; print('volta', volta, 'desvio mediano %.2f max %.2f' % (np.median(abs(a)), abs(a).max())); P, L = reamostra(P, 1.)
    if volta < 3: w = None
C = faixa(P, l); w = g1(median_filter(w, 61, mode='wrap'), 10, mode='wrap'); w = np.interp(np.arange(len(P)), np.linspace(0, len(P), len(w)), w); np.savez(os.path.join(D, 'eixo.npz'), eixo=P, largura=w, comprimento=L); print('comprimento %.0f m, largura %s' % (L, np.percentile(w, [5, 50, 95]).round(1)))
lv = np.arange(32, -32.01, -.4); V = faixa(P, lv).astype('u1'); K = []; N = len(P); T = 520                       # faixa: esquerda em cima, 6 tiras
for q in range(6):
    T0 = q * N // 6; b = Image.fromarray(np.take(V, range(T0, T0 + N // 6), 0, mode='wrap').transpose(1, 0, 2)).resize((1540, 240), Image.LANCZOS); dr = ImageDraw.Draw(b)
    for m in range((T0 // 50 + 1) * 50, T0 + N // 6, 50): x = (m - T0) * 1540 / (N // 6); dr.line([x, 0, x, 8], fill=(255, 255, 0)); dr.text((x + 2, 0), str(m), fill=(255, 255, 0), font_size=14)
    for z in (-1, 1): y = 120 - z * 7 / 32 * 120; dr.line([0, y, 12, y], fill=(255, 0, 0), width=2)
    K.append(np.asarray(b))
Image.fromarray(np.vstack(K)).save(os.path.join(O, 'faixa.jpg'), quality=90)
