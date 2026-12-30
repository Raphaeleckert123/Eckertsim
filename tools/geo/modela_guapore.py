"""Malha visual de Guapore, toda feita aqui a partir de data/guapore/pista.npz (bake_guapore.py). Saida: game/pistas/guapore/guapore.glb e mato_gua.bin.
Predio dos boxes: projeto da reforma (7.450 m2, terraco para a pista); so a area e publicada, entao 230 x 16 m em dois pisos e 40 vaos e ESTIMADO. Mata: so a posicao vem da foto."""
import os, io, json, struct, numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates as mc
from scipy.spatial import cKDTree
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); D = os.path.join(R, 'data/guapore'); G = os.path.join(R, 'game/pistas/guapore'); d = np.load(os.path.join(D, 'pista.npz')); rng = np.random.default_rng(5)
k3 = lambda a: (np.roll(a, 1, 0) + 4 * a + np.roll(a, -1, 0)) / 6
C, NN, T, Z, OFF, WR, WL, FAR, KB, HW, MID, ORG, SM, BRI = (d[k] for k in ('q', 'n', 't', 'Z', 'off', 'wr', 'wl', 'far', 'KB', 'hw', 'mid', 'org', 'sm', 'bri')); ASL = d['asl']; N = len(C); DS = float(d['ds']); L = N * DS; S = np.arange(N) * DS; ALL = np.arange(N); P = k3(C)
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
        lt = np.stack([np.broadcast_to(l, N)[ix] for l in lats], 1); n, k = lt.shape; h = np.stack([(h_at(ix, lt[:, j]) + np.broadcast_to(dz[j], N)[ix]) for j in range(k)], 1); v = np.dstack([P[ix][:, None] + NN[ix][:, None] * lt[..., None], h]); i = np.arange(n - 1)[:, None] * k + np.arange(k - 1)[None]; q = np.stack([i, i + k, i + k + 1, i, i + k + 1, i + 1], -1).reshape(-1, 3); u = np.arange(n) * DS / uv[0]; cr = np.c_[np.zeros(n), np.cumsum(np.hypot(np.diff(lt, axis=1), np.diff(h, axis=1)), 1)]; poe(m, v, q, np.dstack([np.repeat(u[:, None], k, 1), cr / uv[1]]))
