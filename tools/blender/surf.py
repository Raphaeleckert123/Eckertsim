"""Nucleo de superficies da carroceria: secoes medidas (mm) -> pele continua em curvatura (spline cubica C2 nos dois sentidos),
com vincos arredondados por raio, espessura de chapa, emendas, parafusos e recortes. Coordenadas (f, l, z) do ir18.py, em mm."""
import math
import numpy as np


def _solve(t, Y):
    """Segundas derivadas da spline cubica natural por (t, Y)."""
    n = len(t); h = np.diff(t); M = np.zeros_like(Y)
    if n < 3: return M
    A = np.zeros((n-2, n-2)); i = np.arange(n-2); A[i, i] = 2*(h[:-1]+h[1:]); A[i[1:], i[1:]-1] = h[1:-1]; A[i[:-1], i[:-1]+1] = h[1:-1]
    d = np.diff(Y, axis=0)/h.reshape(-1, *[1]*(Y.ndim-1)); M[1:-1] = np.linalg.solve(A, 6*np.diff(d, axis=0).reshape(n-2, -1)).reshape(n-2, *Y.shape[1:]); return M


def spl(t, Y, q, t0=None, t1=None):
    """Spline cubica C2 por (t, Y) avaliada em q. t0/t1: tangentes nas pontas (dY/dt), se dadas."""
    t, Y, q = np.asarray(t, float), np.asarray(Y, float), np.asarray(q, float); sh = Y.shape[1:]
    if t0 is not None or t1 is not None:                            # ponta presa: no fantasma muito perto da ponta
        e = 1e-3
        if t0 is not None: h = (t[1]-t[0])*e; t = np.r_[t[0], t[0]+h, t[1:]]; Y = np.concatenate([Y[:1], Y[:1]+np.asarray(t0)*h, Y[1:]])
        if t1 is not None: h = (t[-1]-t[-2])*e; t = np.r_[t[:-1], t[-1]-h, t[-1]]; Y = np.concatenate([Y[:-1], Y[-1:]-np.asarray(t1)*h, Y[-1:]])
    M = _solve(t, Y); i = np.clip(np.searchsorted(t, q)-1, 0, len(t)-2); r = lambda a: a.reshape(-1, *[1]*len(sh)); h = r(t[i+1]-t[i]); a, b = r(t[i+1]-q)/h, r(q-t[i])/h
    return a*Y[i]+b*Y[i+1]+((a**3-a)*M[i]+(b**3-b)*M[i+1])*h*h/6


def chord(P, e=.6):
    """Parametro acumulado por corda^e (P: k x ... x 3), media nas demais dimensoes."""
    d = np.linalg.norm(np.diff(P, axis=0), axis=-1); d = d.reshape(len(d), -1).mean(1); return np.r_[0, np.cumsum(np.maximum(d, 1e-6)**e)]


def _arc(C, n, skip0=0., skip1=0., dens=None):
    """Reamostra a polilinha densa C (m x 3) em n pontos uniformes, cortando skip0/skip1 mm nas pontas."""
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; a, b = min(skip0, s[-1]*.48), s[-1]-min(skip1, s[-1]*.48); u = np.linspace(0, 1, n) if dens is None else dens
    q = a+(b-a)*u; return np.stack([np.interp(q, s, C[:, k]) for k in range(3)], 1)


def curve(P, ns, cr={}, e=.6, nf=5, tan=(None, None)):
    """Curva pelos pontos P (k x 3): spline C2 entre vincos; cr = {indice: raio em mm} (0 = canto vivo). ns: amostras por trecho (int ou lista)."""
    P = np.asarray(P, float); k = len(P); br = [0]+sorted(j for j in cr if 0 < j < k-1)+[k-1]; out = []; ns = [ns]*(len(br)-1) if np.isscalar(ns) else ns
    for i, (a, b) in enumerate(zip(br, br[1:])):
        Q = P[a:b+1]; t = chord(Q[:, None], e); C = spl(t, Q, np.linspace(0, t[-1], max(40, 24*(b-a))), tan[0] if a == 0 else None, tan[1] if b == k-1 else None) if b-a > 1 else Q
        ra, rb = (cr.get(a, 0) if a else 0), (cr.get(b, 0) if b < k-1 else 0); S = _arc(C, ns[i], ra, rb)
        if i and cr.get(a, 0) > 0:                                  # arredonda o vinco com Bezier de grau 2
            p0, p1, p2 = out[-1], P[a], S[0]; u = np.linspace(0, 1, nf+2)[1:-1, None]; out += list((1-u)**2*p0+2*u*(1-u)*p1+u*u*p2)
        elif i: S = S[1:]
        out += list(S)
    return np.array(out)


