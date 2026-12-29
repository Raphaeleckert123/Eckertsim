"""Nuvem de pontos a laser do autodromo -> data/raw/lidar/ims.bin (formato em laz.cpp).
Fonte: USGS 3DEP, projeto IN_Central_MarionCo_2016 (dominio publico), servido em EPT. Densidade total ate PERTO m do oval e dentro dele; de la ate LONGE, so os niveis grossos.
uso: python lidar.py [lista]      lista = so mostra quantos blocos e pontos"""
import json, math, os, struct, subprocess, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from fetch import RAW, ROOT, UA
B = "https://s3-us-west-2.amazonaws.com/usgs-lidar-public/USGS_LPC_IN_Central_MarionCo_2016_LAS_2018/"
D = os.path.join(RAW, "lidar"); PERTO, LONGE, GROSSO = 230., 1000., 7


def get(u):
    for k in range(4):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=40).read()
        except Exception as ex: err = ex
    raise err


def pista():
    b = open(os.path.join(ROOT, "game/pistas/ims/ims.trk"), "rb").read(); n = struct.unpack("<i", b[4:8])[0]; org = np.array(struct.unpack("<3d", b[24:48])); return np.frombuffer(b, "<f4", n*4, 80).reshape(n, 4)[:, :2].astype(float), org


def inv(x, y):                                                      # UTM 16N -> mercator, por Newton sobre a mesma formula do fetch
    from fetch import utm16
    la, lo = np.full(np.shape(x), 39.795), np.full(np.shape(x), -86.2347)
    for _ in range(6):
        for i in range(len(la)):
            X, Y = utm16(la[i], lo[i]); la[i] += (y[i]-Y)/111035.; lo[i] += (x[i]-X)/(111320.*math.cos(math.radians(la[i])))
    R = 6378137.; return R*np.radians(lo), R*np.log(np.tan(np.pi/4+np.radians(la)/2))


def main():
    os.makedirs(D, exist_ok=True); P, org = pista(); j = json.loads(get(B+"ept.json")); b = j["bounds"]; W = b[3]-b[0]
    q = P[::16]+org[:2]; mx, my = inv(q[:, 0], q[:, 1]); M = np.c_[mx, my]; esc = np.hypot(*(M[8]-M[0]))/np.hypot(*(q[8]-q[0])); print("escala do mercator", round(esc, 4))
    A, Bp = M, np.roll(M, -1, 0)
    def dist(c):                                                    # distancia do ponto ao tracado (negativa = dentro)
        e = Bp-A; t = np.clip(((c-A)*e).sum(1)/(e**2).sum(1), 0, 1); d = np.hypot(*(c-A-e*t[:, None]).T).min(); k = (A[:, 1] > c[1]) != (Bp[:, 1] > c[1]); dentro = (c[0] < A[k, 0]+(c[1]-A[k, 1])*(Bp[k, 0]-A[k, 0])/(Bp[k, 1]-A[k, 1])).sum() % 2; return (-d if dentro else d)/esc
    todo, H, sel = ["0-0-0-0"], {}, []
    while todo:                                                     # hierarquia, um nivel de arquivos por vez
        with ThreadPoolExecutor(16) as ex: files = list(ex.map(lambda k: json.loads(get(f"{B}ept-hierarchy/{k}.json")), todo))
        for f in files: H.update({k: v for k, v in f.items() if v != -1 or k not in H})
        nxt = []; sel = []
        pilha = ["0-0-0-0"]
        while pilha:
            k = pilha.pop(); d, x, y, z = map(int, k.split("-")); w = W/2**d; c = np.array([b[0]+(x+.5)*w, b[1]+(y+.5)*w]); r = w*math.sqrt(.5)/esc; s = dist(c)
            if s-r > (PERTO if d > GROSSO else LONGE): continue
            if H.get(k) == -1: nxt.append(k); continue
            if d > GROSSO or w/esc < 2*LONGE+3000: sel.append(k)
            pilha += [f"{d+1}-{2*x+i}-{2*y+m}-{2*z+n}" for i in (0, 1) for m in (0, 1) for n in (0, 1) if f"{d+1}-{2*x+i}-{2*y+m}-{2*z+n}" in H]
        if nxt == todo: raise RuntimeError("hierarquia nao fecha")
        todo = nxt
    sel = [k for k in sel if H[k] > 0]; n = sum(H[k] for k in sel); print(len(sel), "blocos,", f"{n/1e6:.1f} milhoes de pontos, cerca de {n*11.6/1e6:.0f} MB, nivel maximo", max(int(k.split('-')[0]) for k in sel))
    if "lista" in sys.argv: return
    def one(k):
        f = os.path.join(D, k+".laz")
        if not os.path.exists(f):
            a = get(f"{B}ept-data/{k}.laz"); open(f+".tmp", "wb").write(a); os.replace(f+".tmp", f)
        return os.path.getsize(f)
    with ThreadPoolExecutor(16) as ex: print("baixados", round(sum(ex.map(one, sel))/1e6), "MB")
    rsp = [os.path.join("lidar", k+".laz") for k in sel]; bins = []
    def dec(i): o = os.path.join(D, f"p{i}.bin"); return subprocess.run([os.path.join(ROOT, "build/laz.exe"), *map(str, org), o, *rsp[i::6]], cwd=RAW, capture_output=True, text=True), o
    with ThreadPoolExecutor(6) as ex: res = list(ex.map(dec, range(6)))
    cols = [[] for _ in range(7)]
    for r, o in res:
        if r.returncode: raise SystemExit(r.stderr[-2000:])
        a = open(o, "rb").read(); m = struct.unpack("<I", a[:4])[0]; p = 4
        for c, t in zip(cols, ("<f4", "<f4", "<f4", "<u2", "u1", "u1", "<u2")): c.append(np.frombuffer(a, t, m, p)); p += m*np.dtype(t).itemsize
        os.remove(o)
    cols = [np.concatenate(c) for c in cols]; np.savez(os.path.join(RAW, "lidar_ims.npz"), **dict(zip("xyzicrs", cols))); z = cols[2]; print(len(z), "pontos; z", np.percentile(z, [0, 1, 50, 99, 100]).round(2), "classes", dict(zip(*[v.tolist() for v in np.unique(cols[4], return_counts=True)])))


if __name__ == "__main__": main()
