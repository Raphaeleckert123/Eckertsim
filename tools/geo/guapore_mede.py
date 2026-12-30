"""Guapore: eixo pelo OSM e medidas (altura, inclinacao, largura) lidas de uma malha de referencia. So numeros saem daqui; nenhuma malha entra no jogo.
uso: guapore_mede.py <pasta com os .kn5>  -> data/guapore/medidas.npz"""
import sys, json, os, numpy as np
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(R, 'tools/assetto')); import kn5
from scipy.spatial import cKDTree
from scipy.interpolate import splprep, splev, LinearNDInterpolator
el = {e['id']: e['geometry'] for e in json.load(open(os.path.join(R, 'data/guapore/osm.json'), encoding='utf-8'))['elements'] if 'geometry' in e}
la0, lo0 = -28.8465, -51.8525; k = np.cos(np.radians(la0)) * 111320
xy = lambda g: np.array([[(p['lon'] - lo0) * k, (p['lat'] - la0) * 110850] for p in g])
a, b = xy(el[103598914]), xy(el[446405589]); d = lambda p, q: np.hypot(*(p - q))
if d(a[-1], b[0]) > d(a[-1], b[-1]): b = b[::-1]
o = np.vstack([a, b[1:-1]]) if d(b[-1], a[0]) < 5 else np.vstack([a, b[1:]])
tck, _ = splprep(np.vstack([o, o[:1]]).T, s=len(o) * .5, per=1); P = np.array(splev(np.linspace(0, 1, 6001)[:-1], tck)).T
def malhas(f):
    out = []
    def anda(x, M):
        N = x['M'] @ M if x['tipo'] == 1 else M
        if x['tipo'] == 2:
            v = x['v']['p']; q = np.c_[v, np.ones(len(v))] @ N; out.append((x['nome'], q[:, :3], np.asarray(x['i']).reshape(-1, 3)))
        for c in x['filhos']: anda(c, N)
    anda(kn5.le(f)['raiz'], np.eye(4)); return out
pista = [x for x in malhas(os.path.join(sys.argv[1], 'r_mesh.kn5')) if 'road' in x[0].lower()]
V = np.vstack([v for _, v, _ in pista]); Q = np.c_[V[:, 0], -V[:, 2]]; t = cKDTree(Q); melhor = (9e9,)      # norte = -z
def ajusta(W, n=60):      # encaixe rigido com escala, repetido
    e = 0
    for _ in range(n):
        dd, j = t.query(W); ok = dd < max(4, np.percentile(dd, 85)); A, B = W[ok], Q[j[ok]]; ca, cb = A.mean(0), B.mean(0); U, S, Vt = np.linalg.svd((A - ca).T @ (B - cb)); Z = np.diag([1, np.sign(np.linalg.det(Vt.T @ U.T))]); G = Vt.T @ Z @ U.T; f = (S * np.diag(Z)).sum() / ((A - ca) ** 2).sum(); W = (W - ca) @ G.T * f + cb; e = np.mean(np.minimum(t.query(W)[0], 40))
    return e, W
for esp in (1, -1):
    for g in np.radians(np.arange(0, 360, 15)):
        c, s_ = np.cos(g), np.sin(g); W = (P[::25] * [1, esp]) @ np.array([[c, s_], [-s_, c]]); W = W + (Q.max(0) + Q.min(0)) / 2 - (W.max(0) + W.min(0)) / 2; e, W = ajusta(W, 25)
        if e < melhor[0]: melhor = (e, esp, W)
e, esp, W = melhor; e, W = ajusta(W, 60); src = P[::25]; esc = np.hypot(*(W[60] - W[0])) / np.hypot(*(src[60] - src[0]))
M = np.linalg.lstsq(np.c_[src, np.ones(len(src))], W, rcond=None)[0]; E = np.c_[P, np.ones(len(P))] @ M
print('encaixe %.2f m, espelho %d, escala %.4f, giro %.1f' % (e, esp, esc, np.degrees(np.arctan2(M[0, 1], M[0, 0]))))
T = np.roll(E, -3, 0) - np.roll(E, 3, 0); T /= np.hypot(*T.T)[:, None]; N = np.c_[-T[:, 1], T[:, 0]]; L = np.arange(-22, 22.01, .5)
tri = np.vstack([V[f] .reshape(-1, 9) for V, f in [(v, f) for _, v, f in pista]]).reshape(-1, 3, 3); tx = np.c_[tri[:, :, 0].mean(1), -tri[:, :, 2].mean(1)]; tt = cKDTree(tx)
def altura(q):
    z = np.full(len(q), np.nan)
    for j in tt.query(q, k=24)[1].T:
        a_, b_, c_ = [np.c_[tri[j, n, 0], -tri[j, n, 2]] for n in range(3)]; D = (b_[:, 1] - c_[:, 1]) * (a_[:, 0] - c_[:, 0]) + (c_[:, 0] - b_[:, 0]) * (a_[:, 1] - c_[:, 1]); D = np.where(abs(D) < 1e-9, np.nan, D)
        u = ((b_[:, 1] - c_[:, 1]) * (q[:, 0] - c_[:, 0]) + (c_[:, 0] - b_[:, 0]) * (q[:, 1] - c_[:, 1])) / D; w = ((c_[:, 1] - a_[:, 1]) * (q[:, 0] - c_[:, 0]) + (a_[:, 0] - c_[:, 0]) * (q[:, 1] - c_[:, 1])) / D
        ok = (u > -1e-3) & (w > -1e-3) & (u + w < 1.001) & np.isnan(z); z[ok] = (u * tri[j, 0, 1] + w * tri[j, 1, 1] + (1 - u - w) * tri[j, 2, 1])[ok]
    return z
I = np.arange(0, len(E), 10); H = np.array([altura(E[I] + N[I] * l) for l in L]).T; tem = ~np.isnan(H); larg = tem.sum(1) * .5; meio = np.array([np.nanmean(np.where(r, L, np.nan)) if r.any() else np.nan for r in tem])
inc = np.array([np.degrees(np.arctan(np.polyfit(L[r], h[r], 1)[0])) if r.sum() > 8 else np.nan for r, h in zip(tem, H)]); zc = np.nanmedian(H, 1); L0 = np.hypot(*(np.roll(P, -1, 0) - P).T).sum()
np.savez(os.path.join(R, 'data/guapore/medidas.npz'), eixo=P, encaixado=E, idx=I, H=H, L=L, largura=larg, meio=meio, inclinacao=inc, z=zc)
print('comprimento OSM %.0f m | sem asfalto em %d de %d cortes | largura %s | eixo fora do centro %s | altura %.1f a %.1f' % (L0, np.isnan(zc).sum(), len(I), np.nanpercentile(larg, [5, 50, 95]), np.nanpercentile(abs(meio), [50, 90, 100]).round(1), np.nanmin(zc), np.nanmax(zc)))
for k_ in range(0, len(I), 25): print('s %4d  altura %5.1f  inclinacao %5.1f  largura %4.1f  desvio %5.1f' % (k_ * 10 * L0 / len(P), zc[k_], inc[k_], larg[k_], meio[k_]))
