"""Acertos pequenos em modelos prontos, sem refazer o carro. Uso: python tools/carros/acerta_modelos.py (na raiz; repetir nao muda nada)
Aldee 118: vidro traseiro de acrilico no vao medido no modelo (raios de cima), 3 mm, com leve barriga (ESTIMADA).
Sigma e Sigma V8: as luvas sao de um volante com 156 mm de meia largura e a manopla dele fica em 141: 14 mm para dentro."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from retrovisor import Glb, liso
def vidro_aldee(f):
    g = Glb(f); nm = {n.get("name"): n for n in g.j["nodes"]}
    if "vidro_tras" in nm: return "ja tem"
    mat = g.j["meshes"][nm["vidro_L"]["mesh"]]["primitives"][0]["material"]; Z = np.linspace(.815, 1.243, 20); X = np.linspace(-1, 1, 33)
    lado = np.interp(Z, [.80, .85, .95, 1.05, 1.15, 1.20, 1.25], [1.055, 1.025, .967, .905, .822, .790, .762])-.006; meia = np.interp(Z, [.81, 1.24], [.448, .500]); barriga = np.interp(Z, [.81, 1.0, 1.24], [.030, .026, .006])
    cima = np.array([[x*w, y+b*(1-x*x), z] for z, y, w, b in zip(Z, lado, meia, barriga) for x in X]); k = len(X); V = np.vstack([cima, cima-[0, .003, .0]]); n = len(cima); F = []
    for i in range(len(Z)-1):
        for j in range(k-1): a = i*k+j; F += [(a, a+k, a+k+1), (a, a+k+1, a+1), (n+a, n+a+k+1, n+a+k), (n+a, n+a+1, n+a+k+1)]
    F = np.array(F); N = np.vstack([liso(cima, F[(F < n).all(1)]), -liso(cima, F[(F < n).all(1)])]); g.j["nodes"].append({"name": "vidro_tras", "mesh": g.malha("vidro_tras", V, N, F, mat)}); g.j["scenes"][g.j.get("scene", 0)]["nodes"].append(len(g.j["nodes"])-1); g.grava(); return "vidro posto"
def luvas(f, d=.014):
    g = Glb(f); feito = set()
    for n in g.j["nodes"]:
        if n.get("name") not in ("luva_L", "luva_R"): continue
        for p in g.j["meshes"][n["mesh"]]["primitives"]:
            i = p["attributes"]["POSITION"]; V = g.le(i).copy()
            if abs(V[:, 0]).max() < .19 or i in feito: continue
            V[:, 0] -= np.sign(V[:, 0].mean())*d; p["attributes"]["POSITION"] = g.poe(V.astype(np.float32), "VEC3", 34962); feito.add(i)
    if feito: g.grava()
    return "%d partes" % len(feito)
if __name__ == "__main__":
    c = "game/carros/"; print("aldee118", vidro_aldee(c+"aldee118/aldee118.glb"))
    for s in ("sigma", "sigma_v8"): print(s, luvas(c+s+"/"+s+".glb"))
