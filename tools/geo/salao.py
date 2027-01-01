"""Salao da garagem do menu: piso escuro polido, parede em volta e faixas de luz no teto. Uso: salao.py (grava game/marca/salao.glb)"""
import json, math, struct
import numpy as np
mats = [dict(name="piso_salao", pbrMetallicRoughness=dict(baseColorFactor=[.030, .031, .034, 1], metallicFactor=0, roughnessFactor=.22)),
        dict(name="parede_salao", doubleSided=True, pbrMetallicRoughness=dict(baseColorFactor=[.020, .021, .024, 1], metallicFactor=0, roughnessFactor=.95)),
        dict(name="luz_salao", doubleSided=True, pbrMetallicRoughness=dict(baseColorFactor=[1, 1, 1, 1], metallicFactor=0, roughnessFactor=1), emissiveFactor=[1, .97, .92], extensions=dict(KHR_materials_emissive_strength=dict(emissiveStrength=5))),
        dict(name="risca_salao", pbrMetallicRoughness=dict(baseColorFactor=[.96, .30, .03, 1], metallicFactor=0, roughnessFactor=.6), emissiveFactor=[.96, .28, .02], extensions=dict(KHR_materials_emissive_strength=dict(emissiveStrength=.35)))]
P = [[[], [], []] for _ in mats]
def quad(m, a, b, c, d, n):
    v, w, i = P[m]; k = len(v); v += [a, b, c, d]; w += [n] * 4; f = np.dot(np.cross(np.subtract(b, a), np.subtract(c, a)), n) > 0; i += [k, k + 1, k + 2, k, k + 2, k + 3] if f else [k, k + 2, k + 1, k, k + 3, k + 2]
N, R, H = 72, 15., 6.5
cs = [(math.cos(2 * math.pi * k / N), math.sin(2 * math.pi * k / N)) for k in range(N + 1)]
for k in range(N):
    (a, b), (c, d) = cs[k], cs[k + 1]
    for r0, r1, m, y in ((0, 2.84, 0, 0), (2.84, 2.87, 3, 0), (2.87, R, 0, 0)): quad(m, (r0 * a, y, r0 * b), (r1 * a, y, r1 * b), (r1 * c, y, r1 * d), (r0 * c, y, r0 * d), (0, 1, 0))
    n = (-(a + c) / 2, 0, -(b + d) / 2); quad(1, (R * a, 0, R * b), (R * a, H, R * b), (R * c, H, R * d), (R * c, 0, R * d), n); quad(1, (0, H, 0), (R * a, H, R * b), (R * c, H, R * d), (0, H, 0), (0, -1, 0))
for x in (-3.2, 0, 3.2): quad(2, (x - .22, 4.6, -5), (x + .22, 4.6, -5), (x + .22, 4.6, 5), (x - .22, 4.6, 5), (0, -1, 0))
bin_, ac, bv, prim = b"", [], [], []
def poe(a, comp, tipo, alvo, mm=False):
    global bin_; b = a.tobytes(); bv.append(dict(buffer=0, byteOffset=len(bin_), byteLength=len(b), target=alvo)); q = dict(bufferView=len(bv) - 1, componentType=comp, count=len(a), type=tipo)
    if mm: q.update(min=a.min(0).tolist(), max=a.max(0).tolist())
    ac.append(q); bin_ += b + b"\0" * (-len(b) % 4); return len(ac) - 1
for m, (v, w, i) in enumerate(P): v = np.array(v, np.float32); prim.append(dict(attributes=dict(POSITION=poe(v, 5126, "VEC3", 34962, True), NORMAL=poe(np.array(w, np.float32), 5126, "VEC3", 34962), TEXCOORD_0=poe(np.zeros((len(v), 2), np.float32), 5126, "VEC2", 34962)), indices=poe(np.array(i, np.uint32), 5125, "SCALAR", 34963), material=m))
j = json.dumps(dict(asset=dict(version="2.0"), extensionsUsed=["KHR_materials_emissive_strength"], scene=0, scenes=[dict(nodes=[0])], nodes=[dict(name="salao", mesh=0)], meshes=[dict(primitives=prim)], materials=mats, accessors=ac, bufferViews=bv, buffers=[dict(byteLength=len(bin_))])).encode(); j += b" " * (-len(j) % 4)
open("game/marca/salao.glb", "wb").write(struct.pack("<4sII", b"glTF", 2, 28 + len(j) + len(bin_)) + struct.pack("<I4s", len(j), b"JSON") + j + struct.pack("<I4s", len(bin_), b"BIN\0") + bin_); print("salao.glb", len(bin_))
