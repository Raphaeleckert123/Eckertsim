"""Chapa nova desenhada pelas fotos, para o pedaco que o Tripo entregou derretido: para-lama de prototipo (perfil de lado varrido com quinas redondas, flancos e boca da roda). Medidas em mm (f, l, z), lado esquerdo."""
import numpy as np, shapely; from shapely.geometry import Polygon, LineString; from scipy.interpolate import splprep, splev; from scipy.spatial import Delaunay


def suave(P, n, s=0.): P = np.array(P, float); t, _ = splprep(P.T, s=s*len(P), k=3); u = np.linspace(0, 1, 4000); Q = np.stack(splev(u, t), 1); d = np.r_[0, np.cumsum(np.hypot(*np.diff(Q, axis=0).T))]; v = np.interp(np.linspace(0, d[-1], n), d, u); return np.stack(splev(v, t), 1)


def oval(c, a, b, p, z0, n=110):
    """Boca da roda: superelipse de centro c cortada em z0, da frente para tras."""
    q = np.linspace(-1.2, np.pi+1.2, 6000); e = lambda x: np.sign(x)*abs(x)**(2/p); P = np.c_[c[0]+a*e(np.cos(q)), c[1]+b*e(np.sin(q))]; k = P[:, 1] >= z0; P = P[k]; d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; t = np.linspace(0, d[-1], n); P = np.c_[np.interp(t, d, P[:, 0]), np.interp(t, d, P[:, 1])]; P[[0, -1], 1] = z0; return P


def flanco(borda, boca, z0, passo=16.):
    """Triangulos do flanco (f, z): dentro de borda (contorno de cima, da frente para tras), por cima de z0, fora da boca."""
    fr, tr = borda[0], borda[-1]; reta = lambda a, b: np.c_[np.linspace(a[0], b[0], max(2, int(abs(a[0]-b[0])/passo)+1)), np.linspace(a[1], b[1], max(2, int(abs(a[0]-b[0])/passo)+1))]
    an = np.r_[borda, reta(tr, boca[-1])[1:-1], boca[::-1], reta(boca[0], fr)[1:-1]]; G = Polygon(an); assert G.is_valid, 'flanco cruzado'
    x, y = np.meshgrid(np.arange(an[:, 0].min(), an[:, 0].max(), passo), np.arange(z0, an[:, 1].max(), passo*.87)); x = x+(np.arange(len(x)) % 2)[:, None]*passo/2; q = np.c_[x.ravel(), y.ravel()]; q = q[shapely.contains_xy(G.buffer(-passo*.6), q)]; P = np.r_[an, q]; t = Delaunay(P).simplices; c = P[t].mean(1); t = t[shapely.contains_xy(G, c)]; a = P[t]; b, e = a[:, 1]-a[:, 0], a[:, 2]-a[:, 0]; s = b[:, 0]*e[:, 1]-b[:, 1]*e[:, 0]; t = t[abs(s) > 1e-3]; s = s[abs(s) > 1e-3]; t[s < 0] = t[s < 0][:, ::-1]; return P, t


