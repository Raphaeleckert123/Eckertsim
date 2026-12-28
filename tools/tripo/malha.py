"""Contas de malha usadas por limpa.py e confere.py: raios, rodas, reguas. Eixos do projeto em mm: f a frente do eixo dianteiro, l para a esquerda, z do chao para cima."""
import json, os, struct
import numpy as np
import trimesh

RODAS = {"FL": (0, 1), "FR": (0, -1), "RL": (1, 1), "RR": (1, -1)}


def le_ficha(arq):
    """Ficha do carro (carros/<nome>.json) com os valores padrao no que faltar."""
    d = dict(frente="auto", frente_peso=.42, simetria=0, mistura=False, partes={}, vidro=[], roda_modelo="", largura_pneu=[230, 250], volante=None, olho=None, triangulos=150000, triangulos_roda=7000, textura=4096, furo=120, regua=[])
    d.update(json.load(open(arq, encoding="utf8"))); return d


def esfera(n):
    """n direcoes espalhadas por igual."""
    i = np.arange(n)+.5; z = 1-2*i/n; a = np.pi*(1+5**.5)*i; r = np.sqrt(1-z*z); return np.c_[r*np.cos(a), r*np.sin(a), z]


def vista(V, F, tapa=None, olho=None, n=64, eps=1.):
    """Para cada triangulo, quantas direcoes escapam para fora pelo lado da frente e pelo de tras. tapa: quais triangulos fazem sombra (vidro nao faz)."""
    T = trimesh.Trimesh(V, F if tapa is None else F[tapa], process=False); R = trimesh.ray.ray_pyembree.RayMeshIntersector(T); P = V[F]; c = P.mean(1); N = np.cross(P[:, 1]-P[:, 0], P[:, 2]-P[:, 0]); N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12); fr, tr = np.zeros(len(F), int), np.zeros(len(F), int)
    for d in esfera(n):
        s = np.sign(N@d); s[s == 0] = 1; livre = ~R.intersects_any(c+N*(s*eps)[:, None], np.broadcast_to(d, c.shape)); fr += livre & (s > 0); tr += livre & (s < 0)
    if olho is not None:                                 # o que a camera do piloto enxerga tambem fica
        d = np.asarray(olho, float)-c; L = np.linalg.norm(d, axis=1); u = d/L[:, None]; s = np.sign((N*u).sum(1)); s[s == 0] = 1; h = R.intersects_first(c+N*(s*eps)[:, None], u); q = h >= 0
        if q.any(): A = T.triangles[h[q]]; n2 = np.cross(A[:, 1]-A[:, 0], A[:, 2]-A[:, 0]); o = (c+N*(s*eps)[:, None])[q]; t = ((A[:, 0]-o)*n2).sum(1)/np.where(abs((u[q]*n2).sum(1)) < 1e-9, 1e-9, (u[q]*n2).sum(1)); q[np.where(q)[0]] = t < L[h >= 0]
        fr += (~q & (s > 0))*4; tr += (~q & (s < 0))*4
    return fr, tr


def acha_rodas(P, comp):
    """Centro e raio dos eixos na vista lateral, pelo contorno de baixo: o pneu e o unico arco de circulo que encosta no chao. P: pontos (f, l, z) em qualquer unidade; comp: comprimento.
    Devolve [(f, raio), (f, raio)] da frente para tras, ou None."""
    from scipy.optimize import least_squares
    z0 = np.percentile(P[:, 2], .02); m = np.percentile(abs(P[:, 1]), 99); Q = P[(abs(P[:, 1]) > .5*m) & (P[:, 2]-z0 < .10*comp)]; h = comp/800; i = np.floor((Q[:, 0]-P[:, 0].min())/h).astype(int); o = np.lexsort((Q[:, 2], i)); i = i[o]; j = np.r_[True, np.diff(i) > 0]; Q = Q[o][j]; E = np.full(i.max()+1, np.inf); X = P[:, 0].min()+(np.arange(len(E))+.5)*h; E[i[j]] = Q[:, 2]-z0; X[i[j]] = Q[:, 0]; cand = []
    for r in np.linspace(.050, .095, 31)*comp:
        for c in X[::2]:
            k = abs(X-c) < .85*r; e = E[k]-(r-np.sqrt(r*r-(X[k]-c)**2)); cand.append(((abs(e) < .0022*comp).mean(), c, r))
    cand.sort(reverse=True); a = cand[0]; b = next((q for q in cand if abs(q[1]-a[1]) > .35*comp), None)
    if b is None or b[0] < .45: return None
    def fino(q):
        k = (abs(X-q[1]) < .55*q[2]) & np.isfinite(E); k &= abs(E-(q[2]-np.sqrt(np.maximum(q[2]**2-(X-q[1])**2, 0)))) < .004*comp; r = least_squares(lambda w: (np.hypot(X[k]-w[0], E[k]-w[1])-w[2])/comp, [q[1], q[2], q[2]], loss="soft_l1", f_scale=.0008).x; return float(r[0]), float(r[2])
    return sorted((fino(a), fino(b)), key=lambda w: -w[0])


