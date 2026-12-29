"""Mascaras limpas do chao, para a grama nao herdar manchas da foto e do laser.
game/pistas/ims/texturas/solo.png  (mesmo quadro da foto aerea): R = piso duro, G = agua, B = areia dos bunkers
game/pistas/ims/texturas/faixa.png (volta x afastamento 4-30 m): R = brilho do asfalto sem contaminacao da grama, G = grama
Uso: python tools/geo/solo.py  (depois de linhas_internas.py)"""
import json, os, struct
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
from fetch import RAW, utm16

R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); T = os.path.join(R, "game/pistas/ims/texturas")


def tira(m, menor):                                               # apaga manchas menores que 'menor' pixels, nos dois sentidos
    for v in (True, False):
        r, n = nd.label(m == v); a = nd.sum_labels(np.ones_like(r), r, np.arange(n+1)); m = np.where((r > 0) & (a[r] < menor), not v, m)
    return m


# 1. terreno
o = Image.open(os.path.join(T, "ortho.jpg")).convert("RGB"); W, H = 1700, 2241; a = np.asarray(o.resize((W, H), Image.BOX)).astype(float)/255
g = np.stack([nd.gaussian_filter(a[..., k], 1.2) for k in range(3)], -1); exg = 2*g[..., 1]-g[..., 0]-g[..., 2]; lum = g.mean(2)
duro = (exg < .018) & (lum > .33); duro = nd.binary_closing(nd.binary_opening(duro, iterations=1), iterations=1); duro = tira(duro, 130)
bb = json.load(open(os.path.join(RAW, "extent.json")))["bbox"]; org = np.array(struct.unpack("<3d", open(os.path.join(R, "game/pistas/ims/ims.trk"), "rb").read()[24:48]))
def px(p): u = np.c_[(p[:, 0]+.79-bb[0])/(bb[2]-bb[0]), (p[:, 1]-.17-bb[1])/(bb[3]-bb[1])]; return [(float(x*W), float((1-y)*H)) for x, y in u]
ag, ar = Image.new("L", (W, H)), Image.new("L", (W, H)); da, ds = ImageDraw.Draw(ag), ImageDraw.Draw(ar); na = ns = 0
for e in json.load(open(os.path.join(RAW, "osm.json"), encoding="utf-8"))["elements"]:
    t = e.get("tags", {}); q = e.get("geometry")
    if e["type"] != "way" or not q or len(q) < 4: continue
    p = px(np.array([utm16(c["lat"], c["lon"]) for c in q]))
    if t.get("natural") == "water" or t.get("golf") == "water_hazard": da.polygon(p, fill=255); na += 1
    elif t.get("golf") == "bunker" or t.get("natural") == "sand": ds.polygon(p, fill=255); ns += 1
ag, ar = np.asarray(ag) > 0, np.asarray(ar) > 0; duro &= ~(nd.binary_dilation(ag, iterations=3) | nd.binary_dilation(ar, iterations=2)); f = lambda m: np.clip(nd.gaussian_filter(m.astype(float), .9)*255, 0, 255).astype("u1")
Image.fromarray(np.dstack([f(duro), f(ag), f(ar)])).save(os.path.join(T, "solo.png")); print("piso duro %.0f%%  lagos %d  bunkers %d" % (100*duro.mean(), na, ns))

# 2. faixa medida no laser
I = np.asarray(Image.open(os.path.join(R, "data/ims_faixa_original.png")).convert("L")).astype(float); n = I.shape[1]; DS = 4072.7/n; y = np.arange(104)+.5; X = np.concatenate([I]*3, 1)
gr = nd.median_filter(X, (3, 5))[:, n:2*n] > 163
def guia(s0, s1, pts):                                            # borda lida na imagem desenrolada (s, linha 0-312)
    p = np.array(pts, float); k = np.arange(int(s0/DS), int(s1/DS)); return k, np.interp(k*DS, p[:, 0], p[:, 1])/3
k, c = guia(1325, 1436, [(1325, 186), (1345, 171), (1358, 156), (1368, 160), (1395, 196), (1427, 250), (1436, 330)]); gr[:, k] = np.where(y[:, None] > 34, y[:, None] > c[None], gr[:, k])
k, d = guia(1325, 1374, [(1325, 99), (1345, 95), (1360, 78), (1374, 56)]); _, u = guia(1325, 1374, [(1325, 46), (1360, 48), (1374, 56)]); gr[:, k] = np.where(y[:, None] <= 34, (y[:, None] > u[None]) & (y[:, None] < d[None]), gr[:, k]); k, _ = guia(1374, 1436, [(0, 0), (1, 0)]); gr[:35, k] = False
k, c = guia(2262, 2316, [(2262, 95), (2284, 118), (2308, 143), (2316, 150)]); gr[:, k] = np.where(y[:, None] > 34, y[:, None] > c[None], gr[:, k])
gr = tira(np.concatenate([gr]*3, 1), 60)[:, n:2*n]; G3 = np.concatenate([gr]*3, 1).astype(float); suave = nd.gaussian_filter(G3, (.8, 2.2))[:, n:2*n]
perto = nd.binary_dilation(np.concatenate([gr]*3, 1), np.ones((9, 5)))[:, n:2*n]; asf = np.where(perto, np.nan, I); base = np.nanmedian(asf[I < 90]); ok = np.isfinite(asf); idx = nd.distance_transform_edt(~ok, return_distances=False, return_indices=True); asf = asf[tuple(idx)]; asf = np.where(perto, np.minimum(asf, base*1.25), I); asf = nd.gaussian_filter(asf, (.5, 1.))
Image.fromarray(np.dstack([np.clip(asf, 0, 255), suave*255, np.zeros_like(I)]).astype("u1")).save(os.path.join(T, "faixa.png")); print("grama na faixa %.0f%%" % (100*gr.mean()))
