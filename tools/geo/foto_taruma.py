"""Foto aerea do autodromo so para MEDIR (nao entra no jogo nem no repositorio): build/tmp/foto_taruma.png, 0,25 m por pixel na malha local de bake_taruma."""
import io, math, os, sys, urllib.request, numpy as np
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); LAT0, LON0 = -30.0486, -51.0190; KY = 110850.; KX = 111320*math.cos(math.radians(LAT0))
X0, Y0, X1, Y1, P, Z = -560, -520, 560, 460, .25, 19
def tx(lo): return (lo+180)/360*2**Z*256
def ty(la): return (1-np.arcsinh(np.tan(np.radians(la)))/np.pi)/2*2**Z*256
def main():
    a, b = int(tx(LON0+X0/KX)//256), int(tx(LON0+X1/KX)//256); c, d = int(ty(LAT0+Y1/KY)//256), int(ty(LAT0+Y0/KY)//256); M = np.zeros(((d-c+1)*256, (b-a+1)*256, 3), "u1")
    def g(k):
        i, j = k; u = f"https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{Z}/{j}/{i}"
        for _ in range(3):
            try: return k, np.array(Image.open(io.BytesIO(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=20).read())).convert("RGB"))
            except OSError as e: er = e
        print(k, er); return k, 0
    ks = [(i, j) for i in range(a, b+1) for j in range(c, d+1)]; print("blocos", len(ks))
    with ThreadPoolExecutor(8) as ex:
        for (i, j), t in ex.map(g, ks): M[(j-c)*256:(j-c+1)*256, (i-a)*256:(i-a+1)*256] = t
    from scipy.ndimage import map_coordinates
    xs = np.arange(X0, X1, P)+P/2; ys = np.arange(Y1, Y0, -P)-P/2; u = tx(LON0+xs/KX)-a*256-.5; v = ty(LAT0+ys/KY)-c*256-.5; V, U = np.meshgrid(v, u, indexing="ij")
    O = np.dstack([map_coordinates(M[..., q].astype("f4"), [V, U], order=1) for q in range(3)]); Image.fromarray(np.clip(O, 0, 255).astype("u1")).save(os.path.join(R, "build/tmp/foto_taruma.png")); print(O.shape)
if __name__ == "__main__": main()
