"""Linhas pintadas da faixa de rolagem das curvas, tiradas do brilho do laser (game/pistas/ims/texturas/faixa.png: linha 0 = afastamento 4 m, ultima = 30 m).
Os guias (s, linha da imagem 0-312) foram lidos uma vez; a posicao final e a borda asfalto/grama medida em cada estacao. Grava data/ims_linhas.json. Uso: python tools/geo/linhas_internas.py"""
import json, os, struct
import numpy as np
from PIL import Image
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); I = np.asarray(Image.open(os.path.join(R, "game/pistas/ims/texturas/faixa.png")).convert("L")).astype(float)
b = open(os.path.join(R, "game/pistas/ims/ims.trk"), "rb").read(); N = struct.unpack("<i", b[4:8])[0]; DS = struct.unpack("<f", b[12:16])[0]
# nome: (sentido da borda andando para dentro: -1 grama->asfalto, +1 asfalto->grama), guias
G = {"c1c2_fora": (-1, [(352, 85), (372, 110), (400, 122), (450, 135), (540, 142), (600, 138), (660, 122), (700, 107), (718, 104)]), "c1_dentro": (1, [(404, 207), (450, 213), (500, 216), (600, 208), (650, 198), (702, 186)]),
     "c2_fora": (-1, [(1132, 138), (1200, 133), (1300, 105), (1345, 97)]), "c2_dentro": (1, [(1148, 214), (1200, 210), (1300, 195), (1345, 170)]),
     "c3_fora": (-1, [(2308, 60), (2340, 95), (2400, 115), (2450, 130), (2550, 136), (2650, 125), (2750, 102), (2840, 101)]), "c3_dentro": (1, [(2228, 52), (2284, 115)]), "c3_dentro2": (1, [(2308, 142), (2350, 180), (2400, 195), (2500, 210), (2600, 208), (2700, 188), (2750, 179), (2842, 179)]),
     "c4_fora": (-1, [(2990, 113), (3050, 128), (3120, 140), (3200, 138), (3284, 127)]), "c4_dentro": (1, [(2882, 180), (3000, 195), (3060, 210), (3150, 217), (3220, 212), (3274, 207)])}
orig = os.path.join(R, "data/ims_faixa_original.png")
if not os.path.exists(orig): Image.fromarray(I.astype("u1")).save(orig)
I = np.asarray(Image.open(orig)).astype(float)
def curva(y, meia=26):
    """Parabola local robusta (+-52 m): a tinta e pintada em curva continua."""
    n = len(y); x = np.arange(n); r = np.zeros(n)
    for _ in range(4):
        o = np.empty(n)
        for i in range(n): a, c = max(0, i-meia), min(n, i+meia+1); u = (x[a:c]-i)/(meia+1.); w = (1-abs(u)**3)**3/(1+(r[a:c]/.5)**2); o[i] = np.polyfit(u, y[a:c], 2, w=np.sqrt(w))[2]
        r = y-o
    return o


out = {}
for nm, (sg, g) in G.items():
    g = np.array(g, float); i = np.arange(int(np.ceil(g[0, 0]/DS)), int(g[-1, 0]/DS)+1); c = np.interp(i*DS, g[:, 0], g[:, 1])/312*104; r = []
    for k, y0 in zip(i, c):
        y = np.arange(max(0, y0-5), min(103, y0+5), .1); v = np.interp(y, np.arange(104)+.5, I[:, k % N]); d = np.gradient(np.convolve(np.pad(v, 6, "edge"), np.ones(13)/13, "valid"))*sg; j = d.argmax(); w = np.where(abs(y-y[j]) < 3.2, np.clip(d, 0, None), 0); r.append((w*y).sum()/w.sum() if d[j] > .5 else np.nan)      # centro da borda, nao o pico: o pico anda em degraus da grade da imagem
    r = np.array(r); ok = np.isfinite(r); r = np.interp(i, i[ok], r[ok]); m = np.array([np.median(r[max(0, j-6):j+7]) for j in range(len(r))]); r = np.where(abs(r-m) > .8, m, r); r = curva(r); lat = 4+r/104*26-sg*.18          # tinta 18 cm para dentro do asfalto
    out[nm] = [[round(float(k*DS), 2), round(float(l), 3)] for k, l in zip(i, lat)]; print("%-10s s %4.0f-%4.0f  lat %.1f a %.1f  achou %.0f%%  tremor %.2f m" % (nm, i[0]*DS, i[-1]*DS, lat.min(), lat.max(), 100*ok.mean(), np.std(np.diff(lat))))
json.dump(out, open(os.path.join(R, "data/ims_linhas.json"), "w"))
for f, d in (("c1c2_fora", "c1_dentro"), ("c2_fora", "c2_dentro"), ("c3_fora", "c3_dentro2"), ("c4_fora", "c4_dentro")):
    a, c = dict(map(tuple, out[f])), dict(map(tuple, out[d])); w = [c[s]-a[s] for s in a if s in c]; print("largura da faixa", f[:2], "%.1f m (%.1f a %.1f)" % (np.median(w), min(w), max(w)))
