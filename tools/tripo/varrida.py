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


def alisa(V, F, peso, lam):
    """Alisa so onde peso > 0: minimiza |V-V0|2 + lam^4 |lap V|2; ondas menores que uns 6*lam somem. Bordas livres presas."""
    import scipy.sparse as S
    from scipy.sparse.linalg import splu
    U, ir = np.unique(np.round(V, 3), axis=0, return_inverse=True); ir = ir.ravel(); G = ir[F]; w = np.zeros(len(U)); np.maximum.at(w, ir, peso)
    uso = (w[G] > 0).any(1); uso = np.isin(G, np.unique(G[uso])).any(1); g = G[uso]; ids, h = np.unique(g, return_inverse=True); h = h.reshape(-1, 3); P = U[ids]; n = len(P); w = w[ids]
    e = np.r_[h[:, [0, 1]], h[:, [1, 2]], h[:, [2, 0]]]; e = np.sort(e, 1); e, c = np.unique(e, axis=0, return_counts=True); d = np.maximum(np.linalg.norm(P[e[:, 0]]-P[e[:, 1]], axis=1), .4); borda = np.unique(e[c == 1]); w[borda] = 0
    # laplaciano de cotangente, com area por ponto
    I, J, K = [], [], []; A = np.zeros(n)
    for a, b, o in ((0, 1, 2), (1, 2, 0), (2, 0, 1)):
        u, v = P[h[:, a]]-P[h[:, o]], P[h[:, b]]-P[h[:, o]]; x = np.linalg.norm(np.cross(u, v), axis=1); ct = np.clip((u*v).sum(1)/np.maximum(x, 1e-3), .02, 8)/2; I += [h[:, a], h[:, b]]; J += [h[:, b], h[:, a]]; K += [ct, ct]; np.add.at(A, h[:, o], x/6)
    W = S.csr_matrix((np.concatenate(K), (np.concatenate(I), np.concatenate(J))), (n, n)); L = S.diags(np.asarray(W.sum(1)).ravel())-W; A = np.maximum(A, .5); M = S.diags(A)
    X = splu((M+lam**4*(L.T@S.diags(1/A)@L)).tocsc()).solve(M@P); U = U.copy(); U[ids] = P+(X-P)*w[:, None]
    return U[ir]


