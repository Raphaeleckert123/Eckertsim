"""Aldee 118: o painel gerado furava o para-brisa e tinha um bico rasgado no meio. Assenta o painel 18 mm abaixo do vidro, tira o bico e fecha com um remendo.
Uso: arruma_aldee118.py aldee118.glb (antes do limpador.py)"""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(__file__)); import limpador as L
from scipy.interpolate import LinearNDInterpolator
from scipy.spatial import cKDTree
arq = sys.argv[1]; j, B = L.le(arq); B = bytearray(B); no = {x["name"]: x for x in j["nodes"]}; assert "painel_remendo" not in no, "ja arrumado"
def onde(i): a = j["accessors"][i]; v = j["bufferViews"][a["bufferView"]]; return v.get("byteOffset", 0)+a.get("byteOffset", 0)
v = no["vidro_frente"]; G = np.concatenate([np.hstack([L.vetor(j, B, p["attributes"]["POSITION"]), L.vetor(j, B, p["attributes"]["NORMAL"])]) for p in j["meshes"][v["mesh"]]["primitives"]]); G[:, :3] += np.array(v.get("translation", [0, 0, 0])); G = G[G[:, 4] > .25]; gy = LinearNDInterpolator(G[:, [0, 2]], G[:, 1]); fora = lambda P, r: np.max([np.isnan(gy(P[:, 0]+a, P[:, 2]+b)) for a, b in ((0, 0), (r, 0), (-r, 0), (0, -r))], 0)
n = no["carroceria"]; d = np.array(n.get("translation", [0, 0, 0])); topo = []; prims = []
for p in j["meshes"][n["mesh"]]["primitives"]:
    P = L.vetor(j, B, p["attributes"]["POSITION"]).copy()+d; N = L.vetor(j, B, p["attributes"]["NORMAL"]).copy(); I = L.vetor(j, B, p["indices"]).reshape(-1, 3).copy(); h = gy(P[:, 0], P[:, 2]); dentro = ~fora(P, .014) & (P[:, 2] < -.42) & (P[:, 1] < 1.0) & (abs(P[:, 1]-np.nan_to_num(h, nan=9)) < .17)
    # painel = so a pele ligada ao que esta em cima; o que passa do vidro desce junto, macio
    alvo = h-(.018 if j["materials"][p["material"]]["name"] == "escuro" else -.004);      # a lataria so encosta por baixo da borracha
    exc = np.where(dentro, P[:, 1]-alvo, -1); k = exc > -.02; P[k, 1] = np.where(exc[k] > .02, alvo[k], P[k, 1]-(exc[k]+.02)**2/.08); c = P[I].mean(1); bico = (abs(c[:, 0]) < .080) & (c[:, 2] > -.90) & (c[:, 2] < -.60) & dentro[I].all(1) & (c[:, 1] > gy(c[:, 0], c[:, 2])-.12); nome = j["materials"][p["material"]]["name"]; print(nome, "desceram", int((exc > 0).sum()), "max %.3f" % exc.max(), "bico", int(bico.sum())); topo.append(P[dentro & (N[:, 1] > .3) & (abs(P[:, 0]) > .082)]); prims.append((p, P, N, I, bico, k))
T = np.concatenate(topo); T = T[(T[:, 2] < -.55) & (abs(T[:, 0]) < .30)]; s = {}      # so a pele de cima: maior altura por quadradinho de 1 cm
for q in T: c = (round(q[0]*100), round(q[2]*100)); s[c] = q if c not in s or q[1] > s[c][1] else s[c]
T = np.array(list(s.values())); al = LinearNDInterpolator(T[:, [0, 2]], T[:, 1])
for p, P, N, I, bico, k in prims:
    I[bico] = I[bico][:, :1]; g = np.cross(P[I[:, 1]]-P[I[:, 0]], P[I[:, 2]]-P[I[:, 0]]); _, w = np.unique(P.round(5), axis=0, return_inverse=True); w = w.ravel(); S = np.zeros((w.max()+1, 3)); [np.add.at(S, w[I[:, q]], g) for q in range(3)]; m = k & (np.linalg.norm(S[w], axis=1) > 0); N[m] = L.unit(S[w][m])
    a = p["attributes"]; q = (P-d).astype("<f4"); o = onde(a["POSITION"]); B[o:o+q.nbytes] = q.tobytes(); j["accessors"][a["POSITION"]].update(min=q.min(0).tolist(), max=q.max(0).tolist()); q = N.astype("<f4"); o = onde(a["NORMAL"]); B[o:o+q.nbytes] = q.tobytes(); t = {5125: "<u4", 5123: "<u2"}[j["accessors"][p["indices"]]["componentType"]]; q = I.astype(t); o = onde(p["indices"]); B[o:o+q.nbytes] = q.tobytes()
x = np.array([-.094, *np.linspace(-.084, .084, 13), .094]); z = np.linspace(-.96, -.59, 32); X, Z = np.meshgrid(x, z); Y = al(X, Z)
for q in range(Y.shape[1]):      # frente: segue reto por baixo da borracha
    b_ = np.where(~np.isnan(Y[:, q]))[0]
    if len(b_) > 6: i0 = b_[0]; inc = np.clip((Y[i0+5, q]-Y[i0, q])/5, 0, .006); Y[:i0, q] = Y[i0, q]-inc*np.arange(i0, 0, -1)
Y = np.where(np.isnan(gy(X, Z-.0)), np.where(Z < -.8, Y-.004, Y), np.minimum(Y, np.nan_to_num(gy(X, Z), nan=9)-.014)); ok = ~np.isnan(Y); Y[:, [0, -1]] -= .004; V = np.stack([X, Y, Z], -1); n1, n2 = Y.shape; F = np.array([t for i in range(n1-1) for q in range(n2-1) if ok[i:i+2, q:q+2].all() for t in ((i*n2+q, (i+1)*n2+q, i*n2+q+1), (i*n2+q+1, (i+1)*n2+q, (i+1)*n2+q+1))]); V = np.nan_to_num(V.reshape(-1, 3)); g = np.cross(V[F[:, 1]]-V[F[:, 0]], V[F[:, 2]]-V[F[:, 0]]); S = np.zeros_like(V); [np.add.at(S, F[:, q], g) for q in range(3)]; S = np.where(np.linalg.norm(S, axis=1, keepdims=True) > 0, S, [0, 1., 0]); assert g[:, 1].mean() > 0
m, B = L.malha(j, bytes(B), [(V, L.unit(S), F)], "painel_remendo"); j["nodes"].append(dict(name="painel_remendo", mesh=m)); j["scenes"][j.get("scene", 0)]["nodes"].append(len(j["nodes"])-1); L.grava(arq, j, B); print("remendo", len(F))
