"""Junta as fotos NAIP de uma pista em data/raw/<pista>/foto.png (0,3 m por ponto; y para baixo a partir do canto noroeste) e da a conversao do OSM."""
import json, os, sys
import numpy as np
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def foto(nome):
    from PIL import Image      # o Python do Blender nao tem PIL: so quem abre a foto precisa
    Image.MAX_IMAGE_PIXELS = None
    d = os.path.join(R, "data/raw", nome); f = os.path.join(d, "foto.png")
    if not os.path.exists(f):
        I = [[Image.open(f"{d}/naip_{i}_{k}.tif").convert("RGB") for i in range(4)] for k in range(4)]; w, h = I[0][0].size; o = Image.new("RGB", (4*w, 4*h)); [o.paste(I[k][i], (i*w, (3-k)*h)) for k in range(4) for i in range(4)]; o.save(f)
    return Image.open(f)


def vias(nome):
    """[(etiquetas, pontos em metros a partir do canto sudoeste da extensao)]"""
    sys.argv = ["x", nome]; import fetch_pista as F
    B = F.B; out = []
    for e in json.load(open(os.path.join(R, "data/raw", nome, "osm.json"), encoding="utf8"))["elements"]:
        if e.get("geometry"): out.append((dict(e.get("tags", {}), id=e["id"]), np.array([np.subtract(F.utm(g["lat"], g["lon"]), B[:2]) for g in e["geometry"] if g])))
    return out, B
