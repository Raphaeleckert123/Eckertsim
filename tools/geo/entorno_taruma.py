"""Entorno de Taruma (4,4 x 4,4 km), classes medidas em imagem aerea de 1 m (a imagem fica so em build/tmp; nada dela entra no jogo).
Saida: data/taruma/entorno.npz: mato, campo seco (malha de 8 m, x -2200.., y -2200..), casas (x, y, comprimento, largura, rumo, vermelho)."""
import os, sys, numpy as np
from PIL import Image
from scipy import ndimage as nd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import foto_taruma as F
f = os.path.join(F.R, "build/tmp/foto_entorno.png"); L = 2200
if not os.path.exists(f):
    o = os.path.join(F.R, "build/tmp/foto_taruma.png"); g = o+".fica"; os.replace(o, g)
    try: F.X0, F.Y0, F.X1, F.Y1, F.P, F.Z = -L, -L, L, L, 1., 17; F.main(); os.replace(o, f)
    finally: os.replace(g, o)
I = np.asarray(Image.open(f).convert("RGB")).astype("f4")[::-1]; r, g, b = (nd.uniform_filter(I[..., k], 3) for k in range(3)); v = (r+g+b)/3; vb = nd.uniform_filter(v, 11)      # linha 0 = y -2200
rug = nd.uniform_filter(v*v, 15)-nd.uniform_filter(v, 15)**2; mato = nd.binary_closing(nd.binary_opening((vb < 72) & (g > b-2) | (vb < 90) & (rug > 160) & (g > r-2), iterations=2), iterations=2)
R3 = I[..., 0], I[..., 1], I[..., 2]; v1 = I.mean(2); teto = ((v1 > 165) & (np.ptp(I, 2) < 45)) | ((R3[0]-R3[1] > 28) & (R3[0]-R3[2] > 38) & (v1 > 85) & (v1 < 185)); teto = nd.binary_opening(teto & ~mato, iterations=1); lb, n = nd.label(teto); C = []
for i, s in enumerate(nd.find_objects(lb), 1):
    y, x = np.nonzero(lb[s] == i); a = len(x)
    if a < 28 or a > 2500: continue
    p = np.c_[x, y].astype(float); m = p.mean(0); w, e = np.linalg.eigh(np.cov((p-m).T)); u = e[:, 1]; c = (p-m)@np.c_[u, e[:, 0]]; h = np.ptp(c, 0)+1
    if a/(h[0]*h[1]) < .55 or h[0]/h[1] > 5: continue
    k = lb[s] == i; q = I[s][k].mean(0); C.append((s[1].start+m[0]-L, s[0].start+m[1]-L, h[0], h[1], np.arctan2(u[1], u[0]), q[0]-q[2] > 35))
C = np.array(C); viz = np.array([(np.hypot(*(C[:, :2]-c[:2]).T) < 90).sum() for c in C]); C = C[(viz > 5) | (C[:, 2]*C[:, 3] > 500)]                                # casa isolada de um so ponto claro e quase sempre solo
b8 = lambda a: a.reshape(550, 8, 550, 8).mean((1, 3)); seco = np.clip((r-g-2)/14, 0, 1)*np.clip((r-b-22)/16, 0, 1)*~mato
np.savez(os.path.join(F.R, "data/taruma/entorno.npz"), mato=b8(mato.astype("f4")), seco=b8(seco), casas=C.astype("f4")); print("mato %.0f%%, casas %d" % (mato.mean()*100, len(C)))
lg = np.dstack([nd.gaussian_filter(b8(((r-g > -4) & ~mato).astype("f4")), .7), nd.gaussian_filter(b8(seco), .7), b8(mato.astype("f4"))])[::-1]; Image.fromarray((np.clip(lg, 0, 1)*255).astype("u1")).save(os.path.join(F.R, "game/pistas/ims/texturas/solo_longe.png"))      # R campo seco, G terra, B mata
o = I*.6; o[mato] = o[mato]*.4+[0, 90, 0]; o = Image.fromarray(o.astype("u1")); from PIL import ImageDraw; D = ImageDraw.Draw(o)
for x, y, l, w, t, vm in C: c, s = np.cos(t), np.sin(t); D.polygon([(x+L+c*a*l/2-s*e*w/2, y+L+s*a*l/2+c*e*w/2) for a, e in ((-1, -1), (1, -1), (1, 1), (-1, 1))], fill=(255, 60, 40) if vm else (255, 255, 255))
o.transpose(Image.FLIP_TOP_BOTTOM).resize((1400, 1400)).save(os.path.join(F.R, "build/tmp/entorno.png"))
