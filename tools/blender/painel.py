"""Paineis de carroceria: superficie por grade densa, recortes no espaco (x, y) da superficie, chapa com espessura e borda redonda,
normais analiticas e pintura por posicao 3D num atlas unico. Coordenadas (f, l, z) em mm, como em surf.py."""
import math, os
import bpy, numpy as np
from mathutils import Vector, geometry
from surf import *

MAT = {}                                                            # nome -> material, posto por quem usa
Y0 = [0.]                                                           # y (m) do eixo dianteiro no referencial do jogo
PINT = []                                                           # paineis pintados: (objeto, superficie, lado, uv bruto por canto, faces pintadas)
ESP = np.array([1., -1., 1.])


class Sup:
    """Superficie por grade G (n x m x 3). (x, y): comprimento medio acumulado das linhas e das colunas, em mm. dentro: ponto do lado de dentro."""
    def __init__(s, G, dentro=None):
        s.G = np.asarray(G, float); s.n, s.m = s.G.shape[:2]; s.x = np.r_[0, np.cumsum(np.maximum(np.linalg.norm(np.diff(s.G, axis=0), axis=-1).mean(1), 1e-3))]; s.y = np.r_[0, np.cumsum(np.maximum(np.linalg.norm(np.diff(s.G, axis=1), axis=-1).mean(0), 1e-3))]
        s.N = unit(np.cross(np.gradient(s.G, s.x, axis=0, edge_order=2), np.gradient(s.G, s.y, axis=1, edge_order=2))); s.flip = 1
        if dentro is not None and ((s.G-np.asarray(dentro, float))*s.N).sum(-1).mean() < 0: s.N = -s.N; s.flip = -1

    def at(s, Q):
        Q = np.asarray(Q, float); a = np.interp(Q[..., 0], s.x, np.arange(s.n)); b = np.interp(Q[..., 1], s.y, np.arange(s.m)); i, j = np.minimum(a.astype(int), s.n-2), np.minimum(b.astype(int), s.m-2); u, v = (a-i)[..., None], (b-j)[..., None]
        f = lambda A: (1-u)*((1-v)*A[i, j]+v*A[i, j+1])+u*((1-v)*A[i+1, j]+v*A[i+1, j+1]); return f(s.G), unit(f(s.N))

    def inv(s, P, w=(1, 1, 1), ok=None):
        """(x, y) do ponto da superficie mais proximo de cada P. w = peso dos eixos (0 projeta); ok = mascara n x m de onde procurar."""
        W = np.asarray(w, float); A = s.G*W; out = []; pen = 0 if ok is None else np.where(ok, 0, 1e12)
        for p in np.atleast_2d(np.asarray(P, float))*W:
            i, j = divmod(int((((A-p)**2).sum(-1)+pen).argmin()), s.m); a, b = float(i), float(j)
            for _ in range(10):
                i, j = min(int(a), s.n-2), min(int(b), s.m-2); u, v = a-i, b-j; g = A[i:i+2, j:j+2]; q = (1-u)*((1-v)*g[0, 0]+v*g[0, 1])+u*((1-v)*g[1, 0]+v*g[1, 1]); du = (1-v)*(g[1, 0]-g[0, 0])+v*(g[1, 1]-g[0, 1]); dv = (1-u)*(g[0, 1]-g[0, 0])+u*(g[1, 1]-g[1, 0])
                M = np.array([[du@du, du@dv], [du@dv, dv@dv]])+np.eye(2)*1e-9; d = np.linalg.solve(M, [du@(p-q), dv@(p-q)]); a, b = min(max(a+np.clip(d[0], -2, 2), 0), s.n-1), min(max(b+np.clip(d[1], -2, 2), 0), s.m-1)
            out.append((np.interp(a, np.arange(s.n), s.x), np.interp(b, np.arange(s.m), s.y)))
        return np.array(out)

    def off(s, d): t = Sup(s.G+d*s.N); t.N = s.N; t.flip = s.flip; t.x, t.y = s.x, s.y; return t


# ------------------------------------------------------------------ poligonos em (x, y)
def rnd(Q, r, n=7):
    """Poligono fechado com cantos arredondados (r = numero ou um por vertice)."""
    Q = np.asarray(Q, float); k = len(Q); r = [r]*k if np.isscalar(r) else r; out = []
    for i in range(k):
        a, p, b = Q[i-1], Q[i], Q[(i+1) % k]; la, lb = np.linalg.norm(a-p), np.linalg.norm(b-p); d = min(r[i], la*.48, lb*.48)
        if d < .05: out.append(p); continue
        p0, p2 = p+(a-p)*d/la, p+(b-p)*d/lb; out += [(1-t)**2*p0+2*t*(1-t)*p+t*t*p2 for t in np.linspace(0, 1, n)]
    return np.array(out)


def dens(Q, h, fecha=True):
    Q = np.asarray(Q, float); R = np.concatenate([Q, Q[:1]]) if fecha else Q; out = []
    for a, b in zip(R, R[1:]): k = max(1, int(math.ceil(np.linalg.norm(b-a)/h))); out += [a+(b-a)*t/k for t in range(k)]
    return np.array(out if fecha else out+[R[-1]])


