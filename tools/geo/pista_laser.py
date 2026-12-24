"""Indianapolis medida so no laser publico (USGS 2016): muro externo -> eixo construtivo -> linha branca, zebras, muros, pavimento, borracha e alturas.
Saida: data/raw/pista.npz (coordenadas relativas a ORG0). Afastamento l: positivo = dentro. e = distancia da face do muro externo."""
import os, numpy as np
from scipy import ndimage as nd
from scipy.spatial import cKDTree
from alturas import nuvem
from corte import eixo as eixo_antigo, carrega
from fetch import RAW
from fit_oval import fit
DS = 2.; DO, O0, O1 = .5, -12., 30.; OFF = np.arange(O0, O1+DO/2, DO)
SAFER_T = .711                                                    # espuma de 20 pol + tubo de 8 pol: quanto a barreira avanca sobre o muro de concreto
MEIO = 7.62                                                       # eixo a 25 pes do muro de concreto: meio das retas de 50 pes


def suave(v, sig, wrap=True): return nd.gaussian_filter1d(np.asarray(v, float), sig, axis=0, mode="wrap" if wrap else "nearest")
def mediana(v, r): return np.array([np.nanmedian(np.take(v, range(a-r, a+r+1), mode="wrap")) for a in range(len(v))])


def reamostra(q, ds):
    f = np.vstack([q, q[:1]]); s = np.r_[0, np.cumsum(np.hypot(*np.diff(f, axis=0).T))]; n = int(round(s[-1]/ds)); u = np.arange(n)*s[-1]/n; return np.c_[np.interp(u, s, f[:, 0]), np.interp(u, s, f[:, 1])], s[-1]


def direcao(q):
    t = np.roll(q, -1, 0)-np.roll(q, 1, 0); t /= np.hypot(*t.T)[:, None]; return t, np.c_[-t[:, 1], t[:, 0]]


class Eixo:
    """Projeta pontos no eixo: estacao s e afastamento l."""
    def __init__(self, q, L): self.q, self.L, self.n = q, L, len(q); self.ds = L/len(q); self.t, self.N = direcao(q); f = 8; u = np.arange(self.n*f)/f; i = u.astype(int); w = (u-i)[:, None]; j = (i+1) % self.n; self.u = u*self.ds; self.p = q[i]*(1-w)+q[j]*w; t = self.t[i]*(1-w)+self.t[j]*w; self.T = t/np.hypot(*t.T)[:, None]; self.kd = cKDTree(self.p)
    def __call__(self, x, y, longe=45.):
        d, k = self.kd.query(np.c_[x, y], distance_upper_bound=longe, workers=-1); ok = np.isfinite(d); k = np.where(ok, k, 0); e = np.c_[x, y]-self.p[k]; a = (e*self.T[k]).sum(1); return (self.u[k]+a) % self.L, self.T[k, 0]*e[:, 1]-self.T[k, 1]*e[:, 0], ok


class Nuvem:
    """Pontos perto da pista no eixo dado, com a diferenca media entre as faixas de voo retirada."""
    def __init__(self, ex):
        x, y, z, i, c, r, f = nuvem(); s, l, ok = ex(x, y); self.s, self.l, self.z, self.i, self.c, self.f = s[ok], l[ok], z[ok].astype(float), np.minimum(i[ok].astype(float), 30000), c[ok], f[ok]; self.L = ex.L
        g = (self.c == 2) & (abs(self.l) < 6); n = int(ex.L/4); b = np.minimum((self.s/ex.L*n).astype(int), n-1); A = np.stack([self.l, np.ones(len(b))], 1); H = {}
        for q in np.unique(self.f):                               # altura no eixo por faixa de voo, estacoes de 4 m
            m = g & (self.f == q); w = np.stack([np.bincount(b[m], v, n) for v in (A[m, 0]**2, A[m, 0], np.ones(m.sum()), A[m, 0]*self.z[m], self.z[m])], 1); w = sum(np.roll(w, a, 0) for a in (-1, 0, 1)); d = w[:, 0]*w[:, 2]-w[:, 1]**2; H[q] = np.where((w[:, 2] > 40) & (d > 1), (w[:, 0]*w[:, 4]-w[:, 1]*w[:, 3])/np.maximum(d, 1e-9), np.nan)
        base = max(H, key=lambda q: np.isfinite(H[q]).sum()); self.desvio = {q: float(np.nanmedian(H[q]-H[base])) for q in H}; print("faixas de voo, diferenca de altura (m):", {int(q): round(v, 3) for q, v in self.desvio.items()})
        for q, v in self.desvio.items(): self.z[self.f == q] -= v