def mede(P, regua, pneus=None):
    """Mede cada regua da ficha: {nome, eixo, pega: max|min, caixa: {f, l, z}, valor, tol}. Em l vale o modulo. Devolve [(nome, medido, valor, tol, origem)]."""
    o = []
    for r in regua:
        if r["eixo"] == "pneu": v = None if pneus is None else float(np.mean(pneus))*2
        else:
            A = np.c_[P[:, 0], abs(P[:, 1]), P[:, 2]]; k = np.ones(len(A), bool)
            for e, (a, b) in r["caixa"].items(): k &= (A[:, "flz".index(e)] >= a) & (A[:, "flz".index(e)] <= b)
            x = A[k, "flz".index(r["eixo"])]; v = None if len(x) < 5 else float(np.percentile(x, 99.8 if r["pega"] == "max" else .2))
        o.append((r["nome"], v, r["valor"], r["tol"], r.get("origem", "")))
    return o


def farelo(V, F, lim=40.):
    """(quais ilhas sao farelo, ilha de cada ponto): menores que lim mm e a mais de 15 mm de qualquer ilha grande."""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components; from scipy.spatial import cKDTree
    n = len(V); c = connected_components(coo_matrix((np.ones(len(F)*2), (np.r_[F[:, 0], F[:, 1]], np.r_[F[:, 1], F[:, 2]])), (n, n)), False)[1]; m = c.max()+1; lo, hi = np.full((m, 3), 1e9), np.full((m, 3), -1e9); np.minimum.at(lo, c, V); np.maximum.at(hi, c, V); d = np.linalg.norm(hi-lo, axis=1); g = d > lim*3
    if not g.any(): return np.zeros(m, bool), c
    q = d[c] <= lim; perto = np.full(m, 1e9)
    if q.any(): np.minimum.at(perto, c[q], cKDTree(V[g[c]]).query(V[q])[0])
    return (d <= lim) & (perto > 15) & np.isin(np.arange(m), c[F[:, 0]]), c


def assimetria(V, F, n=20000):
    """Distancia de cada ponto ao lado espelhado (mediana e 90%)."""
    from scipy.spatial import cKDTree
    T = trimesh.Trimesh(V, F, process=False); np.random.seed(1); P = T.sample(n*6); a, b = P[P[:, 1] > 0], P[P[:, 1] < 0]*[1, -1, 1]
    if min(len(a), len(b)) < 100: return 1e9, 1e9
    d = cKDTree(b).query(a[:n])[0]; e = cKDTree(a).query(a[:n], k=2)[0][:, 1]; d = np.maximum(d-np.median(e), 0); return float(np.median(d)), float(np.percentile(d, 90))


# ------------------------------------------------------------------ leitura do glb como o jogo le
class Glb:
    """So o que o motor usa. Vertices ja em (f, l, z) mm quando se pede por mundo()."""
    def __init__(s, arq):
        b = open(arq, "rb").read(); assert b[:4] == b"glTF", "nao e glb"; n = struct.unpack("<I", b[12:16])[0]; s.j = json.loads(b[20:20+n]); s.bin = b[28+n:]; s.tam = len(b)
    def acc(s, i):
        a = s.j["accessors"][i]; v = s.j["bufferViews"][a["bufferView"]]; t = {5126: "<f4", 5125: "<u4", 5123: "<u2", 5121: "u1"}[a["componentType"]]; k = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[a["type"]]; o = v.get("byteOffset", 0)+a.get("byteOffset", 0); e = np.dtype(t).itemsize*k; p = v.get("byteStride", e)
        if p == e: return np.frombuffer(s.bin, t, a["count"]*k, o).reshape(-1, k)
        return np.stack([np.frombuffer(s.bin, t, k, o+q*p) for q in range(a["count"])])
    def matriz(s, i):
        pai = {c: k for k, n in enumerate(s.j["nodes"]) for c in n.get("children", [])}; M = np.eye(4)
        while i is not None:
            n = s.j["nodes"][i]
            if "matrix" in n: L = np.array(n["matrix"], float).reshape(4, 4).T
            else: x, y, z, w = n.get("rotation", [0, 0, 0, 1]); R = np.array([[1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)], [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)], [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)]]); L = np.eye(4); L[:3, :3] = R*np.array(n.get("scale", [1, 1, 1])); L[:3, 3] = n.get("translation", [0, 0, 0])
            M = L@M; i = pai.get(i)
        return M
    def nos(s): return [(i, n.get("name", "")) for i, n in enumerate(s.j["nodes"]) if "mesh" in n]
    def malha(s, i, A):
        """(V em mm f l z, F, material por face, uv, normais) do no i; A = distancia (m) da origem ao eixo dianteiro."""
        M = s.matriz(i); V, F, K, U, N, o = [], [], [], [], [], 0
        for p in s.j["meshes"][s.j["nodes"][i]["mesh"]]["primitives"]:
            v = s.acc(p["attributes"]["POSITION"]).astype(float); q = (np.c_[v, np.ones(len(v))]@M.T)[:, :3]; f = s.acc(p["indices"]).reshape(-1, 3).astype(int)+o if "indices" in p else np.arange(len(v)).reshape(-1, 3)+o; V.append(np.c_[-q[:, 2]-A, -q[:, 0], q[:, 1]]*1000); F.append(f); K.append(np.full(len(f), p.get("material", 0))); U.append(s.acc(p["attributes"]["TEXCOORD_0"]) if "TEXCOORD_0" in p["attributes"] else np.full((len(v), 2), np.nan)); o += len(v)
            if "NORMAL" in p["attributes"]: w = s.acc(p["attributes"]["NORMAL"]).astype(float)@np.linalg.inv(M[:3, :3]); N.append(np.c_[-w[:, 2], -w[:, 0], w[:, 1]])
            else: N.append(np.zeros((len(v), 3)))
        return np.concatenate(V), np.concatenate(F), np.concatenate(K), np.concatenate(U), np.concatenate(N)