def suave(P, h=6., fecha=True):
    """Curva spline (fechada ou nao) pelos pontos, amostrada a cada ~h."""
    P = np.asarray(P, float); Q = np.concatenate([P[-3:], P, P[:3]]) if fecha else P; t = chord(Q[:, None], .5); a, b = (3, 3+len(P)) if fecha else (0, len(P)-1); C = spl(t, Q, np.linspace(t[a], t[b], 40*len(P)+1)); L = np.linalg.norm(np.diff(C, axis=0), axis=1).sum(); k = max(8, int(L/h)); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]
    q = np.linspace(0, s[-1], k+1); D = np.stack([np.interp(q, s, C[:, i]) for i in range(C.shape[1])], 1); return D[:-1] if fecha else D


def inside(Q, X):
    Q, X = np.asarray(Q, float), np.asarray(X, float); a, b = Q, np.roll(Q, -1, 0); r = np.zeros(len(X), bool)
    for i in range(0, len(X), 20000):
        x, y = X[i:i+20000, 0, None], X[i:i+20000, 1, None]; c = (a[:, 1] > y) != (b[:, 1] > y)
        with np.errstate(divide="ignore", invalid="ignore"): r[i:i+20000] = (c & (x < (b[:, 0]-a[:, 0])*(y-a[:, 1])/(b[:, 1]-a[:, 1])+a[:, 0])).sum(1) % 2 == 1
    return r


def _perto(X, B):
    d = np.empty(len(X))
    for i in range(0, len(X), 8000): d[i:i+8000] = np.sqrt(((X[i:i+8000, None]-B[None])**2).sum(-1).min(1))
    return d


def recorta(S, outer=None, holes=(), hb=5.):
    """Malha de S em (x, y): quads da grade se nao ha recorte; senao Delaunay com as bordas presas. Faces no sentido x -> y."""
    n, m = S.n, S.m; xi, yi = np.meshgrid(S.x, S.y, indexing="ij"); X = np.c_[xi.ravel(), yi.ravel()]; i, j = np.meshgrid(np.arange(n-1), np.arange(m-1), indexing="ij"); a = (i*m+j).ravel()
    if outer is None and not len(holes): return X, np.stack([a, a+m, a+m+1, a+1], 1)
    id_ = np.arange(n*m).reshape(n, m); bd = np.r_[id_[:-1, 0], id_[-1, :-1], id_[:0:-1, -1], id_[0, :0:-1]]; laco = [X[bd] if outer is None else dens(outer, hb)]+[dens(q, hb) for q in holes]
    ok = inside(laco[0], X)
    if outer is None: ok[:] = True; ok[bd] = False
    for q in laco[1:]: ok &= ~inside(q, X)
    C = X[ok]; cut = np.concatenate(laco if outer is not None else laco[1:]); C = C[_perto(C, cut) > .5*hb]; B = np.concatenate(laco); V = np.concatenate([B, C]); E, o = [], 0
    for q in laco: k = len(q); E += [(o+i, o+(i+1) % k) for i in range(k)]; o += k
    r = geometry.delaunay_2d_cdt([Vector(v) for v in V.tolist()], E, [], 0, 1e-4, False); V = np.array([tuple(v) for v in r[0]]); F = np.array([f for f in r[2] if len(f) == 3]); c = V[F].mean(1); ok = inside(laco[0], c)
    for q in laco[1:]: ok &= ~inside(q, c)
    F = F[ok]; p = V[F]; ar = (p[:, 1, 0]-p[:, 0, 0])*(p[:, 2, 1]-p[:, 0, 1])-(p[:, 1, 1]-p[:, 0, 1])*(p[:, 2, 0]-p[:, 0, 0]); F = F[abs(ar) > 1e-5]; ar = ar[abs(ar) > 1e-5]; F[ar < 0] = F[ar < 0][:, ::-1]; u, k = np.unique(F, return_inverse=True); return V[u], k.reshape(F.shape)


# ------------------------------------------------------------------ malhas
def malha(name, V, FF, mats, MI, N=None, UV=None):
    """V em mm (f, l, z); FF: lista de matrizes de faces; MI: material de cada matriz."""
    V = np.asarray(V, float)
    if N is not None:                                                # toda face gira no sentido da propria normal
        N = np.asarray(N, float); FF = [np.asarray(f) for f in FF]
        for i, f in enumerate(FF):
            if len(f): g = np.cross(V[f[:, 2]]-V[f[:, 0]], V[f[:, -1]]-V[f[:, 1]]) if f.shape[1] == 4 else np.cross(V[f[:, 1]]-V[f[:, 0]], V[f[:, 2]]-V[f[:, 0]]); FF[i] = np.where(((g*N[f].sum(1)).sum(1) < 0)[:, None], f[:, ::-1], f)
    W = np.stack([-V[:, 1], V[:, 0]+Y0[0]*1000, V[:, 2]], 1)/1000; FF, MI = zip(*[(f, m) for f, m in zip(FF, MI) if len(f)]); me = bpy.data.meshes.new(name); lv = np.concatenate([np.asarray(f).ravel() for f in FF]).astype("i4"); k = np.concatenate([np.full(len(f), np.shape(f)[1]) for f in FF])
    me.vertices.add(len(V)); me.vertices.foreach_set("co", W.astype("f4").ravel()); me.loops.add(len(lv)); me.loops.foreach_set("vertex_index", lv); me.polygons.add(len(k)); me.polygons.foreach_set("loop_start", np.r_[0, np.cumsum(k)[:-1]].astype("i4"))
    for m in ([mats] if isinstance(mats, str) else mats): me.materials.append(MAT[m])
    me.update(calc_edges=True); me.polygons.foreach_set("material_index", np.concatenate([np.full(len(f), i) for f, i in zip(FF, MI)]).astype("i4")); me.shade_smooth()
    if UV is not None: me.uv_layers.new(name="UVMap").data.foreach_set("uv", np.asarray(UV, "f4")[lv].ravel())
    if N is not None: N = np.asarray(N, float); me.attributes.new("custom_normal", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", unit(np.stack([-N[:, 1], N[:, 0], N[:, 2]], 1)).astype("f4").ravel()); me.update()   # vetor direto: o formato compacto (normals_split_custom_set) perde a conta em chapa fina
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); return o


