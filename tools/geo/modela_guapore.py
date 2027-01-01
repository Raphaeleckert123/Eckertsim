"""Malha visual de Guapore, toda feita aqui a partir de data/guapore/pista.npz (bake_guapore.py). Saida: game/pistas/guapore/guapore.glb e mato_gua.bin.
Predio dos boxes: projeto da reforma (7.450 m2, terraco para a pista); so a area e publicada, entao 230 x 16 m em dois pisos e 40 vaos e ESTIMADO. Mata: so a posicao vem da foto."""
import os, sys, io, json, struct, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from guapore_mapa import VIAS, LAGOS, CLUBE, CASAS, SERVICO, ARVORES, kart, passo, m as mp
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates as mc
from scipy.spatial import cKDTree
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); D = os.path.join(R, 'data/guapore'); G = os.path.join(R, 'game/pistas/guapore'); d = np.load(os.path.join(D, 'pista.npz')); rng = np.random.default_rng(5)
k3 = lambda a: (np.roll(a, 1, 0) + 4 * a + np.roll(a, -1, 0)) / 6
C, NN, T, Z, OFF, WR, WL, FAR, KB, HW, MID, ORG, SM, BRI, SC, BH, SE = (d[k] for k in ('q', 'n', 't', 'Z', 'off', 'wr', 'wl', 'far', 'KB', 'hw', 'mid', 'org', 'sm', 'bri', 'sc', 'bh', 'se')); ASL = d['asl']; N = len(C); DS = float(d['ds']); L = N * DS; S = np.arange(N) * DS; ALL = np.arange(N); P = k3(C)
Zp = np.c_[2 * Z[:, :1] - Z[:, 1:2], Z, 2 * Z[:, -1:] - Z[:, -2:-1]]; Zs = k3((Zp[:, :-2] + 4 * Zp[:, 1:-1] + Zp[:, 2:]) / 6)
def h_at(i, l): f = np.clip(l - OFF[0], 0, len(OFF) - 1.001); j = f.astype(int); f = f - j; return Zs[i, j] * (1 - f) + Zs[i, j + 1] * f
span = lambda *z: np.any([(SM >= a) & (SM <= b) if a <= b else (SM >= a) | (SM <= b) for a, b in z], 0)
MT, ME, IM = {}, {}, []
def imagem(a): b = io.BytesIO(); Image.fromarray((np.clip(a, 0, 1) * 255).astype('u1')).save(b, 'PNG'); IM.append(b.getvalue()); return len(IM) - 1
def mat(n, cor=(1, 1, 1), asp=.85, metal=0., tex=None, alfa=None): MT[n] = (cor, asp, metal, tex, alfa); ME[n] = []
def poe(m, v, f, uv=None):
    v, f = np.asarray(v, float).reshape(-1, 3), np.asarray(f, int).reshape(-1, 3); a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]; fn = np.cross(b - a, c - a); nr = np.zeros_like(v)
    for k in range(3): np.add.at(nr, f[:, k], fn)
    ME[m].append((v, nr / np.maximum(np.linalg.norm(nr, axis=1), 1e-9)[:, None], v[:, :2] / 8 if uv is None else np.asarray(uv, float).reshape(-1, 2), f))
def tira(m, lats, dz, on=None, uv=(8, 8), abs_=None):      # faixa ao longo da pista, por trechos; lats da direita para a esquerda
    on = np.ones(N, bool) if on is None else on; tr = []
    if on.all(): tr = [np.r_[ALL, 0]]
    else:
        s = int(np.where(~on)[0][0]); o = np.roll(ALL, -s); q = np.flatnonzero(np.diff(np.r_[0, on[o].astype(int), 0])); tr = [o[a:b] for a, b in q.reshape(-1, 2) if b - a > 1]
    for ix in tr:
        lt = np.stack([np.broadcast_to(l, N)[ix] for l in lats], 1); n, k = lt.shape; h = np.stack([(h_at(ix, lt[:, j]) + np.broadcast_to(dz[j], N)[ix]) for j in range(k)], 1); v = np.dstack([P[ix][:, None] + NN[ix][:, None] * lt[..., None], h]); i = np.arange(n - 1)[:, None] * k + np.arange(k - 1)[None]; q = np.stack([i, i + k, i + k + 1, i, i + k + 1, i + 1], -1).reshape(-1, 3); u = np.arange(n) * DS / uv[0]; ab = np.dstack([np.repeat(((np.arange(n) + ix[0]) * DS / 12)[:, None], k, 1), 1 - lt / 12]); cr = np.c_[np.zeros(n), np.cumsum(np.hypot(np.diff(lt, axis=1), np.diff(h, axis=1)), 1)]; poe(m, v, q, ab if abs_ else np.dstack([np.repeat(u[:, None], k, 1), cr / uv[1]]))      # abs_: o asfalto do motor quer metros ao longo e a partir do centro