def paralama(C, lo, li, boca, z0, ro=60., ri=50., beico=28., coroa=5.):
    """C: contorno de lado, da ponta da frente (embaixo) ate a ponta de tras. lo, li: funcoes (f, z) -> l do flanco de fora e de dentro. Devolve malha do lado esquerdo e o anel da boca (para a caixa da roda)."""
    T = np.gradient(C, axis=0); T /= np.hypot(*T.T)[:, None]; N = np.c_[T[:, 1], -T[:, 0]]; m = C.mean(0); N *= np.sign(((m-C)*N).sum(1).mean()); N[[0, -1]] = [[np.sign(N[0, 0]), 0], [np.sign(N[-1, 0]), 0]]; f = lambda g, P: g(P[:, 0], P[:, 1]); L = []
    rr = lambda r: r(C[:, 0]) if callable(r) else np.full(len(C), r); ro, ri = rr(ro), rr(ri); q = np.linspace(np.pi/2, 0, 9)
    p = lambda d: C+N*np.broadcast_to(d, len(C))[:, None]
    for a in q: P = p(ri*(1-np.cos(a))+0); L.append(np.c_[P[:, 0], f(li, P)+ri*(1-np.sin(a)), P[:, 1]])
    A, B = f(li, C)+ri, f(lo, C)-ro
    for u in np.linspace(0, 1, 18)[1:-1]: P = p(-coroa*4*u*(1-u)); L.append(np.c_[P[:, 0], A+(B-A)*u, P[:, 1]])
    for a in q[::-1]: P = p(ro*(1-np.cos(a))); L.append(np.c_[P[:, 0], f(lo, P)-ro*(1-np.sin(a)), P[:, 1]])
    n, k = len(C), len(L); V = [np.concatenate(L)]; F = [np.array([x for i in range(k-1) for j in range(n-1) for a in [i*n+j] for x in ((a, a+n, a+1), (a+1, a+n, a+n+1))])]; tot = n*k
    for g, r, s in ((lo, ro, 1), (li, ri, -1)):
        P, t = flanco(p(r), boca, z0); W = np.c_[P[:, 0], f(g, P), P[:, 1]]; V.append(W); F.append((t if s < 0 else t[:, ::-1])+tot); tot += len(W)
        b = boca; W = np.r_[np.c_[b[:, 0], f(g, b), b[:, 1]], np.c_[b[:, 0], f(g, b)-s*beico, b[:, 1]]]; j = np.arange(len(b)-1); h = len(b); t = np.r_[np.c_[j, j+1, j+h], np.c_[j+1, j+h+1, j+h]]; V.append(W); F.append((t if s > 0 else t[:, ::-1])+tot); tot += len(W)
    V, F = np.concatenate(V), np.concatenate(F); c = V[F].mean(1); nn = np.cross(V[F[:, 1]]-V[F[:, 0]], V[F[:, 2]]-V[F[:, 0]]); top = np.arange(len(F)) < 2*(k-1)*(n-1); print('para-lama', len(F), 'normal do alto para cima', (nn[top & (c[:, 2] > 550), 2] > 0).mean().round(2), 'flanco de fora', (nn[(~top) & (c[:, 1] > 880) & (c[:, 0] > 450), 1] > 0).mean().round(2)); return V, F


def tapa(V, F, caixa):
    """Fecha com leque os furos da casca cujo contorno cabe inteiro na caixa (f0, f1, |l|0, |l|1, z0, z1)."""
    from collections import defaultdict
    U, inv = np.unique(np.round(V, 2), axis=0, return_inverse=True); inv = inv.ravel(); G = inv[F]; E = np.r_[G[:, :2], G[:, 1:], G[:, [2, 0]]]; ch = {}
    for a, b in E.tolist(): ch[(a, b)] = 1
    pr = defaultdict(list); [pr[b].append(a) for a, b in ch if (b, a) not in ch]; novo, nv, usado = [], [], set(); k0 = len(V); f0, f1, l0, l1, z0, z1 = caixa
    for p0 in list(pr):
        if p0 in usado: continue
        L, p = [p0], p0
        while pr[p]:
            q = pr[p][0]; 
            if q == p0 or q in usado or len(L) > 4000: break
            L.append(q); usado.add(q); p = q
        P = U[L]; a = abs(P[:, 1])
        if len(L) > 2 and pr[p] and pr[p][0] == p0 and P[:, 0].min() > f0 and P[:, 0].max() < f1 and a.min() > l0 and a.max() < l1 and P[:, 2].min() > z0 and P[:, 2].max() < z1:
            c = P.mean(0); n = k0+len(nv); nv += [*P, c]; m = len(L); novo += [(n+i, n+(i+1) % m, n+m) for i in range(m)]; print('tapa furo de', m, 'pontos em', c.round())
    return (np.r_[V, nv], np.r_[F, novo]) if novo else (V, F)