def _borda(F):
    k = F.shape[1]; E = np.concatenate([F[:, [i, (i+1) % k]] for i in range(k)]); n = E.max()+1; a = E[:, 0]*n+E[:, 1]; b = E[:, 1]*n+E[:, 0]; return E[~np.isin(a, b)]


def painel(name, S, outer=None, holes=(), th=3., mats=("paint", "carbon"), side=1, hb=5., off=0., miolo=True):
    """Chapa recortada: pele de fora (mats[0]), de dentro (mats[1]) e borda redonda. th = 0: so a pele. side = -1: lado espelhado (l < 0)."""
    Q, F = recorta(S, outer, holes, hb); P, N = S.at(Q); P = P+off*N; F = F if S.flip > 0 else F[:, ::-1]; o = len(P); V, NN, FF, MI, UV, pt = [P], [N], [F], [0], [Q], [np.ones(o, bool)]
    if th:
        V.append(P-th*N); NN.append(-N); UV.append(Q); pt.append(np.zeros(o, bool)); E = _borda(F); b, e = np.unique(E, return_inverse=True); e = e.reshape(E.shape); t = unit(P[E[:, 1]]-P[E[:, 0]]); d = np.zeros((len(b), 3))
        if miolo: FF.append(F[:, ::-1]+o); MI.append(1)
        for c in (0, 1): np.add.at(d, e[:, c], np.cross(t, N[E[:, c]]))
        d = unit(d); Pb, Nb = P[b], N[b]; r = min(th/2, 1.5); base = 2*o; q = .7071; g = Q[E[:, 1]]-Q[E[:, 0]]; g = np.stack([g[:, 1], -g[:, 0]], 1)*(1 if S.flip > 0 else -1); dq = np.zeros((len(b), 2))
        for c in (0, 1): np.add.at(dq, e[:, c], g/np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-9))
        dq /= np.maximum(np.linalg.norm(dq, axis=1, keepdims=True), 1e-9); abre = (0,)*6 if mats[-1] == "paint" else (0, 0, 0, th-r, th-r*(1-q), th) if mats[0] == "paint" else (0, .4*r, r, th-r, th-r*(1-q), th)   # a textura desdobra pela lateral
        rows = [(Pb, Nb), (Pb-r*(1-q)*Nb+r*q*d, q*(Nb+d)), (Pb-r*Nb+r*d, d), (Pb-(th-r)*Nb+r*d, d), (Pb-(th-r*(1-q))*Nb+r*q*d, q*(d-Nb)), (Pb-th*Nb, -Nb)]
        for i, (p, n_) in enumerate(rows): V.append(p); NN.append(n_); UV.append(Q[b]+dq*abre[i]); pt.append(np.full(len(b), i < 3))
        k = len(b); st = lambda i: np.stack([e[:, 1]+base+i*k, e[:, 0]+base+i*k, e[:, 0]+base+(i+1)*k, e[:, 1]+base+(i+1)*k], 1); FF += [np.concatenate([st(0), st(1)]), np.concatenate([st(2), st(3), st(4)])]; MI += [0, 1]
    V, NN, UV, pt = (np.concatenate(a) for a in (V, NN, UV, pt))
    if side < 0: V, NN = V*ESP, NN*ESP; FF = [f[:, ::-1] for f in FF]
    a = malha(name, V, FF, list(mats) if th else [mats[0]], MI, NN, UV/32.); a["side"] = side
    if mats[0] == "paint": PINT.append((a, S, side, UV, pt | (mats[-1] == "paint"), off))
    return a


def nosup(S, Q, r=0., h=12., w=(1, 1, 1), ok=None):
    """Contorno 3D (cantos arredondados em raio r) levado para o (x, y) de S, ponto a ponto a cada h mm."""
    Q = np.asarray(Q, float); return S.inv(dens(rnd(Q, r) if np.any(r) else Q, h), w, ok)


