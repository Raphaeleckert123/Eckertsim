"""Mapa de classes do chao de Taruma, tirado da foto aerea (so as classes; nenhum pixel da foto entra no jogo).
game/pistas/taruma/texturas/solo_taruma.png: 0,5 m por pixel, x -560..560 e y 460..-520 na malha local; R = piso batido, G = terra vermelha. data/taruma/mato.npy: onde ha arvore (2 m)."""
import os, sys, numpy as np
from PIL import Image
from scipy import ndimage as nd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from taruma_tracado import foto, R
import bake_taruma as T
I = foto(); s = nd.uniform_filter(I, (5, 5, 1)); r, g, b = s[..., 0], s[..., 1], s[..., 2]; v = s.mean(2); f4 = lambda a, k=4: a[:a.shape[0]//k*k, :a.shape[1]//k*k].reshape(a.shape[0]//k, k, -1, k).mean((1, 3))
rug = nd.uniform_filter(I.mean(2)**2, 25)-nd.uniform_filter(I.mean(2), 25)**2; vb = nd.uniform_filter(v, 17)
terra = np.clip((r-g-14)/24, 0, 1)*np.clip((r-b-24)/14, 0, 1); clara = np.clip((v-118)/22, 0, 1)*np.clip((34-(r-g))/8, 0, 1); piso = np.clip((v-112)/25, 0, 1)*np.clip((34-(r-b))/10, 0, 1)*np.clip((6-(g-r))/6, 0, 1); mato = (vb < 72) & (g > b-2) | (vb < 88) & (rug > 230) & (g > r)
d = np.load(os.path.join(T.D, "pista.npz")); q = d["q"]+d["org"][:2]; P = np.zeros(mato.shape, bool)                    # pista, zebras e boxes nao sao terra nem mato
for k in np.arange(-34, 34.1, .25):
    ok = (k > -d["hw"]-d["gr"]-.4) & (k < d["hw"]+d["gl"]+.4); p = q[ok]+d["n"][ok]*k
    for f in (0, .5): x = p+(d["t"][ok]*f); P[np.clip(((460-x[:, 1])/.25).astype(int), 0, P.shape[0]-1), np.clip(((x[:, 0]+560)/.25).astype(int), 0, P.shape[1]-1)] = True
P = nd.binary_dilation(P, iterations=1); terra[P] = 0; piso[P] = 0; mato = nd.binary_opening(mato & ~P, iterations=6)
ss = np.arange(len(q))*float(d["ds"])                       # patio dos boxes: asfalto velho
for k in np.arange(20, 62, .25):
    ok = (ss > 2795) | (ss < 78); p = q[ok]+d["n"][ok]*k
    for f in (0, .5): x = p+d["t"][ok]*f; j = np.clip(((460-x[:, 1])/.25).astype(int), 0, P.shape[0]-1), np.clip(((x[:, 0]+560)/.25).astype(int), 0, P.shape[1]-1); piso[j] = 1; terra[j] = 0; mato[j] = False
# desgaste (E): terra exposta na beira do asfalto, na saida de curva por fora, na corda por dentro e no pe do barranco
N = len(q); K = nd.uniform_filter1d(d["k"], 25, mode="wrap"); saida = lambda sg: nd.uniform_filter1d(np.roll(np.clip(-sg*K*170, 0, 1), 35), 45, mode="wrap"); corda = lambda sg: np.clip(sg*K*150, 0, 1); rg = np.random.default_rng(4); ruido = lambda w_: (lambda z: z/z.std())(nd.gaussian_filter1d(rg.standard_normal(N), w_, mode="wrap")); D_ = np.zeros(P.shape, "f4"); alto = np.zeros((N, 2), bool)
for a_, b_, sg, h_ in T.COSTAS: alto[(ss > a_) & (ss < b_), int(sg > 0)] = True
for e, sg in enumerate((-1, 1)):
    borda = d["hw"]+(d["gl"] if e else d["gr"]); W = d["wl"] if e else d["wr"]; larg = .5*np.clip(.9+.45*ruido(9)+.3*ruido(3), .25, 2.2)+3.4*saida(sg)*np.clip(1+.35*ruido(8), .3, 1.8)+1.5*corda(sg)
    for k in np.arange(.25, 44, .25):
        x_ = k-borda; u_ = np.clip(1.15-x_/larg, 0, 1)*(x_ > -.3); pe_ = np.clip(1.25-np.abs(k-W-.4)/1.9, 0, 1)*alto[:, e]*np.clip(.85+.25*ruido(6), .3, 1); v_ = np.maximum(u_, pe_); ok = (v_ > .02) & (k < np.minimum(d["far"][:, e], 43))
        p = q[ok]+d["n"][ok]*(sg*k)
        for f in (0, .5): x = p+d["t"][ok]*f; j = np.clip(((460-x[:, 1])/.25).astype(int), 0, P.shape[0]-1), np.clip(((x[:, 0]+560)/.25).astype(int), 0, P.shape[1]-1); D_[j] = np.maximum(D_[j], v_[ok])
Cm = np.array(T.CAMINHO, float); u_ = np.linspace(0, len(Cm)-1, 400); cs, cl = (np.interp(u_, np.arange(len(Cm)), Cm[:, k]) for k in (0, 1)); i_ = cs.astype(int)      # caminho do resgate
for k in np.arange(-2.6, 2.61, .125):
    x = q[i_]+d["t"][i_]*((cs-i_)+k*.75)[:, None]+d["n"][i_]*(cl+k*.65)[:, None]; j = np.clip(((460-x[:, 1])/.25).astype(int), 0, P.shape[0]-1), np.clip(((x[:, 0]+560)/.25).astype(int), 0, P.shape[1]-1); D_[j] = np.maximum(D_[j], 1.3-abs(k)*.3); mato[j] = False
morro = np.zeros(P.shape, "f4")                             # atras dos muros: grama alta e mal cuidada, pouca terra (indicado pelo usuario)
for e, sg in enumerate((-1, 1)):
    W = d["wl"] if e else d["wr"]
    for k in np.arange(8, 75, .25):
        v_ = np.clip((k-W-1.6)/1.5, 0, 1)*np.clip((75-k)/12, 0, 1); ok = (v_ > 0) & (k < np.where(d["far"][:, e] < 46, d["far"][:, e], 75)); p = q[ok]+d["n"][ok]*(sg*k)
        for f in (0, .5): x = p+d["t"][ok]*f; j = np.clip(((460-x[:, 1])/.25).astype(int), 0, P.shape[0]-1), np.clip(((x[:, 0]+560)/.25).astype(int), 0, P.shape[1]-1); morro[j] = np.maximum(morro[j], v_[ok])
for e, sg in enumerate((-1, 1)):                            # dentro dos muros a grama e aparada
    for k in np.arange(0, 44, .25):
        ok = k < (d["wl"] if e else d["wr"])+1.; p = q[ok]+d["n"][ok]*(sg*k)
        for f in (0, .5): x = p+d["t"][ok]*f; morro[np.clip(((460-x[:, 1])/.25).astype(int), 0, P.shape[0]-1), np.clip(((x[:, 0]+560)/.25).astype(int), 0, P.shape[1]-1)] = 0
morro = nd.grey_opening(nd.grey_closing(morro, 5), 5); terra = terra*(1-.78*morro)
D_ = nd.grey_closing(D_, 3); D_[P & (terra == 0)] *= .8; terra = np.maximum(terra, D_)
o = np.dstack([nd.gaussian_filter(f4(a, 2), 1.) for a in (piso, terra, clara*terra)]); im_ = Image.fromarray(np.dstack([o*255, 128+127*nd.gaussian_filter(f4(morro, 2), 1.)]).astype("u1"))      # A = mato alto (nunca zero: o importador apaga a cor de ponto transparente)
im_.save(os.path.join(R, "game/pistas/taruma/texturas/solo_taruma.png")); m = f4(mato.astype(float), 8) > .5; np.save(os.path.join(T.D, "mato.npy"), m)
print("mato %.0f%%, terra %.0f%%, piso %.0f%%" % (m.mean()*100, (o[..., 1] > .4).mean()*100, (o[..., 0] > .4).mean()*100)); c = np.dstack([f4(nd.uniform_filter(I[..., k], 3)) for k in range(3)]); G_ = o; o = o[::2, ::2]; w = np.kron(m, np.ones((2, 2)))[..., None]*[0, 90, 0]+o*[255, 200, 0]+o[..., 1:2]*[0, -140, 0]+o[..., 2:]*[0, 120, 60]; w = w[:c.shape[0], :c.shape[1]]; Image.fromarray(np.clip(np.hstack([c, w]), 0, 255).astype("u1")).resize((1680, 735)).save(os.path.join(R, "build/tmp/classes.png"))

# a fisica usa a mesma terra: classe 3 no mapa de pavimento do .trk (ultimos N x M bytes)
arq = os.path.join(R, "game/pistas/taruma/taruma.trk"); b = bytearray(open(arq, "rb").read()); off = d["off"]; n_ = N*len(off); mk = np.frombuffer(bytes(b[-n_:]), "u1").reshape(N, -1).copy(); mk[mk == 3] = 0
xy = q[:, None]+d["n"][:, None]*off[None, :, None]; j = np.clip(((460-xy[..., 1])/.5).astype(int), 0, G_.shape[0]-1), np.clip(((xy[..., 0]+560)/.5).astype(int), 0, G_.shape[1]-1); mk[(mk == 0) & (G_[..., 1][j] > .5)] = 3; b[-n_:] = mk.tobytes(); open(arq, "wb").write(bytes(b)); print("terra na faixa da pista: %.0f%% do que nao e asfalto" % (100*(mk == 3).sum()/(mk != 1).sum()))
