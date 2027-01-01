"""Malha visual de Santa Cruz do Sul, toda feita aqui a partir de data/santacruz/pista.npz (bake_santacruz.py) e dos pontos lidos no satelite. Saida: santacruz.glb e mato_scs.bin.
Cores: foto de 10/09/2025 e foto de corrida de agosto de 2026 (muros verdes). ESTIMADOS: altura de predios, muros, cercas, tunel e arquibancadas."""
import os, sys, io, json, struct, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates as mc
from scipy.spatial import cKDTree
from shapely.geometry import Polygon, box as sbox
from shapely.ops import triangulate, unary_union
import santacruz_tracado as V
from bake_santacruz import dentro, st
R, D = V.R, V.D; G = os.path.join(R, 'game/pistas/santacruz'); d = np.load(os.path.join(D, 'pista.npz')); rng = np.random.default_rng(5)
C, NN, T, Z, OFF, KB, HL, HR, ORG, MASK = (d[k] for k in ('q', 'n', 't', 'Z', 'off', 'KB', 'hl', 'hr', 'org', 'mask')); BP, BN, BT, BZ, BO, BL, BR, G0, G1 = (d[k] for k in ('P', 'NN', 'T', 'Zb', 'bo', 'bhl', 'bhr', 'g0', 'g1')); N = len(C); DS = float(d['ds']); L = N * DS; ALL = np.arange(N); K = len(BP); O2 = ORG[:2]
k3 = lambda a: (np.roll(a, 1, 0) + 4 * a + np.roll(a, -1, 0)) / 6
P = k3(C); Zp = np.c_[2 * Z[:, :1] - Z[:, 1:2], Z, 2 * Z[:, -1:] - Z[:, -2:-1]]; Zs = k3((Zp[:, :-2] + 4 * Zp[:, 1:-1] + Zp[:, 2:]) / 6)      # a fisica usa B-spline: a malha segue a mesma conta
def h_at(i, l): f = np.clip(l - OFF[0], 0, len(OFF) - 1.001); j = f.astype(int); f = f - j; return Zs[i, j] * (1 - f) + Zs[i, j + 1] * f
def hb_at(i, l): f = np.clip(l - BO[0], 0, len(BO) - 1.001); j = f.astype(int); f = f - j; return BZ[i, j] * (1 - f) + BZ[i, j + 1] * f
M = gaussian_filter(np.load(os.path.join(D, 'mdt5.npy')).astype(float), 1.2) - ORG[2]; ter = lambda p: mc(M, [(p[:, 1] + O2[1] + 850) / 5, (p[:, 0] + O2[0] + 1000) / 5], order=1, mode='nearest')
tr, tb = cKDTree(P), cKDTree(BP[int(G0):int(G1)])
def alt0(p, baixa=0.):
    """Altura do chao em qualquer ponto: secao da fisica perto da pista e do box, relevo publico longe. baixa: quanto afunda debaixo do asfalto."""
    p = np.asarray(p, float).reshape(-1, 2); r, i = tr.query(p); l = ((p - P[i]) * NN[i]).sum(1); u = st((r - 34) / 9); h = h_at(i, np.clip(l, -43.4, 43.4)) * (1 - u) + ter(p) * u; e = np.where(l > 0, HL[i], HR[i]); h = h - baixa * (np.abs(l) < e + 1.2) * (r < 16)
    rb, j = tb.query(p); j = j + int(G0); lb = ((p - BP[j]) * BN[j]).sum(1); eb = np.where(lb > 0, BL[j], BR[j]); w = 1 - st((np.abs(lb) - eb - 1.5) / 16); w = w * (1 - st(np.sqrt(np.maximum(rb ** 2 - lb ** 2, 0)) / 22)); w = np.where((rb < 26) & (np.abs(l) > e + 1.5), w, 0) ; return h * (1 - w) + (hb_at(j, lb) - baixa * (np.abs(lb) < eb + 1.2)) * w
# Tunel de acesso por baixo da pista: a estrada passa num corte de terra dos dois lados. Vao de 4,6 m ESTIMADO pelas fotos de 2016
TY0, TY1 = -278.6, -255.2; _ac = V.reamostra(np.array(V.ACESSO, float), 1., False) - O2; _ac = _ac[(_ac[:, 1] + O2[1] > -360) & (_ac[:, 0] + O2[0] < -138)]; _ay = _ac[:, 1] + O2[1]; _kt = int(np.argmin(np.hypot(*(P + O2 - (-160.5, -267)).T))); ZT = float(Zs[_kt].mean()) - 5.7
_ad = np.maximum(np.maximum(TY0 - _ay, _ay - TY1), 0); _az = gaussian_filter(np.minimum(alt0(_ac), ZT + .075 * _ad + .0006 * _ad ** 2), 4, mode='nearest'); _at = cKDTree(_ac)
# Barranco atras dos muros e das barreiras do lado de fora: existe em toda a volta nas fotos; altura ESTIMADA (2,2 m atras do muro da reta, cerca de 1 m no resto)
from santacruz_muros import MUROS, SOLTOS
_b = np.vstack([w for l_, t_, w in MUROS if l_ == -1]) - O2; _bn = np.vstack([np.c_[-g[:, 1], g[:, 0]] / np.hypot(*g.T)[:, None] for g in (np.gradient(w, axis=0) for l_, t_, w in MUROS if l_ == -1)]); _bh = np.concatenate([np.full(len(w), {'concreto': 2.2, 'pneus': 1.1, 'cerca': 1.7}[t_]) for l_, t_, w in MUROS if l_ == -1]); _X = _b + O2; _bh = _bh * np.clip((np.hypot(_X[:, 0] + 160, _X[:, 1] + 278) - 38) / 30, 0, 1); _bh = gaussian_filter(_bh, 14, mode='nearest'); _bz = gaussian_filter(alt0(_b), 5, mode='nearest'); _bk = cKDTree(_b)
def alt(p, baixa=0., corte=True):
    """Altura do chao com barrancos e com o corte do tunel."""
    p = np.asarray(p, float).reshape(-1, 2); h = alt0(p, baixa); r, i = _bk.query(p); fora = -((p - _b[i]) * _bn[i]).sum(1) > .3 * r; h = np.where(fora & (r > .4) & (r < 34) & (tr.query(p)[0] < 95), np.maximum(h, _bz[i] + _bh[i] * st((r - .6) / 4.6) * (1 - st((r - 11) / 20))), h)
    if corte: y = p[:, 1] + O2[1]; d_, j = _at.query(p); h = np.where((d_ < 26) & ((y < TY0) | (y > TY1)), np.minimum(h, _az[j] + np.maximum(d_ - 4.7, 0) / 1.25), h)
    return h
cruz = lambda a, b: a[0] * b[1] - a[1] * b[0]
MT, ME, IM = {}, {}, []
def imagem(a): b = io.BytesIO(); Image.fromarray((np.clip(a, 0, 1) * 255).astype('u1')).save(b, 'PNG'); IM.append(b.getvalue()); return len(IM) - 1
def mat(n, cor=(1, 1, 1), asp=.85, metal=0., tex=None, alfa=None): MT[n] = (cor, asp, metal, tex, alfa); ME[n] = []
def poe(m, v, f, uv=None):
    v, f = np.asarray(v, float).reshape(-1, 3), np.asarray(f, int).reshape(-1, 3); fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); nr = np.zeros_like(v)
    for k in range(3): np.add.at(nr, f[:, k], fn)
    ME[m].append((v, nr / np.maximum(np.linalg.norm(nr, axis=1), 1e-9)[:, None], v[:, :2] / 8 if uv is None else np.asarray(uv, float).reshape(-1, 2), f))
def fita(m, A, Nn, h, ix, lats, dz, uv=(8, 8), abs_=False, s0=0.):      # faixa ao longo de um eixo; lats da direita para a esquerda
    n, k = len(ix), len(lats); lt = np.stack([np.broadcast_to(l, len(A))[ix] for l in lats], 1).astype(float); y = np.stack([h(ix, lt[:, j]) + np.broadcast_to(dz[j], len(A))[ix] for j in range(k)], 1); v = np.dstack([A[ix][:, None] + Nn[ix][:, None] * lt[..., None], y]); i = np.arange(n - 1)[:, None] * k + np.arange(k - 1)[None]; f = np.stack([i, i + k, i + k + 1, i, i + k + 1, i + 1], -1).reshape(-1, 3); s = np.arange(n) * DS + s0
    cr = np.c_[np.zeros(n), np.cumsum(np.hypot(np.diff(lt, axis=1), np.diff(y, axis=1)), 1)]; poe(m, v, f, np.dstack([np.repeat((s / 12)[:, None], k, 1), 1 - lt / 12]) if abs_ else np.dstack([np.repeat((s / uv[0])[:, None], k, 1), cr / uv[1]]))
