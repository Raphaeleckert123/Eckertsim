"""Tracado de Taruma medido na foto aerea: desenrola a pista, acha as duas bordas do asfalto e refaz o eixo. Saida data/taruma/medidas.npz (eixo q na malha local, larguras)."""
import os, sys, types
try: import bpy
except ImportError: sys.modules["bpy"] = types.ModuleType("bpy")
import numpy as np
import bake_taruma as T
from bake_taruma import periodic, resample, frame
from scipy.ndimage import map_coordinates, median_filter, uniform_filter
R = T.R; DS = 1.; OFF = np.arange(-36, 36.01, .25)


def foto():
    from PIL import Image
    return np.array(Image.open(os.path.join(R, "build/tmp/foto_taruma.png"))).astype("f4")


def tira(I, q, n, off=OFF):
    P = q[:, None]+n[:, None]*off[None, :, None]; return np.dstack([map_coordinates(I[..., c], [(460-P[..., 1])/.25-.5, (P[..., 0]+560)/.25-.5], order=1, mode="nearest") for c in range(3)])


def rastro(S, lado, ini, folga=3.2, reto=(0, 0)):
    """Linha branca da borda: programacao dinamica ciclica (no maximo 0,25 m de lado por metro andado) sobre brilho em crista + troca asfalto/fora."""
    v = S.min(2); c = len(OFF)//2; X = v[:, c::lado]; k = np.arange(X.shape[1])*.25; r = uniform_filter(X, (3, 2)); fo = np.roll(uniform_filter(X, (3, 5)), -6, 1); de = np.roll(uniform_filter(X, (3, 5)), 6, 1)
    sat = S.max(2)-S.min(2); sx = uniform_filter(sat[:, c::lado], (5, 7)); dif = np.roll(sx, -6, 1)-np.roll(sx, 6, 1); g = np.clip(r-.5*(fo+de), 0, 45)/45+.5*np.clip(r-de, 0, 40)/40+.6*np.clip(dif, 0, 40)/40
    g -= .035*np.clip(abs(k[None]-ini[:, None])-1., 0, None)**2; g[abs(k[None]-ini[:, None]) > folga+1.5] = -9; j0, j1 = int(3/.25), int(17/.25); g = g[:, j0:j1]; N, m = g.shape; G = np.vstack([g[-150:], g, g[:150]]); C = np.zeros_like(G); B = np.zeros(G.shape, int); C[0] = G[0]
    for i in range(1, len(G)):
        o = np.stack([np.r_[-99, C[i-1][:-1]]-.12, C[i-1], np.r_[C[i-1][1:], -99]-.12]); q = o.argmax(0); C[i] = G[i]+o[q, np.arange(m)]; B[i] = q-1
    j = C[-1].argmax(); P = np.zeros(len(G), int)
    for i in range(len(G)-1, -1, -1): P[i] = j; j = j+B[i][j]
    return (P[150:-150]+j0)*.25


def volta(a, k):  # mediana ciclica
    p = np.r_[a[-k:], a, a[:k]]; return median_filter(p, 2*k+1)[k:-k]


def main():
    I = foto(); W = T.osm(); g = [W[w][0] for w in T.LOOP]; p = np.vstack(g); p = p[np.r_[True, np.hypot(*np.diff(p, axis=0).T) > .01]]; q = periodic(resample(p, DS)[0], 25, DS); q = np.roll(q, -int(np.hypot(*(q-[-9.5, -262.1]).T).argmin()), 0)   # comeco 170 m antes da chegada
    for it in range(4):
        t, n, _ = frame(q); S = tira(I, q, n); s = np.arange(len(q)); e, l = rastro(S, -1, np.full(len(q), 6.7), 4.5-.8*it), rastro(S, 1, np.full(len(q), 6.7), 4.5-.8*it); c = periodic((l-e)/2, 30, DS)
        print("volta %d: comprimento %.0f m, deslocamento medio %.2f, max %.2f, largura mediana %.1f (%.1f a %.1f)" % (it, len(q)*DS, abs(c).mean(), abs(c).max(), np.median(e+l), *np.percentile(e+l, [5, 95])))
        if it < 3: q = periodic(resample(q+n*np.clip(c, -3, 3)[:, None], DS)[0], 18, DS)
    # reta dos boxes: a faixa de arrancada alarga a pista de um lado so e engana o centro; eixo = reta ajustada nos trechos limpos
    k = len(q); a, b = 2790, k+262; i = np.r_[2790:2880, k+238:k+262] % k; o = q[i].mean(0); u = np.linalg.svd(q[i]-o)[2][0]; res = (q[i]-o)@np.array([-u[1], u[0]]); print("reta: desvio dos trechos limpos %.2f m" % abs(res).max())
    j = np.arange(a, b) % k; w = np.clip(np.minimum(np.arange(b-a), np.arange(b-a)[::-1])/60, 0, 1); w = w*w*(3-2*w); pr = o+((q[j]-o)@u)[:, None]*u; q[j] += w[:, None]*(pr-q[j]); q = resample(q, DS)[0]
    t, n, _ = frame(q); S = tira(I, q, n); v = S.min(2); c = len(OFF)//2; f = v[120:230, c-20:c+20].mean(1); i0 = 120+int((f-uniform_filter(f, 9)).argmax()); print("linha de chegada em s", i0, "posicao", q[i0].round(1)); q = np.roll(q, -i0, 0)
    t, n, k_ = frame(q); S = tira(I, q, n); e, l = rastro(S, -1, np.full(len(q), 6.7), 2.1), rastro(S, 1, np.full(len(q), 6.7), 2.1); print("final: %.0f m, largura mediana %.1f" % (len(q)*DS, np.median(e+l)))
    np.savez_compressed(os.path.join(T.D, "medidas.npz"), q=q, l=l, e=e)
    np.savez_compressed(os.path.join(R, "build/tmp/tar_med.npz"), q=q, n=n, t=t, e=e, l=l, S=S.astype("u1"))


if __name__ == "__main__": main()
