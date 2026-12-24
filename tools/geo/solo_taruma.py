"""Mapa de classes do chao de Taruma, tirado da foto aerea (so as classes; nenhum pixel da foto entra no jogo).
game/textures/solo_taruma.png: 1 m por pixel, x -560..560 e y 460..-520 na malha local; R = piso batido, G = terra vermelha. data/taruma/mato.npy: onde ha arvore (2 m)."""
import os, sys, numpy as np
from PIL import Image
from scipy import ndimage as nd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from taruma_tracado import foto, R
import bake_taruma as T
I = foto(); s = nd.uniform_filter(I, (5, 5, 1)); r, g, b = s[..., 0], s[..., 1], s[..., 2]; v = s.mean(2); f4 = lambda a, k=4: a[:a.shape[0]//k*k, :a.shape[1]//k*k].reshape(a.shape[0]//k, k, -1, k).mean((1, 3))
rug = nd.uniform_filter(I.mean(2)**2, 25)-nd.uniform_filter(I.mean(2), 25)**2; vb = nd.uniform_filter(v, 17)
terra = np.clip((r-g-3)/12, 0, 1)*np.clip((r-b-24)/14, 0, 1); clara = np.clip((v-118)/22, 0, 1)*np.clip((34-(r-g))/8, 0, 1); piso = np.clip((v-112)/25, 0, 1)*np.clip((34-(r-b))/10, 0, 1)*np.clip((6-(g-r))/6, 0, 1); mato = (vb < 72) & (g > b-2) | (vb < 88) & (rug > 230) & (g > r)
d = np.load(os.path.join(T.D, "pista.npz")); q = d["q"]+d["org"][:2]; P = np.zeros(mato.shape, bool)                    # pista, zebras e boxes nao sao terra nem mato
for k in np.arange(-34, 34.1, .25):
    ok = (k > -d["hw"]-d["gr"]-.4) & (k < d["hw"]+d["gl"]+.4); p = q[ok]+d["n"][ok]*k
    for f in (0, .5): x = p+(d["t"][ok]*f); P[np.clip(((460-x[:, 1])/.25).astype(int), 0, P.shape[0]-1), np.clip(((x[:, 0]+560)/.25).astype(int), 0, P.shape[1]-1)] = True
P = nd.binary_dilation(P, iterations=1); terra[P] = 0; piso[P] = 0; mato = nd.binary_opening(mato & ~P, iterations=6)
ss = np.arange(len(q))*float(d["ds"])                       # patio dos boxes: asfalto velho
for k in np.arange(20, 62, .25):
    ok = (ss > 2795) | (ss < 78); p = q[ok]+d["n"][ok]*k
    for f in (0, .5): x = p+d["t"][ok]*f; j = np.clip(((460-x[:, 1])/.25).astype(int), 0, P.shape[0]-1), np.clip(((x[:, 0]+560)/.25).astype(int), 0, P.shape[1]-1); piso[j] = 1; terra[j] = 0; mato[j] = False
o = np.dstack([nd.gaussian_filter(f4(a), 1.) for a in (piso, terra, clara*terra)]); Image.fromarray((o*255).astype("u1")).save(os.path.join(R, "game/textures/solo_taruma.png")); m = f4(mato.astype(float), 8) > .5; np.save(os.path.join(T.D, "mato.npy"), m)
print("mato %.0f%%, terra %.0f%%, piso %.0f%%" % (m.mean()*100, (o[..., 1] > .4).mean()*100, (o[..., 0] > .4).mean()*100)); c = np.dstack([f4(nd.uniform_filter(I[..., k], 3)) for k in range(3)]); w = np.kron(m, np.ones((2, 2)))[..., None]*[0, 90, 0]+o*[255, 200, 0]+o[..., 1:2]*[0, -140, 0]+o[..., 2:]*[0, 120, 60]; w = w[:c.shape[0], :c.shape[1]]; Image.fromarray(np.clip(np.hstack([c, w]), 0, 255).astype("u1")).resize((1680, 735)).save(os.path.join(R, "build/tmp/classes.png"))