def muro(m, l, h, e, on, uv=(8, 2)): sg = np.sign(np.mean(l)); a, b = (l, l + sg * e); a, b = (b, a) if sg > 0 else (a, b); lo, hi = (l, l + sg * e) if sg > 0 else (l + sg * e, l); g = h_at(ALL, l); y = lambda q, z: g + z - h_at(ALL, q); tira(m, [lo, lo, hi, hi], [y(lo, -.4), y(lo, h), y(hi, h), y(hi, -.4)], on, uv)
def caixa(m, c, ax, sx, sy, z0, z1):
    ax = np.asarray(ax, float); ay = np.array([-ax[1], ax[0]]); q = [np.asarray(c) + ax * a * sx / 2 + ay * b * sy / 2 for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; F = [(q[i], q[(i + 1) % 4]) for i in range(4)]
    for a, b in F: poe(m, [(*a, z0), (*b, z0), (*b, z1), (*a, z1)], [(0, 1, 2), (0, 2, 3)], np.array([(0, 0), (1, 0), (1, 1), (0, 1)]) * [np.hypot(*(b - a)) / 4, (z1 - z0) / 4])
    poe(m, [(*p, z1) for p in q], [(0, 1, 2), (0, 2, 3)]); poe(m, [(*p, z0) for p in q], [(0, 2, 1), (0, 3, 2)])
def ruido(n, a, s): g = sum(gaussian_filter(rng.standard_normal((n, n)), q, mode='wrap') * q for q in s); return a * g / g.std()
# materiais
mat('asphalt', asp=.9); mat('asphalt2', (.9, .9, .9), .9); mat('line', (.82, .82, .80), .6); mat('grass'); mat('concreto', (.56, .55, .52), .9); mat('steel', (.55, .56, .58), .45, .8); mat('white', (.80, .80, .78), .7); mat('dark', (.03, .03, .035), .6); mat('vidro', (.03, .05, .06), .08); mat('metal_verm', (.45, .04, .03), .6); mat('mata', (.045, .085, .03), .95); mat('cinza', (.27, .26, .25), .85); mat('espelho', (.40, .47, .52), .14, .55); mat('lona', (.82, .82, .80), .8); mat('poste', (.36, .34, .31), .92); mat('telha', (.34, .12, .06), .9); mat('piscina', (.02, .28, .36), .08); mat('agua'); mat('alvenaria', (.62, .58, .50), .9)
g = ruido(256, .10, (.7, 1.6, 6)); mat('brita', asp=.95, tex=imagem((np.array([.62, .53, .40])[None, None] * (1 + g[..., None])))); pn = np.zeros((64, 64, 3)) + .055; y, x = np.mgrid[:64, :64]; pn[(y % 16) < 2] = .015; pn *= (.6 + .6 * np.sin(np.pi * x / 64))[..., None]; mat('pneus', asp=.9, tex=imagem(pn))
zb = np.zeros((32, 384, 3)); zb[:, :128] = (.0, .36, .15); zb[:, 128:256] = (.90, .90, .88); zb[:, 256:] = (.72, .05, .06); mat('zebra_it'.replace('zebra', 'kerb'), asp=.6, tex=imagem(zb * (1 + .06 * rng.standard_normal((32, 384, 1)))))
xq = np.zeros((16, 16, 3)); xq[:8, :8] = xq[8:, 8:] = 1; mat('xadrez', asp=.7, tex=imagem(xq * .85 + .02))
def suja(im, f, esc=.55): n_ = gaussian_filter(rng.standard_normal(im.shape[:2]), 3, mode='wrap'); n_ /= n_.std(); y_ = np.linspace(0, 1, im.shape[0])[:, None]; return im * (1 - f * np.clip(.35 * n_ + .5 * y_, 0, 1))[..., None] ** esc
mw = np.zeros((96, 512, 3)); mw[:, :256] = (.86, .84, .79); mw[:, 256:] = (.74, .13, .10); n_ = gaussian_filter(rng.standard_normal((96, 512)), 2.2, mode='wrap'); n_ /= n_.std(); mw[n_ > 2.3] = (.58, .55, .51); mat('muro_it', asp=.85, tex=imagem(suja(mw, .45))); mat('guard_it', asp=.5, tex=imagem(suja(mw, .25)))
te = np.array([.66, .41, .235])[None, None] * (1 + ruido(256, .16, (.8, 2., 7, 18)))[..., None]; te[ruido(256, 1., (1., 1.5)) > 2.1] = (.52, .38, .28); mat('terra', asp=.97, tex=imagem(te)); ca = np.array([.56, .52, .46])[None, None] * (1 + ruido(256, .13, (.7, 1.4, 8)))[..., None]; mat('cascalho', asp=.95, tex=imagem(ca)); av = np.array([.40, .39, .38])[None, None] * (1 + ruido(256, .10, (.7, 3, 14)))[..., None]; mat('asf_velho', asp=.92, tex=imagem(av))
fy, fx = np.mgrid[:128, :128]; fi = (((fx + fy) % 16) < 1.6) | (((fx - fy) % 16) < 1.6); tl = np.zeros((128, 128, 4)); tl[..., :3] = np.array([.33, .27, .22]) * (1 + .3 * gaussian_filter(rng.standard_normal((128, 128)), 4, mode='wrap')[..., None] * 8); tl[..., 3] = fi; mat('fence', asp=.8, metal=.3, tex=imagem(tl), alfa='MASK')
# pista
fr = np.linspace(-1, 1, 15); tira('asphalt', [HW * f for f in fr], [0] * 15, abs_=1); zb_ = lambda e: np.where(KB[:, e] > .003, KB[:, 2 + e], 0.)
for sg in (-1, 1): a, b = sorted((sg * (HW - .25), sg * (HW - .10)), key=lambda q: q.mean()); tira('line', [a, b], [.008, .008], None if sg < 0 else ~span((2797, 236)) & ~span((394, 440)))
# Linhas do box lidas na foto. Entrada: a linha que separa nasce no traco atravessado em s 2812 e acaba em 2896; e a unica pintura ali, com 3 a 5 m de asfalto por fora dela.
# Saida: faixa entre duas linhas continuas; a de fora vira a borda da pista em 445, a de dentro segue pela pista ate 515.
su_ = lambda pts, g=5: gaussian_filter(np.interp(SM, *zip(*pts)), g / DS); traco = lambda l_, on, e=.13, z=.03: tira('line', [l_ - e, l_ + e], [z, z], on)
le = su_([(2795, 5.8), (2812, 5.1), (2824, 4.6), (2839, 3.8), (2852, 3.2), (2867, 2.9), (2880, 3.5), (2896, 5.4), (2915, 7.)], 2.5); traco(le, span((2812, 2896)), .10)
from bake_guapore import ALARGA, RENTE
RE = np.interp(SM, *zip(*RENTE)); traco(RE, span((2911, 236)), .09, .035); tira('asphalt2', [HW - .1 + np.maximum(RE + .15 - HW + .1, .02) * f for f in np.linspace(0, 1, 6)], [.012] * 6, span((2908, 3014)), abs_=1)      # reta: pista colada no muro dos boxes, linha rente a ele
EB = np.interp(SM, *zip(*ALARGA)); tira('asphalt2', [HW - .1 + np.maximum(EB - HW + .1, .02) * f for f in np.linspace(0, 1, 6)], [.012] * 6, span((2793, 2905)), abs_=1)
SR = su_([(222, 13.8), (242, 14.3), (264, 14.5), (290, 14.1), (314, 13.5), (340, 12.), (358, 10.5), (377, 7.9), (405, 4.5), (430, 2.4), (452, 2.1), (517, 2.), (560, 2.)]); SL = su_([(222, 20.7), (264, 20.5), (290, 20.1), (314, 19.5), (342, 17.8), (373, 14.8), (405, 10.8), (426, 7.3), (442, 5.5), (460, 5.4), (500, 5.4)])      # pontos lidos na foto esticada (01/01/2027): saem quase retas, sem barriga
ew_ = np.interp(SM, [2855, 2900], [1.7, 3.5]); e0, e1 = SE - ew_, SE + ew_
for lo, hi, z_ in ((e0, e1, span((2862, 3016))), (SR, SL, span((224, 446)))):
    lo = np.maximum(lo, HW - .1); hi = np.maximum(hi, lo + .05); tira('asphalt2', [lo + (hi - lo) * f for f in np.linspace(0, 1, 7)], [.015] * 7, z_, abs_=1)
    if hi[int(np.argmin(abs(SM - 300)))] > 19: traco(np.maximum(hi - .2, HW - .17), z_)
traco(SR + .1, span((224, 517)))
pt_ = span((200, 242)); tira('asphalt2', [HW - .1 + (20.6 - HW) * f for f in np.linspace(0, 1, 9)], [.02] * 9, pt_, abs_=1)      # patio do box ate a boca da faixa de saida
for s_, a_, b_ in ((2925, None, None), (230, 14.1, 20.5), (2812, 5.1, 9.2)):      # limite de velocidade: comeca e acaba
    i_ = int(np.argmin(abs(SM - s_))); a_, b_ = (e0[i_], e1[i_]) if a_ is None else (a_, b_); lx = np.linspace(a_, b_, 9); V = np.vstack([np.c_[P[i_] + np.outer(lx, NN[i_]) + T[i_] * q_, h_at(np.full(9, i_), lx) + .035] for q_ in (0, .35)]); poe('line', V, [t for k in range(8) for t in ((k, k + 9, k + 10), (k, k + 10, k + 1))])
# boxes: linha rente ao muro, faixa rapida (4 m) e uma vaga riscada na frente de cada garagem
fx_ = span((3014, 222)); traco(np.full(N, 9.72), span((3016, 206)), .07, .04); traco(np.full(N, 13.75), fx_, .08, .04)
for k in range(25):
    i_ = int(round((L - 48. + k * 10) / DS)) % N; lx = np.linspace(13.9, 19.4, 7)
    if SM[i_] > 3014 or SM[i_] < 222: V = np.vstack([np.c_[P[i_] + np.outer(lx, NN[i_]) + T[i_] * q_, h_at(np.full(7, i_), lx) + .035] for q_ in (-.06, .06)]); poe('line', V, [t for j in range(6) for t in ((j, j + 7, j + 8), (j, j + 8, j + 1))])
al = ASL > HW + .3; tira('asphalt2', [HW + (ASL - HW) * f for f in np.linspace(0, 1, 13)], [0] * 13, al, abs_=1)
for e, sg in ((0, -1), (1, 1)):
    on = KB[:, e] > .003; w, h = KB[:, 2 + e], KB[:, e]; q = [0, .15, .4, .7, 1., 1.03]; al_ = [0, .45, .85, 1., .9, -3.]; ls = [sg * (HW + w * f) for f in q]; hs = [h * f + .004 for f in al_]
    if sg < 0: ls, hs = ls[::-1], hs[::-1]
    tira('kerb_it', ls, hs, on, (4.5, 1.))
# chao ao lado: por celulas da grade da fisica, grama ou brita, da borda ate 43,5 m ou o meio do vao entre dois trechos
for sg, e in ((-1, 0), (1, 1)):
    ini = np.maximum(HW + zb_(e), ASL if sg > 0 else HW); fim = np.maximum(np.minimum(43.5, FAR[:, e]), ini + .6); u = np.r_[0, .4, np.arange(1, 45)] ; lt = np.minimum(ini[:, None] + u[None], fim[:, None]); lm = (lt[:, 1:] + lt[:, :-1]) / 2; b = mc(BRI.astype(float), [np.repeat(ALL[:, None], lm.shape[1], 1), sg * lm - OFF[0]], order=0) > .5
    h = np.stack([h_at(ALL, sg * lt[:, j]) for j in range(lt.shape[1])], 1); h[:, 0] -= np.where(KB[:, e] > .003, .02, 0); V = np.dstack([P[:, None] + NN[:, None] * (sg * lt)[..., None], h]); n, k = lt.shape; i = ALL[:, None] * k + np.arange(k - 1)[None]; j = np.roll(ALL, -1)[:, None] * k + np.arange(k - 1)[None]; f = np.stack([i, j, j + 1, i, j + 1, i + 1], -1).reshape(n, k - 1, 2, 3); f = f if sg > 0 else f[..., ::-1]; viva = (lt[:, 1:] - lt[:, :-1]) > .01
    for m, c in (('grass', viva),): poe(m, V, f[c].reshape(-1, 3), V[..., :2] / 8)
# brita: contorno continuo, sem degrau de celula
from bake_guapore import BRITA
for V_ in BRITA:
    V_ = np.array(V_, float); lo, hi = np.full(N, 1e9), np.full(N, -1e9)
    for (ax_, ay_), (bx_, by_) in zip(V_, np.roll(V_, -1, 0)):
        if abs(bx_ - ax_) < 1e-6: continue
        c = (SM >= min(ax_, bx_)) & (SM <= max(ax_, bx_)); y = ay_ + (by_ - ay_) * (SM - ax_) / (bx_ - ax_); lo = np.where(c, np.minimum(lo, y), lo); hi = np.where(c, np.maximum(hi, y), hi)
    on = hi > lo + .3; ix_ = np.flatnonzero(on); lo[ix_] = gaussian_filter(lo[ix_], 3, mode='nearest'); hi[ix_] = gaussian_filter(hi[ix_], 3, mode='nearest'); lo = np.where(on, lo, 0); hi = np.where(on, hi, 0); tira('brita', [lo + (hi - lo) * f for f in np.linspace(0, 1, 24)], [.0] + [.045] * 22 + [.0], on, (3, 3))
# muros de concreto pintados e gastos, alambrado velho com falhas em cima, barranco de terra exposta (usuario e onboard de 2026); os pneus sao os moveis do jogo
r_, l_ = WR < 40, WL < 40; rb = np.random.default_rng(31); sua = lambda q, a: a * gaussian_filter(rb.standard_normal(N), q, mode='wrap') / gaussian_filter(rb.standard_normal(N), q, mode='wrap').std()
def alambrado(l, sg, z0, on, alt=2.1):      # vaos de 3 m: tela inteira, faltando ou tombada; postes velhos fora de prumo
    g = h_at(ALL, l) + z0; id_ = np.flatnonzero(on)[::3]
    for i in id_:
        j = (i + 3) % N; u = rb.random(); t1 = rb.normal(0, .05); p, q = P[i] + NN[i] * l[i], P[j] + NN[j] * l[j]; caixa('poste', p, T[i], .10, .10, g[i] - .3, g[i] + alt * (1 if u < .95 else .55))
        if not on[j] or u < .13: continue
        d_ = NN[i] * sg * (rb.uniform(.5, 1.1) if u < .22 else t1); h_ = alt * (.62 if u < .22 else rb.uniform(.93, 1.)); V = [(*p, g[i] + .03), (*q, g[j] + .03), (*(q + d_), g[j] + h_), (*(p + d_), g[i] + h_)]; U = np.array([(0, 1), (2, 1), (2, 1 - h_ / 1.6), (0, 1 - h_ / 1.6)]); poe('fence', V, [(0, 1, 2), (0, 2, 3)], U); poe('fence', V, [(0, 2, 1), (0, 3, 2)], U)
def guard(l, on, m='guard_it'):
    g0 = h_at(ALL, l)
    for z0 in (.42, .74): y = lambda q, z: g0 + z - h_at(ALL, q); ls = [l, l + .07, l + .02, l + .07, l]; zs = [z0 - .15, z0 - .07, z0, z0 + .07, z0 + .15]; dz = [y(q, z) for q, z in zip(ls, zs)]; tira(m, ls, dz, on, (8, 1)); tira(m, ls[::-1], dz[::-1], on, (8, 1))
    for i in np.flatnonzero(on)[::3]: caixa('poste', P[i] + NN[i] * (l[i] - .1), T[i], .12, .12, g0[i] - .3, g0[i] + .9)
tun = span((1343, 1367)); bar = BH > .3; mr, ml = r_ & ~tun & ~bar, l_ & ~tun & ~span((3000, 384)) & ~span((2920, 3004))
muro('muro_it', -WR, 1.05, .28, mr, (8, 2.4)); muro('muro_it', WL, 1.05, .28, ml, (8, 2.4)); muro('metal_verm', -WR - .02, 1.25, .36, tun & r_); muro('metal_verm', WL + .02, 1.25, .36, tun & l_)
alambrado(-WR - .14, -1, 1.02, mr); alambrado(WL + .14, 1, 1.02, ml)
lt_ = [WR + 2.7 + sua(3, .25), WR + 2.1 + sua(2, .1), WR + 1.5, WR + 1.1, WR + .7, WR + .35, WR - .1, WR - .7 + sua(2, .2)]; dz_ = [.01] + [.05 + np.abs(sua(1.5, .10)) for _ in range(5)] + [.03, .012]; tira('terra', [-q for q in lt_], dz_, bar & r_, (6, 6)); alambrado(-WR - 1.7, -1, 0, bar & r_, 1.9)
for w_, sg, on in ((WR, -1, mr), (WL, 1, ml)):      # terra batida no pe do muro
    a_ = sg * w_; b_ = sg * np.maximum(w_ - .55 - np.abs(sua(4, .5)), HW + .5); q = (a_, b_) if sg < 0 else (b_, a_); tira('terra', list(q), [.014, .014], on, (6, 6))
# lado de dentro do box: muro alto e trechos de guard-rail pintado
box = MID > .1; reto = span((3012, 190)) & box; muro('white', MID, 1.55, .3, reto); guard(MID, box & ~reto); guard(WL, l_ & span((270, 370)));      # saida: so guard-rail a esquerda (usuario)
guard(WL - .1, span((2912, 2950))); muro('white', WL, 1.7, .25, span((2950, 3004)))
# largada, portico e boxes do projeto
i0 = int(np.argmin(np.minimum(SM, SM.max() - SM + 1))); lx = np.linspace(-HW[i0] + .3, HW[i0] - .3, 9); a = P[i0] + np.outer(lx, NN[i0]); b = a + T[i0] * 1.2; ha = h_at(np.full(9, i0), lx) + .012; V = np.vstack([np.c_[a, ha], np.c_[b, ha]]); poe('xadrez', V, [t for k in range(8) for t in ((k, k + 9, k + 10), (k, k + 10, k + 1))], np.vstack([np.c_[lx / 1.2, 0 * lx], np.c_[lx / 1.2, 0 * lx + 1]]))
pt = lambda s, l: (lambda i: P[i] + NN[i] * l)(int(round((s % L) / DS)) % N); hz = lambda s, l: float(h_at(np.array([int(round((s % L) / DS)) % N]), np.array([float(l)]))[0])
# sem portico na reta (usuario)
#, pt(6, l), T[i0], .35, .35, hz(6, l) - .3, hz(6, l) + 6.6)
#c = (pt(6, -HW[i0] - 1.6) + pt(6, MID[i0] + .9)) / 2; caixa('dark', c, T[i0], .5, HW[i0] + MID[i0] + 3., hz(6, 0) + 5.6, hz(6, 0) + 6.6)
# predio do projeto (imagem publicada em 02/2026): 24 boxes de 10 x 10 m com terraco e toldos; na ponta da saida, base envidracada sobre pilares e torre de dois andares em balanco. Alturas ESTIMADAS
A0 = L - 48.; BL = 20.; zb0 = max(hz(A0 + k * 10, l) for k in range(30) for l in (BL + .1, BL + 9)) + .03; ax = pt(A0 + 300, BL) - pt(A0, BL); ax /= np.hypot(*ax); ay = np.array([-ax[1], ax[0]]); o = pt(A0, BL); q = lambda a, b: o + ax * a + ay * b; K = lambda m, a0, a1, b0, b1, z0, z1: caixa(m, q((a0 + a1) / 2, (b0 + b1) / 2), ax, a1 - a0, b1 - b0, zb0 + z0, zb0 + z1)
K('concreto', 240, 312, -.4, 18.5, -2.5, 0); K('concreto', -1, 312, 9.8, 18.5, -2.5, 0); [caixa('concreto', q(k * 10 + 5, 4.8), ax, 10.02, 10.2, zb0 - 2.5, hz(A0 + k * 10 + 5, BL + 4) + .02) for k in range(24)]; K('concreto', 0, 240, 0, 16, 4.5, 4.7); K('white', 0, 240, -.25, 0, 4.2, 5.0); K('white', 0, 240, 16, 16.2, 0, 5.)
for k in range(25): K('concreto', k * 10 - .25, k * 10 + .25, 0, .6, -1, 4.5); K('white', k * 10 - .1, k * 10 + .1, .6, 10, -1, 4.5); K('dark', k * 10 - .04, k * 10 + .04, -.1, -.02, 5., 6.1)
K('concreto', 0, 240, 10, 10.2, -1, 4.5)
for k in range(24): K('dark', k * 10 + 1.2, k * 10 + 8.8, 9.9, 10, 0, 3.4)
for z in (.35, .7, 1.05): K('dark', 0, 240, -.09, -.03, 5 + z - .025, 5 + z)
for k in range(12):      # toldos brancos em ponta e bandeiras
    a_ = k * 20 + 10; c_ = q(a_, 7.5); u = [q(a_ + i * 9.6, 7.5 + j * 6.5) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for i in range(4): V = [(*u[i], zb0 + 7.6), (*u[(i + 1) % 4], zb0 + 7.6), (*c_, zb0 + 10.6)]; poe('lona', V, [(0, 1, 2)]); poe('lona', V, [(0, 2, 1)]); caixa('dark', u[i], ax, .12, .12, zb0 + 4.7, zb0 + 7.6)
    K('steel', a_ - .04, a_ + .04, .2, .28, 5, 11.4); K('metal_verm', a_, a_ + 1.5, .22, .26, 10.4, 11.3)
K('cinza', 240, 246, -.4, 14, 0, 11)
for a_ in np.arange(246, 300, 7.): K('cinza', a_, a_ + .7, 0, .7, 0, 4.6); K('cinza', a_, a_ + .7, 16.5, 17.2, 0, 4.6)
K('vidro', 284, 300, 2, 14, 0, 4.6); K('cinza', 262, 272, 5, 13, 0, 4.6); K('white', 246, 312, -1, 18.5, 4.6, 5.5); K('espelho', 246.2, 300, -.8, 18.3, 5.5, 8.2); K('white', 246, 300.2, -1, 18.5, 8.2, 9.2); K('metal_verm', 300, 300.7, 6.2, 11.8, 5.5, 8.9); K('dark', 300.2, 300.8, 6.8, 11.2, 5.5, 8.4)
for f_ in np.linspace(0, 1, 9): K('cinza', 300 + 9 * f_, 301.2 + 9 * f_, 3, 14, 4.6 * f_ - .1, min(4.6, 4.6 * f_ + 1.4))      # apoio inclinado da ponta
for z in (.35, .7, 1.05):
    K('dark', 300.5, 311.9, -.9, -.84, 5.5 + z - .025, 5.5 + z); K('dark', 311.84, 311.9, -.9, 18.4, 5.5 + z - .025, 5.5 + z); K('dark', 246, 300, -.9, -.84, 9.2 + z - .025, 9.2 + z); K('dark', 300, 300.06, -.9, 18.4, 9.2 + z - .025, 9.2 + z)
for a_ in np.arange(248, 299, 6.): K('dark', a_, a_ + 3.4, -.95, -.8, 6.6, 7.7)
K('cinza', 262, 274, 4, 13, 9.2, 12.4)
for a_, b_ in ((257, 1), (257, 16), (279, 1), (279, 16)): K('dark', a_, a_ + .5, b_, b_ + .5, 9.2, 12.4)
for z0, z1, m_ in ((12.4, 13.5, 'white'), (13.5, 16., 'espelho'), (16., 17., 'white'), (17., 19.5, 'espelho'), (19.5, 20.6, 'white')): e_ = .12 if m_ == 'espelho' else 0; K(m_, 255 + e_, 281 - e_, -.5 + e_, 17.5 - e_, z0, z1)
for z in (14.3, 17.8):
    for a_ in np.arange(257, 280, 4.): K('dark', a_, a_ + 1.3, -.55, -.3, z, z + 1.1); K('dark', a_, a_ + 1.3, 17.3, 17.55, z, z + 1.1)
    for b_ in np.arange(1, 16, 3.4): K('dark', 280.8, 281.05, b_, b_ + 1.2, z, z + 1.1); K('dark', 254.95, 255.2, b_, b_ + 1.2, z, z + 1.1)
K('cinza', 262, 274, 5, 12, 20.6, 22.2); K('mata', 284, 304, -2.4, -1.2, -.2, 1.1)
for b_ in (4, 12): K('steel', 296, 296.08, b_, b_ + .08, 9.2, 17); K('metal_verm', 296, 297.8, b_, b_ + .04, 15.9, 17)
QB, ZB = (o.copy(), ax.copy(), ay.copy()), zb0
# terreno em volta (relevo publico) e serra ao fundo (estimada)
M = np.load(os.path.join(D, 'mdt5.npy')).astype(float) - ORG[2]; M = gaussian_filter(M, 1); gx = np.arange(-950, 951, 5.); X, Y = np.meshgrid(gx - ORG[0], gx - ORG[1]); tr = cKDTree(P); r, kk = tr.query(np.c_[X.ravel(), Y.ravel()]); r = r.reshape(X.shape); kk = kk.reshape(X.shape); lat = ((np.c_[X.ravel(), Y.ravel()] - P[kk.ravel()]) * NN[kk.ravel()]).sum(1).reshape(X.shape); hb = h_at(kk.ravel(), np.clip(lat.ravel(), -43.4, 43.4)).reshape(X.shape); CAMP = ((SM[kk] > 2860) | (SM[kk] < 470)) & (lat < 0); w = np.clip((r - np.where(CAMP, 85, 43)) / 45, 0, 1); w = w * w * (3 - 2 * w); H = hb * (1 - w) + M * w; H = np.where(r < 43, H - .9 * np.clip((43 - r) / 5, 0, 1), H)
KT = kart(D); kp = np.vstack(KT) - ORG[:2]; planos = [(mp([(x, y)])[0] - ORG[:2], max(rx, ry) * .6567 * 1.05, 14.) for x, y, rx, ry, _ in LAGOS] + [(mp([CLUBE['piscina']])[0] - ORG[:2] + (0, 8), 34., 22.), ((kp.max(0) + kp.min(0)) / 2, 78., 25.)] + [(mp([(x, y)])[0] - ORG[:2], max(w_, d_) * .7, 8.) for x, y, w_, d_, _ in CASAS]; NIV = []
for (cx, cy), ra_, tr_ in planos: dd = np.hypot(X - cx, Y - cy); nv = float(np.median(H[dd < max(ra_ * .8, 7)])); NIV.append(nv); f_ = np.clip((ra_ + tr_ - dd) / tr_, 0, 1) * np.clip((r - 44) / 8, 0, 1); f_ = f_ * f_ * (3 - 2 * f_); H = H * (1 - f_) + nv * f_
def alt(p):      # altura do chao em qualquer ponto (perto da pista, a secao medida; longe, o terreno)
    p = np.asarray(p, float).reshape(-1, 2); r_i, k_i = tr.query(p); l_i = ((p - P[k_i]) * NN[k_i]).sum(1); a_ = h_at(k_i, np.clip(l_i, -43.4, 43.4)); b_ = mc(H, [(p[:, 1] + ORG[1] + 950) / 5, (p[:, 0] + ORG[0] + 950) / 5], order=1); return np.where(r_i < 43.3, a_, b_)
def via(m, lg, p, dz=.06, corta=True):
    p = passo(p - ORG[:2], 2.); t_ = np.gradient(p, axis=0); t_ /= np.hypot(*t_.T)[:, None]; n_ = np.c_[-t_[:, 1], t_[:, 0]]; k = max(3, int(lg / 1.5) + 1); la = np.linspace(-lg / 2, lg / 2, k); V = (p[:, None] + n_[:, None] * la[None, :, None]).reshape(-1, 2); r_i, k_i = tr.query(V); l_i = np.abs(((V - P[k_i]) * NN[k_i]).sum(1)); fora = ~((r_i < 40) & (l_i < HW[k_i] + .4)) & ~((r_i < 40) & (((V - P[k_i]) * NN[k_i]).sum(1) > 0) & ((SM[k_i] > 2885) | (SM[k_i] < 232)) & (l_i < 28.2)); i = np.arange(len(p) - 1)[:, None] * k + np.arange(k - 1)[None]; f = np.stack([i, i + k, i + k + 1, i, i + k + 1, i + 1], -1).reshape(-1, 3)
    f = f[fora[f].all(1)]; f = f[:, ::1]; Z_ = alt(V) + dz + np.where(r_i > 43, .05, 0); W = np.c_[V, Z_]; nz = np.cross(W[f[:, 1]] - W[f[:, 0]], W[f[:, 2]] - W[f[:, 0]])[:, 2]; f[nz < 0] = f[nz < 0][:, ::-1]; u = np.repeat(np.arange(len(p)) * 2., k); poe(m, W, f, np.c_[u, np.tile(la, len(p))] / 5)
for mt_, lg_, pt_, _ in VIAS.values(): via(mt_, lg_, pt_)
for e_ in KT: via('asf_velho', 7., e_, .08)
def disco(m, c, rx, ry, g, z, k=40, on=.07): a_ = np.linspace(0, 2 * np.pi, k, endpoint=False); rr = 1 + on * np.sin(3 * a_ + 1) + on * .6 * np.sin(5 * a_); e_ = np.c_[np.cos(a_) * rx * rr, np.sin(a_) * ry * rr]; e_ = e_ @ np.array([[np.cos(g), np.sin(g)], [-np.sin(g), np.cos(g)]]); V = np.vstack([[(*c, z)], np.c_[c + e_, np.full(k, z)]]); poe(m, V, [(0, i + 1, (i + 1) % k + 1) for i in range(k)])
for k, (x_, y_, rx, ry, g_) in enumerate(LAGOS): c_ = planos[k][0]; disco('terra', c_, rx * .6567 + 2, ry * .6567 + 2, -g_, NIV[k] + .06); disco('agua' if k < 3 else 'terra', c_, rx * .6567, ry * .6567, -g_, NIV[k] + .11)
def casa(c, w_, d_, g, z, h, tel='telha', par='alvenaria', agua=1.8):
    a_ = np.array([np.cos(g), np.sin(g)]); b_ = np.array([-a_[1], a_[0]]); c = np.asarray(c); caixa(par, c, a_, w_, d_, z - 1, z + h); e_ = [c + a_ * i * (w_ / 2 + .5) + b_ * j * (d_ / 2 + .5) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; t0, t1 = c - a_ * (w_ / 2 + .5), c + a_ * (w_ / 2 + .5); V = [*[(*x, z + h) for x in e_], (*t0, z + h + agua), (*t1, z + h + agua)]; F_ = [(0, 1, 5), (0, 5, 4), (2, 3, 4), (2, 4, 5), (1, 2, 5), (3, 0, 4)]
    for f_ in F_: poe(tel, V, [f_]); poe(tel, V, [f_[::-1]])
    for u in np.arange(-w_ / 2 + 1.5, w_ / 2 - 1, 3.): caixa('vidro', c + a_ * u - b_ * d_ / 2, a_, 1.3, .1, z + 1, z + 2.2); caixa('vidro', c + a_ * u + b_ * d_ / 2, a_, 1.3, .1, z + 1, z + 2.2)
for (x_, y_, w_, d_, g_), nv in zip(CASAS, NIV[len(LAGOS) + 2:]): casa(mp([(x_, y_)])[0] - ORG[:2], w_, d_, -g_, nv, 3.1)
nc = NIV[len(LAGOS)]; gc = -.18; ac = np.array([np.cos(gc), np.sin(gc)]); pc_ = mp([CLUBE['piscina']])[0] - ORG[:2]; cc = mp([CLUBE['casa']])[0] - ORG[:2]; casa(cc, 24, 11, gc, nc, 3.4); caixa('concreto', pc_, ac, 30, 17, nc - .5, nc + .10); caixa('white', pc_, ac, 25.8, 11.3, nc, nc + .16); caixa('piscina', pc_, ac, 25, 10.5, nc, nc + .18); caixa('white', cc + ac * 17, ac, .3, 3.2, nc, nc + 3.4)      # clube da AGA com a piscina, dentro da curva 2
n = len(gx); i = np.arange(n - 1)[:, None] * n + np.arange(n - 1)[None]; perto = np.minimum.reduce([r[:-1, :-1], r[1:, :-1], r[:-1, 1:], r[1:, 1:]]) < 30; f = np.stack([i, i + 1, i + n + 1, i, i + n + 1, i + n], -1)[~perto].reshape(-1, 3); V = np.dstack([X, Y, H]).reshape(-1, 3); poe('grass', V, f, V[:, :2] / 8)
bd = np.r_[np.arange(n), np.arange(1, n) * n + n - 1, (n - 1) * n + np.arange(n - 2, -1, -1), np.arange(n - 2, 0, -1) * n]; B0 = V[bd]; ce = V[:, :2].mean(0); dr = B0[:, :2] - ce; an = np.arctan2(dr[:, 1], dr[:, 0]); mo = sum(np.sin(an * k + p) / k for k, p in ((3, .4), (5, 2.), (9, 1.), (17, 4.))); an_ = [(1., 0.), (1.35, .35), (1.9, .8), (2.8, 1.), (4.2, 1.15)]; md = B0[:, 2].mean(); RR = [np.c_[ce + dr * a, B0[:, 2] * (1 - b) + (md + 55 + 45 * mo) * b] for a, b in an_]; m = len(bd); i = np.arange(m)
poe('mata', np.vstack(RR), np.vstack([np.c_[np.r_[a * m + i, a * m + i], np.r_[(a + 1) * m + i, (a + 1) * m + (i + 1) % m], np.r_[(a + 1) * m + (i + 1) % m, a * m + (i + 1) % m]] for a in range(len(RR) - 1)]))
ARB = 5
# mata: verde escuro e rugoso na foto; so as posicoes
F = np.asarray(Image.open(os.path.join(R, 'data/raw/guapore/foto.jpg'))).astype(float); lu = gaussian_filter(F.mean(-1), 6); ve = gaussian_filter(F[..., 1] - F[..., 0], 6); rg = np.sqrt(gaussian_filter((F.mean(-1) - lu) ** 2, 6)); l2 = gaussian_filter(F.mean(-1), 2.); v2 = gaussian_filter(F[..., 1] - F[..., 0], 2.); mm = ((lu < 78) & (ve > 6) & (rg > 6)) | ((l2 < 62) & (v2 > 3) & (rg > 9)); viv = cKDTree(np.vstack([passo(v_[2], 2.) for v_ in VIAS.values() if v_[1] < 20] + KT) - ORG[:2]); q = rng.uniform(-638, 638, (190000, 2)); ok = mm[np.clip((1600 - q[:, 1] / .4).astype(int), 0, 3199), np.clip((1600 + q[:, 0] / .4).astype(int), 0, 3199)]; q = q[ok] - ORG[:2]; r, kk = tr.query(q); lt = ((q - P[kk]) * NN[kk]).sum(1); li = np.where(lt > 0, WL[kk], WR[kk]); ok = (r > np.minimum(li, 40) + 4) & (r > 14); ok &= ~((SM[kk] > 2850) | (SM[kk] < 260)) | (lt < 0) | (r > 60); ok &= ~(((SM[kk] > 2850) | (SM[kk] < 225)) & (lt < 0) & (r < 56)); ok &= viv.query(q)[0] > 5.5
den = np.zeros(len(q), bool)      # miolo: dentro do tracado so as arvores marcadas na foto
for A_, B_ in zip(P, np.roll(P, -1, 0)): c = (A_[1] > q[:, 1]) != (B_[1] > q[:, 1]); den ^= c & (q[:, 0] < (B_[0] - A_[0]) * (q[:, 1] - A_[1]) / (B_[1] - A_[1] + 1e-12) + A_[0])
ok &= ~den; so_ = mp(ARVORES) - ORG[:2]; r2, k2 = tr.query(so_); q = np.vstack([so_, q]); r = np.r_[r2, r]; kk = np.r_[k2, kk]; lt = np.r_[((so_ - P[k2]) * NN[k2]).sum(1), lt]; ok = np.r_[np.ones(len(so_), bool), ok]
for (c_, ra_, _) in planos[:len(LAGOS)] + planos[len(LAGOS) + 2:]: ok &= np.hypot(*(q - c_).T) > ra_ + 2
ok &= np.hypot(*((q - pc_ - (0, 8)) / (1, .8)).T) > 24; ok &= ~((lt < 0) & (SM[kk] > 1890) & (SM[kk] < 2150) & (r < 42) & (rng.random(len(r)) < .72))      # clareira do camping no morro do Radiador
q, r, kk, lt = q[ok], r[ok], kk[ok], lt[ok]
o = np.argsort(r + rng.uniform(0, 260, len(r))); fica = []; ce_ = set()
for k in o:
    g_ = 6 if r[k] < 160 else 9; c = (g_, int(q[k, 0] // g_), int(q[k, 1] // g_))      # longe, mais rala: cobre a foto inteira
    if c in ce_: continue
    ce_.add(c); fica.append(k)
    if len(fica) >= 17000: break
q, r, kk, lt = q[fica], r[fica], kk[fica], lt[fica]; hT = mc(H, [(q[:, 1] + ORG[1] + 950) / 5, (q[:, 0] + ORG[0] + 950) / 5], order=1); hz_ = np.where(r < 43, h_at(kk, lt), hT); u = rng.random(len(q)); sp = np.where(u < .30, 0, np.where(u < .58, 1, np.where(u < .80, 2, np.where(u < .93, 5, 3)))); MT_ = np.c_[q[:, 0], hz_ - .1, -q[:, 1], rng.random(len(q)) * 6.28, rng.uniform(.75, 1.2, len(q)), sp]
s_ = np.arange(-190., 612., 1.5) + rng.uniform(-.6, .6, 535); s_ = s_[(rng.random(len(s_)) < .72) & (np.sin(s_ * .11) + np.sin(s_ * .043) > -.9)]; i_ = np.round(s_ / DS).astype(int) % N; l_ = -(WR[i_] + rng.uniform(.5, 1.6, len(i_))); p_ = P[i_] + NN[i_] * l_[:, None]      # arbustos por cima do muro da direita da reta (usuario; cerca viva na foto entre 340 e 600)
MT_ = np.vstack([MT_, np.c_[p_[:, 0], h_at(i_, l_) - .05, -p_[:, 1], rng.random(len(i_)) * 6.28, rng.uniform(.8, 1.35, len(i_)), np.full(len(i_), ARB)]]); MT_.astype('<f4').tofile(os.path.join(G, 'mato_gua.bin'))
# camping plano a direita da reta: carros, barracas, churrasqueiras, mesas, mastros e tendas do jogo (x, y, z, giro, tipo, sorteio) e gente
AM, GE = [], []; ra = np.random.default_rng(9)
for s_ in np.arange(-150, 200, 11.):
    for fil in (3.6, 15., 27.):      # colado: a primeira fila encosta no muro (usuario)
        if ra.random() < .12: continue
        i_ = int(round((s_ + ra.uniform(-2, 2)) / DS)) % N; g_ = float(np.arctan2(T[i_, 1], T[i_, 0]))
        def bota(ds_, l_, tp, giro=0., lst=AM): i2 = int(round((i_ * DS + ds_) / DS)) % N; l2 = -(WR[i2] + max(l_, 1.6)); p_ = P[i2] + NN[i2] * l2; z_ = float(h_at(np.array([i2]), np.array([max(l2, -43.)]))[0]); lst.append((p_[0], z_, -p_[1], g_ + giro, tp, ra.random()))
        bota(0, fil, ra.integers(0, 3), np.pi / 2 + ra.uniform(-.15, .15)); bota(4., fil + 1, 3 if ra.random() < .7 else 10, ra.uniform(-.3, .3))
        if ra.random() < .55: bota(2., fil - 4.5, 4); bota(3.6, fil - 4.8, 5)
        if ra.random() < .2: bota(5.5, fil - 3, 6)
        for _ in range(ra.integers(1, 4)): bota(ra.uniform(0, 6), fil - ra.uniform(3, 6.5), ra.integers(0, 3), ra.uniform(0, 6.28), GE)
for s_ in np.arange(1905, 2140, 10.):      # camping no morro do Radiador, acima do barranco
    for fil in (0., 13.):
        if ra.random() < .15: continue
        i_ = int(np.argmin(abs(SM - s_))); g_ = float(np.arctan2(T[i_, 1], T[i_, 0])); b0 = 7.5 + fil
        if WR[i_] + b0 > 40: continue
        bota(0, b0, ra.integers(0, 3), np.pi / 2 + ra.uniform(-.3, .3)); bota(4., b0 + 1, 3 if ra.random() < .75 else 10, ra.uniform(-.4, .4))
        if ra.random() < .6: bota(2., b0 - 4., 4); bota(3.6, b0 - 4.2, 5)
        if ra.random() < .2: bota(5.5, b0 - 3, 6)
        for _ in range(ra.integers(1, 4)): bota(ra.uniform(0, 6), b0 - ra.uniform(3, 5), ra.integers(0, 3), ra.uniform(0, 6.28), GE)
# faixas de pano e bandeiras da torcida no muro da direita da reta (cores lisas, sem marca)
PC = [('pano%d' % k, c) for k, c in enumerate(((.62, .05, .05), (.05, .16, .50), (.85, .70, .06), (.05, .36, .12), (.85, .85, .82)))]; s_ = -165.
for m_, c in PC: mat(m_, c, .95)
while s_ < 560:
    s_ += ra.uniform(3, 13); i0 = int(round(s_ / DS)) % N; k = int(round(ra.uniform(1.6, 4.5) / DS)); ix = (i0 + np.arange(k + 1)) % N; l_ = -(WR[ix] - .05); g0 = h_at(ix, l_); a_, c_ = ra.uniform(.15, .4), ra.uniform(.85, 1.06); m_ = PC[ra.integers(0, 5)][0]; V = np.vstack([np.c_[P[ix] + NN[ix] * l_[:, None], g0 + z] for z in (a_, c_)]); n_ = k + 1; F_ = [t for j in range(k) for t in ((j, j + n_, j + n_ + 1), (j, j + n_ + 1, j + 1))]; poe(m_, V, F_); poe(m_, V, [t[::-1] for t in F_])
    if ra.random() < .4: bota_i = i_; i_ = i0; g_ = float(np.arctan2(T[i_, 1], T[i_, 0])); bota(0, 1.7, 6)
for x_, y_, g_, tp, co in SERVICO:      # carros de servico nas agulhas, atras de blocos de concreto
    c_ = mp([(x_, y_)])[0] - ORG[:2]; z_ = float(alt(c_)[0]); AM.append((c_[0], z_, -c_[1], np.radians(g_), tp, co)); r_i, k_i = tr.query(c_); e_ = P[k_i] - c_; e_ /= np.hypot(*e_); f_ = np.array([-e_[1], e_[0]])
    for k in (-1, 1): b_ = c_ + e_ * 3.6 + f_ * k * 1.6; h_ = float(alt(b_)[0]); caixa('metal_verm' if k < 0 else 'white', b_, f_, 3., .5, h_ - .2, h_ + .9)
    p_ = c_ - e_ * 2.2; GE.append((p_[0], float(alt(p_)[0]), -p_[1], np.arctan2(e_[1], e_[0]), 0, ra.random()))
# gente no terraco dos boxes e nas duas sacadas da torre, quase todos na grade olhando a pista (usuario); quantidade ESTIMADA
rt = np.random.default_rng(77); o_, ax_, ay_ = QB; gp = float(np.arctan2(-ay_[1], -ay_[0]))
def sobe(a, b, z, giro): p_ = o_ + ax_ * a + ay_ * b; GE.append((p_[0], ZB + z, -p_[1], gp + giro, 0, rt.random()))
for a_ in np.arange(1.5, 239, 1.15):
    if rt.random() < .55: sobe(a_ + rt.uniform(-.3, .3), rt.uniform(.45, .8), 4.7, rt.uniform(-.35, .35))
    if rt.random() < .22: sobe(a_, rt.uniform(2.5, 13), 4.7, rt.uniform(0, 6.28))
for a_ in np.arange(301.5, 311, .9): sobe(a_, -.35, 5.5, rt.uniform(-.3, .3))
for a_ in np.arange(248, 299, 1.6):
    if rt.random() < .6: sobe(a_, -.35, 9.2, rt.uniform(-.3, .3))
np.array(AM, '<f4').tofile(os.path.join(G, 'ambiente_gua.bin')); np.array(GE, '<f4').tofile(os.path.join(G, 'publico_gua.bin'))
# postos de fiscais com painel eletronico (s 572, 835, 1012, 1946 e 2933: construcoes vistas na foto; os outros sao ESTIMADOS) e placas de frenagem
def lugar_(s_, sd, l_): i_ = int(np.argmin(abs(SM - s_))); p_ = P[i_] + NN[i_] * sd * l_; return [round(float(S[i_]), 1), sd, round(float(p_[0]), 3), round(float(alt(p_)[0]), 3), round(float(-p_[1]), 3)]
def fora_(s_, sd): i_ = int(np.argmin(abs(SM - s_))); w_ = (WL if sd > 0 else WR)[i_]; print('posto', s_, sd, 'muro a %.1f' % w_); return w_ + 1.04      # cavalga o muro: pes da frente no concreto, piso acima da grade, pes de tras do lado de fora (usuario)
PO = [lugar_(s_, sd, fora_(s_, sd)) + ([] if casa_ else [1]) for s_, sd, casa_ in ((572, -1, 1), (835, -1, 1), (1012, 1, 1), (1310, -1, 1), (1500, -1, 1), (1645, -1, 1), (1946, 1, 1), (2240, -1, 1), (2518, -1, 1), (2600, -1, 1), (2770, -1, 0), (60, -1, 0), (300, -1, 0))] + [lugar_(2933, 1, fora_(2933, 1))]
PL = [lugar_(ap - m_, sd, float(HW[int(np.argmin(abs(SM - (ap - m_))))]) + 1.9) + [m_] for ap, sd in ((600, -1), (925, 1), (1420, -1), (1905, 1), (2312, -1), (2625, -1)) for m_ in (150, 100, 50) if not (ap in (925, 1905, 2625) and m_ == 150)]
# olhos de gato junto da linha branca, nos dois lados da volta inteira (usuario); passo de 8 m ESTIMADO
OL = []
for s_ in np.arange(0, L - 4, L / round(L / 8)):
    i_ = int(s_ / DS) % N; g_ = float(np.arctan2(T[i_, 0], T[i_, 1]))
    for sd in (-1, 1):
        # a volta inteira, tambem ao longo do box (usuario, 30/12)
        l_ = sd * (HW[i_] - .04); p_ = P[i_] + NN[i_] * l_; OL.append([round(float(p_[0]), 3), round(float(h_at(np.array([i_]), np.array([l_]))[0]), 3), round(float(-p_[1]), 3), round(-g_, 4)])
print('olhos de gato', len(OL)); json.dump(dict(postos=PO, placas=PL, olhos=OL), open(os.path.join(G, 'postos_gua.json'), 'w'))
# jardim: hortensias, vasos, touceiras e flores do gramado, feitos aqui. Posicoes ESTIMADAS (a foto nao mostra planta pequena); hortensia e a flor tipica da serra
rj = np.random.default_rng(21)
for m_, c in (('folha_a', (.055, .15, .035)), ('folha_b', (.12, .21, .05)), ('flor_azul', (.20, .29, .72)), ('flor_rosa', (.78, .24, .42)), ('flor_branca', (.90, .88, .80)), ('flor_amarela', (.90, .60, .04)), ('flor_vermelha', (.72, .04, .04)), ('flor_lilas', (.45, .24, .62)), ('barro', (.50, .20, .10))): mat(m_, c, .85)
FL = ['flor_azul', 'flor_rosa', 'flor_branca', 'flor_amarela', 'flor_vermelha', 'flor_lilas']
def esfera(k): u = rj.standard_normal((k, 3)); u[:, 2] = np.abs(u[:, 2]) + .15; return u / np.linalg.norm(u, axis=1)[:, None]
def folhas(c, dir_, tam):      # losangos soltos, com a normal da copa
    k = len(c); a = np.cross(dir_, rj.standard_normal((k, 3))); a /= np.linalg.norm(a, axis=1)[:, None]; b = np.cross(dir_, a) + dir_ * rj.uniform(-.5, .5, (k, 1)); t_ = (tam * rj.uniform(.7, 1.3, k))[:, None]; V = np.stack([c - a * t_, c - b * t_ * .5, c + a * t_, c + b * t_ * .5], 1).reshape(-1, 3); i = np.arange(k)[:, None] * 4; return V, np.repeat(dir_, 4, 0), np.vstack([i + (0, 1, 2), i + (0, 2, 3)])
OV = np.array([(1, 0, 0), (0, 1, 0), (-1, 0, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)], float); OF = np.array([(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (1, 0, 5), (2, 1, 5), (3, 2, 5), (0, 3, 5)])
def bolas(c, raio): k = len(c); V = (c[:, None] + OV[None] * raio * rj.uniform(.8, 1.15, (k, 1, 1))).reshape(-1, 3); return V, np.tile(OV, (k, 1)), (OF[None] + np.arange(k)[:, None, None] * 6).reshape(-1, 3)
def hortensia(): u = esfera(64); w = esfera(15); e = np.array([.55, .55, .75]); return [('folha_a', *folhas(u * e * rj.uniform(.75, 1, (64, 1)) + (0, 0, .08), u, .13)), ('FLOR', *bolas(w * e * 1.02 + (0, 0, .12), .115))]
def lamina(k, alt_, ab, larg=.022):      # touceira: folhas compridas que abrem e dobram
    t_ = rj.uniform(0, 6.283, k); d_ = np.c_[np.cos(t_), np.sin(t_)]; h_ = alt_ * rj.uniform(.7, 1.1, k); s_ = np.c_[-d_[:, 1], d_[:, 0]] * larg; r_ = ab * rj.uniform(.5, 1.1, k); z = np.zeros(k); p = [np.c_[d_ * .03 - s_, z], np.c_[d_ * .03 + s_, z], np.c_[d_ * (r_ * .45)[:, None] - s_, h_ * .75], np.c_[d_ * (r_ * .45)[:, None] + s_, h_ * .75], np.c_[d_ * r_[:, None], h_]]; V = np.stack(p, 1).reshape(-1, 3); i = np.arange(k)[:, None] * 5; n_ = np.repeat(np.c_[d_ * .5, np.full(k, .86)], 5, 0); return V, n_, np.vstack([i + (0, 1, 3), i + (0, 3, 2), i + (2, 3, 4)])
def petala(c, raio): k = len(c); t_ = np.arange(5) * 1.2566; h_ = np.c_[np.cos(t_), np.sin(t_), np.full(5, .25)] * raio; V = np.concatenate([c[:, None], c[:, None] + h_[None]], 1).reshape(-1, 3); i = np.arange(k)[:, None] * 6; return V, np.tile((0, 0, 1.), (len(V), 1)), np.vstack([i + (0, 1 + j, 1 + (j + 1) % 5) for j in range(5)])
def agapanto():      # hastes finas saindo da touceira, cada uma com um cacho de florzinhas
    t_ = rj.uniform(0, 6.283, 4); c = np.c_[np.cos(t_) * .16, np.sin(t_) * .16, rj.uniform(.58, .76, 4)]; pe = c * (.25, .25, 0); w = np.array([.009, 0, 0]); w2 = np.array([0, .009, 0]); V = np.stack([pe - w, pe + w, c + w, c - w, pe - w2, pe + w2, c + w2, c - w2], 1).reshape(-1, 3); k = np.arange(4)[:, None] * 8; f = np.vstack([k + t for t in ((0, 1, 2), (0, 2, 3), (4, 5, 6), (4, 6, 7))]); u = esfera(44); return [('folha_a', *lamina(16, .45, .42)), ('folha_b', V, np.tile((0, .3, .95), (len(V), 1)), f), ('FLOR', *bolas(np.repeat(c, 11, 0) + u * (.075, .075, .06), .024))]
def capim(): return [('folha_b', *lamina(12, .42, .30, .014))]
def florzinha(): c = np.c_[rj.uniform(-.16, .16, (4, 2)), rj.uniform(.12, .22, 4)]; return [('FLOR', *petala(c, .05))]
def vaso(cor, dentro, a_=.24, h_=.42):
    t_ = np.arange(12) * 6.2832 / 12; an = [(a_ * .68, 0.), (a_, h_ * .86), (a_ * 1.1, h_ * .87), (a_ * 1.1, h_), (a_ * .92, h_), (a_ * .9, h_ * .9), (.01, h_ * .9)]; V = np.vstack([np.c_[np.cos(t_) * r_, np.sin(t_) * r_, np.full(12, z)] for r_, z in an]); n_ = np.tile(np.c_[np.cos(t_), np.sin(t_), np.full(12, .2)], (7, 1)); n_[60:] = (0, 0, 1); f = [t for j in range(6) for i in range(12) for t in ((j * 12 + i, j * 12 + (i + 1) % 12, j * 12 + 12 + (i + 1) % 12), (j * 12 + i, j * 12 + 12 + (i + 1) % 12, j * 12 + 12 + i))]; f = np.array(f); s_ = len(f) * 5 // 6
    return [(cor, V, n_, f[:s_]), ('terra', V, n_, f[s_:])] + [(m, v * .62 + (0, 0, h_ * .85), n, g) for m, v, n, g in dentro]
def planta(feitio, p, z, esc=(.8, 1.2), flor=None):      # copia tres variantes nas posicoes, com giro e tamanho proprios
    p = np.asarray(p, float).reshape(-1, 2); z = np.asarray(z, float).reshape(-1); var = [feitio() for _ in range(3)]; qv = rj.integers(0, 3, len(p)); cor = rj.integers(0, len(flor or FL), len(p)); g = rj.uniform(0, 6.283, len(p)); e = rj.uniform(*esc, len(p))
    for v in range(3):
        for m, V, n_, f in var[v]:
            for c_ in range(len(flor or FL)) if m == 'FLOR' else (None,):
                ix = np.flatnonzero((qv == v) & ((cor == c_) if c_ is not None else True))
                if not len(ix): continue
                C_, S_ = np.cos(g[ix])[:, None], np.sin(g[ix])[:, None]; gira = lambda A: np.stack([A[None, :, 0] * C_ - A[None, :, 1] * S_, A[None, :, 0] * S_ + A[None, :, 1] * C_, np.broadcast_to(A[None, :, 2], (len(ix), len(A)))], -1); W = gira(V) * e[ix][:, None, None] + np.c_[p[ix], z[ix]][:, None]; nn_ = gira(n_ / np.linalg.norm(n_, axis=1)[:, None]).reshape(-1, 3); W = W.reshape(-1, 3); ME[(flor or FL)[c_] if c_ is not None else m].append((W, nn_, W[:, :2], (f[None] + np.arange(len(ix))[:, None, None] * len(V)).reshape(-1, 3)))
def roda_(c, rx, ry, g, k, fol): t_ = np.sort(rj.uniform(0, 6.283, k)); a = np.c_[np.cos(t_) * (rx + rj.uniform(0, fol, k)), np.sin(t_) * (ry + rj.uniform(0, fol, k))]; return c + np.c_[a[:, 0] * np.cos(g) - a[:, 1] * np.sin(g), a[:, 0] * np.sin(g) + a[:, 1] * np.cos(g)]
def livre(p, z=None): p = np.asarray(p).reshape(-1, 2); return p[viv.query(p)[0] > 5.]
HO, AG, CA, VA = [], [], [], []
# clube da AGA: canteiro de hortensias na casa, vasos na borda da piscina
an_ = np.array([-ac[1], ac[0]])
HO += [cc + ac * a + an_ * s * 6.5 for s in (-1, 1) for a in np.arange(-11, 11.1, 1.5) if abs(a) > 1.8]; AG += [pc_ + ac * a + an_ * s * 9.4 for s in (-1, 1) for a in np.arange(-15, 15.1, 1.2)]
VZ = [(pc_ + ac * a + an_ * s * 7.4, nc + .1) for s in (-1, 1) for a in np.arange(-13, 13.1, 4.3)] + [(cc + ac * a + an_ * s * 6.1, nc) for s in (-1, 1) for a in (-1.5, 1.5)]
# casas, lagos
for (x_, y_, w_, d_, g_) in CASAS:
    c_ = mp([(x_, y_)])[0] - ORG[:2]; e0_ = np.array([np.cos(g_), -np.sin(g_)]); e1_ = np.array([np.sin(g_), np.cos(g_)]); HO += [c_ + e0_ * a + e1_ * s * (d_ / 2 + 1.) for s in (-1, 1) for a in np.arange(-w_ / 2, w_ / 2 + .1, 1.8) if rj.random() < .6 and abs(a) > 1.2]; VA += [c_ + e0_ * a + e1_ * (d_ / 2 + .5) for a in (-1., 1.)]
for k, (_, _, rx, ry, g_) in enumerate(LAGOS): c_ = planos[k][0]; CA += list(roda_(c_, rx * .6567 + .8, ry * .6567 + .8, -g_, 90, 2.4)); AG += list(roda_(c_, rx * .6567 + 1.5, ry * .6567 + 1.5, -g_, 26, 2.)); HO += list(roda_(c_, rx * .6567 + 3., ry * .6567 + 3., -g_, 9, 2.))
# predio dos boxes: vasos no terraco, nos fundos e na entrada da torre
o_, ax_, ay_ = QB; qb = lambda a, b: o_ + ax_ * a + ay_ * b
VZ += [(qb(a, .75), ZB + 5.) for a in np.arange(5, 240, 10.)] + [(qb(a, 17.1), ZB) for a in np.arange(0, 241, 10.)] + [(qb(a, b), ZB) for a in np.arange(247, 300, 6.) for b in (19.4,)]; AG += [qb(a, 20.) for a in np.arange(246, 311, 1.6)]
# mastros altos de luz em petala, com um projetor menor a meia altura, como o da foto da saida dos boxes; patio, saida, publico da reta e morro do Radiador (usuario). Lugar exato, quantidade e altura ESTIMADOS
mat('refletor', (.95, .95, .90), .4); LZ = []
def mastro(c, alvo, z0, za, h=17.):
    fr = (alvo - c) / np.hypot(*(alvo - c)); caixa('poste', c, fr, .24, .24, z0 - 1.5, z0 + h * .5); caixa('poste', c, fr, .16, .16, z0 + h * .5, z0 + h)
    for k in range(6): t_ = k * np.pi / 3; d_ = fr * np.cos(t_) + np.array([-fr[1], fr[0]]) * np.sin(t_); caixa('dark', c + d_ * .62, d_, .95, .46, z0 + h - .10, z0 + h + .16); caixa('refletor', c + d_ * .66, d_, .74, .36, z0 + h - .15, z0 + h - .10)
    caixa('dark', c + fr * .3, fr, .3, .5, z0 + h * .55, z0 + h * .55 + .4); LZ.append((c[0], z0 + h - .25, -c[1], alvo[0], za, -alvo[1]))
for a, b, a2, b2 in ((40, 27, 40, 34), (120, 27, 120, 34), (200, 27, 200, 34), (290, 27, 290, 34), (322, 4, 332, -8)): mastro(qb(a, b), qb(a2, b2), hz(A0 + a, BL + b), hz(A0 + a2, BL + b2))
for s_, f1, f2 in ((-90, 33, 10), (90, 33, 10)) + tuple((s, 25, 6) for s in (1925, 1985, 2045, 2105)):
    i_ = int(np.argmin(abs(SM - s_))) if s_ > 1000 else int(round(s_ / DS)) % N; la = [-min(WR[i_] + f, 42.5) for f in (f1, f2)]; pz = [(P[i_] + NN[i_] * l, float(h_at(np.array([i_]), np.array([l]))[0])) for l in la]; mastro(pz[0][0], pz[1][0], pz[0][1], pz[1][1])
np.array(LZ, '<f4').tofile(os.path.join(R, 'game/pistas/guapore/luzes_gua.bin'))
# muro da direita da reta e do morro do Radiador: hortensias entre os arbustos, touceiras no pe do muro
for a, b_, pas, de in ((-190, 612, 5.5, 1.1), (1900, 2150, 4., 2.4)):
    for s_ in np.arange(a, b_, pas):
        i_ = int(round((s_ + rj.uniform(-2, 2)) / DS)) % N; HO.append(P[i_] - NN[i_] * (WR[i_] + de + rj.uniform(0, .8)))
for lado, W_ in ((-1, WR), (1, WL)):
    i_ = np.flatnonzero((W_ < 40) & (rj.random(N) < .22) & ~((lado > 0) & ((SM > 2890) | (SM < 235)))); CA += list(P[i_] + NN[i_] * (lado * (W_[i_] - rj.uniform(.25, .7, len(i_))))[:, None])
# camping: um vaso ou outro na frente da barraca
for x_, _, y_, g_, tp, _ in AM:
    if tp in (3, 10) and rj.random() < .45: VA.append(np.array([x_, -y_]) + np.array([np.cos(g_), np.sin(g_)]) * 2.2)
# flores miudas no gramado, em manchas
ce_ = rj.integers(0, N, 330); i_ = (np.repeat(ce_, 16) + np.round(rj.normal(0, 2.2, 5280) / DS).astype(int)) % N; l_ = np.repeat(rj.choice((-1, 1), 330) * rj.uniform(9, 30, 330), 16) + rj.normal(0, 1.6, 5280); mk_ = d['mask'][i_, np.clip(np.round(l_ - OFF[0]).astype(int), 0, len(OFF) - 1)] | BRI[i_, np.clip(np.round(l_ - OFF[0]).astype(int), 0, len(OFF) - 1)]; bom = ~mk_ & (np.abs(l_) > HW[i_] + 1.5) & (l_ < WL[i_] - .4) & (l_ > -WR[i_] + .4) & (np.abs(l_) < FAR[i_, (l_ > 0).astype(int)]); i_, l_ = i_[bom], l_[bom]
planta(florzinha, P[i_] + NN[i_] * l_[:, None], h_at(i_, l_), (.8, 1.5), ['flor_branca', 'flor_amarela', 'flor_lilas'])
HO, AG, CA, VA = livre(HO), livre(AG), livre(CA), livre(VA)
planta(hortensia, HO, alt(HO) - .05, (.9, 1.7), ['flor_azul', 'flor_azul', 'flor_rosa', 'flor_lilas', 'flor_branca']); planta(agapanto, AG, alt(AG) - .02, (.8, 1.25), ['flor_lilas', 'flor_azul', 'flor_branca']); planta(capim, CA, alt(CA) - .02, (.7, 1.5))
VP = np.vstack([[p for p, _ in VZ], VA]); VH = np.r_[[z for _, z in VZ], alt(VA)]; tq = rj.integers(0, 4, len(VP))
for k, (cor, den_) in enumerate((('barro', hortensia), ('white', agapanto), ('concreto', hortensia), ('barro', agapanto))): planta(lambda: vaso(cor, den_()), VP[tq == k], VH[tq == k], (.9, 1.35))
print('jardim: %d hortensias, %d agapantos, %d touceiras, %d vasos, %d tufos de flor' % (len(HO), len(AG), len(CA), len(VP), len(i_)))
# GLB
B = bytearray(); bv, ac, pr, mj = [], [], [], []
def grava(a, ct, ty, alvo): B.extend(b'\0' * (-len(B) % 4)); bv.append(dict(buffer=0, byteOffset=len(B), byteLength=a.nbytes, target=alvo)); B.extend(a.tobytes()); x = dict(bufferView=len(bv) - 1, componentType=ct, count=len(a) if ty != 'SCALAR' else a.size, type=ty); x.update(dict(min=a.min(0).tolist(), max=a.max(0).tolist()) if ty == 'VEC3' else {}); ac.append(x); return len(ac) - 1
gira = lambda v: np.c_[v[:, 0], v[:, 2], -v[:, 1]].astype('<f4'); nos, mes, tt = [], [], 0
for n_, (cor, asp, me_, tex, alfa) in MT.items():
    if not ME[n_]: continue
    o = np.cumsum([0] + [len(p[0]) for p in ME[n_]]); v, nr, uv = (np.vstack([p[c] for p in ME[n_]]) for c in range(3)); f = np.vstack([p[3] + a for p, a in zip(ME[n_], o)]); us = np.unique(f); re = np.zeros(len(v), int); re[us] = np.arange(len(us)); v, nr, uv, f = v[us], nr[us], uv[us], re[f]; tt += len(f); pm = dict(baseColorFactor=[*map(float, cor), 1.], roughnessFactor=asp, metallicFactor=me_)
    if tex is not None: pm['baseColorTexture'] = dict(index=tex)
    mj.append(dict(name=n_, pbrMetallicRoughness=pm, **(dict(alphaMode='MASK', alphaCutoff=.5) if alfa else {}))); mes.append(dict(name=n_, primitives=[dict(attributes=dict(POSITION=grava(gira(v), 5126, 'VEC3', 34962), NORMAL=grava(gira(nr), 5126, 'VEC3', 34962), TEXCOORD_0=grava(uv.astype('<f4'), 5126, 'VEC2', 34962)), indices=grava(f.astype('<u4').ravel(), 5125, 'SCALAR', 34963), material=len(mj) - 1)])); nos.append(dict(name=n_, mesh=len(mes) - 1))
im = []
for b in IM: B.extend(b'\0' * (-len(B) % 4)); bv.append(dict(buffer=0, byteOffset=len(B), byteLength=len(b))); B.extend(b); im.append(dict(bufferView=len(bv) - 1, mimeType='image/png'))
B.extend(b'\0' * (-len(B) % 4)); j = json.dumps(dict(asset=dict(version='2.0', generator='modela_guapore.py'), scene=0, scenes=[dict(nodes=list(range(len(nos))))], nodes=nos, meshes=mes, materials=mj, accessors=ac, bufferViews=bv, buffers=[dict(byteLength=len(B))], images=im, textures=[dict(source=k) for k in range(len(im))])).encode(); j += b' ' * (-len(j) % 4)
open(os.path.join(G, 'guapore.glb'), 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(j) + len(B)) + struct.pack('<I4s', len(j), b'JSON') + j + struct.pack('<I4s', len(B), b'BIN\0') + bytes(B))
ch = np.vstack([p[1][np.unique(p[3])] for m in ('asphalt', 'asphalt2', 'grass', 'brita') for p in ME[m]]); print('triangulos %d, %.1f MB, arvores %d, chao com a normal para baixo %.2f%%, zebra para cima %.2f' % (tt, (len(B) + len(j)) / 1e6, len(q), 100 * (ch[:, 2] < 0).mean(), np.mean(np.vstack([p[1] for p in ME['kerb_it']])[:, 2] > 0)))
