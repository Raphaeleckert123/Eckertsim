"""Nuvem no referencial da pista: estacao s, afastamento l (positivo = dentro) e altura z. Uso em outros scripts: S, L, Z, I, C, R = carrega()"""
import os, struct, numpy as np
from scipy.spatial import cKDTree
from fetch import RAW, ROOT
from alturas import nuvem


def eixo():
    b = open(os.path.join(ROOT, "game/pistas/ims/ims.trk"), "rb").read(); N, M = struct.unpack("<ii", b[4:12]); ds, o0, do = struct.unpack("<3f", b[12:24]); C = np.frombuffer(b, "<f4", N*4, 80).reshape(N, 4).astype(float); Z = np.frombuffer(b, "<f4", N*M, 80+N*16).reshape(N, M).astype(float)
    k3 = lambda a: (np.roll(a, 1, 0)+4*a+np.roll(a, -1, 0))/6; P = k3(C); T = np.roll(C[:, :2], -1, 0)-np.roll(C[:, :2], 1, 0); T /= np.hypot(*T.T)[:, None]; return P, T, np.c_[-T[:, 1], T[:, 0]], ds, k3(Z), o0, do


def frame(x, y, longe=140.):
    P, T, N, ds, *_ = eixo(); n = len(P); f = 4; u = np.arange(n*f)/f; i = u.astype(int); t = (u-i)[:, None]; q = P[i, :2]*(1-t)+P[(i+1) % n, :2]*t; d, k = cKDTree(q).query(np.c_[x, y], distance_upper_bound=longe, workers=-1); ok = np.isfinite(d); k = np.where(ok, k, 0); T2 = T[i[k]]*(1-t[k])+T[(i[k]+1) % n]*t[k]; T2 /= np.hypot(*T2.T)[:, None]
    e = np.c_[x, y]-q[k]; a = (e*T2).sum(1); l = T2[:, 0]*e[:, 1]-T2[:, 1]*e[:, 0]; return (u[k]*ds+a) % (n*ds), l, ok


def carrega(longe=140.):
    f = os.path.join(RAW, "corte.npz")
    if not os.path.exists(f):
        x, y, z, i, c, r, s = nuvem(); S, L, ok = frame(x, y, longe); np.savez(f, s=S[ok].astype("f4"), l=L[ok].astype("f4"), z=z[ok], i=i[ok], c=c[ok], r=r[ok], x=x[ok], y=y[ok])
    d = np.load(f); return {k: d[k] for k in d.files}


if __name__ == "__main__":
    d = carrega(); print({k: (len(v), float(v.min()), float(v.max())) for k, v in d.items()})
