"""Arvores escaneadas do Poly Haven (CC0), versao 2K -> build/polyhaven/arvores/<nome>. Confere tamanho e md5 de cada arquivo."""
import hashlib, json, os, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); D = os.path.join(R, "build/polyhaven/arvores"); H = {"User-Agent": "Mozilla/5.0"}
def abre(u): return urllib.request.urlopen(urllib.request.Request(u, headers=H), timeout=60)
def baixa(a):
    url, rel, tam, md5, base = a; p = os.path.normpath(os.path.join(base, rel)); assert p.startswith(os.path.normpath(base)+os.sep) and url.startswith("https://dl.polyhaven.org/"), (url, rel)
    if os.path.exists(p) and os.path.getsize(p) == tam: return 0
    os.makedirs(os.path.dirname(p), exist_ok=True); h = hashlib.md5()
    with abre(url) as r, open(p+".parte", "wb") as f:
        while b := r.read(1 << 20): f.write(b); h.update(b)
    assert h.hexdigest() == md5, rel; os.replace(p+".parte", p); return tam
if __name__ == "__main__":
    L = []
    for n in sys.argv[1:] or ["jacaranda_tree", "pine_sapling_medium", "tree_small_02", "island_tree_02"]:
        g = json.load(abre("https://api.polyhaven.com/files/"+n))["gltf"]["2k"]["gltf"]; b = os.path.join(D, n); L.append((g["url"], n+".gltf", g["size"], g["md5"], b)); L += [(v["url"], k, v["size"], v["md5"], b) for k, v in g["include"].items()]
    with ThreadPoolExecutor(6) as e: print("baixado %.0f MB em %d arquivos" % (sum(e.map(baixa, L))/1e6, len(L)))
