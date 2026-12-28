"""Entorno de Indianapolis (7,2 x 7,2 km + centro da cidade no horizonte). Fontes: USGS 3DEP e NAIP (dominio publico), OpenStreetMap (ODbL).
Uso: entorno_ims.py baixa | entorno_ims.py faz   -> data/ims_entorno.npz e data/raw/ims_longe/foto.jpg"""
import json, os, sys, urllib.parse, numpy as np
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fetch as F
try: from PIL import Image
except ImportError: Image = None                                      # dentro do Blender so casa_fora e usada
CX, CY, L = 565580, 4405285, 3600; BB = [CX-L, CY-L, CX+L, CY+L]; Q = os.path.join(F.RAW, "ims_longe"); LA, LO = 39.7950, -86.2340


def baixa():
    os.makedirs(Q, exist_ok=True); n = 4; w = 2*L/n
    def foto(ij):
        i, j = ij; nm = f"ims_longe/naip_{i}_{j}.tif"
        if os.path.exists(os.path.join(F.RAW, nm)): return
        b = [BB[0]+i*w, BB[1]+j*w, BB[0]+(i+1)*w, BB[1]+(j+1)*w]
        for k in range(4):
            try: F.export(F.NAIP[k % 2], nm, b, (1000, 1000), bandIds="0,1,2", timeout=40); return
            except Exception as e: er = e
        print("falhou", nm, repr(er))
    def dem():
        if not os.path.exists(os.path.join(Q, "dem.tif")): F.export("https://elevation.nationalmap.gov/arcgis/rest/services/3DEPElevation/ImageServer", "ims_longe/dem.tif", BB, (900, 900), pixelType="F32", interpolation="RSP_BilinearInterpolation")
    def osm(nm, q):
        if os.path.exists(os.path.join(Q, nm)): return
        for h in ("https://overpass-api.de/api/interpreter", "https://overpass.kumi.systems/api/interpreter"):
            try: b = F.get(h, urllib.parse.urlencode({"data": q}).encode()); json.loads(b); F.save("ims_longe/"+nm, b); return
            except Exception as e: print("falhou", nm, h, repr(e)[:150])
    dl, dm = L/111000, L/85400; cx = f"({LA-dl},{LO-dm},{LA+dl},{LO+dm})"
    with ThreadPoolExecutor(5) as ex:
        fs = [ex.submit(foto, (i, j)) for i in range(n) for j in range(n)]+[ex.submit(dem), ex.submit(osm, "predios.json", f'[out:json][timeout:120];way["building"]{cx};out tags geom;'),
              ex.submit(osm, "centro.json", '[out:json][timeout:120];(way["building"]["height"](39.755,-86.180,39.785,-86.140);way["building"]["building:levels"](39.755,-86.180,39.785,-86.140););out tags geom;')]
        for f in fs: f.result()


def alt(t, area, casa):
    try: h = float(str(t.get("height", "")).replace("m", "").split()[0])
    except (ValueError, IndexError): h = 0
    try: h = h or 3.7*float(t.get("building:levels", 0) or 0)
    except ValueError: pass
    return h or (3.1 if casa else 5.5 if area < 900 else 8.)


def casa_fora(m, TR):
    """Casa de bairro: a mais de 110 m da pista e do lado de fora do oval."""
    a, c = TR[::3], np.roll(TR[::3], -1, 0); cz = (a[:, 1] > m[1]) != (c[:, 1] > m[1]); d = c[:, 1]-a[:, 1]; x = (c[:, 0]-a[:, 0])*(m[1]-a[:, 1])/np.where(d == 0, 1e-9, d)+a[:, 0]
    return np.hypot(*(TR-m).T).min() > 110 and (cz & (m[0] < x)).sum() % 2 == 0


