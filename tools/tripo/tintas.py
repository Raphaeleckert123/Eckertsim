"""Tinta por material em vez de textura: corta a malha na linha exata entre duas cores, para a borda ficar limpa em qualquer distancia."""
import numpy as np
from scipy.sparse import coo_matrix, diags
from scipy.sparse.csgraph import connected_components


def solda(P, F, tol=2):
    _, a, w = np.unique(np.round(P, tol), axis=0, return_index=True, return_inverse=True); F = w.ravel()[F]; k = (F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2]); return P[a], F[k], a, k


def arestas(E):
    """np.unique de pares de indices, por chave de 64 bits (bem mais rapido que por linha)."""
    k, inv, c = np.unique(E[:, 0].astype("i8") << 32 | E[:, 1], return_inverse=True, return_counts=True); return np.c_[k >> 32, k & 0xffffffff], inv.ravel(), c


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


def plano(V, F, p, *extra):
    """Fica so com o lado p > 0 (p: um numero por ponto, zero na linha do corte). extra: colunas por ponto que acompanham."""
    p = p.copy(); p[abs(p) < 1e-4] = 1e-4; S = p[F] > 0; k = S.sum(1); m = np.where((k > 0) & (k < 3))[0]; f = F[m]; s = S[m]; um = s.sum(1) == 1; so = np.where(um[:, None], s, ~s).argmax(1); f = np.take_along_axis(f, (so[:, None]+[0, 1, 2]) % 3, 1); E = np.concatenate([f[:, [0, 1]], f[:, [0, 2]]]); u, inv = np.unique(np.sort(E, 1), axis=0, return_inverse=True); inv = inv.ravel(); t = (p[u[:, 0]]/(p[u[:, 0]]-p[u[:, 1]]))[:, None]; n0 = len(V); X = [np.r_[x, x[u[:, 0]]*(1-t)+x[u[:, 1]]*t] for x in (V, *extra)]; a, b = n0+inv[:len(m)], n0+inv[len(m):]
    F = np.r_[F[k == 3], np.c_[f[:, 0], a, b][um], np.c_[a, f[:, 1], f[:, 2]][~um], np.c_[a, f[:, 2], b][~um]]; us, i = np.unique(F, return_inverse=True); return (X[0][us], i.reshape(-1, 3), *[x[us] for x in X[1:]])


def espelha(V, F, *extra):
    """Junta a metade l < 0 com o reflexo dela."""
    V = V.copy(); V[abs(V[:, 1]) < .02, 1] = 0; n = len(V); P = np.r_[V, V*[1, -1, 1]]; G = np.r_[F, F[:, ::-1]+n]; P, G, a, _ = solda(P, G); return (P, G, *[np.r_[x, x][a] for x in extra])


def vota_cor(V, X, Q, k=6):
    """Cor media da textura em volta de cada ponto."""
    from scipy.spatial import cKDTree
    return Q[cKDTree(X).query(V, k=k, workers=-1)[1]].mean(1)


def refina(V, F, quais, lado, *extra, voltas=5):
    """Parte as arestas maiores que lado mm nos triangulos marcados por quais(centros), sem abrir fresta com os vizinhos."""
    for _ in range(voltas):
        m = quais(V[F].mean(1)); E = np.sort(np.r_[F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]], 1); u, inv, _ = arestas(E); inv = inv.reshape(3, -1).T; L = np.linalg.norm(V[u[:, 0]]-V[u[:, 1]], axis=1); c = np.zeros(len(u), bool); c[inv[m].ravel()] = True; c &= L > lado
        if not c.any(): break
        n = -np.ones(len(u), int); n[c] = len(V)+np.arange(c.sum()); V = np.r_[V, (V[u[c, 0]]+V[u[c, 1]])/2]; extra = [np.r_[x, (x[u[c, 0]]+x[u[c, 1]])/2] for x in extra]; M = n[inv]; k = (M >= 0).sum(1); o = [F[k == 0]]
        i = k == 3; a, b, d = F[i].T; p, q, r = M[i].T; o += [np.c_[a, p, r], np.c_[p, b, q], np.c_[r, q, d], np.c_[p, q, r]]
        i = np.where(k == 1)[0]; j = (M[i] >= 0).argmax(1); f = np.take_along_axis(F[i], (j[:, None]+[0, 1, 2]) % 3, 1); p = M[i, j]; o += [np.c_[f[:, 0], p, f[:, 2]], np.c_[p, f[:, 1], f[:, 2]]]
        i = np.where(k == 2)[0]; j = ((M[i] < 0).argmax(1)+1) % 3; f = np.take_along_axis(F[i], (j[:, None]+[0, 1, 2]) % 3, 1); p, q = M[i, j], M[i, (j+1) % 3]; o += [np.c_[p, f[:, 1], q], np.c_[f[:, 0], p, q], np.c_[f[:, 0], q, f[:, 2]]]; F = np.concatenate(o)
    return (V, F, *extra)


