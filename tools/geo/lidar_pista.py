"""Nuvem de pontos a laser no corredor de uma pista -> data/raw/<pista>/laser.npz (x, y, z em metros a partir do canto do extent; intensidade, classe, retorno, linha de voo).
Fonte: USGS 3DEP (dominio publico) em EPT. Uso: lidar_pista.py <pista> [raio] [lista]"""
import json, math, os, struct, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from fetch import RAW, ROOT, utm16
from lidar import get
FONTES = {"longbeach": ("CA_LosAngeles_1_B23", 30), "stpete": ("FL_Peninsular_Pinellas_2018", -6)}      # conjunto e graus ate o meridiano da zona 16


def main():
    nome = sys.argv[1]; raio = float(sys.argv[2]) if len(sys.argv) > 2 else 90.; conj, giro = FONTES[nome]; base = f"https://s3-us-west-2.amazonaws.com/usgs-lidar-public/{conj}/"; D = os.path.join(RAW, nome, "laser"); os.makedirs(D, exist_ok=True)
    E = json.load(open(os.path.join(RAW, nome, "extent.json")))["bbox"]; d = np.load(os.path.join(ROOT, "data", nome, "pista.npz")); q = d["q"][::8]+d["org"][:2]+E[:2]
    la, lo = np.full(len(q), 33.76 if nome == "longbeach" else 27.77), np.full(len(q), -118.19 if nome == "longbeach" else -82.63)
    for _ in range(6):
        for i in range(len(q)): X, Y = utm16(la[i], lo[i]+giro); la[i] += (q[i, 1]-Y)/110900.; lo[i] += (q[i, 0]-X)/(111320.*math.cos(math.radians(la[i])))
    R = 6378137.; M = np.c_[R*np.radians(lo), R*np.log(np.tan(np.pi/4+np.radians(la)/2))]; esc = 1/math.cos(math.radians(la[0])); b = json.loads(get(base+"ept.json"))["bounds"]; W = b[3]-b[0]; H = {}; sel = []
    perto = lambda k: (lambda n, x, y, w: np.hypot(np.maximum(abs(M[:, 0]-b[0]-(x+.5)*w)-w/2, 0), np.maximum(abs(M[:, 1]-b[1]-(y+.5)*w)-w/2, 0)).min() < raio*esc)(k[0], k[1], k[2], W/2**k[0])
    todo = [(0, 0, 0, 0)]; nm = lambda k: "-".join(map(str, k))
    while todo:
        with ThreadPoolExecutor(12) as ex: L = list(ex.map(lambda k: json.loads(get(f"{base}ept-hierarchy/{nm(k)}.json")), todo))
        prox = []
        for ini, f in zip(todo, L):
            pil = [ini]
            while pil:
                k = pil.pop(); c = f.get(nm(k))
                if c is None or not perto(k): continue
                if c == -1: prox.append(k); continue
                H[k] = c; n, x, y, z = k; pil += [(n+1, 2*x+i, 2*y+j, 2*z+m) for i in (0, 1) for j in (0, 1) for m in (0, 1)]
        todo = prox
    sel = [k for k in H if H[k] > 0 and k[0] >= 8]; print(nome, len(sel), "blocos", round(sum(H[k] for k in sel)/1e6, 1), "milhoes de pontos, nivel", max(k[0] for k in sel))
    if "lista" in sys.argv: return
    def um(k):
        f = os.path.join(D, nm(k)+".laz")
        if not os.path.exists(f): a = get(f"{base}ept-data/{nm(k)}.laz"); open(f+".tmp", "wb").write(a); os.replace(f+".tmp", f)
        return os.path.getsize(f)
    with ThreadPoolExecutor(12) as ex: print("baixados", round(sum(ex.map(um, sel))/1e6), "MB")
    env = dict(os.environ, LAZ_GRAUS=str(giro)); arq = [nm(k)+".laz" for k in sel]
    def dec(i): o = os.path.join(D, f"p{i}.bin"); return subprocess.run([os.path.join(ROOT, "build/laz_pista.exe"), str(E[0]), str(E[1]), "0", o, *arq[i::4]], cwd=D, capture_output=True, text=True, env=env), o
    with ThreadPoolExecutor(4) as ex: res = list(ex.map(dec, range(4)))
    cols = [[] for _ in range(7)]; ruim = []
    for r, o in res:
        ruim += [l.split(': ')[1].strip() for l in r.stderr.splitlines() if 'NAO CONFERE' in l]
        if r.returncode and not all('NAO CONFERE' in l for l in r.stderr.splitlines() if l.strip()): raise SystemExit(r.stderr[-1500:])
        a = open(o, "rb").read(); m = struct.unpack("<I", a[:4])[0]; p = 4
        for c, t in zip(cols, ("<f4", "<f4", "<f4", "<u2", "u1", "u1", "<u2")): c.append(np.frombuffer(a, t, m, p)); p += m*np.dtype(t).itemsize
        os.remove(o)
    if ruim: print("cabecalho nao confere em", ruim)
    if len(ruim) > .02*len(sel): raise SystemExit("blocos demais sem conferir")
    cols = [np.concatenate(c) for c in cols]; Q = q-E[:2]; from scipy.spatial import cKDTree; ok = cKDTree(Q).query(np.c_[cols[0], cols[1]], distance_upper_bound=raio)[0] < raio; cols = [c[ok] for c in cols]
    np.savez(os.path.join(RAW, nome, "laser.npz"), **dict(zip("xyzicrs", cols))); z = cols[2]; dem = np.load(os.path.join(ROOT, "data", nome, "dem.npy")); s = cols[4] == 2; dz = z[s]-dem[cols[1][s].astype(int).clip(0, dem.shape[0]-1), cols[0][s].astype(int).clip(0, dem.shape[1]-1)]
    print(len(z), "pontos no corredor; chao contra o relevo de 1 m: mediana", np.median(dz).round(3), "desvio", np.percentile(abs(dz), 68).round(3), "classes", dict(zip(*[v.tolist() for v in np.unique(cols[4], return_counts=True)])))


if __name__ == "__main__": main()
