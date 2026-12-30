"""Poe a luz de chuva (caixa com 3 x 5 leds, 110 x 70 mm) na traseira, no centro do carro. O motor pisca o no luz_chuva. Posicao e tamanho ESTIMADOS.
Uso: luz_chuva.py carro.glb altura_m fundo_z_m (fundo: onde a caixa encosta na carroceria)"""
import os, sys, numpy as np
sys.path.insert(0, os.path.dirname(__file__)); import limpador as L
def caixa(c, t, ch=.004):      # caixa de cantos chanfrados na face de tras
    x, y, z = np.array(t)/2; a = [np.array([[sx*px, sy*py, pz] for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))])+c for px, py, pz in ((x, y, -z), (x, y, z-ch), (x-ch, y-ch, z))]; V, N, F = [], [], []
    def q(p): n = L.unit(np.cross(p[1]-p[0], p[2]-p[0])); k = len(V)*4; V.append(p); N.append(np.tile(n, (4, 1))); F.extend([(k, k+1, k+2), (k, k+2, k+3)])
    for r in (0, 1): [q(np.array([a[r][i], a[r][(i+1) % 4], a[r+1][(i+1) % 4], a[r+1][i]])) for i in range(4)]
    q(a[2]); q(a[0][::-1]); return np.concatenate(V), np.concatenate(N), np.array(F)
def poe(arq, y, z):
    j, B = L.le(arq); assert not any(x["name"] == "luz_chuva" for x in j["nodes"]), "ja tem"; c = np.array([0, y, z+.012]); corpo = [caixa(c, (.110, .070, .044)), caixa(c+[0, 0, -.045], (.050, .030, .070))]
    leds = [caixa(c+[(k-2)*.0195, (i-1)*.0195, .0235], (.0165, .0165, .005), .002) for i in range(3) for k in range(5)]; m1, B = L.malha(j, B, corpo, "luz_chuva_caixa"); m2, B = L.malha(j, B, leds, "luz_chuva"); mt = next((i for i, x in enumerate(j["materials"]) if x["name"] == "red_light"), -1)
    if mt < 0: mt = len(j["materials"]); j["materials"].append(dict(name="red_light", pbrMetallicRoughness=dict(baseColorFactor=[.55, .02, .015, 1], metallicFactor=0, roughnessFactor=.25)))
    j["meshes"][m2]["primitives"][0]["material"] = mt; k = len(j["nodes"]); j["nodes"] += [dict(name="caixa_da_chuva", mesh=m1), dict(name="luz_chuva", mesh=m2)]; j["scenes"][j.get("scene", 0)]["nodes"] += [k, k+1]; L.grava(arq, j, B); print(os.path.basename(arq), "luz de chuva em", y, z)
if __name__ == "__main__": poe(sys.argv[1], float(sys.argv[2]), float(sys.argv[3]))
