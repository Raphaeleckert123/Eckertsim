"""Relevo de Santa Cruz do Sul (31/12/2026): perto da pista vale o Copernicus GLO-30, feito depois da obra de 2005; a carta da ANA achatava os morros. Longe, fica a grade combinada, porque o Copernicus inclui a copa das arvores.
Uso: santacruz_relevo.py copernicus_5m.npy grade_antiga.npy (as duas na grade de 5 m do bake)"""
import sys, os, numpy as np
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree
import santacruz_tracado as V
C, A = np.load(sys.argv[1]).astype(float), np.load(sys.argv[2]).astype(float); q = V.eixo()[0]; X, Y = np.meshgrid(np.arange(-1000, 801, 5.), np.arange(-850, 1201, 5.)); d = cKDTree(q).query(np.c_[X.ravel(), Y.ravel()])[0].reshape(X.shape)
w = np.clip((110 - d) / 70, 0, 1); w = w * w * (3 - 2 * w); dif = gaussian_filter(C - A, 1.6); M = A + w * dif; M = np.where(w > 0, w * gaussian_filter(M, 1.2) + (1 - w) * M, M); np.save(os.path.join(V.D, 'mdt5.npy'), M.astype('f4')); print('mudou ate %.1f m' % abs(M - A).max())