def cava(name, S, q, prof, mat="dark", side=1, hb=8.):
    """Poco fechado atras de um furo q de S: paredes retas para baixo (prof em mm) e fundo."""
    P, N = S.at(dens(q, hb)); a = sum(P[i-1, 0]*P[i, 1]-P[i, 0]*P[i-1, 1] for i in range(len(P))); P = P if a > 0 else P[::-1]; k = len(P); c = P.mean(0); D = np.array([0, 0, -float(prof)]); T = unit(np.roll(P, -1, 0)-np.roll(P, 1, 0)); n = unit(np.cross([0, 0, 1.], T)); up = np.repeat([[0, 0, 1.]], k+1, 0); j = np.arange(k); V = np.concatenate([P, P+D, P+D, (c+D)[None]]); F = [np.stack([j, j+k, (j+1) % k+k, (j+1) % k], 1), np.stack([np.full(k, 3*k), 2*k+j, 2*k+(j+1) % k], 1)]; NN = np.concatenate([n, n, up])
    for i in (0, 1): f = F[i][0]; F[i] = F[i] if np.cross(V[f[1]]-V[f[0]], V[f[2]]-V[f[0]])@NN[f[0]] > 0 else F[i][:, ::-1]
    if side < 0: V, NN = V*ESP, NN*ESP; F = [f[:, ::-1] for f in F]
    return malha(name, V, F, mat, [0, 0], NN, V[:, :2]/32.)


def tubo(name, P, r, mat="carbon", k=16, achat=1., pontas=True, eixo=None):
    """Tubo de raio r (numero ou por ponto) pela linha P em mm; achat < 1 vira perfil de asa achatado na vertical (ou no eixo dado)."""
    P = np.asarray(P, float); n = len(P); T = unit(np.gradient(P, axis=0)); up = np.array([0, 0, 1.]) if eixo is None else np.asarray(eixo, float); a = np.cross(T, up); bad = np.linalg.norm(a, axis=1) < .15; a[bad] = np.cross(T[bad], [1., 0, 0]); a = unit(a); b = np.cross(a, T); r = np.broadcast_to(np.asarray(r, float), (n,))[:, None, None]; w = np.linspace(0, 2*np.pi, k, endpoint=False); c, s = np.cos(w)[None, :, None], np.sin(w)[None, :, None]
    G = P[:, None]+r*(c*a[:, None]+s*achat*b[:, None]); N = unit(c*achat*a[:, None]+s*b[:, None])*np.ones((n, 1, 1)); F = grid_faces(n, k, True)
    V, NN, FF = [G.reshape(-1, 3)], [N.reshape(-1, 3)], [F]; o = n*k
    if pontas:
        for i, sg in ((0, -1), (n-1, 1)): V.append(np.concatenate([P[i:i+1], G[i]])); NN.append(np.repeat(T[i:i+1]*sg, k+1, 0)); j = np.arange(k); q = np.stack([np.zeros(k, int), 1+j, 1+(j+1) % k], 1)+o; FF.append(q if sg > 0 else q[:, ::-1]); o += k+1
    V, NN = np.concatenate(V), np.concatenate(NN); f = FF[0][0]; g = np.cross(V[f[1]]-V[f[0]], V[f[2]]-V[f[0]])@NN[f[0]] < 0; FF[0] = FF[0][:, ::-1] if g else FF[0]
    for i in range(1, len(FF)): f = FF[i][0]; FF[i] = FF[i][:, ::-1] if np.cross(V[f[1]]-V[f[0]], V[f[2]]-V[f[0]])@NN[f[0]] < 0 else FF[i]
    return malha(name, V, FF, mat, [0]*len(FF), NN, V[:, :2]/32.)


def torno(name, prof, c, eixo, mat, k=48, quina=35.):
    """Solido de revolucao: prof = [(raio, altura ao longo do eixo)], centro c. Quinas acima de 'quina' graus ficam vivas."""
    pr = np.asarray(prof, float); ez = unit(np.asarray(eixo, float)); ex = unit(np.cross(ez, [0, 0, 1.] if abs(ez[2]) < .9 else [1., 0, 0])); ey = np.cross(ez, ex); w = np.linspace(0, 2*np.pi, k, endpoint=False); d = np.diff(pr, axis=0); d = d/np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9); nn = np.c_[d[:, 1], -d[:, 0]]; me_ = (pr[1:]+pr[:-1])/2; nn = -nn if (np.linalg.norm(np.diff(pr, axis=0), axis=1)*(nn[:, 0]*me_[:, 0]+nn[:, 1]*(me_[:, 1]-pr[:, 1].mean()))).sum() < 0 else nn; V, N, F, o = [], [], [], 0
    rad = np.cos(w)[:, None]*ex+np.sin(w)[:, None]*ey; q = math.cos(math.radians(quina)); g = [[0]]
    for i in range(1, len(d)): g[-1].append(i) if d[i]@d[i-1] > q else g.append([i])
    for seg in g:
        ii = seg+[seg[-1]+1]; m = np.stack([nn[max(i-1, seg[0])]+nn[min(i, seg[-1])] for i in ii]); m = unit(m)
        V.append((np.asarray(c)+pr[ii, 0][:, None, None]*rad+pr[ii, 1][:, None, None]*ez).reshape(-1, 3)); N.append((m[:, 0][:, None, None]*rad+m[:, 1][:, None, None]*ez).reshape(-1, 3)); F.append(grid_faces(len(ii), k, True)+o); o += len(ii)*k
    V, N = np.concatenate(V), np.concatenate(N)
    for i, f in enumerate(F): c0 = V[f]; s = np.einsum("ij,ij->i", np.cross(c0[:, 1]-c0[:, 0], c0[:, 2]-c0[:, 0])+np.cross(c0[:, 2]-c0[:, 0], c0[:, 3]-c0[:, 0]), N[f].mean(1)).sum(); F[i] = f if s > 0 else f[:, ::-1]
    return malha(name, V, F, mat, [0]*len(F), N, V[:, :2]/32.)


