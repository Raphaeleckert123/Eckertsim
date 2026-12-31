"""Curva suave que passa pela linha medida: rigida em reta e arco, solta nas transicoes. Usada em santacruz_fino.py e velopark_fino.py."""
import numpy as np
from scipy.ndimage import gaussian_filter1d as g1
from scipy.sparse import diags, csr_matrix
from scipy.sparse.linalg import spsolve
def suave(Q, m, o, p, onda=80., h=.5, k0=1.2e-4, rig=1.):
    """Afastamento de Q ao longo de m que segue o medido o (peso p) rigido onde a curvatura e constante (reta e arco) e solto nas transicoes. onda: menor onda aceita em reta e arco, m; k0: variacao de curvatura (1/m2) em que comeca a soltar; rig: fator de rigidez por ponto (menor que 1 em curva muito fechada)."""
    n = len(Q); lam = (onda / (2 * np.pi * h)) ** 6 * rig; D = csr_matrix((n, n))
    for c, k in ((-1., -1), (3., 0), (-3., 1), (1., 2)): D = D + csr_matrix((np.full(n, c), (np.arange(n), (np.arange(n) + k) % n)), shape=(n, n))
    A = [D @ diags(m[:, j]) for j in (0, 1)]; b = [-(D @ Q[:, j]) for j in (0, 1)]; w, g = p.copy(), np.full(n, (30. / onda) ** 6)
    for e in (1., .8, .6, .5, .4, .35, .3, .3, .3, .3):
        G = diags(g * lam); K = sum(a.T @ G @ a for a in A); r0 = sum(a.T @ (G @ x) for a, x in zip(A, b)); x = spsolve((K + diags(w)).tocsc(), r0 + w * o); w = p / (1 + ((o - x) / e) ** 2)      # quem destoa pesa menos
        dk = np.sqrt(sum((a @ x - y) ** 2 for a, y in zip(A, b))) / h ** 3; dk = g1(dk, 6, mode='wrap'); g = np.sqrt(g * np.maximum(1 / (1 + (dk / k0) ** 2), 1e-3))
    return x