def remenda(V, F, vista, P, lixo=(), anel=45., prof=70., suave_=0., passo=11., nome='', dentro=True, miolo=None):
    """Troca o que esta dentro do contorno por folha nova, costurada na borda do corte. A forma vem da lataria que se ve no anel em volta (e dentro, se dentro), menos os contornos de lixo; placa fina com folga suave_ (mm). miolo: pontos (x, y, altura) a mais para guiar."""
    import shapely; from collections import defaultdict; from mathutils.geometry import delaunay_2d_cdt; from scipy.interpolate import RBFInterpolator; from lataria import eixos, contorno, sinal, raios, risca, usa, normal
    o, e, u, n = eixos(vista); p = contorno(P); a, b, c, d = p.buffer(anel).bounds; q = lambda X: ((X-o)@e, (X-o)@u, (X-o)@n); X, Y = [w.ravel() for w in np.meshgrid(np.arange(a, c, 9.), np.arange(b, d, 9.))]; pt = shapely.points(X, Y); k = shapely.contains(p.buffer(anel), pt)
    if not dentro: k &= ~shapely.contains(p, pt)
    for z in lixo: k &= ~shapely.contains(contorno(z), pt)
    X, Y = X[k], Y[k]; O = o+X[:, None]*e+Y[:, None]*u+n*6000; h, ir, _ = raios(V, F).intersects_location(O, np.broadcast_to(-n, O.shape), multiple_hits=False); X, Y, Z = X[ir], Y[ir], (h-o)@n
    from scipy.spatial import cKDTree
    for _ in range(3): md = np.median(Z[cKDTree(np.c_[X, Y]).query(np.c_[X, Y], 24)[1]], 1); k = abs(Z-md) < 14; X, Y, Z = X[k], Y[k], Z[k]
    if miolo is not None: m = np.array(miolo, float); X, Y, Z = np.r_[X, m[:, 0]], np.r_[Y, m[:, 1]], np.r_[Z, m[:, 2]]
    fo = RBFInterpolator(np.c_[X, Y]/100, Z, kernel='thin_plate_spline', smoothing=suave_, neighbors=160)
    # corta: so as camadas perto da folha
    x, y, z = q(V); s = np.full(len(V), 99.); k = np.where((x > a) & (x < c) & (y > b) & (y < d))[0]; s[k] = sinal(p, x[k], y[k]); V, F = risca(V, F, s); x, y, z = q(V); s = np.full(len(V), 99.); k = np.where((x > a) & (x < c) & (y > b) & (y < d))[0]; s[k] = sinal(p, x[k], y[k]); h = np.full(len(V), 1e6); h[k] = z[k]-fo(np.c_[x[k], y[k]]/100)
    m = V[F].mean(1); mx_, my_, mz_ = q(m); sm_ = np.full(len(F), 99.); k = np.where((mx_ > a) & (mx_ < c) & (my_ > b) & (my_ < d))[0]; sm_[k] = sinal(p, mx_[k], my_[k]); fora = (sm_ < 0) & (abs(h[F].mean(1)) < prof); F = F[~fora]
    # borda do corte: maior volta
    U, iv = np.unique(np.round(V, 2), axis=0, return_inverse=True); iv = iv.ravel(); G = iv[F]; E = np.r_[G[:, [0, 1]], G[:, [1, 2]], G[:, [2, 0]]]; es, ct = np.unique(np.sort(E, 1), axis=0, return_counts=True); es = es[ct == 1]; ux, uy, uz = q(U); su = np.full(len(U), 99.); k = np.unique(es); su[k] = sinal(p, ux[k], uy[k]); hu = np.full(len(U), 1e6); hu[k] = uz[k]-fo(np.c_[ux[k], uy[k]]/100); bom = (abs(su) < 1.5) & (abs(hu) < 25); es = es[bom[es].all(1)]; viz = defaultdict(list)
    for i, j in es: viz[i].append(j); viz[j].append(i)
    vis, L = set(), []
    for i in viz:
        if i in vis: continue
        r = [i]; vis.add(i)
        for lado in (0, 1):
            v = r[-1]
            while True:
                w = [t_ for t_ in viz[v] if t_ not in vis]
                if not w: break
                v = w[0]; vis.add(v); r.append(v)
            if not lado: r = r[::-1]
        L.append(r)
    # todos os pontos da borda, em ordem no contorno: onde a borda falha (haste, recorte) entra a propria folha
    ids = np.array([i for r in L if len(r) > 6 for i in r]); t_ = shapely.line_locate_point(p.exterior, shapely.points(ux[ids], uy[ids])); od = np.argsort(t_); ids, t_ = ids[od], t_[od]; k = np.r_[True, np.diff(t_) > .15]; ids, t_ = ids[k], t_[k]; Lg = p.exterior.length; B, H = [], []
    for i in range(len(ids)):
        B.append((ux[ids[i]], uy[ids[i]])); H.append(uz[ids[i]]); g = (t_[(i+1) % len(ids)]-t_[i]) % Lg
        for r in range(1, int(g/passo)): w = p.exterior.interpolate((t_[i]+g*r/int(g/passo)) % Lg).coords[0]; B.append(w); H.append(float(fo(np.array([w])/100)[0]))
    B, H = np.array(B), np.array(H); fb = RBFInterpolator(np.r_[B, np.c_[X, Y]]/100, np.r_[H-fo(B/100), np.zeros(len(X))], kernel='linear', neighbors=60)
    xs, ys = [w.ravel() for w in np.meshgrid(np.arange(a, c, passo), np.arange(b, d, passo))]; ys = ys+np.tile([0, passo/2], len(ys))[:len(ys)]*0; k = shapely.contains(p.buffer(-passo*.6), shapely.points(xs, ys)); M_ = np.r_[B, np.c_[xs, ys][k]]; nb = len(B)
    Q, _, T_, *_ = delaunay_2d_cdt([tuple(w) for w in M_], [(i, (i+1) % nb) for i in range(nb)], [], 0, 1e-5); Q = np.array([tuple(w) for w in Q]); T_ = np.array(T_); T_ = T_[shapely.contains(p.buffer(.3), shapely.points(Q[T_].mean(1)))]; di = np.maximum(0, -sinal(p, Q[:, 0], Q[:, 1])); w = np.exp(-(di/25)**2); hz = fo(Q/100)+fb(Q/100)*w; j = np.linalg.norm(Q[:, None]-B[None], axis=2) if len(Q) < 6000 else None; dd, jj = cKDTree(B).query(Q); hz[dd < 1e-3] = H[jj[dd < 1e-3]]
    W = o+Q[:, :1]*e+Q[:, 1:]*u+n*hz[:, None]; nn = normal(W, T_)@n; T_ = np.where((nn < 0)[:, None], T_[:, ::-1], T_); print('remenda', nome, 'tirou', fora.sum(), 'voltas', sorted(len(r) for r in L)[::-1][:4], 'borda', len(ids), 'de', nb, 'degrau', np.percentile(abs(H-fo(B/100)), [50, 95, 100]).round(1)); return usa(np.r_[V, W], np.r_[F, T_+len(V)])
