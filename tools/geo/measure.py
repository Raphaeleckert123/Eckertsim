"""Mede o oval real: une os trechos do OSM e corta perfis transversais no DEM.
Uso: blender -b --factory-startup -P tools/geo/measure.py   (usa o numpy do Blender)"""
import json, os, struct, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fetch import RAW, utm16

OVAL = [51308226, 588780333, 588780334, 588780332, 588780335, 588780343,
        588780345, 588780347, 588780349, 588780351]


def read_dem():
    b = open(os.path.join(RAW, "dem_1m.tif"), "rb").read()
    e = "<" if b[:2] == b"II" else ">"
    o = struct.unpack(e+"I", b[4:8])[0]; tag = {}
    for i in range(struct.unpack(e+"H", b[o:o+2])[0]):
        t, ty, c, v = struct.unpack(e+"HHII", b[o+2+i*12:o+14+i*12]); tag[t] = (c, v)
    W, H, T = tag[256][1], tag[257][1], tag[322][1]
    c, v = tag[324]; off = struct.unpack(f"{e}{c}I", b[v:v+4*c])
    nx = -(-W//T); out = np.zeros((-(-H//T)*T, nx*T), "f4")
    for k, p in enumerate(off):
        r, q = divmod(k, nx)
        out[r*T:r*T+T, q*T:q*T+T] = np.frombuffer(b, e+"f4", T*T, p).reshape(T, T)
    return out[:H, :W]


def oval():
    ways = {x["id"]: x for x in json.load(open(os.path.join(RAW, "osm.json"), encoding="utf-8"))["elements"] if x["type"] == "way"}
    left = [[utm16(g["lat"], g["lon"]) for g in ways[i]["geometry"]] for i in OVAL]
    line = left.pop(0); gaps = []
    while left:
        d = [np.hypot(w[0][0]-line[-1][0], w[0][1]-line[-1][1]) for w in left]
        k = int(np.argmin(d)); gaps.append(round(float(d[k]), 2)); w = left.pop(k)
        line += w[1:] if d[k] < .01 else w
    gaps.append(round(float(np.hypot(line[0][0]-line[-1][0], line[0][1]-line[-1][1])), 2))
    p = np.array(line)
    return p[np.r_[True, np.hypot(*np.diff(p, axis=0).T) > .01]], gaps


def resample(p, step):
    if np.hypot(*(p[0]-p[-1])) > .01: p = np.vstack([p, p[:1]])
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
    n = round(s[-1]/step); q = np.arange(n)*s[-1]/n
    return np.c_[np.interp(q, s, p[:, 0]), np.interp(q, s, p[:, 1])], s[-1]


if __name__ == "__main__":
    dem = read_dem(); x0, y0, x1, y1 = json.load(open(os.path.join(RAW, "extent.json")))["bbox"]
    print("DEM", dem.shape, "min/max", dem.min(), dem.max())

    def z(x, y):
        c, r = x-x0-.5, y1-y-.5; i, j = np.floor(c).astype(int), np.floor(r).astype(int); a, b = c-i, r-j
        return (dem[j, i]*(1-a)+dem[j, i+1]*a)*(1-b)+(dem[j+1, i]*(1-a)+dem[j+1, i+1]*a)*b

    p, gaps = oval(); q, L = resample(p, 5.0)
    print("emendas (m)", gaps); print(f"comprimento {L:.1f} m  (oficial 2,5 mi = 4023,4 m)")
    k = 8; a = np.roll(q, k, 0); b = np.roll(q, -k, 0)
    t = b-a; t /= np.hypot(*t.T)[:, None]; n = np.c_[-t[:, 1], t[:, 0]]
    la, lb, lc = np.hypot(*(q-a).T), np.hypot(*(b-q).T), np.hypot(*(b-a).T)
    u, v = q-a, b-a; cur = 2*(u[:, 0]*v[:, 1]-u[:, 1]*v[:, 0])/(la*lb*lc)
    print("sentido", "anti-horario" if cur.sum() > 0 else "horario")
    off = np.arange(-16, 16.5, 1.0)
    Z = np.array([z(q[:, 0]+n[:, 0]*o, q[:, 1]+n[:, 1]*o) for o in off]).T
    m = abs(off) <= 4; bank = np.degrees(np.arctan(-np.polyfit(off[m], Z[:, m].T, 1)[0]))
    print("altitude no eixo", Z[:, 16].min().round(2), Z[:, 16].max().round(2))
    print("s(m) raio(m) inclinacao(graus)")
    for i in range(0, len(q), 20):
        print(f"{i*L/len(q):6.0f} {1/cur[i] if abs(cur[i])>3e-4 else 0:7.0f} {bank[i]:6.2f}")
    turn = cur > 1/330
    print(f"curvas: raio mediano {np.median(1/cur[turn]):.1f} m, inclinacao mediana {np.median(bank[turn]):.2f}, p90 {np.percentile(bank[turn],90):.2f}")
    print(f"retas: inclinacao mediana {np.median(bank[abs(cur)<3e-4]):.2f}")
    i = np.where(turn)[0][np.argsort(bank[turn])[len(bank[turn])//2]]
    print("perfil tipico de curva (offset + = lado interno):"); print(" ".join(f"{o:.0f}:{h-Z[i,16]:.2f}" for o, h in zip(off, Z[i])))
