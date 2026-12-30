"""Compara a pista de Guapore com a malha de referencia indicada pelo usuario: encaixe, altura, inclinacao, largura. So numeros. uso: guapore_ref.py <pasta dos .kn5>"""
import os, sys, numpy as np
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path[:0] = [os.path.join(R, 'tools/assetto'), os.path.join(R, 'tools/geo')]; import kn5
from scipy.spatial import cKDTree
from bake_taruma import frame
d = np.load(os.path.join(R, 'data/guapore/pista.npz')); q = d['q'] + d['org'][:2]; sm = d['sm']; n0 = d['n']
def malhas(f):
    o = []
    def anda(x, M):
        M = x['M'] @ M if x['tipo'] == 1 else M
        if x['tipo'] == 2: v = x['v']['p']; o.append((x['nome'], x.get('mat'), (np.c_[v, np.ones(len(v))] @ M)[:, :3], np.asarray(x['i']).reshape(-1, 3)))
        for c in x['filhos']: anda(c, M)
    anda(kn5.le(f)['raiz'], np.eye(4)); return o
m = malhas(os.path.join(sys.argv[1], 'r_mesh.kn5')); T = np.vstack([v[f] for _, _, v, f in m]); T = np.stack([T[..., 0], -T[..., 2], T[..., 1]], -1); ce = T[:, :, :2].mean(1); tt = cKDTree(ce)
def altura(p):
    z = np.full(len(p), np.nan)
    for j in tt.query(p, k=30)[1].T:
        a, b, c = T[j, 0], T[j, 1], T[j, 2]; D = (b[:, 1] - c[:, 1]) * (a[:, 0] - c[:, 0]) + (c[:, 0] - b[:, 0]) * (a[:, 1] - c[:, 1]); D = np.where(abs(D) < 1e-9, np.nan, D); u = ((b[:, 1] - c[:, 1]) * (p[:, 0] - c[:, 0]) + (c[:, 0] - b[:, 0]) * (p[:, 1] - c[:, 1])) / D; w = ((c[:, 1] - a[:, 1]) * (p[:, 0] - c[:, 0]) + (a[:, 0] - c[:, 0]) * (p[:, 1] - c[:, 1])) / D; ok = (u > -1e-3) & (w > -1e-3) & (u + w < 1.001) & np.isnan(z); z[ok] = (u * a[:, 2] + w * b[:, 2] + (1 - u - w) * c[:, 2])[ok]
    return z
K = np.eye(3); W = q[::10]; l = np.arange(-20, 20.1, .5)      # encaixe pelo meio da faixa de asfalto da referencia, sem escala
C, Q = W.mean(0), ce; W = W - C + (Q.max(0) + Q.min(0)) / 2 - ((W.max(0) + W.min(0)) / 2 - C); tv = cKDTree(Q)
for it in range(40):
    n = frame(W)[1]; X = (W[:, None] + n[:, None] * l[None, :, None]).reshape(-1, 2); H = altura(X).reshape(len(W), -1); tem = ~np.isnan(H); meio = np.where(tem.any(1), (tem * l).sum(1) / np.maximum(tem.sum(1), 1), np.nan)
    ok = ~np.isnan(meio); alvo = np.where(ok[:, None], W + n * np.nan_to_num(meio)[:, None], Q[tv.query(W)[1]]); a, b = W.mean(0), alvo.mean(0); U, S, V = np.linalg.svd((W - a).T @ (alvo - b)); G = (U @ V).T; W2 = (W - a) @ G.T + b; mv = abs(W2 - W).max(); W = W2
    if mv < .003: break
s = sm[::10]; larg = tem.sum(1) * .5; inc = np.array([np.degrees(np.arctan(np.polyfit(l[r], h[r], 1)[0])) if r.sum() > 8 else np.nan for r, h in zip(tem, H)]); z = np.array([np.interp(c, l[r], h[r]) if r.sum() > 2 else np.nan for r, h, c in zip(tem, H, meio)])
print('cortes sem asfalto %d de %d | centro da referencia contra o nosso: mediana %.1f m, 90%% %.1f, max %.1f | desnivel ref %.1f m' % ((~ok).sum(), len(ok), *np.nanpercentile(abs(meio), [50, 90, 100]), np.nanmax(z) - np.nanmin(z)))
zn = d['Z'][:, 44][::10]; bn = np.degrees(np.arctan(d['b']))[::10]; z0 = np.nanmean(z) - zn.mean(); np.savez(os.path.join(R, 'data/guapore/ref.npz'), s=s, z=z, inc=inc, larg=larg, meio=meio)
for i in range(0, len(s), 8): print('s %4d desvio %5.1f | alt ref %5.1f nosso %5.1f | incl ref %5.1f nosso %5.1f | larg ref %4.1f nosso %4.1f' % (s[i], meio[i], z[i] - z0, zn[i], inc[i], bn[i], larg[i], 2 * d['hw'][::10][i]))
g = malhas(os.path.join(sys.argv[1], 'actk_guapore.kn5')); print(sorted({x[0].split('_')[0].split('-')[0] for x in g})[:70])