def junta_obj(name, obs):
    """Une objetos num so (menos nos no jogo)."""
    obs = [o for o in obs if o]; bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in obs]; bpy.context.view_layer.objects.active = obs[0]; bpy.ops.object.join(); obs[0].name = name; return obs[0]


def parafusos(name, PN, r=5.5, h=2., mat="metal"):
    """Cabecas abauladas: PN = [(ponto, normal)]."""
    return junta_obj(name, [torno(name, [(0, h), (r*.55, h*.92), (r*.9, h*.45), (r, 0), (r, -2)], p, n, mat, 14) for p, n in PN])


def fita(name, S, Q, larg=2., alt=0., mat="gap", side=1, h=6., esp=1.4):
    """Linha Q em (x, y) sobre S: alt = 0 -> fita rente (emenda); alt > 0 -> aba fina em pe (gurney) com essa altura."""
    Q = dens(Q, h, False); P, N = S.at(Q); T = unit(np.gradient(P, axis=0)); B = np.cross(T, N); n = len(P); L = (B*larg/2, -B*larg/2) if not alt else (B*esp/2, -B*esp/2)
    if not alt: V = np.concatenate([P+L[0]+.35*N, P+L[1]+.35*N]); NN = np.concatenate([N, N]); i = np.arange(n-1); FF = [np.stack([i, i+1, i+1+n, i+n], 1)]
    else:
        pts = [P+L[0]-2*N, P+L[0]+alt*N, P+L[0]+alt*N, P+L[1]+alt*N, P+L[1]+alt*N, P+L[1]-2*N]; nn = [B, B, N, N, -B, -B]; V = np.concatenate(pts); NN = np.concatenate(nn); i = np.arange(n-1); FF = [np.stack([i+a*n, i+1+a*n, i+1+(a+1)*n, i+(a+1)*n], 1) for a in (0, 2, 4)]
    for a, f in enumerate(FF): c = V[f[len(f)//2]]; FF[a] = f if np.cross(c[1]-c[0], c[2]-c[0])@NN[f[len(f)//2][0]] > 0 else f[:, ::-1]
    if side < 0: V, NN = V*ESP, NN*ESP; FF = [f[:, ::-1] for f in FF]
    return malha(name, V, FF, mat, [0]*len(FF), NN, V[:, :2]/32.)


# ------------------------------------------------------------------ pintura
_GL = {}


def texto_malha(txt, fonte="C:/Windows/Fonts/ariblk.ttf", divide=0):
    """Texto em triangulos no plano: (V n x 2, T m x 3). divide: quantas vezes cada triangulo e partido em quatro, para assentar em superficie curva."""
    cu = bpy.data.curves.new("t", "FONT"); cu.body = txt; cu.resolution_u = 5; cu.font = bpy.data.fonts.load(fonte, check_existing=True) if os.path.exists(fonte) else cu.font; o = bpy.data.objects.new("t", cu); bpy.context.collection.objects.link(o); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); me.calc_loop_triangles(); V = np.array([v.co[:2] for v in me.vertices]); T = np.array([t.vertices[:] for t in me.loop_triangles])
    for _ in range(divide): E = np.sort(np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), 1); u, j = np.unique(E, axis=0, return_inverse=True); j = j.ravel()+len(V); m = len(T); V = np.concatenate([V, (V[u[:, 0]]+V[u[:, 1]])/2]); a, b, c = j[:m], j[m:2*m], j[2*m:]; T = np.concatenate([np.stack([T[:, 0], a, c], 1), np.stack([a, T[:, 1], b], 1), np.stack([c, b, T[:, 2]], 1), np.stack([a, b, c], 1)])
    return V, T


def glifo(s, fonte="C:/Windows/Fonts/ariblk.ttf", alt=220, inclina=.18):
    """Mascara 0..1 de um texto (linhas de baixo para cima), recortada nos limites do desenho."""
    if (s, fonte, alt) in _GL: return _GL[s, fonte, alt]
    c = bpy.data.curves.new("t", "FONT"); c.body = s; c.shear = inclina; c.resolution_u = 8; c.font = bpy.data.fonts.load(fonte, check_existing=True) if os.path.exists(fonte) else c.font; o = bpy.data.objects.new("t", c); bpy.context.collection.objects.link(o); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); me.calc_loop_triangles()
    V = np.array([v.co[:2] for v in me.vertices]); T = np.array([t.vertices[:] for t in me.loop_triangles]); a, b = V.min(0), V.max(0); k = alt*3/(b[1]-a[1]); V = (V-a)*k; W, H = int((b[0]-a[0])*k)+3, alt*3+3; M = np.zeros((H, W), "f4")
    for t in T:
        p = V[t]; x0, y0 = np.floor(p.min(0)).astype(int); x1, y1 = np.ceil(p.max(0)).astype(int)+1; X, Y = np.meshgrid(np.arange(x0, x1)+.5, np.arange(y0, y1)+.5); e = [(q[0]-p_[0])*(Y-p_[1])-(q[1]-p_[1])*(X-p_[0]) for p_, q in zip(p, np.roll(p, -1, 0))]; M[y0:y1, x0:x1] = np.maximum(M[y0:y1, x0:x1], (((e[0] >= 0) & (e[1] >= 0) & (e[2] >= 0)) | ((e[0] <= 0) & (e[1] <= 0) & (e[2] <= 0)))[:M.shape[0]-y0, :M.shape[1]-x0])
    h, w = M.shape[0]//3, M.shape[1]//3; M = M[:h*3, :w*3].reshape(h, 3, w, 3).mean((1, 3)); _GL[s, fonte, alt] = M; return M


