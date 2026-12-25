"""Asfalto, grama e terra em 8K para o motor proprio -> build/tex8k (fora do repositorio: sao grandes; sem elas o motor usa as de 4K)."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import texturas_reais as t
from concurrent.futures import ThreadPoolExecutor
t.Image.MAX_IMAGE_PIXELS = None; D = os.path.join(t.R, "build/tex8k"); os.makedirs(D, exist_ok=True); ref = t.D
def media(n): a = t.np.asarray(t.Image.open(os.path.join(ref, n)).convert("RGB").resize((512, 512), t.Image.BOX), "f4")/255; return t.lin(a).mean((0, 1))
def cor(o, n):                      # mesma cor media da versao de 4K, faixa a faixa para caber na memoria
    im = t.Image.open(os.path.join(t.O, o+".jpg")).convert("RGB"); p = t.np.asarray(im.resize((512, 512), t.Image.BOX), "f4")/255; k = media(n)/t.lin(p).mean((0, 1)); x = t.np.arange(256, dtype="f4")/255
    lut = [int(round(255*float(v))) for c in range(3) for v in t.np.clip(t.srgb(t.lin(x)*k[c]), 0, 1)]; im.point(lut).save(os.path.join(D, n), quality=94, subsampling=0); print(n, im.size, "ganho", k.round(3))
def relevo(o, n): t.Image.open(os.path.join(t.O, o+".jpg")).convert("RGB").save(os.path.join(D, n), quality=95, subsampling=0); print(n)
if __name__ == "__main__":
    L = [(cor, "asphalt_track_Diffuse", "real_asf.jpg"), (cor, "sparse_grass_Diffuse", "real_grama.jpg"), (cor, "gravel_floor_04_Diffuse", "real_terra.jpg"), (relevo, "asphalt_track_nor_gl", "real_asf_n.jpg"), (relevo, "sparse_grass_nor_gl", "real_grama_n.jpg"), (relevo, "gravel_floor_04_nor_gl", "real_terra_n.jpg")]
    with ThreadPoolExecutor(3) as e: list(e.map(lambda a: a[0](*a[1:]), L))