def muro(m, l, h, e, on, uv=(8, 2)): sg = np.sign(np.mean(l)); a, b = (l, l + sg * e); a, b = (b, a) if sg > 0 else (a, b); lo, hi = (l, l + sg * e) if sg > 0 else (l + sg * e, l); g = h_at(ALL, l); y = lambda q, z: g + z - h_at(ALL, q); tira(m, [lo, lo, hi, hi], [y(lo, -.4), y(lo, h), y(hi, h), y(hi, -.4)], on, uv)
def caixa(m, c, ax, sx, sy, z0, z1):
    ax = np.asarray(ax, float); ay = np.array([-ax[1], ax[0]]); q = [np.asarray(c) + ax * a * sx / 2 + ay * b * sy / 2 for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; F = [(q[i], q[(i + 1) % 4]) for i in range(4)]
    for a, b in F: poe(m, [(*a, z0), (*b, z0), (*b, z1), (*a, z1)], [(0, 1, 2), (0, 2, 3)], np.array([(0, 0), (1, 0), (1, 1), (0, 1)]) * [np.hypot(*(b - a)) / 4, (z1 - z0) / 4])
    poe(m, [(*p, z1) for p in q], [(0, 1, 2), (0, 2, 3)]); poe(m, [(*p, z0) for p in q], [(0, 2, 1), (0, 3, 2)])
def ruido(n, a, s): g = sum(gaussian_filter(rng.standard_normal((n, n)), q, mode='wrap') * q for q in s); return a * g / g.std()
# materiais
mat('asphalt', asp=.9); mat('asphalt2', (.9, .9, .9), .9); mat('line', (.82, .82, .80), .6); mat('grass'); mat('concreto', (.56, .55, .52), .9); mat('steel', (.55, .56, .58), .45, .8); mat('white', (.80, .80, .78), .7); mat('dark', (.03, .03, .035), .6); mat('vidro', (.03, .05, .06), .08); mat('metal_verm', (.45, .04, .03), .6); mat('mata', (.045, .085, .03), .95)
g = ruido(256, .10, (.7, 1.6, 6)); mat('brita', asp=.95, tex=imagem((np.array([.62, .53, .40])[None, None] * (1 + g[..., None])))); pn = np.zeros((64, 64, 3)) + .055; y, x = np.mgrid[:64, :64]; pn[(y % 16) < 2] = .015; pn *= (.6 + .6 * np.sin(np.pi * x / 64))[..., None]; mat('pneus', asp=.9, tex=imagem(pn))
zb = np.zeros((32, 384, 3)); zb[:, :128] = (.0, .36, .15); zb[:, 128:256] = (.90, .90, .88); zb[:, 256:] = (.72, .05, .06); mat('zebra_it'.replace('zebra', 'kerb'), asp=.6, tex=imagem(zb * (1 + .06 * rng.standard_normal((32, 384, 1)))))
xq = np.zeros((16, 16, 3)); xq[:8, :8] = xq[8:, 8:] = 1; mat('xadrez', asp=.7, tex=imagem(xq * .85 + .02))
# pista
fr = np.linspace(-1, 1, 15); tira('asphalt', [HW * f for f in fr], [0] * 15); zb_ = lambda e: np.where(KB[:, e] > .003, KB[:, 2 + e], 0.)
for sg in (-1, 1): a, b = sorted((sg * (HW - .25), sg * (HW - .10)), key=lambda q: q.mean()); tira('line', [a, b], [.008, .008])
al = ASL > HW + .3; tira('asphalt2', [HW + (ASL - HW) * f for f in np.linspace(0, 1, 13)], [0] * 13, al)
for e, sg in ((0, -1), (1, 1)):
    on = KB[:, e] > .003; w, h = KB[:, 2 + e], KB[:, e]; q = [0, .15, .4, .7, 1., 1.03]; al_ = [0, .45, .85, 1., .9, -3.]; ls = [sg * (HW + w * f) for f in q]; hs = [h * f + .004 for f in al_]
    if sg < 0: ls, hs = ls[::-1], hs[::-1]
    tira('kerb_it', ls, hs, on, (4.5, 1.))
# chao ao lado: por celulas da grade da fisica, grama ou brita, da borda ate 43,5 m ou o meio do vao entre dois trechos
for sg, e in ((-1, 0), (1, 1)):
    ini = np.maximum(HW + zb_(e), ASL if sg > 0 else HW); fim = np.maximum(np.minimum(43.5, FAR[:, e]), ini + .6); u = np.r_[0, .4, np.arange(1, 45)] ; lt = np.minimum(ini[:, None] + u[None], fim[:, None]); lm = (lt[:, 1:] + lt[:, :-1]) / 2; b = mc(BRI.astype(float), [np.repeat(ALL[:, None], lm.shape[1], 1), sg * lm - OFF[0]], order=0) > .5
    h = np.stack([h_at(ALL, sg * lt[:, j]) for j in range(lt.shape[1])], 1); h[:, 0] -= np.where(KB[:, e] > .003, .02, 0); V = np.dstack([P[:, None] + NN[:, None] * (sg * lt)[..., None], h]); n, k = lt.shape; i = ALL[:, None] * k + np.arange(k - 1)[None]; j = np.roll(ALL, -1)[:, None] * k + np.arange(k - 1)[None]; f = np.stack([i, j, j + 1, i, j + 1, i + 1], -1).reshape(n, k - 1, 2, 3); f = f if sg > 0 else f[..., ::-1]; viva = (lt[:, 1:] - lt[:, :-1]) > .01
    for m, c in (('grass', viva & ~b), ('brita', viva & b)): poe(m, V, f[c].reshape(-1, 3), V[..., :2] / (8 if m == 'grass' else 3))
# muros: concreto, guard-rail e pneus conforme o Nobres do Grid
r_, l_ = WR < 40, WL < 40; conc_r = span((1335, 1400), (2950, 330)) & r_; conc_l = (span((1110, 1240), (1335, 1385), (1900, 2110)) & l_)
box = MID > .1; muro('white', MID, 1.05, .3, box); muro('concreto', -WR, 1., .3, conc_r); muro('concreto', WL, 1., .3, conc_l)
tun = span((1343, 1367)); muro('metal_verm', -WR - .02, 1.25, .36, tun & r_); muro('metal_verm', WL + .02, 1.25, .36, tun & l_)
PV, PF = [], []
for e, sg, w, on, co in ((0, -1, WR, r_, conc_r), (1, 1, WL, l_ & ~span((2880, 440)), conc_l)):
    gr = on & ~co; g0 = h_at(ALL, sg * w)
    for z0 in (.38, .72): lo, hi = sorted((sg * w, sg * (w + .06)), key=lambda q: q.mean()); y = lambda q, z: g0 + z - h_at(ALL, q); ls = [sg * w, sg * (w + .07), sg * (w + .02), sg * (w + .07), sg * w]; zs = [z0 - .15, z0 - .07, z0, z0 + .07, z0 + .15]; tira('steel', ls if sg > 0 else ls, [y(q, z) for q, z in zip(ls, zs)], gr, (4, 1)); tira('steel', ls[::-1], [y(q, z) for q, z in zip(ls[::-1], zs[::-1])], gr, (4, 1))
    for i in np.flatnonzero(gr)[::4]: caixa('steel', P[i] + NN[i] * sg * (w[i] + .16), T[i], .12, .12, g0[i] - .3, g0[i] + .85)
pn_on = {0: span((600, 880), (1420, 1640), (2480, 2560), (2610, 2850)) & r_, 1: span((985, 1230), (1930, 2110)) & l_}
for e, sg, w in ((0, -1, WR), (1, 1, WL)):
    for fila in range(2): q = w - .02 - .62 * (fila + 1); muro('pneus', sg * q, 1.05, .60, pn_on[e], (.62, 1.05))
# largada, portico e boxes do projeto
i0 = int(np.argmin(np.minimum(SM, SM.max() - SM + 1))); lx = np.linspace(-HW[i0] + .3, HW[i0] - .3, 9); a = P[i0] + np.outer(lx, NN[i0]); b = a + T[i0] * 1.2; ha = h_at(np.full(9, i0), lx) + .012; V = np.vstack([np.c_[a, ha], np.c_[b, ha]]); poe('xadrez', V, [t for k in range(8) for t in ((k, k + 9, k + 10), (k, k + 10, k + 1))], np.vstack([np.c_[lx / 1.2, 0 * lx], np.c_[lx / 1.2, 0 * lx + 1]]))
pt = lambda s, l: (lambda i: P[i] + NN[i] * l)(int(round((s % L) / DS)) % N); hz = lambda s, l: float(h_at(np.array([int(round((s % L) / DS)) % N]), np.array([float(l)]))[0])
# sem portico na reta (usuario)
#, pt(6, l), T[i0], .35, .35, hz(6, l) - .3, hz(6, l) + 6.6)
#c = (pt(6, -HW[i0] - 1.6) + pt(6, MID[i0] + .9)) / 2; caixa('dark', c, T[i0], .5, HW[i0] + MID[i0] + 3., hz(6, 0) + 5.6, hz(6, 0) + 6.6)
A0, NB, W1 = L - 60., 40, 5.75; zb0 = max(hz(A0 + k * 10, l) for k in range(24) for l in (28.5, 42)) + .06; ax = pt(A0 + 230, 28.4) - pt(A0, 28.4); comp = float(np.hypot(*ax)); ax /= comp; ay = np.array([-ax[1], ax[0]]); o = pt(A0, 28.4); q = lambda a, b: o + ax * a + ay * b
caixa('concreto', q(comp / 2, 8), ax, comp + 1, 17, zb0 - 2.5, zb0); caixa('white', q(comp / 2, 15.9), ax, comp, .2, zb0, zb0 + 8.2); caixa('concreto', q(comp / 2, 8), ax, comp + .6, 16.6, zb0 + 3.6, zb0 + 4.); caixa('concreto', q(comp / 2, 9.8), ax, comp + .6, 13.4, zb0 + 7.8, zb0 + 8.2); caixa('vidro', q(comp / 2, 4.6), ax, comp - .4, .1, zb0 + 4., zb0 + 7.8)
W1 = comp / NB
for k in range(NB + 1): caixa('white', q(k * W1, 8), ax, .3, 16, zb0, zb0 + 3.6); caixa('white', q(np.clip(k * W1, .2, comp - .2), 4.4), ax, .3, .3, zb0 + 4., zb0 + 7.8)
for k in range(NB): caixa('dark', q((k + .5) * W1, 9.), ax, W1 - .3, .1, zb0, zb0 + 3.6)
for z in (.55, 1.05): caixa('steel', q(comp / 2, .1), ax, comp, .06, zb0 + 4 + z - .04, zb0 + 4 + z)
caixa('white', q(-6, 8), ax, 9, 9, zb0 - 1, zb0 + 12); caixa('vidro', q(-6, 8), ax, 9.3, 9.3, zb0 + 12, zb0 + 14.6); caixa('white', q(-6, 8), ax, 10, 10, zb0 + 14.6, zb0 + 15)
# terreno em volta (relevo publico) e serra ao fundo (estimada)
M = np.load(os.path.join(D, 'mdt5.npy')).astype(float) - ORG[2]; M = gaussian_filter(M, 1); gx = np.arange(-950, 951, 5.); X, Y = np.meshgrid(gx - ORG[0], gx - ORG[1]); tr = cKDTree(P); r, kk = tr.query(np.c_[X.ravel(), Y.ravel()]); r = r.reshape(X.shape); kk = kk.reshape(X.shape); lat = ((np.c_[X.ravel(), Y.ravel()] - P[kk.ravel()]) * NN[kk.ravel()]).sum(1).reshape(X.shape); hb = h_at(kk.ravel(), np.clip(lat.ravel(), -43.4, 43.4)).reshape(X.shape); CAMP = ((SM[kk] > 2860) | (SM[kk] < 470)) & (lat < 0); w = np.clip((r - np.where(CAMP, 85, 43)) / 45, 0, 1); w = w * w * (3 - 2 * w); H = hb * (1 - w) + M * w; H = np.where(r < 43, H - .9 * np.clip((43 - r) / 5, 0, 1), H)
n = len(gx); i = np.arange(n - 1)[:, None] * n + np.arange(n - 1)[None]; perto = np.minimum.reduce([r[:-1, :-1], r[1:, :-1], r[:-1, 1:], r[1:, 1:]]) < 30; f = np.stack([i, i + 1, i + n + 1, i, i + n + 1, i + n], -1)[~perto].reshape(-1, 3); V = np.dstack([X, Y, H]).reshape(-1, 3); poe('grass', V, f, V[:, :2] / 8)
bd = np.r_[np.arange(n), np.arange(1, n) * n + n - 1, (n - 1) * n + np.arange(n - 2, -1, -1), np.arange(n - 2, 0, -1) * n]; B0 = V[bd]; ce = V[:, :2].mean(0); dr = B0[:, :2] - ce; an = np.arctan2(dr[:, 1], dr[:, 0]); mo = sum(np.sin(an * k + p) / k for k, p in ((3, .4), (5, 2.), (9, 1.), (17, 4.))); an_ = [(1., 0.), (1.35, .35), (1.9, .8), (2.8, 1.), (4.2, 1.15)]; md = B0[:, 2].mean(); RR = [np.c_[ce + dr * a, B0[:, 2] * (1 - b) + (md + 55 + 45 * mo) * b] for a, b in an_]; m = len(bd); i = np.arange(m)
poe('mata', np.vstack(RR), np.vstack([np.c_[np.r_[a * m + i, a * m + i], np.r_[(a + 1) * m + i, (a + 1) * m + (i + 1) % m], np.r_[(a + 1) * m + (i + 1) % m, a * m + (i + 1) % m]] for a in range(len(RR) - 1)]))
# mata: verde escuro e rugoso na foto; so as posicoes
F = np.asarray(Image.open(os.path.join(R, 'data/raw/guapore/foto.jpg'))).astype(float); lu = gaussian_filter(F.mean(-1), 6); ve = gaussian_filter(F[..., 1] - F[..., 0], 6); rg = np.sqrt(gaussian_filter((F.mean(-1) - lu) ** 2, 6)); mm = (lu < 78) & (ve > 6) & (rg > 6); q = rng.uniform(-630, 630, (60000, 2)); ok = mm[np.clip((1600 - q[:, 1] / .4).astype(int), 0, 3199), np.clip((1600 + q[:, 0] / .4).astype(int), 0, 3199)]; q = q[ok] - ORG[:2]; r, kk = tr.query(q); lt = ((q - P[kk]) * NN[kk]).sum(1); li = np.where(lt > 0, WL[kk], WR[kk]); ok = (r > np.minimum(li, 40) + 4) & (r > 14); ok &= ~((SM[kk] > 2850) | (SM[kk] < 260)) | (lt < 0) | (r > 60); ok &= ~(((SM[kk] > 2850) | (SM[kk] < 480)) & (lt < 0) & (r < 82)); q, r, kk, lt = q[ok], r[ok], kk[ok], lt[ok]
o = np.argsort(r + rng.uniform(0, 260, len(r))); fica = []; ce_ = set()
for k in o:
    c = (int(q[k, 0] // 6), int(q[k, 1] // 6))
    if c in ce_: continue
    ce_.add(c); fica.append(k)
    if len(fica) >= 7500: break
q, r, kk, lt = q[fica], r[fica], kk[fica], lt[fica]; hT = mc(H, [(q[:, 1] + ORG[1] + 950) / 5, (q[:, 0] + ORG[0] + 950) / 5], order=1); hz_ = np.where(r < 43, h_at(kk, lt), hT); u = rng.random(len(q)); sp = np.where(u < .30, 0, np.where(u < .58, 1, np.where(u < .80, 2, np.where(u < .93, 5, 3)))); np.c_[q[:, 0], hz_ - .1, -q[:, 1], rng.random(len(q)) * 6.28, rng.uniform(.75, 1.2, len(q)), sp].astype('<f4').tofile(os.path.join(G, 'mato_gua.bin'))
# camping plano a direita da reta: carros, barracas, churrasqueiras, mesas, mastros e tendas do jogo (x, y, z, giro, tipo, sorteio) e gente
AM, GE = [], []; ra = np.random.default_rng(9)
for s_ in np.arange(-150, 200, 11.):
    for fil in (31., 45., 60.):
        if ra.random() < .18: continue
        i_ = int(round((s_ + ra.uniform(-2, 2)) / DS)) % N; g_ = float(np.arctan2(T[i_, 1], T[i_, 0]))
        def bota(ds_, l_, tp, giro=0., lst=AM): i2 = int(round((i_ * DS + ds_) / DS)) % N; l2 = -max(l_, WR[i2] + 3.); p_ = P[i2] + NN[i2] * l2; z_ = float(h_at(np.array([i2]), np.array([max(l2, -43.)]))[0]); lst.append((p_[0], z_, -p_[1], g_ + giro, tp, ra.random()))
        bota(0, fil, ra.integers(0, 3), np.pi / 2 + ra.uniform(-.15, .15)); bota(4., fil + 1, 3 if ra.random() < .7 else 10, ra.uniform(-.3, .3))
        if ra.random() < .55: bota(2., fil - 4.5, 4); bota(3.6, fil - 4.8, 5)
        if ra.random() < .2: bota(5.5, fil - 3, 6)
        for _ in range(ra.integers(1, 4)): bota(ra.uniform(0, 6), fil - ra.uniform(3, 6.5), ra.integers(0, 3), ra.uniform(0, 6.28), GE)
np.array(AM, '<f4').tofile(os.path.join(G, 'ambiente_gua.bin')); np.array(GE, '<f4').tofile(os.path.join(G, 'publico_gua.bin'))
# GLB
B = bytearray(); bv, ac, pr, mj = [], [], [], []
def grava(a, ct, ty, alvo): B.extend(b'\0' * (-len(B) % 4)); bv.append(dict(buffer=0, byteOffset=len(B), byteLength=a.nbytes, target=alvo)); B.extend(a.tobytes()); x = dict(bufferView=len(bv) - 1, componentType=ct, count=len(a) if ty != 'SCALAR' else a.size, type=ty); x.update(dict(min=a.min(0).tolist(), max=a.max(0).tolist()) if ty == 'VEC3' else {}); ac.append(x); return len(ac) - 1
gira = lambda v: np.c_[v[:, 0], v[:, 2], -v[:, 1]].astype('<f4'); nos, mes, tt = [], [], 0
for n_, (cor, asp, me_, tex, alfa) in MT.items():
    if not ME[n_]: continue
    o = np.cumsum([0] + [len(p[0]) for p in ME[n_]]); v, nr, uv = (np.vstack([p[c] for p in ME[n_]]) for c in range(3)); f = np.vstack([p[3] + a for p, a in zip(ME[n_], o)]); us = np.unique(f); re = np.zeros(len(v), int); re[us] = np.arange(len(us)); v, nr, uv, f = v[us], nr[us], uv[us], re[f]; tt += len(f); pm = dict(baseColorFactor=[*map(float, cor), 1.], roughnessFactor=asp, metallicFactor=me_)
    if tex is not None: pm['baseColorTexture'] = dict(index=tex)
    mj.append(dict(name=n_, pbrMetallicRoughness=pm)); mes.append(dict(name=n_, primitives=[dict(attributes=dict(POSITION=grava(gira(v), 5126, 'VEC3', 34962), NORMAL=grava(gira(nr), 5126, 'VEC3', 34962), TEXCOORD_0=grava(uv.astype('<f4'), 5126, 'VEC2', 34962)), indices=grava(f.astype('<u4').ravel(), 5125, 'SCALAR', 34963), material=len(mj) - 1)])); nos.append(dict(name=n_, mesh=len(mes) - 1))
im = []
for b in IM: B.extend(b'\0' * (-len(B) % 4)); bv.append(dict(buffer=0, byteOffset=len(B), byteLength=len(b))); B.extend(b); im.append(dict(bufferView=len(bv) - 1, mimeType='image/png'))
B.extend(b'\0' * (-len(B) % 4)); j = json.dumps(dict(asset=dict(version='2.0', generator='modela_guapore.py'), scene=0, scenes=[dict(nodes=list(range(len(nos))))], nodes=nos, meshes=mes, materials=mj, accessors=ac, bufferViews=bv, buffers=[dict(byteLength=len(B))], images=im, textures=[dict(source=k) for k in range(len(im))])).encode(); j += b' ' * (-len(j) % 4)
open(os.path.join(G, 'guapore.glb'), 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(j) + len(B)) + struct.pack('<I4s', len(j), b'JSON') + j + struct.pack('<I4s', len(B), b'BIN\0') + bytes(B))
ch = np.vstack([p[1][np.unique(p[3])] for m in ('asphalt', 'asphalt2', 'grass', 'brita') for p in ME[m]]); print('triangulos %d, %.1f MB, arvores %d, chao com a normal para baixo %.2f%%, zebra para cima %.2f' % (tt, (len(B) + len(j)) / 1e6, len(q), 100 * (ch[:, 2] < 0).mean(), np.mean(np.vstack([p[1] for p in ME['kerb_it']])[:, 2] > 0)))
