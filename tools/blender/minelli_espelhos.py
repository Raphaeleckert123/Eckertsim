"""Poe os retrovisores do Minelli M3 no modelo pronto (o gerador inteiro pede trimesh). Uso: python tools/blender/minelli_espelhos.py arquivo.glb ...; depois python tools/retrovisor.py arquivo.glb ...
As tres fotos do azul sao sem retrovisor: lugar, tamanho e forma ESTIMADOS pelos do Techspeed (mesma categoria, cockpit quase igual). Repetir nao muda nada."""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from retrovisor import Glb, liso
A = 1.494; ax = lambda V: np.stack([-V[:, 1], V[:, 2], -V[:, 0]-A], 1)      # f a frente do eixo dianteiro, l esquerda, z -> eixos do jogo
def no(g, nome, V, F, mat):
    V = ax(np.asarray(V, float)); F = np.array([t for f in F for t in ((f[0], f[i], f[i+1]) for i in range(1, len(f)-1))]); c = V.mean(0); P = V[F]; fora = (np.cross(P[:, 1]-P[:, 0], P[:, 2]-P[:, 0])*(P.mean(1)-c)).sum()
    if fora < 0: F = F[:, ::-1]
    g.j["nodes"].append({"name": nome, "mesh": g.malha(nome, V, liso(V, F), F, mat)}); g.j["scenes"][g.j.get("scene", 0)]["nodes"].append(len(g.j["nodes"])-1)
def capa(c, s, k=28):
    V = []; R_ = ((-.036, 1.), (-.010, 1.), (.015, .85), (.032, .55), (.040, .15))
    for d, e in R_: V += [(c[0]+d-.12*s*y+.03*z, c[1]+y, c[2]+z) for y, z in ((.074*e*math.copysign(abs(math.cos(a))**.6, math.cos(a)), .039*e*math.copysign(abs(math.sin(a))**.6, math.sin(a))) for a in np.linspace(0, 2*math.pi, k, endpoint=False))]
    return V, [(i*k+j, i*k+(j+1) % k, (i+1)*k+(j+1) % k, (i+1)*k+j) for i in range(len(R_)-1) for j in range(k)]+[tuple(range(k))[::-1], tuple(range(len(V)-k, len(V)))]
def haste(a, b, r=.008, k=14):
    a, b = np.array(a, float), np.array(b, float); d = (b-a)/np.linalg.norm(b-a); u = np.cross(d, [1., 0, 0]); u /= np.linalg.norm(u); w = np.cross(d, u); t = np.linspace(0, 2*math.pi, k, endpoint=False); V = [tuple(p+w*(math.cos(x)*r*1.6)+u*(math.sin(x)*r*.55)) for p in (a, b) for x in t]
    return V, [(j, (j+1) % k, k+(j+1) % k, k+j) for j in range(k)]+[tuple(range(k))[::-1], tuple(range(k, 2*k))]
def vidro(c, n, w, h, k=24):
    n = np.array(n, float); n /= np.linalg.norm(n); a = np.cross([0, 0, 1.], n); a /= np.linalg.norm(a); b = np.cross(n, a); t = np.linspace(0, 2*math.pi, k, endpoint=False); e = lambda v: np.sign(v)*abs(v)**.4
    V = [tuple(c+a*w/2*e(math.cos(x))+b*h/2*e(math.sin(x))+n*q) for q in (.004, 0) for x in t]; return V, [tuple(range(k)), tuple(range(k, 2*k))[::-1]]+[(i, (i+1) % k, k+(i+1) % k, k+i) for i in range(k)]
if __name__ == "__main__":
    for arq in sys.argv[1:]:
        g = Glb(arq); nm = [m["name"].split(".")[0] for m in g.j["materials"]]
        if any(n.get("name", "").startswith("mirror_glass") for n in g.j["nodes"]): print(arq, "ja tem"); continue
        for s, t in ((1, "L"), (-1, "R")):
            c = np.array([-.62, s*.372, .662]); no(g, "esp_h"+t, *haste((-.66, s*.215, .600), c-[0, s*.03, .02]), nm.index("escuro") if "escuro" in nm else nm.index("dark")); no(g, "esp"+t, *capa(c, s), nm.index("livery")); no(g, "mirror_glass_"+t, *vidro(c+[-.038, 0, 0], (-1, -s*.12, .03), .125, .058), nm.index("metal"))
        g.grava(); print(arq, "retrovisores postos")
