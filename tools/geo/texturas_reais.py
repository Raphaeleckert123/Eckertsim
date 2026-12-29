"""Texturas fotografadas (Poly Haven, CC0, originais 8K em build/polyhaven) -> game/pistas/comum/texturas/real_*.jpg em 4K e o muro de Taruma.
O brilho medio e igualado ao que o jogo ja usava: muda o detalhe, nao a cor da pista."""
import os, sys, numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); Image.MAX_IMAGE_PIXELS = None
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); O, D = os.path.join(R, "build/polyhaven"), os.path.join(R, "game/pistas")
lin = lambda a: np.where(a <= .04045, a/12.92, ((a+.055)/1.055)**2.4).astype("f4"); srgb = lambda a: np.where(a <= .0031308, a*12.92, 1.055*np.maximum(a, 1e-6)**(1/2.4)-.055)
def le(n, q): im = Image.open(os.path.join(O, n+".jpg")); im.draft("RGB", (q, q)); return np.asarray(im.convert("RGB").resize((q, q), Image.LANCZOS), "f4")/255
def grava(n, a): Image.fromarray((np.clip(a, 0, 1)*255+.5).astype("u1")).save(os.path.join(D, "comum" if n.startswith("real_") else "taruma", "texturas", n), **({"quality": 91, "subsampling": 0} if n.endswith("jpg") else {}))
def asfalto():
    v = lin(np.asarray(Image.open(os.path.join(D, "tar_asf.png")).convert("RGB"), "f4")/255); a = lin(le("asphalt_track_Diffuse", 4096)); r = a/a.mean((0, 1)); r = 1+(r-1)*min(1.6, v.std()/v.mean()/r.std()); grava("real_asf.jpg", srgb(np.maximum(r, .05)*v.mean((0, 1)))); grava("real_asf_n.jpg", le("asphalt_track_nor_gl", 4096)); print("asfalto", v.mean((0, 1)))
def grama(): grava("real_grama.jpg", le("sparse_grass_Diffuse", 4096)); grava("real_grama_n.jpg", le("sparse_grass_nor_gl", 4096))
def terra(): grava("real_terra.jpg", le("gravel_floor_04_Diffuse", 2048)); grava("real_terra_n.jpg", le("gravel_floor_04_nor_gl", 2048))
def muro():
    import texturas_taruma as T
    T.concreto(); m = lin(np.asarray(Image.open(os.path.join(D, "tar_muro.png")).convert("RGB").resize((4096, 1024), Image.BICUBIC), "f4")/255); c = lin(le("concrete_wall_008_Diffuse", 1024)); c = c/c.mean((0, 1)); grava("tar_muro.png", srgb(m*np.tile(1+(c-1)*1.3, (1, 4, 1)).clip(.3, 1.8)))      # 2 m por repeticao
if __name__ == "__main__": {"asfalto": asfalto, "grama": grama, "terra": terra, "muro": muro}[sys.argv[1]]()
