"""Baixa os dados publicos de uma pista dos EUA para data/raw/<pista>: OSM (ODbL), NAIP, 3DEP e lista do laser (USGS, dominio publico).
Uso: fetch_pista.py <pista> [osm dem naip lidar]. Coordenadas em UTM NAD83 da zona da tabela."""
import json, math, os, sys
PISTAS = {"longbeach": (33.7585, -118.2005, 33.7705, -118.1815, 11)}       # S, W, N, E, zona UTM
nome = sys.argv[1]; S, W, N, E, Z = PISTAS[nome]
import fetch as F, fetch_stpete as T
F.RAW = T.RAW = RAW = os.path.join(F.ROOT, "data", "raw", nome); os.makedirs(RAW, exist_ok=True); F.S, F.W, F.N, F.E = S, W, N, E; EPSG = 26900+Z
utm = lambda lat, lon: F.utm16(lat, lon-87+(183-6*Z))                       # a formula usa o meridiano -87
x0, y0 = utm(S, W); x1, y1 = utm(N, E); B = [math.floor(x0/10)*10, math.floor(y0/10)*10, math.ceil(x1/10)*10, math.ceil(y1/10)*10]; w, h = B[2]-B[0], B[3]-B[1]


def export(svc, arq, b, px, **k):
    q = dict(bbox=",".join(map(str, b)), bboxSR=EPSG, imageSR=EPSG, size=f"{px[0]},{px[1]}", format="tiff", f="image", **k); err = None
    for _ in range(4):
        try:
            blob = F.get(svc+"/exportImage?"+T.urllib.parse.urlencode(q), timeout=40); assert blob[:2] in (b"II", b"MM"), blob[:200]; F.save(arq, blob); return
        except Exception as ex: err = ex
    print("  ERRO", arq, repr(err))


def lidar():
    q = T.urllib.parse.urlencode(dict(datasets="Lidar Point Cloud (LPC)", bbox=f"{W},{S},{E},{N}", max=80, outputFormat="JSON")); d = json.loads(F.get("https://tnmaccess.nationalmap.gov/api/v1/products?"+q)); json.dump(d, open(os.path.join(RAW, "lidar.json"), "w"))
    for i in d["items"]: print("  laser", i["title"][:90], i.get("publicationDate"), round((i.get("sizeInBytes") or 0)/1e6), "MB")


def naip():
    n = 4; a, b = w/n, h/n; j = [(i, k) for i in range(n) for k in range(n) if not os.path.exists(os.path.join(RAW, f"naip_{i}_{k}.tif"))]      # so o que falta
    with T.ThreadPoolExecutor(4) as ex: list(ex.map(lambda q: export(F.NAIP[1], f"naip_{q[0]}_{q[1]}.tif", [B[0]+q[0]*a, B[1]+q[1]*b, B[0]+(q[0]+1)*a, B[1]+(q[1]+1)*b], (round(a/.3), round(b/.3)), bandIds="0,1,2"), j))


if __name__ == "__main__":
    json.dump({"epsg": EPSG, "bbox": B}, open(os.path.join(RAW, "extent.json"), "w")); print("extensao", B, w, h)
    J = dict(osm=F.osm, naip=naip, lidar=lidar, dem=lambda: export("https://elevation.nationalmap.gov/arcgis/rest/services/3DEPElevation/ImageServer", "dem.tif", B, (w, h), pixelType="F32", interpolation="RSP_BilinearInterpolation"))
    for k in sys.argv[2:] or J:
        try: J[k]()
        except Exception as ex: print("  ERRO", k, repr(ex)[:300])
