"""Baixa os dados reais de St. Petersburg para data/raw/stpete. Mesmas fontes de Indianapolis (OSM ODbL; USGS dominio publico).
UTM 17N / NAD83 (EPSG:26917), metros. Uso: fetch_stpete.py [osm dem naip lidar]"""
import json, math, os, sys, urllib.parse
from concurrent.futures import ThreadPoolExecutor
import fetch as F
F.RAW = RAW = os.path.join(F.ROOT, "data", "raw", "stpete"); F.S, F.W, F.N, F.E = S, W, N, E = 27.7615, -82.6425, 27.7765, -82.6215
utm17 = lambda lat, lon: F.utm16(lat, lon-6)          # a formula usa o meridiano -87; o da zona 17 e -81


def export(svc, name, b, px, **k):
    q = dict(bbox=",".join(map(str, b)), bboxSR=26917, imageSR=26917, size=f"{px[0]},{px[1]}", format="tiff", f="image", **k); err = None
    for _ in range(4):
        try:
            blob = F.get(svc+"/exportImage?"+urllib.parse.urlencode(q), timeout=40); assert blob[:2] in (b"II", b"MM"), blob[:200]; F.save(name, blob); return
        except Exception as ex: err = ex
    print("  ERRO", name, repr(err))


x0, y0 = utm17(S, W); x1, y1 = utm17(N, E); B = [math.floor(x0/10)*10, math.floor(y0/10)*10, math.ceil(x1/10)*10, math.ceil(y1/10)*10]
if __name__ == "__main__":
    json.dump({"epsg": 26917, "bbox": B}, open(os.path.join(RAW, "extent.json"), "w")); w, h = B[2]-B[0], B[3]-B[1]; print("extensao", B, w, h)
    def lidar():
        q = urllib.parse.urlencode(dict(datasets="Lidar Point Cloud (LPC)", bbox=f"{W},{S},{E},{N}", max=60, outputFormat="JSON")); d = json.loads(F.get("https://tnmaccess.nationalmap.gov/api/v1/products?"+q))
        json.dump(d, open(os.path.join(RAW, "lidar.json"), "w")); [print("  laser", i["title"], i.get("publicationDate"), round((i.get("sizeInBytes") or 0)/1e6), "MB", i["downloadURL"]) for i in d["items"]]
    def naip():
        n, m = 4, 4; j = [(i, k) for i in range(n) for k in range(m)]; a, b = w/n, h/m
        with ThreadPoolExecutor(4) as ex: list(ex.map(lambda q: export(F.NAIP[(q[0]+q[1]) % 2], f"naip_{q[0]}_{q[1]}.tif", [B[0]+q[0]*a, B[1]+q[1]*b, B[0]+(q[0]+1)*a, B[1]+(q[1]+1)*b], (round(a/.3), round(b/.3)), bandIds="0,1,2"), j))
    J = dict(osm=F.osm, naip=naip, lidar=lidar, dem=lambda: export("https://elevation.nationalmap.gov/arcgis/rest/services/3DEPElevation/ImageServer", "dem.tif", B, (w, h), pixelType="F32", interpolation="RSP_BilinearInterpolation"))
    for k in sys.argv[1:] or J:
        try: J[k]()
        except Exception as ex: print("  ERRO", k, repr(ex))
