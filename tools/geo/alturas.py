"""Nuvem a laser -> malhas de altura (0,5 m) no referencial da pista: superficie, solo e altura sobre o solo. Saida: data/raw/alturas.npz"""
import os, numpy as np
from scipy import ndimage as nd
from fetch import RAW, ROOT
from lidar import pista
RES = .5; X0, X1, Y0, Y1 = -1000., 1000., -1500., 1500.


def nuvem():
    d = np.load(os.path.join(RAW, "lidar_ims.npz")); x, y, z, i, c, r, s = (d[k] for k in "xyzicrs"); ok = (c != 7) & (c != 18) & (z > -25) & (z < 75); return x[ok], y[ok], z[ok], i[ok], c[ok], r[ok], s[ok]


def main():
    x, y, z, i, c, r, s = nuvem(); w, h = int((X1-X0)/RES), int((Y1-Y0)/RES); a, b = ((x-X0)/RES).astype(int), ((y-Y0)/RES).astype(int); k = (a >= 0) & (a < w) & (b >= 0) & (b < h); a, b, z, c, i = a[k], b[k], z[k], c[k], i[k]; q = b*w+a
    top = np.full(w*h, -np.inf); np.maximum.at(top, q, z); n = np.bincount(q, minlength=w*h).reshape(h, w); top = top.reshape(h, w); top[~np.isfinite(top)] = np.nan
    g = c == 2; sm = np.bincount(q[g], z[g], w*h); sn = np.bincount(q[g], minlength=w*h); G = np.where(sn > 0, sm/np.maximum(sn, 1), np.nan).reshape(h, w)
    def fill(A):
        m = np.isnan(A); j = nd.distance_transform_edt(m, return_distances=False, return_indices=True); return A[tuple(j)]
    G = nd.gaussian_filter(fill(G), 1.); T = fill(top); it = np.bincount(q, i, w*h)/np.maximum(n.ravel(), 1)
    np.savez_compressed(os.path.join(RAW, "alturas.npz"), topo=T.astype("f4"), solo=G.astype("f4"), n=n.astype("u2"), brilho=it.reshape(h, w).astype("f4"), ext=np.array([X0, X1, Y0, Y1, RES])); print("malha", w, h, "vazios", np.isnan(top).mean().round(3), "altura max", np.nanmax(T-G).round(1))


if __name__ == "__main__": main()
