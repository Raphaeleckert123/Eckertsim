"""Baixa os dados reais de Indianapolis (IMS) para data/raw.

Fontes: OpenStreetMap (ODbL, exige credito), USGS 3DEP (dominio publico),
USGS NAIP (dominio publico). Tudo em UTM 16N / NAD83 (EPSG:26916), metros.
"""
import json, math, os, sys, time, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
RAW = os.path.join(ROOT, "data", "raw")
UA = {"User-Agent": "track-geodata-fetch/1.0"}
S, W, N, E = 39.7830, -86.2460, 39.8070, -86.2220


def utm16(lat, lon):
    a, f, k0 = 6378137.0, 1 / 298.257222101, 0.9996
    e2 = f * (2 - f); ep2 = e2 / (1 - e2)
    p, l = math.radians(lat), math.radians(lon + 87.0)
    s, c, t = math.sin(p), math.cos(p), math.tan(p)
    n = a / math.sqrt(1 - e2 * s * s); T = t * t; C = ep2 * c * c; A = l * c
    m = a * ((1 - e2/4 - 3*e2**2/64 - 5*e2**3/256) * p
             - (3*e2/8 + 3*e2**2/32 + 45*e2**3/1024) * math.sin(2*p)
             + (15*e2**2/256 + 45*e2**3/1024) * math.sin(4*p)
             - (35*e2**3/3072) * math.sin(6*p))
    x = k0*n*(A + (1-T+C)*A**3/6 + (5-18*T+T*T+72*C-58*ep2)*A**5/120) + 500000
    y = k0*(m + n*t*(A*A/2 + (5-T+9*C+4*C*C)*A**4/24
                     + (61-58*T+T*T+600*C-330*ep2)*A**6/720))
    return x, y


def get(url, data=None, timeout=240):
    with urllib.request.urlopen(urllib.request.Request(url, data=data, headers=UA), timeout=timeout) as r:
        return r.read()


def save(name, blob):
    with open(os.path.join(RAW, name), "wb") as fh:
        fh.write(blob)
    print(f"  {name}: {len(blob)/1e6:.2f} MB")


def export(service, name, bbox, px, timeout=240, **extra):
    q = dict(bbox=",".join(map(str, bbox)), bboxSR=26916, imageSR=26916,
             size=f"{px[0]},{px[1]}", format="tiff", f="image", **extra)
    blob = get(service + "/exportImage?" + urllib.parse.urlencode(q), timeout=timeout)
    if blob[:2] not in (b"II", b"MM"):
        raise RuntimeError(f"{name}: resposta nao e TIFF: {blob[:300]!r}")
    save(name, blob)


def osm():
    q = f"""[out:json][timeout:120];(
      way["highway"="raceway"]({S},{W},{N},{E});
      relation["highway"="raceway"]({S},{W},{N},{E});
      way["leisure"="track"]({S},{W},{N},{E});
      way["building"]({S},{W},{N},{E});
      way["barrier"]({S},{W},{N},{E});
      way["highway"]({S},{W},{N},{E});
      way["natural"]({S},{W},{N},{E});
      way["golf"]({S},{W},{N},{E});
    );out body geom;"""
    err = None
    for host in ("https://overpass-api.de/api/interpreter", "https://overpass.kumi.systems/api/interpreter"):
        try:
            blob = get(host, urllib.parse.urlencode({"data": q}).encode())
            json.loads(blob); save("osm.json", blob); return
        except Exception as ex:
            err = ex; print("  falhou", host, ex)
    raise err


NAIP = [f"https://imagery.nationalmap.gov/arcgis/rest/services/{x}/ImageServer" for x in ("USGSNAIPPlus", "USGSNAIPImagery")]


def naip(bbox, res=0.6, n=4, m=6):
    """Baixa em n x m blocos pequenos, alinhados ao pixel, alternando os dois servicos do USGS."""
    w, h = (bbox[2]-bbox[0])/n, (bbox[3]-bbox[1])/m

    def one(ij):
        i, j = ij
        name = f"naip4x6_{i}_{j}.tif"
        if os.path.exists(os.path.join(RAW, name)):
            return None
        b = [bbox[0]+i*w, bbox[1]+j*h, bbox[0]+(i+1)*w, bbox[1]+(j+1)*h]
        for k in range(4):
            try:
                export(NAIP[k % 2], name, b, (round(w/res), round(h/res)), bandIds="0,1,2", timeout=20)
                return None
            except Exception as ex:
                err = f"{name}: {ex!r}"
                time.sleep(1 + k)
        return err

    with ThreadPoolExecutor(4) as ex:
        bad = [r for r in ex.map(one, [(i, j) for j in range(m) for i in range(n)]) if r]
    if bad:
        raise RuntimeError("; ".join(bad))


def main():
    os.makedirs(RAW, exist_ok=True)
    x0, y0 = utm16(S, W); x1, y1 = utm16(N, E)
    bbox = [math.floor(x0/10)*10, math.floor(y0/10)*10, math.ceil(x1/10)*10, math.ceil(y1/10)*10]
    w, h = bbox[2]-bbox[0], bbox[3]-bbox[1]
    json.dump({"epsg": 26916, "bbox": bbox}, open(os.path.join(RAW, "extent.json"), "w"))
    print("extensao", bbox, w, "x", h, "m")
    jobs = {
        "osm": osm,
        "dem": lambda: export("https://elevation.nationalmap.gov/arcgis/rest/services/3DEPElevation/ImageServer",
                              "dem_1m.tif", bbox, (w, h), pixelType="F32", interpolation="RSP_BilinearInterpolation"),
        "naip": lambda: naip(bbox),
    }
    bad = 0
    for k in (sys.argv[1:] or jobs):
        print(k)
        try: jobs[k]()
        except Exception as ex: bad += 1; print("  ERRO", repr(ex))
    sys.exit(bad)


if __name__ == "__main__":
    main()
