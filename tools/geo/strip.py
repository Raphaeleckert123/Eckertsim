"""Desenrola o oval: foto aerea em cima e inclinacao transversal (DEM) embaixo.
Eixo x = distancia, eixo y = afastamento do eixo do OSM (topo = muro externo)."""
import json, os, sys
import bpy, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fetch import RAW
from measure import oval, read_dem, resample

OUT = os.path.join(os.path.dirname(RAW), "..", "build", "strip"); os.makedirs(OUT, exist_ok=True)
bb = json.load(open(os.path.join(RAW, "extent.json")))["bbox"]


def load(path):
    im = bpy.data.images.load(path); im.colorspace_settings.name = "Non-Color"
    w, h = im.size; a = np.empty(w*h*im.channels, "f4"); im.pixels.foreach_get(a)
    return a.reshape(h, w, im.channels)[:, :, :3]                    # linha 0 = sul


def mosaic():
    """Usa os 24 blocos pequenos se completos; senao os 6 grandes, com cinza onde faltar."""
    for pat, n, m in (("naip4x6_{}_{}.tif", 4, 6), ("naip_{}_{}.tif", 2, 3)):
        t = {(i, j): os.path.join(RAW, pat.format(i, j)) for i in range(n) for j in range(m)}
        t = {k: v for k, v in t.items() if os.path.exists(v)}
        if len(t) == n*m or n == 2:
            break
    a = {k: load(v) for k, v in t.items()}; h, w = next(iter(a.values())).shape[:2]
    if len(a) < n*m: print("AVISO: blocos faltando:", n*m-len(a))
    g = np.full((h, w, 3), .5, "f4")
    return np.vstack([np.hstack([a.get((i, j), g) for i in range(n)]) for j in range(m)])


def sample(a, x, y):
    h, w = a.shape[:2]
    c = np.clip((x-bb[0])/(bb[2]-bb[0])*w-.5, 0, w-1.01); r = np.clip((y-bb[1])/(bb[3]-bb[1])*h-.5, 0, h-1.01)
    i, j = c.astype(int), r.astype(int); u, v = c-i, r-j
    if a.ndim == 3: u, v = u[..., None], v[..., None]
    return (a[j, i]*(1-u)+a[j, i+1]*u)*(1-v)+(a[j+1, i]*(1-u)+a[j+1, i+1]*u)*v


def frame(q, k=4):
    t = np.roll(q, -k, 0)-np.roll(q, k, 0); t /= np.hypot(*t.T)[:, None]
    return t, np.c_[-t[:, 1], t[:, 0]]


if __name__ == "__main__":
    img = mosaic(); print("mosaico", img.shape, "media", img.mean((0, 1)).round(3))
    dem = read_dem()[::-1]
    q, L = resample(oval()[0], 1.0); n = frame(q)[1]
    off = np.arange(-25, 35, .25)                                   # + = interno
    X = q[:, 0][None]+n[:, 0][None]*off[:, None]; Y = q[:, 1][None]+n[:, 1][None]*off[:, None]
    A = sample(img, X, Y); Z = sample(dem, X, Y)
    sl = -np.degrees(np.arctan(np.gradient(Z, .25, axis=0)))
    np.savez_compressed(os.path.join(OUT, "strip.npz"), A=A.astype("f4"), Z=Z.astype("f4"), off=off, q=q, L=L)
    S = np.stack([np.clip(sl/12, 0, 1), np.clip(1-abs(sl)/12, 0, 1)*.6, np.clip(-sl/12, 0, 1)], -1)
    for v in (-8, 0, 8):
        for T in (A, S): T[np.argmin(abs(off-v)), ::12] = (1, 1, 0)
    # quatro trechos: reta principal, curva 1, reta oposta, curva 3
    rows = []
    for s0 in (3400, 60, 1300, 2050):
        rows += [A[:, s0:s0+620], S[:, s0:s0+620], np.ones((6, 620, 3))]
    P = np.vstack(rows)[::-1]; h, w = P.shape[:2]
    o = bpy.data.images.new("s", w, h); o.colorspace_settings.name = "Non-Color"
    o.pixels.foreach_set(np.dstack([P, np.ones((h, w))]).astype("f4").ravel())
    o.filepath_raw = os.path.abspath(os.path.join(OUT, "strip.png")); o.file_format = "PNG"; o.save(); print(o.filepath_raw, w, h)