volta = np.r_[ALL, 0]; trecho = lambda a, b: (int(round(a / DS)) + np.arange(int(round(((b - a) % L) / DS)) + 1)) % N
pista = lambda m, ix, lats, dz, **k: fita(m, P, NN, h_at, ix, lats, dz, **k); pit = lambda m, a, b, lats, dz, **k: fita(m, BP, BN, hb_at, np.arange(int(a), int(b) + 1), lats, dz, **k)
def caixa(m, c, ax, sx, sy, z0, z1):
    ax = np.asarray(ax, float); ay = np.array([-ax[1], ax[0]]); q = [np.asarray(c) + ax * a * sx / 2 + ay * b * sy / 2 for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for i in range(4): a, b = q[i], q[(i + 1) % 4]; poe(m, [(*a, z0), (*b, z0), (*b, z1), (*a, z1)], [(0, 1, 2), (0, 2, 3)], np.array([(0, 0), (1, 0), (1, 1), (0, 1)]) * [np.hypot(*(b - a)) / 4, (z1 - z0) / 4])
    poe(m, [(*p, z1) for p in q], [(0, 1, 2), (0, 2, 3)]); poe(m, [(*p, z0) for p in q], [(0, 2, 1), (0, 3, 2)])
def ruido(n, a, s): g = sum(gaussian_filter(rng.standard_normal((n, n)), q, mode='wrap') * q for q in s); return a * g / g.std()
mat('asphalt', asp=.9); mat('asphalt2', (.9, .9, .9), .9); mat('line', (.82, .82, .80), .6); mat('line_am', (.78, .58, .08), .6); mat('grass'); mat('brita', (.55, .52, .47), .95); mat('concreto', (.56, .55, .52), .9); mat('white', (.80, .80, .78), .7); mat('barro', (.30, .115, .055), .95); mat('dark', (.03, .03, .035), .5); mat('telhado', (.62, .61, .57), .55, .3); mat('parede', (.74, .73, .69), .85); mat('faixa_ed', (.12, .46, .25), .8); mat('steel', (.36, .35, .34), .5, .7); mat('verde', (.22, .48, .30), .75); mat('azul', (.05, .16, .42), .8); mat('borracha', (.035, .035, .037), .9)
mw = np.ones((256, 1024, 3)) * np.array([.80, .79, .75]); nz_ = gaussian_filter(rng.standard_normal((256, 1024)), (5, 9), mode='wrap'); nz_ /= nz_.std(); nf = gaussian_filter(rng.standard_normal((256, 1024)), .8, mode='wrap'); nf /= nf.std(); ve_ = gaussian_filter(rng.standard_normal((256, 1024)), (40, 1.6), mode='wrap'); ve_ /= ve_.std(); yy = np.linspace(0, 1, 256)[:, None]
mw *= (1 + .045 * nz_ + .03 * nf - .10 * np.clip(ve_ - .6, 0, 2) * (1 - yy) - .30 * np.clip(yy - .70, 0, 1) * (1.4 + .5 * nz_))[..., None]; mw[:, :5] *= .45; mw[:, 5:9] *= .8; mat('muro', asp=.88, tex=imagem(mw))      # placas de 4 m com junta, escorrido e sujeira no pe
g_ = ruido(256, .13, (.7, 1.4, 8)); mat('cascalho', asp=.95, tex=imagem(np.array([.58, .50, .43])[None, None] * (1 + g_[..., None]))); g_ = ruido(256, .10, (.7, 3, 14)); mat('conc_claro', asp=.92, tex=imagem(np.array([.60, .58, .54])[None, None] * (1 + g_[..., None])))
zw = np.ones((32, 256, 3)) * .86; zw[:, :5] = .35; zw *= 1 + .05 * rng.standard_normal((32, 256, 1)); mat('kerb_br', asp=.6, tex=imagem(zw)); zb = np.zeros((32, 256, 3)); zb[:, :128] = (.90, .90, .88); zb[:] = (.06, .26, .46); zb[:, 178:] = (.05, .30, .15); zb[:, 78:178] = (.90, .90, .88); mat('kerb_vd', asp=.6, tex=imagem(zb * (1 + .06 * rng.standard_normal((32, 256, 1))))); fy, fx = np.mgrid[:128, :128]; fi = (((fx + fy) % 16) < 1.6) | (((fx - fy) % 16) < 1.6); tl = np.zeros((128, 128, 4)); tl[..., :3] = .42; tl[..., 3] = fi; mat('fence', asp=.8, metal=.3, tex=imagem(tl), alfa='MASK')
mat('salsicha', (.86, .60, .04), .6)
g_ = ruido(256, .10, (.7, 3, 20)); mat('terra', asp=.95, tex=imagem(np.array([.45, .31, .22])[None, None] * (1 + g_[..., None])))
cr = np.ones((1024, 1024, 3)) * np.array([.50, .475, .42]); g_ = gaussian_filter(rng.standard_normal((1024, 1024)), (30, 90), mode='wrap'); g_ /= g_.std(); g2 = gaussian_filter(rng.standard_normal((1024, 1024)), 1., mode='wrap'); g2 /= g2.std(); cr *= (1 + .05 * g_ + .05 * g2)[..., None]; cr[:, ::256] *= .55; cr[:, 1::256] *= .7; cr[::512] *= .6; mat('conc_reta', asp=.88, tex=imagem(cr))      # placas de 3 m com junta; o motor pinta de asfalto qualquer material chamado concreto_rua
ap = np.ones((64, 256, 3)) * np.array([.84, .84, .82]); ap *= (1 + .025 * rng.standard_normal((64, 256)))[..., None]; mat('apoio', asp=.92, tex=imagem(ap))      # faixa lisa pintada de branco: e assim no satelite de 09/2025, a superficie mais clara da reta
mv = mw / mw.mean() * np.array([.40, .66, .47]); mat('muro_vd', asp=.85, tex=imagem(mv))
# ---- pista, concreto da reta, linhas e zebras
ic = int(np.argmin(np.hypot(*(P + O2 - (-26.5, -183)).T))); rua = np.arange(ic, N + 1) % N; asf = np.arange(0, ic + 1); fr17 = [-HR + (HL + HR) * f for f in np.linspace(0, 1, 17)]
pista('asphalt', asf, fr17, [0] * 17, abs_=True); pista('conc_reta', rua, fr17, [0] * 17, abs_=True)
S_ = ALL * DS; eb = (S_ > 2985) & (S_ < 3078) | (S_ > 78) & (S_ < 172); k0 = int(round(172 / DS)); k1 = int(round(2985 / DS)); k2 = int(round(3078 / DS)); k3_ = int(round(58 / DS))
pista('line', volta, [-HR + .08, -HR + .22], [.010, .010]); pista('line', np.arange(k0, k1 + 1), [HL - .22, HL - .08], [.010, .010]); pista('line', np.arange(k2, N + k3_ + 1) % N, [HL - .22, HL - .08], [.010, .010])
so = lambda m: [q for q in (np.r_[t_, (t_[-1] + 1) % N] for t_ in np.split(np.flatnonzero(m), np.flatnonzero(np.diff(np.flatnonzero(m)) > 1) + 1)) if len(q) > 2]
BX = dict(x.split() for x in open(os.path.join(G, 'santacruz.box'))); n_sal = 0
for z in V.ZEB:      # cada zebra com os blocos brancos na posicao medida na foto
    sg, j = z['lado'], int(z['lado'] > 0); i0, i1 = (int(tr.query(np.array(z[k_]) - O2)[1]) for k_ in ('ini', 'fim')); ix = (i0 - 2 + np.arange((i1 - i0) % N + 5)) % N; w, h, e = KB[:, 2 + j], KB[:, j], HL if sg > 0 else HR; q = [0, .15, .4, .7, 1., 1.05]; a_ = [0, .45, .85, 1., .9, -2.5]; ls = [sg * (e + w * f) for f in q]; hs = [h * f + .004 for f in a_]; ps, s0 = 6.2, 0.
    if len(z['blocos']) > 3:
        c = np.array(z['blocos']) - O2; ic_ = tr.query(c)[1]; sb = ((ic_ - ix[0]) % N) * DS + ((c - P[ic_]) * T[ic_]).sum(1); sb = np.where(sb > L / 2, sb - L, sb); k_ = np.round((sb - sb[0]) / 6.2); ps, b_z = np.polyfit(k_, sb, 1); ps = float(np.clip(ps, 5.6, 6.8)); s0 = .5 * ps - float(np.median(sb - ps * k_))
    if sg < 0: ls, hs = ls[::-1], hs[::-1]
    if z['larga']:      # S em descida: blocos e, atras, a salsicha amarela; o mesmo perfil da fisica (track.cpp)
        x_ = np.r_[np.linspace(0, 1.25, 8), np.linspace(1.25, 1.95, 13), 2., 2.06]; u_z = x_ / 2; sm = lambda a: np.clip(a, 0, 1) ** 2 * (3 - 2 * np.clip(a, 0, 1)); fk = sm(u_z / .35) * sm((1 - u_z) / .35); a0, a1 = (float(BX['sal%d_%s' % (n_sal, k_)]) for k_ in ('ini', 'fim')); d_ = (ALL * DS - a0) % L; cp = (a1 - a0) % L; en = np.where(d_ < cp, sm(np.minimum(d_, cp - d_) / .8), 0.); q_ = np.maximum(1 - ((x_ - 1.6) / .35) ** 2, 0); n_sal += 1
        ls = [sg * (e + v) for v in x_]; hs = [h * a + .08 * en * c + .004 - (.12 if v > 2.01 else 0) for v, a, c in zip(x_, fk, q_)]; s0 = 3.1 - 2.55 - 2 * DS
        for m_, c0, c1 in (('kerb_vd', 0, 8), ('salsicha', 8, len(x_))):
            l1, h1 = (ls[c0:c1], hs[c0:c1]) if sg > 0 else (ls[c0:c1][::-1], hs[c0:c1][::-1]); pista(m_, ix, l1, h1, uv=(6.2, 1.), s0=s0)
        continue
    pista('kerb_vd', ix, ls, hs, uv=(ps, 1.), s0=s0)
import shapely; tol_ = V._tolerancia()
for sg, e, j in ((-1, HR, 0), (1, HL, 1)):      # saia de grama: emenda a borda da pista no terreno
    w = np.where(KB[:, j] > .003, KB[:, 2 + j], 0); ls = [sg * (e + w), sg * (e + w + .8), sg * (e + w + 2.2)]; es_ = shapely.contains_xy(tol_, *(P + sg * NN * (e + w + .4)[:, None] + O2).T) * .07; hs = [-.012 - es_, -.02 - es_, -.09 - es_]      # onde ha asfalto de tolerancia a grama passa por baixo
    if sg < 0: ls, hs = ls[::-1], hs[::-1]
    for ix in ([volta] if sg < 0 else [np.arange(int(176 / DS), int(3012 / DS)), np.arange(int(3079 / DS), N + int(56 / DS)) % N]): pista('grass', ix, ls, hs)      # nos bicos do box e tudo asfalto
def barra(m, A, Nn, Tt, h, i, l0, l1, e, z=.016, ds=0.): lx = np.linspace(l0, l1, max(2, int(abs(l1 - l0)) + 1)); n = len(lx); V_ = np.vstack([np.c_[A[i] + np.outer(lx, Nn[i]) + Tt[i] * (ds + o), h(np.full(n, i), lx) + z] for o in (-e / 2, e / 2)]); poe(m, V_, [t for k in range(n - 1) for t in ((k, k + n, k + n + 1), (k, k + n + 1, k + 1))][::1] if l1 > l0 else [t for k in range(n - 1) for t in ((k, k + n + 1, k + n), (k, k + 1, k + n + 1))])
bp = lambda s, l0, l1, e, m='line': barra(m, P, NN, T, h_at, int(round((s % L) / DS)) % N, l0, l1, e); bb = lambda s, l0, l1, e, m='line': barra(m, BP, BN, BT, hb_at, int(s), l0, l1, e, .045)

bp(0, -HR[0] + .2, HL[0] - .2, .45); bp(3.2, -HR[3] + .2, HL[3] - .2, .12)
for l_ in (1.6, -1.5): pista('line', trecho(8, 230), [l_ - .07, l_ + .07], [.014, .014])
for k in range(20):      # grid lido na foto: fila de 14 m, a da direita 7 m na frente
    for s, c in ((-9.5 - 14 * k, -1.6), (-16.5 - 14 * k, 3.6)):
        c = c - .5 * st((-s - 215) / 40); bp(s, c - 1.25, c + 1.25, .12)
        for q in (-1.25, 1.25): pista('line', trecho((s - 1.2) % L, s % L), [c + q - .06, c + q + .06], [.014, .014])
def poli(m, S, L_, e, z=.016): S = np.asarray(S, float); x = np.arange(S[0], S[-1] + .01, 1.); ix = np.round((x % L) / DS).astype(int) % N; l = np.interp(x, S, L_); full = np.zeros(N); full[ix] = l; pista(m, ix, [full - e / 2, full + e / 2], [z, z])
poli('line', [82, 100, 118, 140, 163], [6.95, 6.6, 5.9, 5.4, 4.85], .16)
poli('line', V.SAIDA_FORA[2:, 0], V.SAIDA_FORA[2:, 1], .15, .052)
def zebrado(s0, s1, lb, lt, n_, sg):      # setas pintadas dos bicos do box
    for k in range(n_):
        f = (k + .5) / n_; s = s0 + (s1 - s0) * f; b_, t_ = np.interp(f, [0, 1], lb), np.interp(f, [0, 1], lt); me = (b_ + t_) / 2
        for q in (b_, t_):
            lt_ = np.linspace(me, q, max(3, int(abs(q - me) * 2) + 2)); x_ = ((s - sg * abs(lt_ - me) * .9) % L) / DS; j_ = np.floor(x_).astype(int) % N; w_ = (x_ % 1)[:, None]; mi_ = lambda A: A[j_] * (1 - w_) + A[(j_ + 1) % N] * w_; X = np.vstack([np.c_[mi_(P) + mi_(NN) * lt_[:, None] + mi_(T) * o, h_at(j_, lt_) + .02 + .035 * np.clip((lt_ - HL[j_] + .5) / .4, 0, 1)] for o in (-.28, .28)]); m = len(lt_); f_ = np.array([t for a in range(m - 1) for t in ((a, a + m, a + m + 1), (a, a + m + 1, a + 1))]); nz = np.cross(X[f_[0, 1]] - X[f_[0, 0]], X[f_[0, 2]] - X[f_[0, 0]])[2]; poe('line', X, f_ if nz > 0 else f_[:, ::-1])
zebrado(61, 82, (7.4, 6.9), (9.6, 7.5), 10, 1)
# ---- box
g0, g1 = int(G0), int(G1); fr = np.linspace(0, 1, 9); _, ib = tr.query(BP); lb_ = ((BP - P[ib]) * NN[ib]).sum(1); ml_ = lb_ - HL[ib]; e0, e1 = int(np.flatnonzero(ml_ > 0)[0]), int(np.flatnonzero(ml_ > 0)[-1]); lad = np.sign(((P[ib] - BP) * BN).sum(1)); dist = np.maximum(ml_ + .1, .05); lo, hi = -BR.copy(), BL.copy()
for m_ in (np.arange(K) < g0 + 25, np.arange(K) > g1 - 40): lo = np.where(m_ & (lad < 0), -np.minimum(BR, dist), lo); hi = np.where(m_ & (lad > 0), np.minimum(BL, dist), hi)
_k = np.arange(K); _t = np.clip((_k - (e1 - 48)) / 48, 0, 1); hi = hi * (1 - _t) + .1 * _t; _t = np.clip((e0 + 34 - _k) / 34, 0, 1); hi = hi * (1 - _t) + .1 * _t      # as pontas do box afinam ate sumir na borda da pista
pit('asphalt2', e0, e1, [lo + (hi - lo) * f for f in fr], [.040] * 9, abs_=True); kE = int(np.argmin(np.hypot(*(BP + O2 - (-90, -248.5)).T))); kS = int(np.argmin(np.hypot(*(BP + O2 - (62.6, 66.)).T))); pit('line', kE, kS, [lo + .12, lo + .26], [.055, .055]); pit('line', kE, 296, [hi - .26, hi - .12], [.055, .055])
lp = np.interp(ALL, *(lambda o: (np.maximum.accumulate(ib[o] + np.arange(len(o)) * 1e-6), lb_[o]))(np.arange(g1 - 45, e1 + 1))); le_ = np.interp(ALL, *(lambda o: (np.maximum.accumulate(ib[o] + np.arange(len(o)) * 1e-6), lb_[o]))(np.arange(e0, g0 + 12)))
_sf = ALL * DS; lp = np.where((_sf > 60) & (_sf < 176), np.maximum(lp, np.interp(_sf, *V.SAIDA_FORA.T) + .15), lp)      # sobrava uma cunha de grama entre a linha de fora e a pista
bico = lambda ix, l1: pista('asphalt2', ix, [HL - .05 + (np.maximum(l1, HL) - HL + .05) * f for f in np.linspace(0, 1, 5)], [.004, .02, .03, .035, .035], abs_=True)
BICOS = [Polygon(np.vstack([(P + NN * (HL - .3)[:, None])[a:b], (P + NN * np.maximum(l, HL)[:, None])[a:b][::-1]])).buffer(0).buffer(1.4) for a, b, l in ((int(56 / DS), int(178 / DS), lp), (int(3010 / DS), int(3080 / DS), le_))]
bico(np.arange(int(56 / DS), int(178 / DS)), lp); bico(np.arange(int(3010 / DS), int(3080 / DS)), le_)
b_ = json.loads('{' + ','.join('"%s":%s' % tuple(l.split()) for l in open(os.path.join(G, 'santacruz.box')) if l.strip()) + '}'); v0, ps, nv = b_['vaga0'], b_['passo'], int(b_['vagas']); pit('line_am', v0 - 6, v0 + (nv - 1) * ps + 6, [np.full(K, .38), np.full(K, .52)], [.055, .055])
for a, z in ((e0, 268), (576, e1)): pit('grass', a, z, [hi, hi + 1.1, hi + 3.6], [.03, .0, -.10] if a < 400 else [.0, -.03, -.10])
pit('grass', g0, g1, [lo - 3.2, lo - 1.1, lo], [-.10, .0, .03])      # saia de grama do box
for k in range(nv + 1): bb(v0 + (k - .5) * ps, .6, 3.6, .12)
for s in (b_['lim0'], b_['lim1']): bb(s, lo[int(s)] + .1, hi[int(s)] - .1, .35)
# ---- terreno
PA = 2.5; gx, gy = np.arange(-642.5, 445.1, PA) - O2[0], np.arange(-492.5, 845.1, PA) - O2[1]; X, Y = np.meshgrid(gx, gy); q = np.c_[X.ravel(), Y.ravel()]; sob = V.piso(q + O2) | V.piso(q + O2, 'brita') | shapely.contains_xy(tol_.buffer(1.8), *(q + O2).T); H = alt(q, .10).reshape(X.shape) - .04 * sob.reshape(X.shape); import shapely; nb_ = np.any([shapely.contains_xy(b_c, q[:, 0], q[:, 1]) for b_c in BICOS + [Polygon(np.vstack([BP[e0:e1 + 1] + BN[e0:e1 + 1] * lo[e0:e1 + 1, None], (BP[e0:e1 + 1] + BN[e0:e1 + 1] * hi[e0:e1 + 1, None])[::-1]])).buffer(0).buffer(1.9)]], 0).reshape(X.shape); H = H - .22 * nb_; n = len(gx); i = np.arange(len(gy) - 1)[:, None] * n + np.arange(n - 1)[None]; Fg = np.stack([i, i + 1, i + n + 1, i, i + n + 1, i + n], -1).reshape(-1, 3); Vg = np.dstack([X, Y, H]).reshape(-1, 3)
cg = Vg[Fg].mean(1)[:, :2] + O2; dz_ = np.ptp(Vg[Fg][:, :, 2], axis=1); boca = (abs(cg[:, 0] + 160.7) < 13) & ((abs(cg[:, 1] - TY0) < 3.2) | (abs(cg[:, 1] - TY1) < 3.2)) & (dz_ > 1.2); poe('grass', Vg, Fg[~boca])      # abre a boca do tunel no terreno
B0 = np.r_[np.c_[X[0], Y[0], H[0]], np.c_[X[1:, -1], Y[1:, -1], H[1:, -1]], np.c_[X[-1, -2::-1], Y[-1, -2::-1], H[-1, -2::-1]], np.c_[X[-2:0:-1, 0], Y[-2:0:-1, 0], H[-2:0:-1, 0]]]; ce = np.array([X.mean(), Y.mean()]); RR = [np.c_[ce + (B0[:, :2] - ce) * a, B0[:, 2] * (1 - b) + B0[:, 2].mean() * b] for a, b in ((1, 0), (1.5, .6), (3, 1), (7, 1))]; m = len(B0); i = np.arange(m); poe('grass', np.vstack(RR), np.vstack([np.r_[np.c_[a * m + i, (a + 1) * m + i, (a + 1) * m + (i + 1) % m], np.c_[a * m + i, (a + 1) * m + (i + 1) % m, a * m + (i + 1) % m]] for a in range(3)]))
def area(m, S, z, tira=None):      # superficie assentada no chao, nos mesmos triangulos do terreno: nao afunda nem flutua
    from shapely import STRtree, prepare, contains_properly, intersects, intersection
    from shapely.affinity import translate
    S = translate(S, -O2[0], -O2[1]); S = S.difference(tira) if tira is not None else S; prepare(S); x0, y0, x1, y1 = S.bounds; ia, ib_ = np.arange(int((x0 - gx[0]) // PA), int((x1 - gx[0]) // PA) + 1), np.arange(int((y0 - gy[0]) // PA), int((y1 - gy[0]) // PA) + 1); A_, B_ = (a.ravel() for a in np.meshgrid(ia, ib_)); x, y = gx[0] + PA * A_, gy[0] + PA * B_; vs = []
    for t_ in (((0, 0), (PA, 0), (PA, PA)), ((0, 0), (PA, PA), (0, PA))):
        T_ = np.stack([np.c_[x + a, y + b] for a, b in t_], 1); import shapely; G_ = shapely.polygons(T_); de = contains_properly(S, G_); vs.append(T_[de]); to = np.flatnonzero(~de & intersects(S, G_))
        for g in intersection(S, G_[to]):
            for q in getattr(g, 'geoms', [g]):
                if q.geom_type != 'Polygon' or q.area < .003: continue
                for u in ([q] if len(q.exterior.coords) == 4 and not q.interiors else triangulate(q)):
                    if u is q or q.buffer(1e-6).contains(u.representative_point()): c_ = np.array(u.exterior.coords)[:3]; vs.append((c_ if cruz(c_[1] - c_[0], c_[2] - c_[0]) > 0 else c_[::-1])[None])
    p = np.vstack(vs).reshape(-1, 2); u, iv = np.unique(np.round(p, 4), axis=0, return_inverse=True); f = iv.reshape(-1, 3); f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]; poe(m, np.c_[u, alt(u) + sobe(u, z)], f, u / 8 + [0, 512]); ed = np.sort(np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1); ed, ct = np.unique(ed, axis=0, return_counts=True); ed = ed[ct == 1]; zt = alt(u) + sobe(u, z); a_, b2 = u[ed[:, 0]], u[ed[:, 1]]; k_ = len(ed); vq = np.vstack([np.c_[a_, zt[ed[:, 0]]], np.c_[b2, zt[ed[:, 1]]], np.c_[a_, zt[ed[:, 0]] - .14], np.c_[b2, zt[ed[:, 1]] - .14]]); o_ = np.arange(k_); fq = np.vstack([np.c_[o_, o_ + 2 * k_, o_ + 3 * k_], np.c_[o_, o_ + 3 * k_, o_ + k_]]); poe(m, vq, fq); poe(m, vq, fq[:, ::-1]); print('  %s: %.0f m2, %d triangulos' % (m, S.area, len(f)))
zl_, zr_ = (np.where(np.convolve(np.r_[KB[-2:, j], KB[:, j], KB[:2, j]] > .003, np.ones(5), 'valid') > 0, KB[:, 2 + j] * 1.04, 0) for j in (1, 0))
anel = Polygon(P + NN * (HL + zl_)[:, None]).buffer(0).symmetric_difference(Polygon(P - NN * (HR + zr_)[:, None]).buffer(0)).buffer(.02)
def sobe(u, z): r, i = tr.query(u); l = ((u - P[i]) * NN[i]).sum(1); f = np.abs(l) - np.where(l > 0, HL[i] + zl_[i], HR[i] + zr_[i]); return z * np.where(r < 25, st(f / 1.5), 1.)
bx = np.vstack([BP[e0:e1 + 1] + BN[e0:e1 + 1] * lo[e0:e1 + 1, None], (BP[e0:e1 + 1] + BN[e0:e1 + 1] * hi[e0:e1 + 1, None])[::-1]]); caixa_box = unary_union([Polygon(bx).buffer(0).buffer(-.05)] + [b_c.buffer(-1.4) for b_c in BICOS]); boca_ = sbox(-166 - O2[0], TY0 - .3 - O2[1], -155 - O2[0], TY1 + .3 - O2[1]); fx_p = Polygon(np.array(V.FAIXA) - O2)
tira = unary_union([anel, caixa_box, boca_, fx_p]); area('asphalt2', V.PAV.intersection(sbox(-638, -488, 438, 838)), .022, tira); area('brita', V.BRITA, .015, tira); CH = np.load(os.path.join(D, 'chao.npz')); hc_, wc_ = CH['forma']; masc = lambda k: np.unpackbits(CH[k])[:hc_ * wc_].reshape(hc_, wc_).astype(bool); from contorno import poligonos
def contorno(m, minimo):      # mascara de 0,5 m da foto -> poligonos lisos
    f = gaussian_filter(m[::2, ::2].astype(float), 1.3); g = [p.simplify(.45).buffer(0) for p in poligonos(-650 + np.arange(f.shape[1]) + .25, 850 - np.arange(f.shape[0])[::-1] - .25, f[::-1], .5)]; return unary_union([x for x in g if x.area > minimo])
lim_t = sbox(-638, -488, 438, 838); area('terra', contorno(masc('terra'), 45).intersection(lim_t).difference(V.PAV.buffer(.3)).difference(V.BRITA).difference(V.CASCALHO).difference(sbox(-558, -288, 558, 688)), .012, tira)      # perto da pista a terra vem do mapa de solo do motor (solo_santacruz.png)
area('cascalho', V.CASCALHO, .012, tira); area('apoio', Polygon(V.FAIXA), .03, anel)
def risco(m, W, e=.14, z=.03, liso=True):      # linha pintada em x, y, pousada na mais alta entre pista e box
    W = np.asarray(W, float); W = V.reamostra(W, .5, False) if len(W) == 2 or not liso else V.reamostra(np.array(splev(np.linspace(0, 1, 120), splprep(W.T, s=len(W) * .004, k=min(3, len(W) - 1))[0])).T, .5, False); W = W - O2; t_ = np.gradient(W, axis=0); t_ /= np.hypot(*t_.T)[:, None]; n_ = np.c_[-t_[:, 1], t_[:, 0]]; k = len(W)
    def topo(p): r_, a_ = tr.query(p); l_ = ((p - P[a_]) * NN[a_]).sum(1); rb_, b_ = tb.query(p); b_ = b_ + int(G0); q_ = ((p - BP[b_]) * BN[b_]).sum(1); return np.maximum(h_at(a_, np.clip(l_, -43, 43)) + .035 * np.clip((l_ - HL[a_] + .4) / .4, 0, 1), np.where((rb_ < 7) & (np.abs(q_) < 5), hb_at(b_, q_) + .040, -1e9))
    v = np.vstack([np.c_[W + n_ * o, topo(W + n_ * o) + z - .016] for o in (-e / 2, e / 2)]); i_ = np.arange(k - 1); poe(m, v, np.vstack([np.c_[i_, i_ + 1, i_ + 1 + k], np.c_[i_, i_ + 1 + k, i_ + k]]))
from scipy.interpolate import splprep, splev
for W in V.LINHAS: risco('line', W, .15)
for a, b in V.HACH: risco('line', [a, b], .34)
_lb, _lc, _nz, _sg = V.ZEB_ENT
for k in range(_nz):      # setas da entrada, entre as duas linhas medidas
    f_ = (k + .5) / _nz; no = lambda W: np.array([np.interp(f_, np.linspace(0, 1, len(W)) if False else (np.array(W)[:, 0] - W[0][0]) / (W[-1][0] - W[0][0]), np.array(W)[:, c]) for c in (0, 1)]); p0, p1 = no(_lb), no(_lc); me_ = (p0 + p1) / 2 + np.array([_sg * .45 * abs(p1[1] - p0[1]), 0]); [risco('line', [me_, x], .55) for x in (p0, p1) if abs(p1[1] - p0[1]) > .5]
def murete(W, h=1.0, e=.30, m='muro', tela=0., pe=.0):
    """Muro continuo: perfil varrido pela linha a cada 1 m, com a quina repartida e a sombra lisa ao longo."""
    W = np.asarray(W, float)[::2] - O2 if len(W) > 4 else np.asarray(W, float) - O2; k = len(W); t_ = np.gradient(W, axis=0); t_ /= np.hypot(*t_.T)[:, None]; n_ = np.c_[-t_[:, 1], t_[:, 0]]; g = gaussian_filter(alt(W), 2., mode='nearest'); s = np.r_[0, np.cumsum(np.hypot(*np.diff(W, axis=0).T))]
    q = [(-e / 2 - pe, -.4), (-e / 2 - pe, .08), (-e / 2, .30), (-e / 2, h - .04), (-e / 2 + .04, h), (e / 2 - .04, h), (e / 2, h - .04), (e / 2, .30), (e / 2 + pe, .08), (e / 2 + pe, -.4)]; i = np.arange(k - 1)
    for (a, za), (b, zb_) in zip(q[:-1], q[1:]):
        v = np.vstack([np.c_[W + n_ * a, g + za], np.c_[W + n_ * b, g + zb_]]); uv = np.vstack([np.c_[s / 4, np.full(k, 1 - np.clip(za, 0, 1) / 1.05)], np.c_[s / 4, np.full(k, 1 - np.clip(zb_, 0, 1) / 1.05)]]); f = np.vstack([np.c_[i, i + k + 1, i + 1], np.c_[i, i + k, i + k + 1]]); nz = np.cross(v[f[0, 1]] - v[f[0, 0]], v[f[0, 2]] - v[f[0, 0]]); fora = np.r_[n_[0] * -(zb_ - za), 0] + np.array([0, 0, b - a]); poe(m, v, f if nz @ fora > 0 else f[:, ::-1], uv)
    for r in (0, k - 1): p = [(*(W[r] + n_[r] * a), g[r] + z) for a, z in q]; c = len(p); f = np.array([(0, x, x + 1) for x in range(1, c - 1)]); poe(m, p, f, np.zeros((c, 2))); poe(m, p, f[:, ::-1], np.zeros((c, 2)))
    if tela:
        v = np.vstack([np.c_[W, g + h - .02], np.c_[W, g + h + tela]]); uv = np.vstack([np.c_[s / 1.6, np.full(k, tela / 1.6)], np.c_[s / 1.6, np.zeros(k)]]); f = np.vstack([np.c_[i, i + 1, i + k + 1], np.c_[i, i + k + 1, i + k]]); poe('fence', v, f, uv); poe('fence', v, f[:, ::-1], uv)
        for r in range(0, k, 3): caixa('steel', W[r], t_[r], .07, .07, g[r] + h - .05, g[r] + h + tela + .05)
        for z in (h + tela,): v = np.vstack([np.c_[W + n_ * o, np.full(k, 0) + g + z + dz] for o, dz in ((-.03, 0), (0, .04), (.03, 0))]); poe('steel', v, np.vstack([np.c_[i, i + k, i + k + 1], np.c_[i, i + k + 1, i + 1], np.c_[i + k, i + 2 * k, i + 2 * k + 1], np.c_[i + k, i + 2 * k + 1, i + k + 1]])[:, ::-1])
def pilhas(W):      # pilhas de tres pneus lado a lado, onde a fisica nao poe os pneus dela
    W = V.reamostra(np.asarray(W, float) - O2, .63, False); z = alt(W); a = np.linspace(0, 2 * np.pi, 11)[:-1]; pf = [(r, .27 * k + h) for k in range(3) for r, h in ((.25, 0), (.31, .06), (.31, .21), (.25, .27))]; m = len(a)
    for w, z_ in zip(W, z):
        v = np.vstack([np.c_[w[0] + r * np.cos(a), w[1] + r * np.sin(a), np.full(m, z_ + h)] for r, h in pf] + [[[*w, z_ + .70]]]); i = np.arange(m); j = (i + 1) % m; f = np.vstack([np.r_[np.c_[k * m + i, k * m + j, (k + 1) * m + j], np.c_[k * m + i, (k + 1) * m + j, (k + 1) * m + i]] for k in range(len(pf) - 1)] + [np.c_[(len(pf) - 1) * m + i, (len(pf) - 1) * m + j, np.full(m, len(pf) * m)]]); poe('borracha', v, f)

def cerca(W, h=2.0, passo=3):      # tela em mouroes de concreto
    W = V.reamostra(np.asarray(W, float) - O2, 1., False); g = alt(W); k = len(W); t_ = np.gradient(W, axis=0); t_ /= np.hypot(*t_.T)[:, None]; i = np.arange(k - 1); v = np.vstack([np.c_[W, g + .05], np.c_[W, g + h]]); uv = np.vstack([np.c_[np.arange(k) / 1.6, np.full(k, h / 1.6)], np.c_[np.arange(k) / 1.6, np.zeros(k)]]); f = np.vstack([np.c_[i, i + 1, i + k + 1], np.c_[i, i + k + 1, i + k]]); poe('fence', v, f, uv); poe('fence', v, f[:, ::-1], uv)
    for r in range(0, k, passo): caixa('concreto', W[r], t_[r], .12, .12, g[r] - .4, g[r] + h + .15)
def fora(W, o):      # linha paralela para fora, sem dar volta em si mesma nas curvas fechadas e sem correr ao lado de outra barreira ja medida
    from shapely.geometry import LineString
    W = V.reamostra(np.asarray(W, float), 1., False); c = LineString(W).offset_curve(-o, join_style=1); c = max(getattr(c, 'geoms', [c]), key=lambda x: x.length); c = np.array(c.coords); c = c if np.hypot(*(c[0] - W[0])) < np.hypot(*(c[-1] - W[0])) else c[::-1]; c = V.reamostra(c, 1., False)
    outros = np.vstack([w for *_, w in MUROS if np.hypot(*(np.asarray(w)[len(w) // 2] - W[len(W) // 2])) > 1]); perto_ = cKDTree(outros).query(c)[0] < o - 1.; r, k = [], 0
    while k < len(c):
        j = k
        while j < len(c) and not perto_[j]: j += 1
        if j - k > 8: r.append(c[k:j])
        k = max(j, k + 1)
    return r
def barreira(W, sg):      # pneus pretos em duas filas, sem pintura
    W = np.asarray(W, float); f = V.reamostra(W, .5, False); g = np.gradient(gaussian_filter(f, (3, 0), mode='nearest'), axis=0); g /= np.hypot(*g.T)[:, None]; nt = np.c_[-g[:, 1], g[:, 0]] * (1 if sg < 0 else -1)
    for o in (.32, .98): pilhas(f + nt * o)
for l_, tp, W in MUROS:
    if tp == 'concreto': murete(W, 1.0, .25, m='muro_vd', pe=.06, tela=0.)
    elif tp == 'cerca': cerca(W)
    else: murete(W, .95, .30, m='borracha')      # os pneus da frente sao do jogo; aqui, o fundo preto que os segura
    if l_ == -1 and tp != 'cerca' and W[:, 1].min() > -230 or (l_ == -1 and tp == 'pneus' and len(W) > 100):
        for w_ in fora(W, 6.): cerca(w_, 2.0)
_rb = np.random.default_rng(77)      # terra vermelha aparecendo na face do barranco, a direita dos esses finais (s 2150 a 2950): em manchas, como na foto
for l_, tp, W in MUROS:
    if l_ != -1 or tp != 'cerca': continue
    W = V.reamostra(np.asarray(W, float), 1., False); s_w = tr.query(W - O2)[1] * DS; g_ = np.gradient(gaussian_filter(W, (3, 0), mode='nearest'), axis=0); g_ /= np.hypot(*g_.T)[:, None]; fo = np.c_[g_[:, 1], -g_[:, 0]]; mancha = gaussian_filter(_rb.standard_normal(len(W)), 6, mode='nearest'); mancha /= mancha.std() + 1e-9; on = (s_w > 2150) & (s_w < 2950) & (mancha > .1)
    for x in np.split(np.flatnonzero(on), np.flatnonzero(np.diff(np.flatnonzero(on)) > 1) + 1):
        if len(x) < 5: continue
        e_ = st(np.minimum(np.arange(len(x)), np.arange(len(x))[::-1]) / 3.); lat_ = np.linspace(1.5, 4.4, 5); k = len(x); v = np.vstack([np.c_[W[x] + fo[x] * (2.9 + (a - 2.9) * e_)[:, None] - O2, alt(W[x] + fo[x] * (2.9 + (a - 2.9) * e_)[:, None] - O2) + .05] for a in lat_]); i_ = np.arange(k - 1); f = np.vstack([np.vstack([np.c_[r * k + i_, r * k + i_ + 1, (r + 1) * k + i_ + 1], np.c_[r * k + i_, (r + 1) * k + i_ + 1, (r + 1) * k + i_]]) for r in range(4)]); nz_ = np.cross(v[f[0, 1]] - v[f[0, 0]], v[f[0, 2]] - v[f[0, 0]])[2]; poe('barro', v, f if nz_ > 0 else f[:, ::-1])
for tp, W in SOLTOS: barreira(W, -1)
_pw = np.array([P[i] + NN[i] * l + O2 for i, l in [(int(round((s % L) / DS)) % N, w) for s, w in ((-215, 9.1), (-150, 9.1), (-80, 9.1), (-20, 9.1), (-2, 9.1))]]); _pw = V.reamostra(_pw, 1., False)      # tablado e tela em cima do muro do box
tb_ = _pw - O2; zt_ = alt(tb_); tg = np.gradient(tb_, axis=0); tg /= np.hypot(*tg.T)[:, None]; tn = np.c_[-tg[:, 1], tg[:, 0]]
for r in range(0, len(tb_), 2): caixa('concreto', tb_[r] + tn[r] * .95, tg[r], 2.02, 1.5, zt_[r] - .2, zt_[r] + .35)
v = np.vstack([np.c_[tb_, zt_ + 1.0], np.c_[tb_, zt_ + 3.2]]); k = len(tb_); i = np.arange(k - 1); f = np.vstack([np.c_[i, i + 1, i + k + 1], np.c_[i, i + k + 1, i + k]]); uv = np.vstack([np.c_[np.arange(k) / 1.6, np.full(k, 1.4)], np.c_[np.arange(k) / 1.6, np.zeros(k)]]); poe('fence', v, f, uv); poe('fence', v, f[:, ::-1], uv)
for r in range(0, k, 3): caixa('steel', tb_[r], tg[r], .07, .07, zt_[r] + .9, zt_[r] + 3.25)
# ---- tunel
zp = float(max(alt(np.array([[-160.5, TY0 + 1], [-160.5, TY1 - 1]]) - O2, corte=False))); ty0, ty1 = TY0 - O2[1], TY1 - O2[1]; xc = -160.7 - O2[0]; zb0 = ZT
for y_, s_ in ((ty0, -1), (ty1, 1)):
    for sg in (-1, 1): caixa('concreto', (xc + sg * 8.7, y_), (1, 0), 10., .5, zb0 - 1, zp + .1)
    caixa('concreto', (xc, y_), (1, 0), 7.4, .5, zb0 + 4.6, zp + .1); caixa('muro_vd', (xc, y_), (1, 0), 27.4, .3, zp + .1, zp + .85)
for sg in (-1, 1): caixa('concreto', (xc + sg * 3.85, (ty0 + ty1) / 2), (1, 0), .3, ty1 - ty0, zb0 - .5, zb0 + 4.7)
caixa('concreto', (xc, (ty0 + ty1) / 2), (1, 0), 7.8, ty1 - ty0, zb0 + 4.6, zb0 + 4.9); caixa('asphalt2', (xc, (ty0 + ty1) / 2), (1, 0), 7.5, ty1 - ty0 + 1.5, zb0 - .3, zb0 + .02)
# ---- predios
def predio(q, h, forro='parede'):      # q: quatro cantos x, y
    q = np.asarray(q, float) - O2; q = q if cruz(q[1] - q[0], q[2] - q[1]) > 0 else q[::-1]; z = float(np.median(alt(q))); u = q[1] - q[0]
    for i in range(4): a, b = q[i], q[(i + 1) % 4]; poe(forro, [(*a, z - .5), (*b, z - .5), (*b, z + h), (*a, z + h)], [(0, 1, 2), (0, 2, 3)])
    lon = np.hypot(*(q[1] - q[0])) > np.hypot(*(q[2] - q[1])); a, b, c, e = q if lon else np.roll(q, -1, 0); n_ = 7      # telhado curvo no comprimento
    A = np.array([a + (e - a) * f for f in np.linspace(0, 1, n_)]); B = np.array([b + (c - b) * f for f in np.linspace(0, 1, n_)]); y = z + h + 1.3 * np.sin(np.linspace(0, np.pi, n_)); v = np.vstack([np.c_[A, y], np.c_[B, y]]); i = np.arange(n_ - 1); f = np.vstack([np.c_[i, i + n_, i + n_ + 1], np.c_[i, i + n_ + 1, i + 1]]); poe('telhado', v, f); poe('telhado', v - [0, 0, .06], f[:, ::-1])
    for s_, W in ((-1, A), (1, B)): poe(forro, np.vstack([np.c_[W, y], np.c_[W, np.full(n_, z + h)]]), np.r_[np.vstack([np.c_[i, i + 1, i + n_], np.c_[i + 1, i + n_ + 1, i + n_]]), np.vstack([np.c_[i, i + n_, i + 1], np.c_[i + 1, i + n_, i + n_ + 1]])])
def bloco(m, c, ang, sx, sy, z0, z1): c = np.asarray(c, float) - O2; z = float(alt(c)[0]); caixa(m, c, (np.cos(ang), np.sin(ang)), sx, sy, z + z0, z + z1)
A0_, A1_ = (np.array(x, float) for x in V.BOXES); u_ = (A1_ - A0_) / np.hypot(*(A1_ - A0_)); nb = np.array([-u_[1], u_[0]]); LB = float(np.hypot(*(A1_ - A0_))); an = float(np.arctan2(u_[1], u_[0])); PF = 12.; pt = lambda a, b: A0_ + u_ * a + nb * b; zbx = float(np.median(alt(np.array([pt(a, 0) for a in np.linspace(5, LB - 5, 20)]) - O2)))
def bl(m, a, b, sx, sy, z0, z1): caixa(m, pt(a, b) - O2, u_, sx, sy, zbx + z0, zbx + z1)
bl('concreto', LB / 2, PF / 2, LB, PF, -1.2, .06); bl('concreto', LB / 2, PF / 2 - .6, LB, PF + 1.2, 3.5, 3.8); bl('faixa_ed', LB / 2, -1.25, LB, .2, 3.3, 4.5); bl('faixa_ed', LB / 2, PF + .1, LB, .2, 3.3, 4.5); bl('parede', LB / 2, PF - .1, LB, .2, 0, 3.5)
for k in range(22): bl('parede', 3 + 8 * k, PF / 2, .25, PF - .5, 0, 3.5)
bl('parede', LB - 12, 5, 22, 9, 3.8, 5.0); bl('dark', LB - 12, 5, 21.8, 8.8, 5.0, 6.6); bl('faixa_ed', LB - 12, 5, 23, 10, 6.6, 7.7)      # sala de imprensa em cima dos boxes, do lado da torre
tw = (36.5, 26.5); bloco('parede', (31, 29), an, 9, 9, 0, 3.2); bloco('faixa_ed', tw, an, 13, 10, 3.2, 4.5); bloco('dark', tw, an, 12.4, 9.4, 4.5, 10.4); bloco('faixa_ed', tw, an, 13, 10, 10.4, 11.8)      # torre de tres andares
for a, b in ((-5.6, -4.2), (0, -4.2), (5.6, -4.2)): c_ = np.array(tw) + u_ * a + nb * b; bloco('faixa_ed', c_, an, .8, .8, 0, 3.2)
predio([(-9, 8), (-4, 20), (15, 15), (11, 0)], 3.6); predio([(43, 84), (56, 79.5), (96, 184), (84, 189)], 3.8); predio([(-338, 398), (-321, 403), (-298, 346), (-312, 344)], 3.6); predio([(-451, 30), (-432, 32), (-428, -24), (-445, -26)], 3.6)
q_ = np.array([(-44, 48), (-24, 53), (-19, 32), (-39, 27)], float) - O2; z_ = float(alt(q_).max()); poe('azul', [(*p_, z_ + .12) for p_ in q_[::-1]], [(0, 1, 2), (0, 2, 3)]); [caixa('concreto', (q_[i] + q_[(i + 1) % 4]) / 2, (q_[(i + 1) % 4] - q_[i]) / np.hypot(*(q_[(i + 1) % 4] - q_[i])), np.hypot(*(q_[(i + 1) % 4] - q_[i])), .3, z_ - 1.5, z_ + .11) for i in range(4)]      # heliponto
def degraus(a, b, larg, n_, alt_, base):      # arquibancada de concreto do passeio (Nobres do Grid): um nivel so, frente alta sobre pilares acima do barranco, sala branca embaixo, telhado de convivencia atras. base: primeiro degrau acima da pista, ESTIMADO na foto da reta
    a, b = np.asarray(a, float) - O2, np.asarray(b, float) - O2; u = b - a; l = np.hypot(*u); u /= l; v = np.array([u[1], -u[0]]); w = larg / n_; _, ip = tr.query(a + u * l / 2); z = max(float(Zs[ip].mean()) + base, float(np.max(alt([a + u * t + v * f for t in np.linspace(0, l, 12) for f in (0, 2, 4)]))) + 1.5); zf = float(np.max(alt([a + u * t + v * f for t in np.linspace(0, l, 12) for f in (larg * .5, larg + 7)]))) + .05; c_ = lambda t, f: a + u * t + v * f; topo = z + alt_
    zt = lambda f: z + alt_ * f / larg
    for k in range(n_): caixa('concreto', c_(l / 2, w * (k + .5)), u, l, w + .02, z + alt_ * k / n_ - .16, z + alt_ * (k + 1) / n_)
    for t in np.linspace(.2, l - .2, 12):      # porticos: pilar da frente, pilar do meio e viga inclinada
        for f in (.35, larg * .42): caixa('concreto', c_(t, f), u, .35, .35, float(alt(c_(t, f))[0]) - .6, zt(f) - .1)
        for k in range(n_): caixa('concreto', c_(t, w * (k + .5)), u, .3, w + .01, zt(w * k) - .62, zt(w * k) - .1)
    f0 = larg * .45; caixa('parede', c_(l / 2, f0), u, l, .15, zf - 2, zt(f0) - .1); caixa('parede', c_(l / 2, larg - .08), u, l, .16, zf - 2, topo)      # sala: parede da frente, fundo e pontas
    for t in (.08, l - .08):
        for k in range(int(f0 / w), n_): caixa('parede', c_(t, w * (k + .5)), u, .16, w + .01, zf - 2, zt(w * k) - .1)
    caixa('concreto', c_(l / 2, (f0 + larg + 7) / 2), u, l, larg + 7 - f0, zf - 1.5, zf + .02)
    for t in np.arange(4, l - 3, 6.): caixa('dark', c_(t, larg + .02), u, 2.4, .05, zf + 2.2, zf + 2.9)      # janelas altas e portas
    for t in np.arange(7, l - 3, 12.): caixa('dark', c_(t, larg + .02), u, 1.1, .05, zf + .02, zf + 2.1)
    caixa('telhado', c_(l / 2, larg + 3.5), u, l, 7.1, zf + 3.3, zf + 3.5); caixa('white', c_(l / 2, larg + 7.0), u, l, .1, zf + 2.95, zf + 3.6); [caixa('steel', c_(t, larg + 6.7), u, .16, .16, zf - .5, zf + 3.3) for t in np.linspace(.3, l - .3, 10)]
    for f, zz in ((.05, z + alt_ / n_), (larg - .05, topo)): [caixa('steel', c_(t, f), u, .06, .06, zz - .1, zz + 1.1) for t in np.arange(.1, l, 2.)]; [caixa('steel', c_(l / 2, f), u, l, .05, zz + q - .03, zz + q + .03) for q in (.4, .75, 1.08)]
    for t in (.05, l - .05):      # guarda das pontas acompanha os degraus
        for k in range(n_): zz = zt(w * (k + 1)); caixa('steel', c_(t, w * (k + .5)), u, .05, .05, zz - .1, zz + 1.05); caixa('steel', c_(t, w * (k + .5)), u, .05, w + .1, zz + .98, zz + 1.05); caixa('steel', c_(t, w * (k + .5)), u, .05, w + .1, zz + .5, zz + .55)
    for t, d in ((-.9, 1), (l + .9, 1)):      # escada lateral
        g0 = float(alt(c_(t, 5.2))[0]); m_ = max(3, int(round((z + alt_ / n_ - g0) / .18)))
        for k in range(m_): caixa('concreto', c_(t, 5.2 - (k + .5) * .29), u, 1.7, .30, g0 - .4 if k < 3 else g0 + k * .18 - .25, g0 + (k + 1) * .18)
        caixa('concreto', c_(t, .25), u, 1.7, .9, z + alt_ / n_ - .2, z + alt_ / n_)
    print('arquibancada: pista', round(float(Zs[ip].mean()), 2), 'frente', round(z, 2), 'topo', round(topo, 2), 'piso do fundo', round(zf, 2))
for q_z, h_z in (([(333, 455), (352, 455), (352, 467), (333, 467)], 3.2), ([(361, 412), (378, 412), (378, 428), (361, 428)], 3.2), ([(404, 592), (417, 592), (417, 614), (404, 614)], 4.5), ([(404, 565), (417, 565), (417, 587), (404, 587)], 4.5), ([(351, 671), (376, 671), (376, 682), (351, 682)], 3.4), ([(254, 422), (269, 418), (274, 436), (260, 440)], 3.), ([(-592, -330), (-566, -352), (-557, -340), (-584, -319)], 9.), ([(-575, -376), (-548, -398), (-541, -388), (-567, -366)], 7.), ([(-510, -328), (-486, -345), (-480, -336), (-504, -319)], 4.)): predio(q_z, h_z)
for x_, y_ in ((-552, -362), (-538, -371), (-526, -380), (-515, -391), (-504, -399)):      # silos do outro lado da rodovia
    a_ = np.linspace(0, 2 * np.pi, 17)[:-1]; c_ = np.array([x_, y_], float) - O2; z_ = float(alt(c_)[0]); pf_ = [(5.2, -.5), (5.2, 9.), (.4, 12.)]; v = np.vstack([np.c_[c_[0] + r_ * np.cos(a_), c_[1] + r_ * np.sin(a_), np.full(16, z_ + h_)] for r_, h_ in pf_]); i = np.arange(16); j = (i + 1) % 16; poe('telhado', v, np.vstack([np.c_[np.r_[i, i] + 16 * k_, np.r_[j, j + 16] + 16 * k_, np.r_[j + 16, i + 16] + 16 * k_] for k_ in (0, 1)]))
degraus((104, 14.5), (127, 65.5), 10., 11, 4.9, 4.6); degraus((231, 353.5), (247.2, 404.5), 10., 11, 4.9, 4.6)
def poste(c, ang, h=10., br=2): c = np.asarray(c, float) - O2; z = float(alt(c)[0]); caixa('steel', c, (1, 0), .18, .18, z - .5, z + h); [(caixa('steel', c + np.array([np.cos(ang + o), np.sin(ang + o)]) * .9, (np.cos(ang + o), np.sin(ang + o)), 1.8, .08, z + h - .05, z + h + .05), caixa('white', c + np.array([np.cos(ang + o), np.sin(ang + o)]) * 1.9, (np.cos(ang + o), np.sin(ang + o)), .7, .3, z + h - .06, z + h + .06)) for o in ((0, np.pi) if br == 2 else (0,))]
for s in range(-200, 1, 40): i = int(round((s % L) / DS)) % N; poste(P[i] + NN[i] * 10.4 + O2, an + np.pi / 2)
for c in [(-52, -130), (-36, -92), (-20, -54), (-5, -16), (-105, -120), (-86, -80), (-68, -42), (62, 90), (78, 130), (94, 172), (108, 212)]: poste(c, an + np.pi / 2)
i = 2; c_ = P[i] + NN[i] * 9.6; z_ = float(h_at(np.array([i]), np.array([0.]))[0]); caixa('steel', c_, u_, .22, .22, z_ - .3, z_ + 6.6); caixa('steel', c_ - NN[i] * 3.4, NN[i], 7., .14, z_ + 6.4, z_ + 6.55); caixa('dark', c_ - NN[i] * 6.3, NN[i], 1.7, .25, z_ + 5.5, z_ + 6.3)      # semaforo de largada no braco do muro do box
# ---- arvores: so nas areas de mata marcadas a mao na foto (pixels da vista geral de 1 px = 0,844 m)
CO = masc('copa'); F = CO; q = rng.uniform((-648, -498), (442, 842), (260000, 2)); q = q[CO[np.clip(((850 - q[:, 1]) * 2).astype(int), 0, hc_ - 1), np.clip(((q[:, 0] + 650) * 2).astype(int), 0, wc_ - 1)]]
from scipy.ndimage import label, distance_transform_edt
lb__, nl_ = label(CO); tam = np.bincount(lb__.ravel()) / 4.; cel = lambda p: lb__[np.clip(((850 - p[:, 1]) * 2).astype(int), 0, hc_ - 1), np.clip(((p[:, 0] + 650) * 2).astype(int), 0, wc_ - 1)]; borda = distance_transform_edt(CO) / 2
cent = np.array([((a_[1].mean()) * .5 - 650, 850 - a_[0].mean() * .5) for k in range(1, nl_ + 1) if 14 <= tam[k] < 90 for a_ in [np.nonzero(lb__ == k)]]) if nl_ < 900 else np.zeros((0, 2))
q = np.vstack([cent, q]) - O2; r, i = tr.query(q); l = ((q - P[i]) * NN[i]).sum(1); mu_ = np.vstack([w for *_, w in MUROS]) - O2
ok = (r > 16) & ~V.piso(q + O2) & (_at.query(q)[0] > 5.5) & (cKDTree(mu_).query(q)[0] > 3.5) & (tb.query(q)[0] > 14); ruas_ = cKDTree(np.vstack([V.reamostra(np.array(W, float), 2., False) for W, _ in V.RUAS]) - O2); ok &= ruas_.query(q)[0] > 5.2
fica, ce_ = [], set()
for k in np.flatnonzero(ok):
    pe_ = 5.5 if min(r[k], ruas_.query(q[k])[0] + 30) < 170 else 8.; c = (int(q[k, 0] // pe_), int(q[k, 1] // pe_), pe_)
    if c not in ce_: ce_.add(c); fica.append(k)
q = q[fica]; tm = tam[cel(q + O2)]; u = rng.random(len(q)); sp = np.where(tm < 32, 5, 9); sp = np.where(sp == 5, 5, 0) + np.where(tm < 32, 0, 1) * np.where(u < .34, 0, np.where(u < .62, 1, np.where(u < .70, 2, np.where(u < .82, 5, 3)))); np.c_[q[:, 0], alt(q) - .1, -q[:, 1], rng.random(len(q)) * 6.28, rng.uniform(.7, 1.1, len(q)), sp].astype('<f4').tofile(os.path.join(G, 'mato_scs.bin')); na = len(q)
# ---- GLB
B = bytearray(); bv, ac, nos, mes, mj, tt = [], [], [], [], [], 0
def grava(a, ct, ty, alvo): B.extend(b'\0' * (-len(B) % 4)); bv.append(dict(buffer=0, byteOffset=len(B), byteLength=a.nbytes, target=alvo)); B.extend(a.tobytes()); x = dict(bufferView=len(bv) - 1, componentType=ct, count=len(a) if ty != 'SCALAR' else a.size, type=ty); x.update(dict(min=a.min(0).tolist(), max=a.max(0).tolist()) if ty == 'VEC3' else {}); ac.append(x); return len(ac) - 1
gira = lambda v: np.c_[v[:, 0], v[:, 2], -v[:, 1]].astype('<f4')
for n_, (cor, asp, me_, tex, alfa) in MT.items():
    if not ME[n_]: continue
    o = np.cumsum([0] + [len(p[0]) for p in ME[n_]]); v, nr, uv = (np.vstack([p[c] for p in ME[n_]]) for c in range(3)); f = np.vstack([p[3] + a for p, a in zip(ME[n_], o)]); tt += len(f); pm = dict(baseColorFactor=[*map(float, cor), 1.], roughnessFactor=asp, metallicFactor=me_)
    if tex is not None: pm['baseColorTexture'] = dict(index=tex)
    mj.append(dict(name=n_, pbrMetallicRoughness=pm, **(dict(alphaMode='MASK', alphaCutoff=.5) if alfa else {}))); mes.append(dict(name=n_, primitives=[dict(attributes=dict(POSITION=grava(gira(v), 5126, 'VEC3', 34962), NORMAL=grava(gira(nr), 5126, 'VEC3', 34962), TEXCOORD_0=grava(uv.astype('<f4'), 5126, 'VEC2', 34962)), indices=grava(f.astype('<u4').ravel(), 5125, 'SCALAR', 34963), material=len(mj) - 1)])); nos.append(dict(name=n_, mesh=len(mes) - 1))
im = []
for b in IM: B.extend(b'\0' * (-len(B) % 4)); bv.append(dict(buffer=0, byteOffset=len(B), byteLength=len(b))); B.extend(b); im.append(dict(bufferView=len(bv) - 1, mimeType='image/png'))
B.extend(b'\0' * (-len(B) % 4)); j = json.dumps(dict(asset=dict(version='2.0', generator='modela_santacruz.py'), scene=0, scenes=[dict(nodes=list(range(len(nos))))], nodes=nos, meshes=mes, materials=mj, accessors=ac, bufferViews=bv, buffers=[dict(byteLength=len(B))], images=im, textures=[dict(source=k) for k in range(len(im))])).encode(); j += b' ' * (-len(j) % 4)
open(os.path.join(G, 'santacruz.glb'), 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(j) + len(B)) + struct.pack('<I4s', len(j), b'JSON') + j + struct.pack('<I4s', len(B), b'BIN\0') + bytes(B))
for m_ in ('asphalt', 'asphalt2', 'conc_reta', 'line', 'line_am', 'grass'): nn = np.vstack([p[1][np.unique(p[3])] for p in ME[m_]]); print('%-10s normal para baixo %.2f%%' % (m_, 100 * (nn[:, 2] < 0).mean()))
print('triangulos %d, %.1f MB, arvores %d' % (tt, (len(B) + len(j)) / 1e6, na))