def arco(V, F, centro, r0, r1, l0, l1, sigma=7.):
    """Alisa a borda cortada em volta da roda: o raio vira uma media ao longo do angulo."""
    E = np.sort(np.r_[F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]], 1); u, _, c = arestas(E); b = np.unique(u[c == 1]); x, z = V[b, 0]-centro[0], V[b, 2]-centro[1]; r = np.hypot(x, z); a = np.degrees(np.arctan2(z, x)); k = (r > r0) & (r < r1) & (abs(V[b, 1]) > l0) & (abs(V[b, 1]) < l1); V = V.copy()
    for s in (1, -1):
        i = np.where(k & (V[b, 1]*s > 0))[0]
        if len(i) < 10: continue
        w = np.exp(-.5*((a[i][:, None]-a[i][None]+180) % 360-180)**2/sigma**2)
        for _ in range(3): m = (w*r[i]).sum(1)/w.sum(1); d = abs(r[i]-m); q = np.exp(-(d/12)**2); w = w*q[None]
        m = (w*r[i]).sum(1)/w.sum(1); y = (w*V[b[i], 1]).sum(1)/w.sum(1); V[b[i], 0] = centro[0]+x[i]*m/r[i]; V[b[i], 2] = centro[1]+z[i]*m/r[i]; V[b[i], 1] = y
    return V


def dentro(P, x, y):
    P = np.asarray(P, float); k = np.zeros(len(x), bool); m = np.where((x >= P[:, 0].min()) & (x <= P[:, 0].max()) & (y >= P[:, 1].min()) & (y <= P[:, 1].max()))[0]; a, b, c = x[m], y[m], np.zeros(len(m), bool)
    for (x0, y0), (x1, y1) in zip(P, np.roll(P, -1, 0)):
        if y0 != y1: c ^= ((y0 > b) != (y1 > b)) & (a < (x1-x0)*(b-y0)/(y1-y0)+x0)
    k[m] = c; return k


def pinta(V, F, N, cl, vista, regras, fundo=30., prof=6000., veta=None):
    """Refaz a cor pelo que se ve de uma vista, com contorno desenhado em vez do borrado da textura. vista = (canto, direita, cima) em mm; regras = [(cor, [(x, y), ...], cores que pode trocar ou None)], na ordem. So mexe no que esta a vista e fora de veta (o interior)."""
    import trimesh
    o, e, u = [np.asarray(x, float) for x in vista]; e, u = e/np.linalg.norm(e), u/np.linalg.norm(u); n = np.cross(e, u); x, y = (V-o)@e, (V-o)@u; q = [dentro(r[1], x, y) for r in regras]; k = np.where(np.any(q, 0) & (N@n > -.15) & (True if veta is None else ~veta))[0]
    R = trimesh.ray.ray_pyembree.RayMeshIntersector(trimesh.Trimesh(V, F, process=False)); O = V[k]+n*prof; lo, ir, _ = R.intersects_location(O, np.broadcast_to(-n, O.shape), multiple_hits=False); d = np.full(len(k), 1e9); d[ir] = (O[ir]-lo)@n; ve = np.zeros(len(V), bool); ve[k[abs(d-prof) < fundo]] = True
    for r, p in zip(regras, q): m = p & ve & (np.isin(cl, r[2]) if len(r) > 2 and r[2] is not None else True); cl[m] = r[0]
    return ve


def tubo(V, N, k, a, b, tol=30., casas=40):
    """Tira os calombos de um cano: fica com o eixo reto e com o raio medio ao longo dele. k: pontos do cano; a, b: pontas do eixo (mm). Devolve eixo e perfil (t, raio)."""
    from scipy.ndimage import gaussian_filter1d
    i = np.where(k)[0]; a, b = np.asarray(a, float), np.asarray(b, float)
    for _ in range(4):
        L = np.linalg.norm(b-a); x = (b-a)/L; t = (V[i]-a)@x; w = V[i]-a-t[:, None]*x; r = np.linalg.norm(w, axis=1); fora = (N[i]*w).sum(1) > .5*r; c = np.clip((t/L*casas).astype(int), 0, casas-1)
        lado = []
        for j in range(casas):
            m = fora & (c == j)
            if m.sum() > 30: p = w[m]; A = np.c_[2*p@(e1 := np.cross(x, [0, 0, 1.])), 2*p@(e2 := np.cross(x, e1)), np.ones(m.sum())]; s = np.linalg.lstsq(A, (p**2).sum(1), rcond=None)[0]; lado.append((( j+.5)/casas, *np.clip(s[:2], -15, 15)))
        z = np.array(lado); f1, f2 = np.polyfit(z[:, 0], z[:, 1], 1), np.polyfit(z[:, 0], z[:, 2], 1); a, b = a+e1*np.polyval(f1, 0)+e2*np.polyval(f2, 0), b+e1*np.polyval(f1, 1)+e2*np.polyval(f2, 1)
    q = np.array([np.median(r[fora & (c == j)]) if (fora & (c == j)).sum() > 10 else np.nan for j in range(casas)]); g = np.arange(casas); q = np.interp(g, g[~np.isnan(q)], q[~np.isnan(q)]); q = gaussian_filter1d(q, 1.2, mode="nearest"); alvo = np.interp(t/L*casas-.5, g, q)
    m = fora & (abs(r-alvo) < tol); V[i[m]] += w[m]*((alvo[m]-r[m])/r[m]*np.clip((tol-abs(r[m]-alvo[m]))/8, 0, 1))[:, None]; print("tubo", len(i), "calombo mm", np.percentile(abs(r[m]-alvo[m]), [50, 95]).round(1)); return a, b, np.c_[(g+.5)/casas, q]
