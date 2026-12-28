"""Muros internos de Indianapolis: vetores 'barrier=wall' do OpenStreetMap, levados para (s, afastamento). Grava data/ims_muros.json (visual) e a coluna do muro esquerdo do ims.trk (colisao).
Uso: python tools/geo/muros_internos.py   (rodar depois de bake_track.py)"""
import json, os, struct, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fetch import RAW, utm16
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); TRK = os.path.join(R, "game/pistas/ims/ims.trk")
JA = {152842133, 152842135, 152842145, 589357972, 589357973}        # muro das equipes e muro principal: ja medidos no laser
b = bytearray(open(TRK, "rb").read()); N, M = struct.unpack("<ii", b[4:12]); DS = struct.unpack("<f", b[12:16])[0]; ORG = np.array(struct.unpack("<3d", b[24:48]))
P = np.frombuffer(bytes(b), "<f4", N*4, 80).reshape(N, 4).astype(float); T = np.roll(P[:, :2], -1, 0)-np.roll(P[:, :2], 1, 0); T /= np.hypot(*T.T)[:, None]; NN = np.c_[-T[:, 1], T[:, 0]]
muro = np.full(N, 1e9); out = []
for e in json.load(open(os.path.join(RAW, "osm.json"), encoding="utf-8"))["elements"]:
    if e.get("tags", {}).get("barrier") not in ("wall", "retaining_wall") or not e.get("geometry") or e["id"] in JA: continue
    p = np.array([utm16(g["lat"], g["lon"]) for g in e["geometry"]])-ORG[:2]; c = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
    if c[-1] < 3: continue
    x = np.arange(0, c[-1], 1.5); q = np.c_[np.interp(x, c, p[:, 0]), np.interp(x, c, p[:, 1])]; d = np.array([np.hypot(*(P[:, :2]-w).T) for w in q]); k = d.argmin(1); l = ((q-P[k, :2])*NN[k]).sum(1); perto = (d.min(1) < 45) & (l > P[k, 3]+6)
    if perto.mean() < .8: continue
    out.append(np.round(q, 3).tolist())
    for i, w in zip(k, l):
        for j in range(-1, 2): muro[(i+j) % N] = min(muro[(i+j) % N], w)
o = 80+N*16+N*M*4; col = np.frombuffer(bytes(b), "<f4", N*12, o).reshape(N, 12).copy(); novo = np.where(muro < 1e8, muro-P[:, 3]-.3, 1e9); antes = col[:, 3].copy(); col[:, 3] = np.minimum(np.where(antes > 20, 28, antes), novo); b[o:o+N*48] = col.astype("<f4").tobytes(); open(TRK, "wb").write(b)
json.dump(out, open(os.path.join(R, "data/ims_muros.json"), "w")); s = np.arange(N)*DS; tem = muro < 1e8
print("trechos", len(out), "voltas com muro interno %.0f m de %.0f" % (tem.sum()*DS, N*DS), "| distancia da linha branca: min %.1f mediana %.1f" % (novo[tem].min(), np.median(novo[tem])), "| s sem muro:", [int(x) for x in s[~tem][::60]])