def carimbo(C, u, v, mask, larg, cor, gira=0., contorno=0., cor2=None):
    """Aplica a mascara em C (... x 3): u, v = coordenadas (mm) no plano do desenho, com 0 no centro; larg = largura em mm."""
    if gira: g = math.radians(gira); u, v = u*math.cos(g)+v*math.sin(g), -u*math.sin(g)+v*math.cos(g)
    h, w = mask.shape; k = w/larg; x, y = u*k+w/2, v*k+h/2; ok = (x > -20) & (x < w+20) & (y > -20) & (y < h+20)
    if not ok.any(): return C
    def am(M, x, y): x = np.clip(x, 0, w-1.001); y = np.clip(y, 0, h-1.001); i, j = y.astype(int), x.astype(int); a, b = y-i, x-j; return (1-a)*((1-b)*M[i, j]+b*M[i, j+1])+a*((1-b)*M[i+1, j]+b*M[i+1, j+1])
    p = np.pad(mask, 1)[1:-1, 1:-1].copy(); p[0] = p[-1] = 0; p[:, 0] = p[:, -1] = 0; X, Y = x[ok], y[ok]; R = C[ok]
    if contorno:
        d = np.zeros(len(X))
        for t in np.linspace(0, 2*np.pi, 16, endpoint=False): d = np.maximum(d, am(p, X+contorno*k*math.cos(t), Y+contorno*k*math.sin(t))*((X+contorno*k*math.cos(t) > 0) & (X+contorno*k*math.cos(t) < w) & (Y+contorno*k*math.sin(t) > 0) & (Y+contorno*k*math.sin(t) < h)))
        R = R*(1-d[:, None])+np.asarray(cor2)*d[:, None]
    a = (am(p, X, Y)*((X > 0) & (X < w) & (Y > 0) & (Y < h)))[:, None]; C[ok] = R*(1-a)+np.asarray(cor)*a; return C


def atlas(cor, lado=4096, folga=4, nome="livery"):
    """Empacota os paineis pintados numa imagem lado x lado, grava os UV e pinta: cor(P, N, objeto) -> RGB linear (... x 3)."""
    R = []
    for a, S, side, UV, pt, off in PINT: q = UV[pt]; lo, hi = q.min(0)-2, q.max(0)+2; R.append((lo, hi-lo))
    def arruma(k):
        pos = [None]*len(R); it = sorted(range(len(R)), key=lambda i: -min(R[i][1])); x = y = hs = 0
        for i in it:
            w, h = R[i][1]*k+2*folga; g = h > w; w, h = (h, w) if g else (w, h); w, h = int(w)+1, int(h)+1
            if w > lado: return None
            if x+w > lado: x, y, hs = 0, y+hs, 0
            pos[i] = (x, y, w, h, g); x += w; hs = max(hs, h)
            if y+hs > lado: return None
        return pos
    a, b = .05, 6.
    for _ in range(22): c = (a+b)/2; a, b = (c, b) if arruma(c) else (a, c)
    k, pos = a, arruma(a); img = np.zeros((lado, lado, 4), "f4"); img[..., 3] = 1
    for (o, S, side, UV, pt, off), (lo, wh), (x, y, w, h, g) in zip(PINT, R, pos):
        q = (UV-lo)*k+folga; uv = np.stack([q[:, 1], q[:, 0]], 1) if g else q; uv = (uv+(x, y))/lado; me = o.data; lv = np.empty(len(me.loops), "i4"); me.loops.foreach_get("vertex_index", lv); cur = np.empty(len(lv)*2, "f4"); L = me.uv_layers[0].data; L.foreach_get("uv", cur); cur = cur.reshape(-1, 2); s = lv < len(pt); s[s] = pt[lv[s]]; mi = np.empty(len(me.polygons), "i4"); me.polygons.foreach_get("material_index", mi); lt = np.empty(len(mi), "i4"); me.polygons.foreach_get("loop_total", lt); s &= np.isin(np.repeat(mi, lt), [i for i, m in enumerate(me.materials) if m == MAT["paint"]]); cur[s] = uv[lv[s]]; L.foreach_set("uv", cur.ravel())
        for r0 in range(0, h, 256):
            r1 = min(h, r0+256); X, Y = np.meshgrid(np.arange(w)+.5-folga, np.arange(r0, r1)+.5-folga); q = np.stack([Y, X] if g else [X, Y], -1)/k+lo; P, N = S.at(q)
            if side < 0: P, N = P*ESP, N*ESP
            img[y+r0:y+r1, x:x+w, :3] = np.clip(cor(P, N, o), 0, 1)
    img[..., :3] = np.where(img[..., :3] < .0031308, img[..., :3]*12.92, 1.055*np.maximum(img[..., :3], 1e-9)**(1/2.4)-.055); im = bpy.data.images.new(nome, lado, lado); im.colorspace_settings.name = "sRGB"; im.pixels.foreach_set(img.ravel()); im.pack(); print("ATLAS", len(PINT), "paineis,", round(1/k, 2), "mm por pixel"); return im


