"""Ferramentas pequenas de modelagem por superfícies: só numpy, shapely e mapbox_earcut.

Ideia: cada região do carro é uma superfície lisa (RBF que passa por pontos medidos) e cada peça é um polígono
recortado nela. As normais saem da própria superfície, então não há ondulação de malha. Referencial do carro:
x para a frente (0 = eixo dianteiro), y para a esquerda, z para cima (0 = chão), em metros.
"""
import json, struct
import numpy as np, shapely, mapbox_earcut
from shapely.geometry import Polygon, box

class RBF:
    """Placa fina por pontos espalhados (a, b) -> valor."""
    def __init__(s, P, v, lis=1e-5):
        P = np.array(P, float); v = np.array(v, float); s.P = P; n = len(P); T = np.c_[np.ones(n), P]
        s.w = np.linalg.solve(np.block([[s.k(P, P) + np.diag(np.broadcast_to(lis, n)), T], [T.T, np.zeros((3, 3))]]), np.r_[v, 0, 0, 0])
    def k(s, A, B): d = ((A[:, None] - B[None]) ** 2).sum(2); return .5 * d * np.log(d + 1e-12)
    def __call__(s, a, b):
        Q = np.c_[np.ravel(a), np.ravel(b)]; out = np.empty(len(Q))
        for i in range(0, len(Q), 20000): q = Q[i:i + 20000]; out[i:i + 20000] = s.k(q, s.P) @ s.w[:-3] + np.c_[np.ones(len(q)), q] @ s.w[-3:]
        return out.reshape(np.shape(a))

class Sup:
    """Superfície ponto = f(u, v), com normal por diferença finita virada para `fora`."""
    def __init__(s, f, fora): s.f, s.fora = f, fora
    def p(s, uv): uv = np.atleast_2d(uv); return s.f(uv[:, 0], uv[:, 1])
    def n(s, uv):
        uv = np.atleast_2d(np.asarray(uv, float)); h = 1e-4; a = s.p(uv + [h, 0]) - s.p(uv - [h, 0]); b = s.p(uv + [0, h]) - s.p(uv - [0, h])
        n = np.cross(a, b); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-20; d = (n * s.fora(s.p(uv))).sum(1); return n * np.where(d < 0, -1, 1)[:, None]
    def desloca(s, d): return Sup(lambda u, v: s.p(np.c_[u, v]) + s.n(np.c_[u, v]) * d, s.fora)

def curva(pts, n=8, fecha=False, cantos=()):
    """Catmull-Rom centrípeta pelos pontos; `cantos` = índices que ficam vivos."""
    P = np.array(pts, float); N = len(P)
    if N < 3: return P
    cantos = {c % N for c in cantos}; out = []
    for i in range(N if fecha else N - 1):
        a, b = P[i], P[(i + 1) % N]; p0 = P[i - 1] if (fecha or i) else 2 * a - b; p3 = P[(i + 2) % N] if (fecha or i + 2 < N) else 2 * b - a
        if i in cantos: p0 = 2 * a - b
        if (i + 1) % N in cantos: p3 = 2 * b - a
        t = [0]; 
        for q, r in ((p0, a), (a, b), (b, p3)): t.append(t[-1] + max(np.linalg.norm(r - q), 1e-9) ** .5)
        x = np.linspace(t[1], t[2], n, endpoint=False)[:, None]; L = lambda q, r, u, v: ((v - x) * q + (x - u) * r) / (v - u)
        A1, A2, A3 = L(p0, a, t[0], t[1]), L(a, b, t[1], t[2]), L(b, p3, t[2], t[3]); out.append(L(L(A1, A2, t[0], t[2]), L(A2, A3, t[1], t[3]), t[1], t[2]))
    if not fecha: out.append(P[-1:])
    return np.vstack(out)

def reamostra(P, passo=None, n=None, fecha=False):
    P = np.asarray(P, float); Q = np.vstack([P, P[:1]]) if fecha else P; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]
    n = n or max(2, int(np.ceil(s[-1] / passo)) + 1); t = np.linspace(0, s[-1], n, endpoint=not fecha); return np.stack([np.interp(t, s, Q[:, k]) for k in range(Q.shape[1])], 1)