def plano(N, n):
    """Plano robusto do miolo da pista por estacao: altura no eixo e inclinacao, suavizados no que e real (ondas > ~40 m)."""
    g = (N.c == 2) & (N.l > -6.3) & (N.l < 6.5); s, l, z = N.s[g], N.l[g], N.z[g]; ds = N.L/n; b = np.round(s/ds).astype(int) % n; w = np.ones(len(s)); G = lambda v: suave(np.bincount(b, v, n), 4.5)
    for _ in range(6):
        d = s-b*ds; d = (d+N.L/2) % N.L-N.L/2; X = np.stack([np.ones(len(s)), l, d], 1); M = np.stack([[G(w*X[:, p]*X[:, q]) for q in range(3)] for p in range(3)]).transpose(2, 0, 1); V = np.stack([G(w*X[:, p]*z) for p in range(3)], 1); c = np.linalg.solve(M+np.eye(3)*1e-9, V[..., None])[..., 0]; r = abs(z-(X*c[b]).sum(1)); w = np.minimum(1, .025/np.maximum(r, 1e-6))
    return c[:, 0], c[:, 1]


def altura_plano(N, a, b): n = len(a); u = N.s/N.L*n; i = u.astype(int) % n; w = u-np.floor(u); j = (i+1) % n; return N.z-((a[i]*(1-w)+a[j]*w)+(b[i]*(1-w)+b[j]*w)*N.l)


def muro(N, h, n, perto):
    """Face interna do muro externo por estacao: media entre o ultimo ponto do topo e o primeiro ponto do chao. perto: palpite de l."""
    ds = N.L/n; p = np.interp(N.s, np.arange(n)*ds, perto, period=N.L); d = N.l-p; k = (d > -3.2) & (d < 2.2); s, d, h = N.s[k], d[k], h[k]; o = np.argsort(s); s, d, h = s[o], d[o], h[o]; F = np.full((n, 3), np.nan); s3 = np.r_[s-N.L, s, s+N.L]; m = len(s)
    for q in range(n):
        a, b = np.searchsorted(s3, (q*ds-5, q*ds+5)); i = np.arange(a, b) % m; D, H = d[i], h[i]; w = D[(H > .55) & (H < 1.35) & (D < 1.6)]; g = D[(abs(H) < .15)]
        if len(w) < 5: continue
        t = np.percentile(w, 95); g = g[g > t-.5]; F[q] = t, np.percentile(g, 1) if len(g) > 4 else np.nan, t-np.percentile(w[w > t-2.4], 5)
    f = np.where(abs(F[:, 1]-F[:, 0]) < .35, (F[:, 0]+F[:, 1])/2, F[:, 0]); m5 = mediana(f, 5); f = np.where(np.isfinite(f) & (abs(f-m5) < .3), f, m5); return perto+suave(mediana(f, 2), 1.5), mediana(F[:, 2], 3), np.nanstd(f-mediana(f, 4))


def mapa(N, l, n, de, ate, passo, cl=(1, 2), ss=3., sl=.7):
    """Brilho medio do laser em malha (estacao, distancia da linha l)."""
    ds = N.L/n; d = N.l-np.interp(N.s, np.arange(n)*ds, l, period=N.L); k = (d > de) & (d < ate) & np.isin(N.c, cl); m = int(round((ate-de)/passo)); q = (np.round(N.s[k]/ds).astype(int) % n)*m+((d[k]-de)/passo).astype(int).clip(0, m-1)
    G = lambda v: nd.gaussian_filter(np.bincount(q, v, n*m).reshape(n, m), (ss, sl), mode=("wrap", "nearest")); w = G(np.ones(k.sum())); return G(N.i[k])/np.maximum(w, 1e-3), w