# ------------------------------------------------------------------ secoes medidas
def alisa(S, tol, preso=(), peso=None):
    """Tira o ruido das medidas: troca as secoes S (n x m x 3) por outras de curvatura suave ao longo de n, sem sair mais que tol mm da superficie medida (desvio na normal). preso: secoes que nao mexem."""
    S = np.asarray(S, float); n = len(S); x = np.r_[0, np.cumsum(np.linalg.norm(np.diff(S, axis=0), axis=-1).mean(1))]; x = x/x[-1]*(n-1); D = np.zeros((n-3, n)); W = np.ones(n) if peso is None else np.array(peso, float); W[list(preso)] = 1e7
    for i in range(n-3):
        for k in range(4): D[i, i+k] = 6/np.prod([x[i+k]-x[i+j] for j in range(4) if j != k])
    N = unit(np.cross(np.gradient(S, axis=0), np.gradient(S, axis=1))); w = W.copy(); M = 300*D.T@D; q = lambda A: math.sqrt(((D@A.reshape(n, -1))**2).mean())
    for _ in range(80):                                              # um peso por secao, igual para todas as linhas: peso por ponto faz linhas vizinhas andarem diferente e cria estria
        P = np.linalg.solve(np.diag(w)+M, w[:, None]*S.reshape(n, -1)).reshape(S.shape); v = abs(((P-S)*N).sum(-1)).max(1); w = np.where(W >= 1e7, w, np.clip(w*(v/tol+1e-3)**.5, 1e-3, 1e5))
    P[list(preso)] = S[list(preso)]; e = abs(((P-S)*N).sum(-1)); print(f"ALISA desvio max {e.max():.1f} mm, medio {e.mean():.1f} mm, aspereza {q(S):.2f} -> {q(P):.2f}"); return P


def grossa(E, esp, n=70, nariz=22):
    """Chapa grossa de bordo redondo: pele de fora E (linhas do bordo de fuga ao de ataque), esp(d, v) = espessura a d mm do bordo de ataque, na fracao v do contorno."""
    X = E.x[-1]; x = np.r_[np.linspace(0, X-30, n), X-30*(1-np.linspace(0, 1, nariz)[1:])**2.2]; G, N = E.at(np.stack(np.meshgrid(x, E.y, indexing="ij"), -1)); d = (X-x)[:, None]; T = esp(d, (E.y/E.y[-1])[None]); r = T/2; a = np.where(d < r, r-np.sqrt(np.maximum(r*r-(r-d)**2, 0)), 0); f, g = (G-N*k[..., None] for k in (a, T-a)); L = np.concatenate([f, g[-2::-1], f[:1]]); M = np.concatenate([(f+g)/2, ((f+g)/2)[-2::-1], ((f+g)/2)[:1]])
    c = lambda j, i: [L[:, j]*.02+M[:, j]*.98, L[:, j]+(M[:, j]-L[:, j])*.04+(L[:, j]-L[:, i])/np.linalg.norm(L[:, j]-L[:, i], axis=1, keepdims=True)*.6]
    A, B = c(0, 1), c(-1, -2); return Sup(np.stack(A+list(L.transpose(1, 0, 2))+B[::-1], 1), M.mean(1)[:, None])


# ------------------------------------------------------------------ formas prontas
def corpo(R, n=60, k=72, pch=None):
    """Corpo ao longo de f: R = [(f, l, z, meia largura, meia altura, expoente)]. Grade fechada, emenda embaixo."""
    R = np.asarray(R, float); t = np.r_[0, np.cumsum(np.maximum(np.linalg.norm(np.diff(R[:, :5], axis=0), axis=1), 1e-3))]; Q = pch(t, R, np.linspace(0, t[-1], n)); w = np.linspace(-np.pi/2, 1.5*np.pi, k+1); c, s = np.cos(w), np.sin(w); e = Q[:, 5:6]
    G = np.stack([np.repeat(Q[:, :1], k+1, 1), Q[:, 1:2]+Q[:, 3:4]*np.sign(c)*np.maximum(abs(c), 1e-9)**(2/e), Q[:, 2:3]+Q[:, 4:5]*np.sign(s)*np.maximum(abs(s), 1e-9)**(2/e)], -1); return Sup(G, Q[:, None, :3])


