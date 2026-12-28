"""Tinta por material em vez de textura: corta a malha na linha exata entre duas cores, para a borda ficar limpa em qualquer distancia."""
import numpy as np
from scipy.sparse import coo_matrix, diags
from scipy.sparse.csgraph import connected_components


def solda(P, F, tol=2):
    _, a, w = np.unique(np.round(P, tol), axis=0, return_index=True, return_inverse=True); F = w.ravel()[F]; k = (F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2]); return P[a], F[k], a, k


def alisa(F, X, n):
    """Media com os vizinhos, n vezes."""
    m = len(X); i = np.r_[F[:, 0], F[:, 1], F[:, 2]]; j = np.r_[F[:, 1], F[:, 2], F[:, 0]]; A = coo_matrix((np.ones(2*len(i)), (np.r_[i, j], np.r_[j, i])), (m, m)).tocsr(); A.data[:] = 1; A = diags(1/np.maximum(np.asarray(A.sum(1)).ravel(), 1))@A
    for _ in range(n): X = .4*X+.6*(A@X)
    return X


def corta(V, F, cl, n_cl, alisar=8, miudo=25.):
    """cl: cor de cada ponto (0 = a de fundo). Devolve V, F, cor de cada face, com as faces partidas onde a cor muda. Manchas menores que miudo mm somem no fundo em volta."""
    H = alisa(F, np.eye(n_cl)[cl].astype("f4"), alisar)
    for _ in range(2):                                   # manchas pequenas viram a cor do vizinho
        c = H.argmax(1); e = np.r_[F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]; e = e[c[e[:, 0]] == c[e[:, 1]]]; q = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (len(V), len(V))), False)[1]; lo, hi = np.full((q.max()+1, 3), 1e9), np.full((q.max()+1, 3), -1e9); np.minimum.at(lo, q, V); np.maximum.at(hi, q, V); s = np.linalg.norm(hi-lo, axis=1)[q] < miudo
        if not s.any(): break
        H[s] = 0; G = H.copy(); m = s[F].any(1); f = F[m]
        for _ in range(60):
            for a, b in ((0, 1), (1, 2), (2, 0)): np.maximum.at(G, f[:, a], H[f[:, b]]*.98); np.maximum.at(G, f[:, b], H[f[:, a]]*.98)
            H[s] = G[s]
        H[s] = np.eye(n_cl)[H[s].argmax(1)]; H = alisa(F, H, 2)
    tag = np.zeros(len(F), int)
    for c in range(1, n_cl):
        p = H[:, c]-.5; p[abs(p) < 1e-3] = 1e-3; livre = tag == 0; S = p[F] > 0; k = S.sum(1); tag[livre & (k == 3)] = c; m = np.where(livre & (k > 0) & (k < 3))[0]
        if not len(m): continue
        f = F[m]; s = S[m]; so = np.where((s.sum(1) == 1)[:, None], s, ~s).argmax(1); r = (so[:, None]+[0, 1, 2]) % 3; f = np.take_along_axis(f, r, 1); dentro = s.sum(1) == 1; E = np.concatenate([f[:, [0, 1]], f[:, [0, 2]]]); K = np.sort(E, 1); u, inv = np.unique(K, axis=0, return_inverse=True); inv = inv.ravel(); t = np.clip(p[u[:, 0]]/(p[u[:, 0]]-p[u[:, 1]]), .04, .96)[:, None]; n0 = len(V); V = np.r_[V, V[u[:, 0]]*(1-t)+V[u[:, 1]]*t]; H = np.r_[H, H[u[:, 0]]*(1-t)+H[u[:, 1]]*t]; H[n0:, c] = .5; a, b = n0+inv[:len(m)], n0+inv[len(m):]
        novo = np.r_[np.c_[f[:, 0], a, b], np.c_[a, f[:, 1], f[:, 2]], np.c_[a, f[:, 2], b]]; tn = np.r_[np.where(dentro, c, 0), np.where(dentro, 0, c), np.where(dentro, 0, c)]; keep = np.ones(len(F), bool); keep[m] = False; F = np.r_[F[keep], novo]; tag = np.r_[tag[keep], tn]
    return V, F, tag
