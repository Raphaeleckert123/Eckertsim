"""Alarga a faixa da fisica de Taruma para a direita, de 44 para 104 m do eixo, e leva o limite ate a face do barranco externo desenhado (curvas 2 a 4).
Roda depois de bake_taruma.py e solo_taruma.py. Pode rodar de novo: parte sempre da faixa de 44 m."""
import os, struct, sys, numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bake_taruma as T
ARQ, MAIS, COL = os.path.join(T.R, "game/pistas/taruma/taruma.trk"), 60, 12
def pe():
    """(s, afastamento) da face do barranco, com a mesma curva da malha "externo" de tools/blender/taruma.py."""
    d = np.load(os.path.join(T.D, "pista.npz")); q, n, t, ds = d["q"], d["n"], d["t"], float(d["ds"]); N = len(q); se, le = np.array(T.EXTERNO, float).T
    sx = np.arange(752., 1082.); k = np.round(sx/ds).astype(int) % N; c = q[k]-n[k]*(np.interp(sx, se, le)+3.4)[:, None]
    for _ in range(3): c = np.stack([np.convolve(np.pad(c[:, e], 5, mode="edge"), np.ones(11)/11, "valid") for e in (0, 1)], 1)
    g = np.gradient(c, axis=0); g /= np.hypot(*g.T)[:, None]; c = c-np.c_[g[:, 1], -g[:, 0]]*3.2
    j = np.array([np.where(np.abs(np.arange(N)*ds-915) < 260, np.hypot(*(q-p).T), 1e9).argmin() for p in c]); v = c-q[j]; s = j*ds+(v*t[j]).sum(1); lat = -(v*n[j]).sum(1); o = np.argsort(s); return s[o], lat[o]
DENTRO = 20      # lado de dentro: de 44 para 64 m, o barranco do miolo (ANEL) vai de 30 a 54 m do eixo entre a curva 2 e a 3
def pe_dentro():
    """(s, afastamento) do pe do barranco do miolo, com a mesma curva da malha "anel" de tools/blender/taruma.py."""
    d = np.load(os.path.join(T.D, "pista.npz")); q, n, t, ds = d["q"], d["n"], d["t"], float(d["ds"]); a = np.array(T.ANEL)-d["org"][:2]; u = np.r_[0, np.cumsum(np.hypot(*np.diff(a, axis=0).T))]; x = np.arange(0, u[-1], 1.5); c = np.stack([np.convolve(np.pad(np.interp(x, u, a[:, e]), 6, mode="edge"), np.ones(13)/13, "valid") for e in (0, 1)], 1)
    g = np.gradient(c, axis=0); g /= np.hypot(*g.T)[:, None]; m = np.c_[-g[:, 1], g[:, 0]]; lg = np.interp(x, (0, u[-1]*.6, u[-1]), (3.6, 3.8, 5.2)); sa = np.arange(len(q))*ds; k0 = np.flatnonzero((sa > 380) & (sa < 850)); R = []
    for lado in (-1, 1):
        p = c+m*(lado*.9*lg)[:, None]; j = k0[[np.hypot(*(q[k0]-p_).T).argmin() for p_ in p]]; v = p-q[j]; R.append((j*ds+(v*t[j]).sum(1), (v*n[j]).sum(1), np.abs((v*t[j]).sum(1)) < 1.5))
    a, b = R; e = a if np.median(a[1]) < np.median(b[1]) else b; s, l, ok = e; ok &= (s > 424) & (s < 826) & (l < 60); o = np.argsort(s[ok]); return s[ok][o], l[ok][o]
def main():
    b = open(ARQ, "rb").read(); N, M = struct.unpack("<ii", b[4:12]); ds, o0, do = struct.unpack("<3f", b[12:24]); i = 80; pega = lambda n, c: np.frombuffer(b, "<f4", n*c, i).reshape(n, c).copy()
    eixo = pega(N, 4); i += 16*N; z = pega(N, M); i += 4*N*M; lin = pega(N, COL); i += 4*N*COL; mk = np.frombuffer(b, "u1", N*M, i).reshape(N, M); k0 = round((-44-o0)/do)
    z, mk = z[:, k0:k0+89], mk[:, k0:k0+89]; d = np.load(os.path.join(T.D, "pista.npz")); org = d["org"]; off = np.arange(-44.-MAIS, -44); xy = d["q"][:, None]+org[:2]-d["n"][:, None]*-off[None, :, None]
    T._A = np.load(os.path.join(T.D, "ajuste.npy")); g = T.ground(xy[..., 0], xy[..., 1])-org[2]-.03*np.clip((-44-off)/3, 0, 1); print("degrau em 44 m: %.2f m" % np.abs(T.ground(*(d["q"]+org[:2]-44*d["n"]).T)-org[2]-z[:, 0])[740:1090].max())
    solo = np.asarray(Image.open(os.path.join(T.R, "game/pistas/taruma/texturas/solo_taruma.png")))[..., 1]; j = np.clip(((460-xy[..., 1])/.5).astype(int), 0, solo.shape[0]-1), np.clip(((xy[..., 0]+560)/.5).astype(int), 0, solo.shape[1]-1)
    ss = np.arange(N)*ds; s, l = pe(); f = (ss > 762) & (ss < 1068); lin[f, 2] = np.interp(ss, s, l)[f]-d["hw"][f]; w = lin[:, 2]+d["hw"]; print("face: %.1f a %.1f m; maior passo %.2f m por metro" % (w[f].min(), w[f].max(), np.abs(np.diff(w[755:1075])).max())); print("emendas", w[758:766].round(1), w[1064:1072].round(1))
    of2 = np.arange(45., 44.1+DENTRO); x2 = d["q"][:, None]+org[:2]+d["n"][:, None]*of2[None, :, None]; g2 = T.ground(x2[..., 0], x2[..., 1])-org[2]-.03*np.clip((of2-44)/3, 0, 1); j2 = np.clip(((460-x2[..., 1])/.5).astype(int), 0, solo.shape[0]-1), np.clip(((x2[..., 0]+560)/.5).astype(int), 0, solo.shape[1]-1)
    s2, l2 = pe_dentro(); s2, l2 = np.r_[395, 405, s2, 828, 846], np.r_[43.6, 46, l2, 43.6, 43.6]; f = (ss > 396) & (ss < 846); lin[f, 3] = np.interp(ss, s2, l2)[f]-d["hw"][f]; w = (lin[:, 3]+d["hw"])[400:850:15]; print("miolo:", w.round(1)); print("raio minimo do lado de dentro ali: %.0f m" % (1/d["k"][400:846].max()))
    with open(ARQ, "wb") as a: a.write(b[:4]+struct.pack("<ii3f", N, 89+MAIS+DENTRO, ds, -44.-MAIS, do)+b[24:80]); a.write(eixo.tobytes()); a.write(np.c_[g, z, g2].astype("<f4").tobytes()); a.write(lin.astype("<f4").tobytes()); a.write(np.c_[np.where(solo[j] > 127, 3, 0).astype("u1"), mk, np.where(solo[j2] > 127, 3, 0).astype("u1")].tobytes())
if __name__ == "__main__": main()