def patch(rows, nu=60, nv=12, cc={}, cr={}, ev=.6, eu=.8, nf=5, tu=(None, None), tv=(None, None), liso=None):
    """Superficie por secoes: rows = [[(f,l,z), ...], ...]. cc: vincos nas colunas {j: raio ou lista de raios por secao}; cr: vincos nas linhas."""
    S = np.stack([curve(r, nv, {j: (x[i] if hasattr(x, "__len__") else x) for j, x in cc.items()}, ev, nf, tv) for i, r in enumerate(rows)]); S = liso(S) if liso else S; n = len(S); br = [0]+sorted(j for j in cr if 0 < j < n-1)+[n-1]; out = []
    L = np.linalg.norm(np.diff(S, axis=0), axis=-1).mean(1); tot = L.sum()
    for i, (a, b) in enumerate(zip(br, br[1:])):
        Q = S[a:b+1]; t = chord(Q, eu); m = max(4, int(round(nu*L[a:b].sum()/tot))); D = spl(t, Q, np.linspace(0, t[-1], max(60, 24*(b-a))), tu[0] if a == 0 else None, tu[1] if b == n-1 else None) if b-a > 1 else np.stack([Q[0]*(1-u)+Q[1]*u for u in np.linspace(0, 1, 3)])
        ra, rb = (cr.get(a, 0) if a else 0), (cr.get(b, 0) if b < n-1 else 0); R = np.stack([_arc(D[:, j], m, ra, rb) for j in range(D.shape[1])], 1)
        if i and cr.get(a, 0) > 0:
            p0, p1, p2 = out[-1], S[a], R[0]; out += [(1-u)**2*p0+2*u*(1-u)*p1+u*u*p2 for u in np.linspace(0, 1, nf+2)[1:-1]]
        elif i: R = R[1:]
        out += list(R)
    return np.array(out)


def mirror(G):
    """Fecha a meia-secao (coluna 0 e a ultima em l=0) com o lado espelhado."""
    return np.concatenate([G, G[:, -2:0:-1]*np.array([1, -1, 1])], 1)


def grid_faces(n, m, loop=False, base=0):
    k = m if loop else m-1; i, j = np.meshgrid(np.arange(n-1), np.arange(k), indexing="ij"); a = i*m+j; b = i*m+(j+1) % m
    return (np.stack([a, b, b+m, a+m], -1)+base).reshape(-1, 4)


def normals(G, loop=False):
    """Normais da grade (n x m x 3)."""
    du = np.gradient(G, axis=0); dv = (np.roll(G, -1, 1)-np.roll(G, 1, 1))/2 if loop else np.gradient(G, axis=1); N = np.cross(du, dv); L = np.linalg.norm(N, axis=-1, keepdims=True); return N/np.maximum(L, 1e-9)


def shell(G, th, loop=False):
    """Chapa com espessura: devolve (vertices, faces) da grade G engrossada em th mm para dentro (sentido -normal), com bordas fechadas."""
    n, m = G.shape[:2]; I = G-normals(G, loop)*np.asarray(th if np.isscalar(th) else np.asarray(th)[..., None]); V = np.concatenate([G.reshape(-1, 3), I.reshape(-1, 3)]); o = n*m; F = [grid_faces(n, m, loop), grid_faces(n, m, loop, o)[:, ::-1]]; id_ = np.arange(o).reshape(n, m)
    for e in ([id_[0], id_[-1][::-1]]+([] if loop else [id_[::-1, 0], id_[:, -1]])):
        if loop and len(e) == m: e = np.r_[e, e[0]]
        F.append(np.stack([e[1:], e[:-1], e[:-1]+o, e[1:]+o], -1))
    return V, np.concatenate(F)


def prof(x, xs, *cols):
    """Interpola varias colunas (spline C2) em x."""
    return [spl(np.asarray(xs, float), np.asarray(c, float), np.atleast_1d(x)) for c in cols]


def superell(a, b, e, n, t0=0., t1=2*math.pi, close=False):
    t = np.linspace(t0, t1, n, endpoint=close); c, s = np.cos(t), np.sin(t); return np.c_[a*np.sign(c)*abs(c)**(2/e), b*np.sign(s)*abs(s)**(2/e)]


def seg_curve(P, br, ns, e=.6, tan=(None, None)):
    """Uma so spline C2 por P, devolvida em trechos entre os indices br (cada um com ns amostras uniformes)."""
    P = np.asarray(P, float); t = chord(P[:, None], e); out = []
    for a, b, n in zip(br, br[1:], ns): out.append(_arc(spl(t, P, np.linspace(t[a], t[b], 24*(b-a)+1), *tan), n))
    return out


def loft_u(S, nu, t0=None, t1=None, cr={}, nf=5, dens=None):
    """Passa a spline no sentido das linhas ja amostradas S (n x m x 3). t0/t1: direcoes unitarias por coluna nas pontas. cr: vincos (raio em mm)."""
    S = np.asarray(S, float); n = len(S); br = [0]+sorted(cr)+[n-1]; L = np.linalg.norm(np.diff(S, axis=0), axis=-1).mean(1); out = []
    for i, (a, b) in enumerate(zip(br, br[1:])):
        Q = S[a:b+1]; t = np.r_[0, np.cumsum(np.maximum(np.linalg.norm(np.diff(Q, axis=0), axis=-1).mean(1), 1e-6))]; m = max(4, int(round(nu*L[a:b].sum()/L.sum())))
        q = np.linspace(0, t[-1], max(80, 30*(b-a))); D = spl(t, Q, q, t0 if a == 0 else None, t1 if b == n-1 else None); ra, rb = (cr.get(a, 0) if a else 0), (cr.get(b, 0) if b < n-1 else 0); R = np.stack([_arc(D[:, j], m, ra, rb, dens if dens is not None and a == 0 and b == n-1 else None) for j in range(D.shape[1])], 1)
        if i and cr.get(a, 0) > 0:
            p0, p1, p2 = out[-1], S[a], R[0]; out += [(1-u)**2*p0+2*u*(1-u)*p1+u*u*p2 for u in np.linspace(0, 1, nf+2)[1:-1]]
        elif i: R = R[1:]
        out += list(R)
    return np.array(out)


def unit(v): return v/np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