def crista(A, passo, ini, fim, custo=300, lado=4):
    """Linha clara fina: caminho de maior crista (programacao dinamica em volta fechada)."""
    n, m = A.shape; R = A-np.maximum(np.roll(A, lado, 1), np.roll(A, -lado, 1)); R2 = A-np.roll(A, lado, 1); R = np.where(np.roll(A, -lado, 1) > A, np.minimum(R2, 2500)*.35, R); sc = np.clip(R, -1500, 4000); idx = np.arange(m)*passo; sc[:, (idx < ini) | (idx > fim)] = -1e6
    C = sc[0].copy(); B = np.zeros((2*n, m), int)
    for i in range(1, 2*n): o = np.stack([np.r_[-1e9, C[:-1]]-custo, C, np.r_[C[1:], -1e9]-custo]); j = o.argmax(0); C = o.max(0)+sc[i % n]; B[i] = np.arange(m)+j-1
    p = np.empty(2*n, int); p[-1] = C.argmax()
    for i in range(2*n-1, 0, -1): p[i-1] = B[i, p[i]]
    p = np.roll(p[n//2:n//2+n], n//2); f = R[np.arange(n), p]; v = lambda o: A[np.arange(n), np.clip(p+o, 0, m-1)]; num = v(-1)-v(1); den = v(-1)-2*v(0)+v(1); return (p+.5+np.clip(np.where(abs(den) > 1, .5*num/den, 0), -.5, .5))*passo, f


def trechos(m, ds, minimo=3):
    n = len(m); 
    if m.all(): return [(0., n*ds)]
    s0 = int(np.flatnonzero(~m)[0]); o = np.roll(m, -s0); e = np.flatnonzero(np.diff(np.r_[0, o.astype(int), 0])); return [(((a+s0) % n)*ds, ((b-1+s0) % n)*ds) for a, b in zip(e[::2], e[1::2]) if b-a >= minimo]


def eixo_novo():
    P, T, N, ds, *_ = eixo_antigo(); d = carrega(); n = len(P); L = n*ds
    class K: pass
    k = K(); k.s, k.l, k.z, k.i, k.c, k.L = d["s"].astype(float), d["l"].astype(float), d["z"].astype(float), d["i"], d["c"], L; a, b = plano(k, n); h = altura_plano(k, a, b); F, esp, ru = muro(k, h, n, P[:, 2]); print(f"muro externo: ruido {ru*100:.1f} cm")
    soft = suave((esp > 1.12).astype(float), 3); W = F-SAFER_T*np.clip(soft*1.0, 0, 1); q = P[:, :2]+N*(W+MEIO)[:, None]
    x, r, idx = fit(q, np.ones(n)); q, L = reamostra(x, DS); return q, L


def tijolos(N):
    """Faixa de tijolos (0,914 m) no brilho do laser, em volta da estacao 0 do mapa."""
    k = (N.c == 2) & (abs(N.l) < 6); s = (N.s[k]+N.L/2) % N.L-N.L/2; j = abs(s) < 12; s, i = s[j], N.i[k][j]; g = np.arange(-10, 10.01, .1); v = np.array([np.median(i[abs(s-a) < .3]) for a in g]); f = [np.median(i[abs(s-a) < .457])-np.median(i[(abs(s-a) > .8) & (abs(s-a) < 2.5)]) for a in g]; a = g[int(np.argmax(f))]; print("tijolos: centro em %+.2f m, contraste %.0f sobre %.0f" % (a, max(f), np.median(v))); return a, max(f)/np.median(v)


if __name__ == "__main__":
    import json; from fetch import utm16
    ORG0 = np.array((565527.11, 4405285.89)); q, L = eixo_novo(); ways = {x["id"]: x for x in json.load(open(os.path.join(RAW, "osm.json"), encoding="utf-8"))["elements"]}; g = np.array([utm16(p["lat"], p["lon"]) for p in ways[1213055867]["geometry"]])-ORG0
    d = np.array([[np.hypot(*(q-p).T).min(), np.hypot(*(q-p).T).argmin()] for p in g]); q = np.roll(q, -int(d[d[:, 0].argmin(), 1]), 0); ex = Eixo(q, L); N = Nuvem(ex); a, c = tijolos(N)
    if c > .15:                                                   # estacao 0 no centro da faixa de tijolos
        f = np.vstack([q, q[:1]]); s = np.arange(len(q)+1)*ex.ds; u = (np.arange(len(q))*ex.ds+a) % L; q = np.c_[np.interp(u, s, f[:, 0]), np.interp(u, s, f[:, 1])]; ex = Eixo(q, L); N = Nuvem(ex); tijolos(N)
    np.savez(os.path.join(RAW, "eixo.npz"), q=q, L=L); np.savez(os.path.join(RAW, "pontos.npz"), s=N.s.astype("f4"), l=N.l.astype("f4"), z=N.z.astype("f4"), i=N.i.astype("f4"), c=N.c); print("eixo", len(q), "estacoes, comprimento %.2f m" % L)