def faz():
    from scipy import ndimage as nd
    I = np.zeros((4000, 4000, 3), "u1")                                # linha 0 = norte
    for i in range(4):
        for j in range(4): I[(3-j)*1000:(4-j)*1000, i*1000:(i+1)*1000] = np.asarray(Image.open(os.path.join(Q, f"naip_{i}_{j}.tif")).convert("RGB"))
    Image.fromarray(I).save(os.path.join(F.ROOT, "data/raw/ims_longe/foto.jpg"), quality=86)
    z = np.asarray(Image.open(os.path.join(Q, "dem.tif")))[::-1].astype("f4"); f = I[::-1].astype("f4"); r, g, b = (nd.uniform_filter(f[..., k], 5) for k in range(3)); v = (r+g+b)/3; rug = nd.uniform_filter(f.mean(2)**2, 9)-nd.uniform_filter(f.mean(2), 9)**2
    print("brilho", np.percentile(v, (5, 25, 50, 75, 95)).round(), "g-r", np.percentile(g-r, (5, 50, 95)).round(1), "rug", np.percentile(rug, (25, 50, 75)).round())
    liso = nd.uniform_filter(rug, 15) < 60                             # agua e asfalto liso
    mato = (v < 101) & (g > r-1) & ~liso; mato = nd.binary_opening(nd.binary_closing(mato, iterations=1), iterations=1)
    c8 = np.add.reduceat(np.add.reduceat(mato.astype("f4"), np.arange(0, 4000, 4), 0), np.arange(0, 4000, 4), 1)/16    # 7,2 m por celula
    import struct; tb = open(os.path.join(F.ROOT, "game/pistas/ims/ims.trk"), "rb").read(); n_ = struct.unpack("<i", tb[4:8])[0]; TR = np.frombuffer(tb, "<f4", n_*4, 80).reshape(n_, 4)[::8, :2]+np.array(struct.unpack("<2d", tb[24:40]))
    casas, V, NP, H = [], [], [], []; bb = json.load(open(os.path.join(F.RAW, "extent.json")))["bbox"]
    for nm in ("predios", "centro"):
        for e in json.load(open(os.path.join(Q, nm+".json"), encoding="utf-8"))["elements"]:
            t = e["tags"]; p = np.array([F.utm16(k["lat"], k["lon"]) for k in e["geometry"]][:-1]); m = p.mean(0)
            if len(p) < 3: continue
            a = np.sum(p[:, 0]*np.roll(p[:, 1], -1)-np.roll(p[:, 0], -1)*p[:, 1])/2; p = p if a > 0 else p[::-1]; a = abs(a); casa = a < 330 and nm == "predios"; h = alt(t, a, casa); d = np.hypot(m[0]-CX, m[1]-CY)
            if bb[0] < m[0] < bb[2] and bb[1] < m[1] < bb[3] and not (casa and casa_fora(m, TR)): continue                 # perto da pista quem faz e track.py
            if a < 45 or (casa and d > 2700) or (nm == "centro" and h < 22): continue
            if casa:
                k = np.roll(p, -1, 0)-p; k = k[np.hypot(*k.T).argmax()]; u = k/np.hypot(*k); w = np.array([-u[1], u[0]]); x, y = p@u, p@w; l, q = np.ptp(x), np.ptp(y); o = u*(x.min()+l/2)+w*(y.min()+q/2)
                if q > l: l, q, u = q, l, w
                casas.append((*(o-[CX, CY]), l, q, np.arctan2(u[1], u[0]), h))
            else: V.append(p-[CX, CY]); NP.append(len(p)); H.append(h)
    np.savez_compressed(os.path.join(F.ROOT, "data/ims_entorno.npz"), z=z[::2, ::2], mato=(c8*255).astype("u1"), casas=np.array(casas, "f4"), pontos=np.vstack(V).astype("f4"), np=np.array(NP, "i4"), alt=np.array(H, "f4"), centro=np.array([CX, CY, L], float), bb=np.array(bb, float))
    print("casas", len(casas), "predios", len(NP), "mais alto", max(H), "mato %.0f%%" % (mato.mean()*100)); o = f[::-1]*.7; o[mato[::-1]] = o[mato[::-1]]*.4+[0, 110, 0]; Image.fromarray(o.astype("u1")).resize((1300, 1300)).save(os.path.join(F.ROOT, "build/tmp/ims_ent.png")); Image.fromarray(o[2600:3300, 2600:3300].astype("u1")).save(os.path.join(F.ROOT, "build/tmp/ims_ent2.png"))


if __name__ == "__main__": {"baixa": baixa, "faz": lambda: faz()}[sys.argv[1]]()