def varre(P, a, b, lat, n=50, k=48, e=4., ponta=3.):
    """Barra por P (mm) com meia largura a (direcao lat) e meia altura b, secao superelipse de expoente e, pontas arredondadas."""
    P = np.asarray(P, float); m = len(P); t = chord(P[:, None], 1.); q = np.linspace(0, t[-1], n); C = spl(t, P, q) if m > 2 else P[:1]+(P[1:]-P[:1])*q[:, None]/t[-1]; a, b = (np.interp(q, t, np.broadcast_to(np.asarray(v, float), (m,))) for v in (a, b)); T = unit(np.gradient(C, axis=0)); L = np.broadcast_to(np.asarray(lat, float), C.shape); L = unit(L-(L*T).sum(1, keepdims=True)*T); U = np.cross(T, L); w = np.linspace(-np.pi/2, 1.5*np.pi, k+1); c, s = np.cos(w), np.sin(w); x, y = np.sign(c)*np.maximum(abs(c), 1e-9)**(2/e), np.sign(s)*np.maximum(abs(s), 1e-9)**(2/e)
    G = C[:, None]+(a[:, None]*x)[..., None]*L[:, None]+(b[:, None]*y)[..., None]*U[:, None]
    def fecha(i, sg):
        o = []
        for g in np.linspace(0, np.pi/2, 5)[1:]: r = ponta*(1-math.cos(g)); o.append(C[i]+sg*T[i]*ponta*math.sin(g)+((a[i]-min(r, a[i]*.9))*x)[:, None]*L[i]+((b[i]-min(r, b[i]*.9))*y)[:, None]*U[i])
        o.append(np.repeat((C[i]+sg*T[i]*ponta)[None], k+1, 0)+(o[-1]-(C[i]+sg*T[i]*ponta))*.01); return np.array(o)
    G = np.concatenate([fecha(0, -1)[::-1], G, fecha(n-1, 1)]); return Sup(G, G[:, :-1].mean(1, keepdims=True))


def asa(st, n=80, k=30, espelha=True, bf=2.):
    """Asa: st = [(bordo de ataque (f,l,z), bordo de fuga (f,l,z), espessura, curvatura)] do centro para a ponta. Invertida: barriga para baixo. bf = espessura do bordo de fuga."""
    A, B, t, m = (np.array(x, float) for x in zip(*st))
    if espelha: i = slice(None, 0 if A[0, 1] == 0 else None, -1); A, B = np.concatenate([A[i]*ESP, A]), np.concatenate([B[i]*ESP, B]); t, m = np.r_[t[i], t], np.r_[m[i], m]
    p = chord(((A+B)/2)[:, None], .9); q = np.linspace(0, p[-1], n); A, B = spl(p, A, q), spl(p, B, q); t, m = np.interp(q, p, t), np.interp(q, p, m); C = B-A; c = np.linalg.norm(C, axis=1, keepdims=True); D = np.gradient((A+B)/2, axis=0); U = unit(np.cross(D, C)); U = np.where((U[len(U)//2, 2] < 0), -U, U)
    x = (1-np.cos(np.linspace(0, np.pi, k)))/2; y = 5*(.2969*np.sqrt(x)-.126*x-.3516*x**2+.2843*x**3-.1036*x**4); f = -4*x*(1-x); X = np.r_[x[::-1], x[1:]]; s = np.r_[np.ones(k), -np.ones(k-1)]; Yt = np.r_[y[::-1], y[1:]]*s; F = np.r_[f[::-1], f[1:]]; E = X*s*bf/2
    G = A[:, None]+X[None, :, None]*C[:, None]+((t[:, None]*Yt+m[:, None]*F)*c+E)[..., None]*U[:, None]; G = np.concatenate([G, G[:, :1]], 1); return Sup(G, (A+.35*C-m[:, None]*c*.9*U)[:, None])


def placa(name, Q, h=0., eixo="l", th=4., mats=("carbon", "carbon"), side=1, holes=(), r=0., fora=1, hb=6., n=36):
    """Chapa pelo contorno Q: (f, z) se eixo = l, (f, l) se z, (l, z) se f. h = posicao no eixo, numero ou funcao(a, b)."""
    Q = rnd(Q, r) if np.any(r) else np.asarray(Q, float); lo, hi = Q.min(0)-3, Q.max(0)+3; H = h if callable(h) else (lambda a, b: np.full(np.shape(a), float(h))); em = lambda a, b: np.stack({"l": (a, H(a, b), b), "z": (a, b, H(a, b)), "f": (H(a, b), a, b)}[eixo], -1); a, b = np.meshgrid(np.linspace(lo[0], hi[0], n), np.linspace(lo[1], hi[1], n), indexing="ij"); S = Sup(em(a, b)); k = {"f": 0, "l": 1, "z": 2}[eixo]
    if S.N[..., k].mean()*fora < 0: S.N = -S.N; S.flip = -1
    w = np.ones(3); w[k] = 0; g = lambda q: S.inv(em(*np.asarray(q, float).T), w); return painel(name, S, g(dens(Q, 25)), [g(dens(q, 25)) for q in holes], th, mats, side, hb)


def tampa(name, P, normal, mat):
    """Poligono plano em leque."""
    P = np.asarray(P, float); k = len(P); V = np.concatenate([P.mean(0, keepdims=True), P]); j = np.arange(k); F = np.stack([np.zeros(k, int), 1+j, 1+(j+1) % k], 1); c = V[F[0]]; F = F if np.cross(c[1]-c[0], c[2]-c[0])@np.asarray(normal, float) > 0 else F[:, ::-1]; return malha(name, V, [F], mat, [0], np.repeat([normal], k+1, 0), V[:, :2]/32.)