class Carro:
    def __init__(s): s.g = {}; s.no = 'carroceria'
    def poe(s, mat, P, N, T):
        """Junta triângulos; a ordem dos vértices é acertada pela normal."""
        P, N, T = np.asarray(P, float), np.asarray(N, float), np.asarray(T, int).reshape(-1, 3)
        if not len(T): return
        g = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); ar = np.linalg.norm(g, axis=1); ok = ar > 1e-11; T, g = T[ok], g[ok]
        v = (g * N[T].sum(1)).sum(1) < 0; T = T.copy(); T[v] = T[v][:, [0, 2, 1]]; s.g.setdefault((s.no, mat), []).append((P, N, T))
    def espelha(s, f):
        """Roda f() e junta também o lado direito."""
        a = {k: len(v) for k, v in s.g.items()}; f()
        for k in list(s.g):
            for P, N, T in s.g[k][a.get(k, 0):len(s.g[k])]: s.g[k].append((P * [1, -1, 1], N * [1, -1, 1], T[:, [0, 2, 1]]))
    def painel(s, mat, sup, pol, passo=.02, aba=.012, folga=0., raio=.003, furos=(), matAba=None, normal=None):
        """Recorta `pol` (shapely ou pontos uv) na superfície; `aba` dobra a borda para dentro, como chapa."""
        pol = pol if isinstance(pol, shapely.Geometry) else Polygon(pol); pol = pol.buffer(0)
        for f in furos: pol = pol.difference(f if isinstance(f, shapely.Geometry) else Polygon(f).buffer(0))
        if folga: pol = pol.buffer(-folga)
        corpo = pol.buffer(-raio) if aba and raio else pol; V, T, mapa = [], [], {}
        def vid(q):
            k = (round(q[0] * 1e6), round(q[1] * 1e6)); 
            if k not in mapa: mapa[k] = len(V); V.append(q)
            return mapa[k]
        for g in getattr(corpo, 'geoms', [corpo]):
            if g.is_empty: continue
            g = shapely.segmentize(g, passo); shapely.prepare(g); x0, y0, x1, y1 = g.bounds; i0, j0 = int(np.floor(x0 / passo)), int(np.floor(y0 / passo)); ni, nj = int(np.ceil(x1 / passo)) - i0, int(np.ceil(y1 / passo)) - j0
            I, J = [a.ravel() for a in np.meshgrid(np.arange(ni), np.arange(nj), indexing='ij')]; X, Y = (I + i0) * passo, (J + j0) * passo
            cel = shapely.box(X, Y, X + passo, Y + passo); dentro = shapely.contains_properly(g, cel); toca = shapely.intersects(g, cel) & ~dentro
            for x, y in zip(X[dentro], Y[dentro]): a, b, c, d = vid((x, y)), vid((x + passo, y)), vid((x + passo, y + passo)), vid((x, y + passo)); T += [(a, b, c), (a, c, d)]
            for r in shapely.intersection(g, cel[toca]):
                for q in getattr(r, 'geoms', [r]):
                    if q.geom_type != 'Polygon' or q.area < 1e-10: continue
                    an = [np.array(c.coords)[:-1] for c in [q.exterior, *q.interiors]]; v = np.vstack(an); t = mapbox_earcut.triangulate_float64(v, np.cumsum([len(a) for a in an]).astype(np.uint32)).reshape(-1, 3); ids = [vid(tuple(p)) for p in v]; T += [tuple(ids[i] for i in tt) for tt in t]
        if not V: return
        V = np.array(V); P = sup.p(V); N = sup.n(V)
        if normal: N = normal(P, N); N /= np.linalg.norm(N, axis=1)[:, None]
        s.poe(mat, P, N, T)
        if aba:
            for g in getattr(corpo, 'geoms', [corpo]):
                if g.is_empty: continue
                for an in [g.exterior, *g.interiors]:
                    c = np.array(shapely.segmentize(an, passo).coords)[:-1]; m = len(c); d = np.roll(c, -1, 0) - np.roll(c, 1, 0); nrm = np.c_[d[:, 1], -d[:, 0]]; nrm /= np.linalg.norm(nrm, axis=1)[:, None] + 1e-15
                    if shapely.is_ccw(an) != (an is g.exterior): nrm = -nrm
                    if an is not g.exterior and not shapely.is_ccw(an): pass
                    P0, N0 = sup.p(c), sup.n(c); fora = sup.p(c + nrm * 1e-3) - P0; fora -= (fora * N0).sum(1)[:, None] * N0; fora /= np.linalg.norm(fora, axis=1)[:, None] + 1e-15
                    R = []; Nn = []
                    for a in np.linspace(0, np.pi / 2, 4): R.append(P0 + fora * raio * np.sin(a) - N0 * raio * (1 - np.cos(a))); Nn.append(N0 * np.cos(a) + fora * np.sin(a))
                    R.append(R[-1] - N0 * aba); Nn.append(Nn[-1]); s.faixa(matAba or mat, R, Nn, True)
    def faixa(s, mat, linhas, normais, fecha=False):
        """Liga linhas de pontos vizinhas (malha regular)."""
        P = np.array(linhas); N = np.array(normais); a, m = P.shape[:2]; T = []
        for i in range(a - 1):
            j = np.arange(m if fecha else m - 1); k = (j + 1) % m; T += [np.c_[i * m + j, i * m + k, (i + 1) * m + k], np.c_[i * m + j, (i + 1) * m + k, (i + 1) * m + j]]
        s.poe(mat, P.reshape(-1, 3), N.reshape(-1, 3), np.vstack(T))
    def grade(s, mat, P, fora=None, fechaU=False, fechaV=False):
        """Malha regular P[i, j] com normais calculadas; `fora` = ponto de dentro da peça."""
        P = np.asarray(P, float); d = lambda A, ax, f: (np.roll(A, -1, ax) - np.roll(A, 1, ax)) if f else np.gradient(A, axis=ax); N = np.cross(d(P, 0, fechaU), d(P, 1, fechaV)); N /= np.linalg.norm(N, axis=2)[:, :, None] + 1e-15
        if fora is not None: N = N * np.where(((P - fora) * N).sum(2, keepdims=True).sum() < 0, -1, 1)
        if fechaU: P = np.concatenate([P, P[:1]]); N = np.concatenate([N, N[:1]])
        s.faixa(mat, P, N, fechaV)
    def tubo(s, mat, eixo, r, lados=12, tampas=True, chato=1., cima=(0, 0, 1)):
        E = np.array(eixo, float); t = np.gradient(E, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; r = np.broadcast_to(r, len(E)); a = np.cross(t, cima) if np.abs(t @ np.array(cima, float)).max() < .97 else np.cross(t, (1., 0, 0) if abs(cima[0]) < .5 else (0, 1., 0)); a /= np.linalg.norm(a, axis=1)[:, None] + 1e-12; b = np.cross(a, t); w = np.linspace(0, 2 * np.pi, lados, endpoint=False)
        D = np.cos(w)[None, :, None] * a[:, None] + np.sin(w)[None, :, None] * b[:, None] * chato; P = E[:, None] + D * r[:, None, None]; M = np.cos(w)[None, :, None] * a[:, None] + np.sin(w)[None, :, None] * b[:, None] / chato; s.faixa(mat, P, M / np.linalg.norm(M, axis=2)[:, :, None], True)
        if tampas:
            for i, sg in ((0, -1), (-1, 1)): s.poe(mat, np.vstack([P[i], E[i]]), np.repeat(t[i][None] * sg, lados + 1, 0), [(j, (j + 1) % lados, lados) for j in range(lados)])
    def gira(s, mat, perfil, centro, eixo=(0, 1, 0), lados=48, suave=True):
        """Sólido de revolução: perfil = [(ao longo do eixo, raio)]."""
        e = np.array(eixo, float); u = np.cross(e, (0, 0, 1.)) if np.hypot(e[0], e[1]) > 1e-9 else np.array([1., 0, 0]); u /= np.linalg.norm(u); v = np.cross(u, e); w = np.linspace(0, 2 * np.pi, lados, endpoint=False); D = np.cos(w)[:, None] * u + np.sin(w)[:, None] * v; p = np.array(perfil, float)
        seg = [p] if suave else [p[i:i + 2] for i in range(len(p) - 1)]
        for q in seg:
            d = np.gradient(q, axis=0); n = np.c_[-d[:, 1], d[:, 0]]; n /= np.linalg.norm(n, axis=1)[:, None] + 1e-15; s.faixa(mat, [np.array(centro) + e * a + D * r for a, r in q], [e * b[0] + D * b[1] for b in n], True)
    def caixa(s, mat, c, t, r=.01, R=None, curv=4):
        """Caixa de cantos arredondados: centro, tamanho, raio, rotação."""
        t = np.array(t) / 2; r = min(r, t.min() * .999); R = np.eye(3) if R is None else R; k = np.tan(np.linspace(-np.pi / 4, np.pi / 4, 2 * curv + 2))
        for ax in range(3):
            for sg in (1, -1):
                A, B = np.meshgrid(k, k, indexing='ij'); q = np.zeros(A.shape + (3,)); q[..., ax] = sg; q[..., (ax + 1) % 3] = A; q[..., (ax + 2) % 3] = B; n = q / np.linalg.norm(q, axis=2)[:, :, None]; base = np.sign(q) * (t - r)
                base[..., (ax + 1) % 3] = np.sign(A) * (t - r)[(ax + 1) % 3]; base[..., (ax + 2) % 3] = np.sign(B) * (t - r)[(ax + 2) % 3]; s.faixa(mat, (base + n * r) @ R.T + c, n @ R.T)
    def conta(s): return sum(len(T) for v in s.g.values() for _, _, T in v)
