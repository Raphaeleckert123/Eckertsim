"""Malha visual do Velopark, toda feita aqui a partir de data/velopark/pista.npz (bake_velopark.py) e dos pontos lidos no satelite. Saida: velopark.glb e mato_vel.bin.
ESTIMADOS: altura de predios, muros, passarela, viaduto e arquibancadas; cores das zebras (vermelho e branco, como na foto)."""
import os, sys, io, json, struct, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates as mc
from scipy.spatial import cKDTree
from shapely.geometry import Polygon, box as sbox
from shapely.ops import triangulate, unary_union
import velopark_tracado as V
from bake_velopark import ASFALTO, dentro, st
R, D = V.R, V.D; G = os.path.join(R, 'game/pistas/velopark'); d = np.load(os.path.join(D, 'pista.npz')); rng = np.random.default_rng(5)
C, NN, T, Z, OFF, KB, HL, HR, ORG, MASK = (d[k] for k in ('q', 'n', 't', 'Z', 'off', 'KB', 'hl', 'hr', 'org', 'mask')); BP, BN, BT, BZ, BO, BL, BR, G0, G1 = (d[k] for k in ('P', 'NN', 'T', 'Zb', 'bo', 'bhl', 'bhr', 'g0', 'g1')); N = len(C); DS = float(d['ds']); L = N * DS; ALL = np.arange(N); K = len(BP); O2 = ORG[:2]
k3 = lambda a: (np.roll(a, 1, 0) + 4 * a + np.roll(a, -1, 0)) / 6
P = k3(C); Zp = np.c_[2 * Z[:, :1] - Z[:, 1:2], Z, 2 * Z[:, -1:] - Z[:, -2:-1]]; Zs = k3((Zp[:, :-2] + 4 * Zp[:, 1:-1] + Zp[:, 2:]) / 6)      # a fisica usa B-spline: a malha segue a mesma conta
def h_at(i, l): f = np.clip(l - OFF[0], 0, len(OFF) - 1.001); j = f.astype(int); f = f - j; return Zs[i, j] * (1 - f) + Zs[i, j + 1] * f
def hb_at(i, l): f = np.clip(l - BO[0], 0, len(BO) - 1.001); j = f.astype(int); f = f - j; return BZ[i, j] * (1 - f) + BZ[i, j + 1] * f
M = gaussian_filter(np.load(os.path.join(D, 'mdt5.npy')).astype(float), 1.2) - ORG[2]; ter = lambda p: mc(M, [(p[:, 1] + O2[1] + 800) / 5, (p[:, 0] + O2[0] + 600) / 5], order=1, mode='nearest')
tr, tb = cKDTree(P), cKDTree(BP[int(G0):int(G1)])
def alt0(p, baixa=0.):
    """Altura do chao em qualquer ponto: secao da fisica perto da pista e do box, relevo publico longe. baixa: quanto afunda debaixo do asfalto."""
    p = np.asarray(p, float).reshape(-1, 2); r, i = tr.query(p); l = ((p - P[i]) * NN[i]).sum(1); u = st((r - 34) / 9); h = h_at(i, np.clip(l, -43.4, 43.4)) * (1 - u) + ter(p) * u; e = np.where(l > 0, HL[i], HR[i]); h = h - baixa * (np.abs(l) < e + 1.2) * (r < 16)
    rb, j = tb.query(p); j = j + int(G0); lb = ((p - BP[j]) * BN[j]).sum(1); eb = np.where(lb > 0, BL[j], BR[j]); w = 1 - st((np.abs(lb) - eb - 1.5) / 7); w = np.where((rb < 26) & (np.abs(l) > e + 1.5), w, 0) ; return h * (1 - w) + (hb_at(j, lb) - baixa * (np.abs(lb) < eb + 1.2)) * w
# Aterros: a passarela sai do aterro que corta a arquibancada oeste; o viaduto de servico sobe por rampas de terra dos dois lados (planta da foto; altura ESTIMADA)
TAB = 6.8      # altura do piso da passarela e do viaduto
def _eixo(W): return V.reamostra(np.asarray(W, float) - O2, 1., False)
_n, _s, _p = _eixo([(97, -245), (94, -280), (91.5, -320), (89, -370), (88.2, -407), (89.5, -425), (92.6, -439.5)]), _eixo([(95.9, -477), (96, -500), (93, -540), (88.5, -590)]), _eixo([(-3, 138.4), (20, 137.6), (45, 136.2), (57, 134)])
def _perfil(W, a, b): z = alt0(W); f = np.clip((np.arange(len(W)) - a) / (b - a), 0, 1); f = f * f * (3 - 2 * f); return z * (1 - f) + TAB * f
ATERROS = [(_n, _perfil(_n, 70, len(_n) - 3), 4.4, 1), (_s[::-1], _perfil(_s[::-1], len(_s) - 100, len(_s) - 3), 4.4, 1), (_p, _perfil(_p, 0, len(_p) - 3), 2.9, 1)]
# Barranco por fora da reta oposta e no fim dela, atras do muro. O relevo da ANA mostra a subida de 1,5 a 2 m no trecho norte; a forma e a altura no sul sao ESTIMADAS (existencia confirmada pelo Raphael)
from velopark_muros import MUROS
_b = np.vstack([w for l_, t_, w in MUROS if l_ == -1 and (w[:, 0].min() > 300 or (w[:, 1].min() > 415 and w[:, 0].min() > 13.6))]) - O2; _b = _b[int(np.argmin(np.hypot(*(_b + O2 - (321, -113)).T))):]; _b = _b[np.r_[True, np.hypot(*np.diff(_b, axis=0).T) > .05]]; _bt = np.gradient(gaussian_filter(_b, (3, 0), mode='nearest'), axis=0); _bt /= np.hypot(*_bt.T)[:, None]; _bs = np.r_[0, np.cumsum(np.hypot(*np.diff(_b, axis=0).T))]; _bz = gaussian_filter(alt0(_b), 6, mode='nearest'); _X = _b + O2
_bh = np.where(_X[:, 1] < 410, 1.3 + 1.1 * st((_X[:, 1] - 120) / 120), np.interp(_X[:, 0], [14, 60, 100, 150, 200, 260, 325], [1.5, 3.2, 4.3, 4.7, 3.4, 2.4, 2.4])); _bh = gaussian_filter(_bh, 8, mode='nearest') * st(_bs / 25) * st((_bs[-1] - _bs) / 20); _bk = cKDTree(_b)      # no norte as fotos de 2016 mostram o barranco passando do alto da tela do muro
def barranco(p, h):
    r, i = _bk.query(p); v = p - _b[i]; d = v[:, 0] * _bt[i, 1] - v[:, 1] * _bt[i, 0]; d = np.where(d > 0, r, -1.); return np.where((d > .5) & (r < 30), np.maximum(h, _bz[i] + _bh[i] * st((d - .7) / 4.8) * (1 - st((d - 13) / 14))), h)
_at = [(cKDTree(W), np.gradient(W, axis=0)) for W, *_ in ATERROS]
def alt(p, baixa=0.):
    """Altura do chao com os aterros e sem a cova entre o fim do barranco e a arquibancada oeste (na foto ali e um plato de terra)."""
    p = np.asarray(p, float).reshape(-1, 2); h = alt1(p, baixa); g = (p - _cv0); ok = (np.abs(g) < 34).all(1)
    if ok.any(): r, i = tr.query(p[ok]); l = np.abs(((p[ok] - P[i]) * NN[i]).sum(1)) - HR[i]; w = st((l - 13) / 6) * st((34 - np.abs(g[ok]).max(1)) / 8); h[ok] += np.maximum(map_coordinates(_cvh, (g[ok] + 40).T, order=1, mode='nearest') - h[ok], 0) * w
    return h
def alt1(p, baixa=0.):
    """Altura do chao com os aterros."""
    p = np.asarray(p, float).reshape(-1, 2); h = alt0(p, baixa); r, i = tr.query(p); l = ((p - P[i]) * NN[i]).sum(1); fz = np.abs(l) - np.where(l > 0, HL[i], HR[i]); longe = fz > 1.8; suave = np.where(r < 30, st((fz - 1.8) / 4.5), 1.)      # o pe do aterro nao entra na zebra nem na pista
    h = barranco(p, h)
    for (W, z, me, _), (t_, g) in zip(ATERROS, _at): d, j = t_.query(p); ok = longe & (d < me + 16) & (((p - W[-1]) @ g[-1]) <= .1); h = np.where(ok, h + np.maximum(z[j] - np.maximum(d - me, 0) / 1.35 - h, 0) * suave, h)
    return h
from scipy.ndimage import map_coordinates, grey_closing
_cv0 = np.array([54., 336.]) - O2; _g = np.arange(-40, 41.); _cvh = gaussian_filter(grey_closing(alt1(np.stack(np.meshgrid(_g, _g, indexing='ij'), -1).reshape(-1, 2) + _cv0).reshape(81, 81), size=(25, 25)), 1.5)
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
mat('asphalt', asp=.9); mat('asphalt2', (.9, .9, .9), .9); mat('line', (.82, .82, .80), .6); mat('line_am', (.78, .58, .08), .6); mat('grass'); mat('concreto', (.56, .55, .52), .9); mat('white', (.80, .80, .78), .7); mat('dark', (.03, .03, .035), .6); mat('telhado', (.62, .61, .57), .55, .3); mat('parede', (.70, .69, .66), .85); mat('steel', (.36, .35, .34), .5, .7); mat('verde', (.20, .33, .22), .8); mat('laranja', (.62, .10, .03), .45, .2); mat('borracha', (.035, .035, .037), .9); mat('cinza_esc', (.135, .138, .142), .82); mat('porta', (.16, .165, .17), .55, .35); mat('vidro_pr', (.02, .025, .03), .12)
mw = np.ones((256, 1024, 3)) * np.array([.80, .79, .75]); nz_ = gaussian_filter(rng.standard_normal((256, 1024)), (5, 9), mode='wrap'); nz_ /= nz_.std(); nf = gaussian_filter(rng.standard_normal((256, 1024)), .8, mode='wrap'); nf /= nf.std(); ve_ = gaussian_filter(rng.standard_normal((256, 1024)), (40, 1.6), mode='wrap'); ve_ /= ve_.std(); yy = np.linspace(0, 1, 256)[:, None]
mw *= (1 + .045 * nz_ + .03 * nf - .10 * np.clip(ve_ - .6, 0, 2) * (1 - yy) - .30 * np.clip(yy - .70, 0, 1) * (1.4 + .5 * nz_))[..., None]; mw[:, :5] *= .45; mw[:, 5:9] *= .8; mat('muro', asp=.88, tex=imagem(mw)); mat('muro_br', asp=.8, tex=imagem(.90 + (mw / mw.mean() - 1) * .35))      # placas de 4 m com junta, escorrido e sujeira no pe
g_ = ruido(256, .13, (.7, 1.4, 8)); mat('cascalho', asp=.95, tex=imagem(np.array([.58, .50, .43])[None, None] * (1 + g_[..., None]))); g_ = ruido(256, .10, (.7, 3, 14)); import arrancada_velopark; mat('conc_claro', asp=.84, tex=imagem(arrancada_velopark.pinta()))
zw = np.ones((32, 256, 3)) * .86; zw[:, :5] = .35; zw *= 1 + .05 * rng.standard_normal((32, 256, 1)); mat('kerb_br', asp=.6, tex=imagem(zw)); zb = np.zeros((32, 256, 3)); zb[:, :128] = (.80, .79, .75); zb[:, 128:] = (.60, .15, .07); mat('kerb_vb', asp=.6, tex=imagem(zb * (1 + .06 * rng.standard_normal((32, 256, 1))))); fy, fx = np.mgrid[:128, :128]; fi = (((fx + fy) % 16) < 1.6) | (((fx - fy) % 16) < 1.6); tl = np.zeros((128, 128, 4)); tl[..., :3] = .42; tl[..., 3] = fi; mat('fence', asp=.8, metal=.3, tex=imagem(tl), alfa='MASK'); tq = np.zeros((128, 128, 4)); tq[..., :3] = .46; tq[..., 3] = ((fx % 32) < 2.2) | ((fy % 32) < 2.2); mat('fence_sol', asp=.6, metal=.4, tex=imagem(tq), alfa='MASK')      # malha quadrada soldada de 10 cm

# ---- pista, linhas de borda e zebras
pista('asphalt', volta, [-HR + (HL + HR) * f for f in np.linspace(0, 1, 17)], [0] * 17, abs_=True)
aberto = d['aberto']; so = lambda m: [np.r_[t_, (t_[-1] + 1) % N] for t_ in ([volta[:-1]] if m.all() else [q for q in np.split(np.roll(ALL, -int(np.flatnonzero(~m)[0])), np.flatnonzero(np.diff(np.roll(m, -int(np.flatnonzero(~m)[0])).astype(int))) + 1) if m[q[0]]])]
pista('line', volta, [-HR + .08, -HR + .22], [.010, .010]); j0, j1 = (int(np.argmin(np.hypot(*(P + NN * HL[:, None] + O2 - x).T))) for x in ((-1.5, -482.2), (92, -444.4)))      # onde o box volta nao ha linha de borda pintada: so a linha comprida de fora (RISCOS)
jb, jc = (int(np.argmin(np.hypot(*(P + NN * HL[:, None] + O2 - x).T))) for x in ((288.6, 118), (298.3, 281)))      # na boca do box a linha da borda e a de V.BOCA
for a_, z_ in ((j1, jb), (jc, N + j0)): pista('line', np.arange(a_, z_ + 1) % N, [HL - .22, HL - .08], [.010, .010])
for j, sg in ((0, -1), (1, 1)):
    for ix, cor_ in [(x, c_) for c_ in (0, 1) for x in so((KB[:, j] > .003) & (d['zc'][:, j] == c_))]:
        w, h, e = KB[:, 2 + j], KB[:, j], HL if sg > 0 else HR; q = [0, .15, .4, .7, 1., 1.05]; a_ = [0, .45, .85, 1., .9, -2.5]; ls = [sg * (e + w * f) for f in q]; hs = [h * f + .004 for f in a_]
        if sg < 0: ls, hs = ls[::-1], hs[::-1]
        pista('kerb_vb', ix, ls, hs, uv=(7., 1.))      # as da chicane tem blocos compridos de vermelho e branco
ic = np.flatnonzero((KB[:, 1] > .003) & (ALL * DS > 1520) & (ALL * DS < 1720))      # faixa verde atras das zebras de dentro do canto nordeste
for ix in np.split(ic, np.flatnonzero(np.diff(ic) > 1) + 1): pista('verde', ix, [HL + KB[:, 3], HL + KB[:, 3] + .95], [.03, .02])
# trackwalk do Nobres do Grid: linha branca larga na frente de toda zebra e guia amarela atras da zebra de dentro da curva da vitoria e na ponta da chicane
for j, sg, e in ((0, -1, HR), (1, 1, HL)):
    for ix in so(KB[:, j] > .003): pista('line', ix, *(([-e - .01, -e + .32], [.011, .011]) if sg < 0 else ([e - .32, e + .01], [.011, .011])))
def atras(a, b, m, w, h):      # a, b: pontos do comeco e do fim; guia baixa encostada atras da zebra da esquerda ou da direita
    i0, i1 = (int(np.argmin(np.hypot(*(P + O2 - q).T))) for q in (a, b)); ix = (i0 + np.arange((i1 - i0) % N + 1)) % N; sg = 1 if KB[ix, 1].max() > KB[ix, 0].max() else -1; j = int(sg > 0); ix = ix[KB[ix, j] > .003]; q = (HL if sg > 0 else HR) + KB[:, 2 + j]
    ls = [q - .02, q + .03, q + w - .05, q + w]; hs = [0, h, h, -.03]
    pista(m, ix, ls if sg > 0 else [-v for v in ls[::-1]], hs if sg > 0 else hs[::-1])
atras((86, 410), (70, 393), 'line_am', .45, .09); atras((30, -322), (21, -329), 'line_am', .45, .06)
# saia de grama: emenda a borda da pista no terreno
for sg, e, j in ((-1, HR, 0), (1, HL, 1)):
    w = np.where(KB[:, j] > .003, KB[:, 2 + j], 0); ls = [sg * (e + w), sg * (e + w + .8), sg * (e + w + 2.2)]; hs = [-.012, -.02, -.09]
    if sg < 0: ls, hs = ls[::-1], hs[::-1]
    pista('grass', volta, ls, hs)
# largada, grid e linha do meio da reta: posicoes da foto
def barra(m, A, Nn, Tt, h, i, l0, l1, e, z=.016, ds=0.): lx = np.linspace(l0, l1, max(2, int(abs(l1 - l0)) + 1)); n = len(lx); V_ = np.vstack([np.c_[A[i] + np.outer(lx, Nn[i]) + Tt[i] * (ds + o), h(np.full(n, i), lx) + z] for o in (-e / 2, e / 2)]); poe(m, V_, [t for k in range(n - 1) for t in ((k, k + n, k + n + 1), (k, k + n + 1, k + 1))][::1] if l1 > l0 else [t for k in range(n - 1) for t in ((k, k + n + 1, k + n), (k, k + 1, k + n + 1))])
bp = lambda s, l0, l1, e, m='line': barra(m, P, NN, T, h_at, int(round((s % L) / DS)) % N, l0, l1, e); bb = lambda s, l0, l1, e, m='line': barra(m, BP, BN, BT, hb_at, int(s), l0, l1, e, .045)
bp(0, -HR[0] + .2, HL[0] - .2, .45); pista('line', trecho(L - 350, L), [-.07, .07], [.014, .014])
for s in np.arange(4, 238, 9.): pista('line', trecho(s, s + 3), [-.07, .07], [.014, .014])
for k in range(24):
    s, c = -(10 + 8. * k), (-3.6 if k % 2 == 0 else 3.6); bp(s, c - 1.25, c + 1.25, .12)
    for q in (-1.25, 1.25): pista('line', trecho((s - 2.2) % L, s % L), [c + q - .06, c + q + .06], [.014, .014])
# ---- pit lane: asfalto, linhas dos dois lados, vagas, linhas de velocidade e a linha que separa a entrada e a saida
g0, g1 = int(G0), int(G1); fr = np.linspace(0, 1, 9); e0 = int(np.flatnonzero((np.einsum('ij,ij->i', BP - P[tr.query(BP)[1]], NN[tr.query(BP)[1]]) - HL[tr.query(BP)[1]]) > .0)[0]); e1 = int(np.flatnonzero((np.einsum('ij,ij->i', BP - P[tr.query(BP)[1]], NN[tr.query(BP)[1]]) - HL[tr.query(BP)[1]]) > .0)[-1])
_, ib = tr.query(BP); lb_ = ((BP - P[ib]) * NN[ib]).sum(1); dirt = np.where(np.arange(K) < g0 + 25, -np.minimum(BR, np.maximum(lb_ - HL[ib] + .1, .05)), -BR); esq = np.where(np.arange(K) > g1 - 12, BL, BL); perto_ = (np.arange(K) > g1 - 30) & (np.arange(K) <= e1); lad = np.sign(((P[ib] - BP) * BN).sum(1)); dist = np.maximum(lb_ - HL[ib] + .1, .05)
lo, hi = -BR.copy(), BL.copy(); ini = np.arange(K) < g0 + 25; fim_ = np.arange(K) > g1 - 40
for m_ in (ini, fim_): lo = np.where(m_ & (lad < 0), -np.minimum(BR, dist), lo); hi = np.where(m_ & (lad > 0), np.minimum(BL, dist), hi)
fl = int(np.argmin(np.hypot(*(BP + O2 - (18, -473)).T))); A0, A1 = int(d['arr0']), int(d['arr1'])      # dentro da arrancada as marcas do box somem e so voltam na saida
for a_, z_ in ((e0, A0), (A1, e1)): pit('asphalt2', a_, z_, [lo + (hi - lo) * f for f in fr], [.040] * 9, abs_=True)
pb, pf = (int(np.argmin(np.hypot(*(BP + O2 - x).T))) for x in ((294.9, 280), (-4, -477.7)))      # entre as faixas atravessadas da entrada e da saida; fora delas, V.BOCA
for a_, z_ in ((pb, A0), (A1, pf)): pit('line_am', a_, z_, [lo + .12, lo + .26], [.055, .055])
b_ = json.loads('{' + ','.join('"%s":%s' % tuple(l.split()) for l in open(os.path.join(G, 'velopark.box')) if l.strip()) + '}'); v0, ps, nv = b_['vaga0'], b_['passo'], int(b_['vagas'])
for a, z in ((pb, v0 - 18), (v0 + (nv - 1) * ps + 18, A0), (A1, pf)): pit('line_am', a, z, [hi - .26, hi - .12], [.045, .045])
pit('line', v0 - 8, v0 + (nv - 1) * ps + 8, [np.full(K, 3.22), np.full(K, 3.36)], [.045, .045])
for k in range(nv + 1): bb(v0 + (k - .5) * ps, 3.4, 6.5, .12)
for k in range(nv): bb(v0 + k * ps + 2.4, 3.9, 5.9, .12, 'line_am')
for s in (b_['lim0'], b_['lim1']): bb(s, -BR[int(s)] + .1, BL[int(s)] - .1, .35)
def risco(m, W, e=.14, z=.03):      # linha pintada em x, y
    W = V.reamostra(np.asarray(W, float) - O2, 1., False); t_ = np.gradient(W, axis=0); t_ /= np.hypot(*t_.T)[:, None]; n_ = np.c_[-t_[:, 1], t_[:, 0]]; k = len(W); v = np.vstack([np.c_[W + n_ * s, alt(W + n_ * s) + z] for s in (-e / 2, e / 2)]); i = np.arange(k - 1); poe(m, v, np.vstack([np.c_[i, i + 1, i + 1 + k], np.c_[i, i + 1 + k, i + k]]))
for W in V.ZEBRADO: risco('line', W, .22, .036)
from velopark_muros import curva
for W in V.RISCOS: risco('line', curva(W, .1), .15, .036)
yb = np.arange(106, 158, 2.); eb = P + NN * HL[:, None] + O2; ob = np.flatnonzero((eb[:, 0] > 270) & (eb[:, 0] < 310) & (eb[:, 1] > 60) & (eb[:, 1] < 200)); ob = ob[np.argsort(eb[ob, 1])]; xd = np.interp(yb, eb[ob, 1], eb[ob, 0]) + .15; en = np.array(V.ENTRADA_E); xe = np.minimum(np.interp(yb, en[:, 1], en[:, 0]) - .1, xd - .01)      # boca do box: asfalto entre a borda da pista e a beira do infield, antes de a faixa comecar
v = np.vstack([np.c_[u_, alt(u_) + z_] for u_, z_ in ((np.c_[xe, yb] - O2, .035), (np.c_[xd, yb] - O2, .006))]); k_ = len(yb); i = np.arange(k_ - 1); poe('asphalt2', v, np.vstack([np.c_[i, i + k_, i + k_ + 1], np.c_[i, i + k_ + 1, i + 1]]))
for c_, e_, W in V.BOCA: risco(c_, curva(W, .06) if len(W) > 3 else W, e_, .064)
for x_, y_, px_, py_, l_, h_ in V.PLACAS:      # placas de concreto da chicane: o mesmo perfil da fisica (track.cpp)
    c_ = np.array([x_, y_]) - O2; u_ = np.array([px_ - x_, py_ - y_]); a_ = np.hypot(*u_); u_ /= a_; w_ = np.array([-u_[1], u_[0]]); g_ = np.linspace(-1, 1, 15); e_ = lambda w: st(np.minimum(1, (1 - np.abs(w)) / .45)); UU, WW = np.meshgrid(g_, g_, indexing='ij'); p_ = c_ + UU.reshape(-1, 1) * u_ * a_ + WW.reshape(-1, 1) * w_ * l_ / 2; z_ = alt(p_) + .034 + h_ * (e_(UU) * e_(WW)).ravel(); k_ = np.arange(225).reshape(15, 15); poe('line_am', np.c_[p_, z_], np.vstack([np.c_[k_[:-1, :-1].ravel(), k_[1:, :-1].ravel(), k_[1:, 1:].ravel()], np.c_[k_[:-1, :-1].ravel(), k_[1:, 1:].ravel(), k_[:-1, 1:].ravel()]]))
# ---- terreno
PATIO = [[(172, 335), (196, 341), (200, 322), (240, 322), (228, 290), (232, 262), (214, 236), (226, 200), (220, 110), (242, 98), (238, 0), (233, -100), (206, -112), (203, -10), (180, -12), (171, -130), (143, -133), (147, 0), (155, 110), (168, 250), (170, 310)], [(112, -60), (137, -62), (141, -20), (118, -20)]]
CONC = arrancada_velopark.CONC
from contorno import poligonos
def contorno(f, x, y):      # poligonos onde f > .5, com furos
    g = [q.simplify(.12).buffer(0) for q in poligonos(x, y, f)]; return unary_union([q for q in g if q.area > 8])
rx, ry = np.arange(-162, 402, .5) + .25, np.arange(-602, 482, .5) + .25; RX, RY = np.meshgrid(rx, ry); rq = np.c_[RX.ravel(), RY.ravel()]; pv, tz = V.piso(rq), V.piso(rq, 'terra')
for W in list(ASFALTO) + PATIO[1:] + [arrancada_velopark.FORA, [(92, 340), (99, 386), (117, 384), (112, 330), (104, 200), (84, -60), (66, -60)]]: k_ = dentro(rq, W); pv |= k_; tz &= ~k_
co_ = dentro(rq, CONC); lis = lambda m: contorno(gaussian_filter(m.reshape(RX.shape).astype(float), 1.8), rx, ry); S_AS, S_TE = lis(pv & ~tz & ~co_), lis(tz)
gx, gy = np.arange(-300, 541, 2.) - O2[0], np.arange(-640, 561, 2.) - O2[1]; X, Y = np.meshgrid(gx, gy); q = np.c_[X.ravel(), Y.ravel()]; sob = V.piso(q + O2) | np.any([dentro(q + O2, W) for W in list(ASFALTO) + PATIO[1:] + [arrancada_velopark.FORA]], 0); H = alt(q, .10).reshape(X.shape) - .04 * sob.reshape(X.shape); n = len(gx); i = np.arange(len(gy) - 1)[:, None] * n + np.arange(n - 1)[None]; poe('grass', np.dstack([X, Y, H]), np.stack([i, i + 1, i + n + 1, i, i + n + 1, i + n], -1).reshape(-1, 3))
B0 = np.r_[np.c_[X[0], Y[0], H[0]], np.c_[X[1:, -1], Y[1:, -1], H[1:, -1]], np.c_[X[-1, -2::-1], Y[-1, -2::-1], H[-1, -2::-1]], np.c_[X[-2:0:-1, 0], Y[-2:0:-1, 0], H[-2:0:-1, 0]]]; ce = np.array([X.mean(), Y.mean()]); RR = [np.c_[ce + (B0[:, :2] - ce) * a, B0[:, 2] * (1 - b) + B0[:, 2].mean() * b] for a, b in ((1, 0), (1.6, .8), (3, 1), (7, 1))]; m = len(B0); i = np.arange(m); poe('grass', np.vstack(RR), np.vstack([np.r_[np.c_[a * m + i, (a + 1) * m + i, (a + 1) * m + (i + 1) % m], np.c_[a * m + i, (a + 1) * m + (i + 1) % m, a * m + (i + 1) % m]] for a in range(3)]))
def area(m, S, z, tira=None, uvf=None):      # superficie assentada no chao, nos mesmos triangulos de 2 m do terreno: nao afunda nem flutua
    from shapely import STRtree, prepare, contains_properly, intersects, intersection
    from shapely.affinity import translate
    S = translate(S, -O2[0], -O2[1]); S = S.difference(tira) if tira is not None else S; prepare(S); x0, y0, x1, y1 = S.bounds; ia, ib_ = np.arange(int((x0 - gx[0]) // 2), int((x1 - gx[0]) // 2) + 1), np.arange(int((y0 - gy[0]) // 2), int((y1 - gy[0]) // 2) + 1); A_, B_ = (a.ravel() for a in np.meshgrid(ia, ib_)); x, y = gx[0] + 2. * A_, gy[0] + 2. * B_; vs = []
    for t_ in (((0, 0), (2, 0), (2, 2)), ((0, 0), (2, 2), (0, 2))):
        T_ = np.stack([np.c_[x + a, y + b] for a, b in t_], 1); import shapely; G_ = shapely.polygons(T_); de = contains_properly(S, G_); vs.append(T_[de]); to = np.flatnonzero(~de & intersects(S, G_))
        for g in intersection(S, G_[to]):
            for q in getattr(g, 'geoms', [g]):
                if q.geom_type != 'Polygon' or q.area < .003: continue
                for u in ([q] if len(q.exterior.coords) == 4 and not q.interiors else triangulate(q)):
                    if u is q or q.buffer(1e-6).contains(u.representative_point()): c_ = np.array(u.exterior.coords)[:3]; vs.append((c_ if cruz(c_[1] - c_[0], c_[2] - c_[0]) > 0 else c_[::-1])[None])
    p = np.vstack(vs).reshape(-1, 2); u, iv = np.unique(np.round(p, 4), axis=0, return_inverse=True); f = iv.reshape(-1, 3); f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]; poe(m, np.c_[u, alt(u) + sobe(u, z)], f, u / 8 + [0, 512] if uvf is None else uvf(u + O2)); print('  %s: %.0f m2, %d triangulos' % (m, S.area, len(f)))
zl_, zr_ = (np.where(np.convolve(np.r_[KB[-2:, j], KB[:, j], KB[:2, j]] > .003, np.ones(5), 'valid') > 0, KB[:, 2 + j] * 1.04, 0) for j in (1, 0))      # o piso de fora comeca depois da zebra
anel = Polygon(P + NN * (HL + zl_)[:, None]).buffer(0).symmetric_difference(Polygon(P - NN * (HR + zr_)[:, None]).buffer(0)).buffer(.02)
def sobe(u, z): r, i = tr.query(u); l = ((u - P[i]) * NN[i]).sum(1); f = np.abs(l) - np.where(l > 0, HL[i] + zl_[i], HR[i] + zr_[i]); return z * np.where(r < 25, st(f / 1.5), 1.)      # encosta na pista na mesma altura dela
from shapely.affinity import translate
limpo = translate(S_AS, -O2[0], -O2[1]).difference(anel).buffer(-1.3).buffer(1.3); limpo = unary_union([g for g in getattr(limpo, 'geoms', [limpo]) if g.area > 60]); S_AS = translate(limpo.buffer(.05), O2[0], O2[1])      # sem lascas soltas na beira da pista
area('asphalt2', S_AS, .022, anel); area('cascalho', S_TE.difference(S_AS), .012, anel); area('conc_claro', Polygon(CONC), .026, anel, arrancada_velopark.uv)
# ---- muros e alambrado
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
def placa(x, y, txt):      # placa de frenagem preta, numero branco em pe, presa no alambrado (trackwalk)
    from PIL import ImageDraw, ImageFont
    im = Image.new('RGB', (64, 64 * len(txt)), (8, 8, 9)); d_ = ImageDraw.Draw(im); ft = ImageFont.load_default(58)
    for k_, c_ in enumerate(txt): d_.text((32, 64 * k_ + 32), c_, fill=(235, 235, 232), font=ft, anchor='mm')
    n_ = 'placa' + txt; mat(n_, asp=.7, tex=imagem(np.asarray(im) / 255.)); W = np.vstack([w for l_, t_, w in MUROS if l_ < 0]); q = W[np.argmin(np.hypot(*(W - (x, y)).T))] - O2; i_ = int(np.argmin(np.hypot(*(P - q).T))); t_ = -(P[(i_ + 3) % N] - P[i_ - 3]); t_ /= np.hypot(*t_); f_ = NN[i_]; z_ = float(alt(q[None])[0]) + 1.25; H_ = .5 * len(txt); q = q + f_ * .10; d_ = -t_      # olhando da pista para a placa, a direita do texto e o sentido contrario ao da normal girada
    a, b = q - d_ * .28, q + d_ * .28; v = [(*a, z_), (*b, z_), (*b, z_ + H_), (*a, z_ + H_)]; uv = [(0, 1), (1, 1), (1, 0), (0, 0)]; nz = np.cross(np.subtract(v[1], v[0]), np.subtract(v[2], v[0])); fr = nz[:2] @ f_ > 0
    if not fr: uv = [(1 - u_, w_) for u_, w_ in uv]
    poe(n_, v, [(0, 1, 2), (0, 2, 3)] if fr else [(0, 2, 1), (0, 3, 2)], uv); poe('dark', v, [(0, 2, 1), (0, 3, 2)] if fr else [(0, 1, 2), (0, 2, 3)])
def pilhas(W):      # pilhas de tres pneus lado a lado, onde a fisica nao poe os pneus dela
    W = V.reamostra(np.asarray(W, float) - O2, .63, False); z = alt(W); a = np.linspace(0, 2 * np.pi, 11)[:-1]; pf = [(r, .27 * k + h) for k in range(3) for r, h in ((.25, 0), (.31, .06), (.31, .21), (.25, .27))]; m = len(a)
    for w, z_ in zip(W, z):
        v = np.vstack([np.c_[w[0] + r * np.cos(a), w[1] + r * np.sin(a), np.full(m, z_ + h)] for r, h in pf] + [[[*w, z_ + .70]]]); i = np.arange(m); j = (i + 1) % m; f = np.vstack([np.r_[np.c_[k * m + i, k * m + j, (k + 1) * m + j], np.c_[k * m + i, (k + 1) * m + j, (k + 1) * m + i]] for k in range(len(pf) - 1)] + [np.c_[(len(pf) - 1) * m + i, (len(pf) - 1) * m + j, np.full(m, len(pf) * m)]]); poe('borracha', v, f)
PN_ = d['PN'].astype(int)
def pneus_longe(l_, W):      # trecho de barreira de pneus que o jogo nao monta (longe da pista ou no miolo): pilhas paradas na frente do muro, do lado da pista
    q = np.asarray(W, float); i = np.array([int(np.argmin(np.hypot(*(P + O2 - w).T))) for w in q]); u = P[i] + O2 - q; r = np.hypot(*u.T); tem = ((PN_[i] & (1 if l_ < 0 else 2)) > 0) & (abs(r - (d['wr'] if l_ < 0 else d['wl'])[i] - 1.1) < .7)
    t_ = np.gradient(q, axis=0); t_ /= np.hypot(*t_.T)[:, None]; n_ = np.c_[-t_[:, 1], t_[:, 0]]; n_ *= np.where(np.median((n_ * u).sum(1)) > 0, 1, -1); x = np.flatnonzero(~tem)
    for g_ in np.split(x, np.flatnonzero(np.diff(x) > 1) + 1):
        if len(g_) > 6: pilhas(q[g_] + n_[g_] * .52)
def grade(W, n_lado, h=1.05):      # tela do trackwalk (foto '04 reta'): poste preso na face do muro a cada 3 m, painel de tela em quadro, ponta dobrada para a pista e cabos de aco
    W = np.asarray(W, float)[::2] - O2; k = len(W); t_ = np.gradient(W, axis=0); t_ /= np.hypot(*t_.T)[:, None]; n_ = np.c_[-t_[:, 1], t_[:, 0]] * n_lado; g = gaussian_filter(alt(W), 2., mode='nearest') + h; s = np.r_[0, np.cumsum(np.hypot(*np.diff(W, axis=0).T))]; i = np.arange(k - 1); pf = [(0, -.02), (0, 2.05), (.50, 2.62)]; c = [0, 2.07, 2.83]
    L_ = [np.c_[W + n_ * a, g + z] for a, z in pf]
    for j in (0, 1):
        v = np.vstack([L_[j], L_[j + 1]]); uv = np.vstack([np.c_[s / 1.6, np.full(k, -c[j] / 1.6)], np.c_[s / 1.6, np.full(k, -c[j + 1] / 1.6)]]); f = np.vstack([np.c_[i, i + 1, i + k + 1], np.c_[i, i + k + 1, i + k]]); poe('fence', v, f, uv); poe('fence', v, f[:, ::-1], uv)
    def barra(V, e):      # tubo fino ao longo da linha
        V = np.asarray(V, float); q = [V + np.c_[n_ * a, np.full(k, b)] for a, b in ((-e, -e), (e, -e), (e, e), (-e, e))]; f = np.vstack([np.c_[np.r_[x * k + i, x * k + i], np.r_[x * k + i + 1, y * k + i + 1], np.r_[y * k + i + 1, y * k + i]] for x, y in ((0, 1), (1, 2), (2, 3), (3, 0))]); v = np.vstack(q); poe('steel', v, f); poe('steel', v, f[:, ::-1])
    barra(L_[1], .025); barra(L_[2], .025); barra(np.c_[W, g + .10], .02)
    for z in (.7, 1.35): barra(np.c_[W + n_ * .04, g + z], .008)
    for r in range(0, k, 3):
        caixa('steel', W[r], t_[r], .08, .08, g[r] - .45, g[r] + 2.08); caixa('steel', W[r] + n_[r] * .17, t_[r], .16, .03, g[r] - .40, g[r] - .02)
        A_ = np.r_[W[r], g[r] + 2.05]; B_ = np.r_[W[r] + n_[r] * .50, g[r] + 2.62]; u_ = np.r_[t_[r], 0] * .04; w_ = np.cross(B_ - A_, u_); w_ = w_ / np.linalg.norm(w_) * .04; v = [q + a * u_ + b * w_ for q in (A_, B_) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; f = np.array([x for j in range(4) for x in ((j, (j + 1) % 4, (j + 1) % 4 + 4), (j, (j + 1) % 4 + 4, j + 4))]); poe('steel', v, f); poe('steel', v, f[:, ::-1])
def grade_pit(W, n_lado, h=1.05, lp=2.9, vao=.42):      # grade padrao de pitlane (Raphael e fotos 3 e 4 da reta): painel rigido em quadro, malha quadrada soldada, ponta dobrada para a pista, chapa abracando o muro, vao entre paineis e cabo ligando. Medidas ESTIMADAS na foto
    W = np.asarray(W, float) - O2; s = np.r_[0, np.cumsum(np.hypot(*np.diff(W, axis=0).T))]; g = gaussian_filter(alt(W), 4., mode='nearest') + h; em = lambda x: np.array([np.interp(x, s, W[:, 0]), np.interp(x, s, W[:, 1])]); hz = lambda x: float(np.interp(x, s, g)); ult = None
    def tubo(A, B, e=.024):
        A, B = np.asarray(A, float), np.asarray(B, float); d_ = (B - A) / np.linalg.norm(B - A); u_ = np.cross(d_, (0, 0, 1.)); u_ = np.array([1., 0, 0]) if np.linalg.norm(u_) < .05 else u_ / np.linalg.norm(u_); w_ = np.cross(d_, u_); v = [q + a * u_ * e + b * w_ * e for q in (A, B) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; f = np.array([x for j in range(4) for x in ((j, (j + 1) % 4, (j + 1) % 4 + 4), (j, (j + 1) % 4 + 4, j + 4))]); poe('steel', v, f); poe('steel', v, f[:, ::-1])
    for x in np.arange(.3, s[-1] - lp, lp + vao):
        a, b = em(x), em(x + lp); t = (b - a) / np.hypot(*(b - a)); n_ = np.array([-t[1], t[0]]) * n_lado; za, zb = hz(x), hz(x + lp); q = lambda p, z, o, dz: np.r_[p + n_ * o, z + dz]; A = [q(a, za, 0, .10), q(a, za, 0, 1.75), q(a, za, .52, 2.35)]; B = [q(b, zb, 0, .10), q(b, zb, 0, 1.75), q(b, zb, .52, 2.35)]; c = (0, 1.65, 2.44)
        for j in (0, 1): uv = [(0, c[j] / .4), (lp / .4, c[j] / .4), (lp / .4, c[j + 1] / .4), (0, c[j + 1] / .4)]; v = [A[j], B[j], B[j + 1], A[j + 1]]; poe('fence_sol', v, [(0, 1, 2), (0, 2, 3)], uv); poe('fence_sol', v, [(0, 2, 1), (0, 3, 2)], uv)
        for j in range(3): tubo(A[j], B[j])
        for p, z, Q in ((a, za, A), (b, zb, B)):
            tubo(q(p, z, 0, 0), Q[1], .03); tubo(Q[1], Q[2], .03); caixa('steel', p, t, .20, .30, z, z + .015)
            for o in (.165, -.165): caixa('steel', p + n_ * o, t, .11, .014, z - .34, z + .015)      # chapa dobrada nas duas faces
        if ult is not None: tubo(ult, A[2], .007)
        ult = B[2]
def sentido(W): t_ = W[-1] - W[0]; return 1 if t_[1] < 0 else -1      # +1: a normal a esquerda da linha aponta para leste
for l_, tp, W in MUROS:
    if tp == 'pneus' and l_: pneus_longe(l_, W)
    if tp == 'concreto' and l_ and len(W) > 300 and W[:, 0].max() < 130 and W[:, 1].max() > 300:      # os dois lados da reta: muro unico (Raphael, 01/01/2027)
        murete(W, 1.05, .30, 'muro_br', pe=.10)
        if l_ < 0: grade(W, sentido(W))      # alambrado de poste e cabo
        else: q_ = W[(W[:, 1] < 296) & (W[:, 1] > -60)]; grade_pit(q_, -sentido(q_)); q_ = W[W[:, 1] > -60]; u_ = np.gradient(q_, axis=0); u_ /= np.hypot(*u_.T)[:, None]; r_ = (q_ + np.c_[-u_[:, 1], u_[:, 0]] * -sentido(q_) * .34)[::2] - O2; z_ = alt(r_); [caixa('dark', (a_ + b_) / 2, (b_ - a_) / np.hypot(*(b_ - a_)), np.hypot(*(b_ - a_)) + .01, .09, (za_ + zb_) / 2 + .0, (za_ + zb_) / 2 + .09) for a_, b_, za_, zb_ in zip(r_[:-1], r_[1:], z_[:-1], z_[1:])]      # canaleta no pe do muro. Entre a reta e a arrancada; comeco e fim ESTIMADOS (no trackwalk a entrada da reta e o primeiro S estao sem tela)
        continue
    if tp == 'pneus' and l_ == -1: murete(W, 1.05, .30, pe=.10, tela=2.6)      # muro e tela; os pneus na frente sao do jogo
    elif tp == 'branco': murete(W, 1.05, .30, 'muro_br', pe=.10, tela=2.6)
    elif tp != 'pneus': murete(W, 1.05, .30, 'muro_br' if tp == 'concreto' else 'muro', pe=.10, tela=2.6 if l_ < 0 and ((tp == 'concreto' and W[:, 0].max() < 100 and W[:, 1].max() > -290) or W[:, 1].min() > 415) else 0.)      # so muro e pneu no autodromo (Raphael, 30/12/2026): nenhum guard-rail
    elif l_: murete(W, .80, .30, m='borracha')      # os pneus soltos sao do jogo; aqui, a base escura que os segura
    else: pilhas(W)
placa(180, 421.5, '100'); placa(130, 421.5, '50')
def placa_muro(s_, txt):      # primeiro S: 150, 100 e 50 em pe em cima do muro da esquerda (foto '04 reta' do trackwalk); viradas para quem chega
    i_ = int(round(s_ / DS)) % N; t_ = P[(i_ + 1) % N] - P[i_ - 1]; t_ /= np.hypot(*t_); W = np.vstack([w for l_, tp_, w in MUROS if l_ > 0 and tp_ == 'concreto']) - O2; c_ = P[i_] + NN[i_] * HL[i_]; q = W[np.argmin(np.hypot(*(W - c_).T))]; z_ = float(alt(q[None])[0]) + 1.0; H_ = .5 * len(txt); d_ = np.array([t_[1], -t_[0]]); n_ = 'placa' + txt
    if n_ not in MT:
        from PIL import ImageDraw, ImageFont
        im = Image.new('RGB', (64, 64 * len(txt)), (8, 8, 9)); g_ = ImageDraw.Draw(im); [g_.text((32, 64 * k_ + 32), c, fill=(235, 235, 232), font=ImageFont.load_default(58), anchor='mm') for k_, c in enumerate(txt)]; mat(n_, asp=.7, tex=imagem(np.asarray(im) / 255.))
    a, b = q - d_ * .28, q + d_ * .28; v = [(*a, z_), (*b, z_), (*b, z_ + H_), (*a, z_ + H_)]; poe(n_, v, [(0, 1, 2), (0, 2, 3)], [(0, 1), (1, 1), (1, 0), (0, 0)]); f_ = np.r_[t_ * .03, 0]; v2 = [tuple(np.array(x) + f_) for x in v]; poe('dark', v2, [(0, 2, 1), (0, 3, 2)])
S1_ = float(np.argmin(np.hypot(*(P + O2 - (37, -302)).T)) * DS)      # comeco da curva do primeiro S
for m_ in (150, 100, 50): placa_muro(S1_ - m_, str(m_))
      # 100 e 50 m antes de virar para a curva da vitoria
for W in d['emenda']:      # emenda entre trechos de muro medidos: a fisica fecha (tapa, no bake) e aqui aparece o mesmo muro
    W = W[np.isfinite(W[:, 0])] + O2; murete(W, 1.05, .30, pe=.10, tela=2.6 if W[:, 0].max() < 100 and W[:, 1].max() > -290 else 0.)
# ---- predios e estruturas
def predio(q, h, forro='parede'):      # q: quatro cantos x, y
    q = np.asarray(q, float) - O2; q = q if cruz(q[1] - q[0], q[2] - q[1]) > 0 else q[::-1]; z = float(np.median(alt(q))); u = q[1] - q[0]
    for i in range(4): a, b = q[i], q[(i + 1) % 4]; poe(forro, [(*a, z - .5), (*b, z - .5), (*b, z + h), (*a, z + h)], [(0, 1, 2), (0, 2, 3)])
    lon = np.hypot(*(q[1] - q[0])) > np.hypot(*(q[2] - q[1])); a, b, c, e = q if lon else np.roll(q, -1, 0); n_ = 7      # telhado curvo no comprimento
    A = np.array([a + (e - a) * f for f in np.linspace(0, 1, n_)]); B = np.array([b + (c - b) * f for f in np.linspace(0, 1, n_)]); y = z + h + 1.3 * np.sin(np.linspace(0, np.pi, n_)); v = np.vstack([np.c_[A, y], np.c_[B, y]]); i = np.arange(n_ - 1); f = np.vstack([np.c_[i, i + n_, i + n_ + 1], np.c_[i, i + n_ + 1, i + 1]]); poe('telhado', v, f); poe('telhado', v - [0, 0, .06], f[:, ::-1])
    for W in (A, B):      # testeiras: frente e costas separadas, senao a normal se anula
        w_ = np.vstack([np.c_[W, y], np.c_[W, np.full(n_, z + h)]]); g_ = np.vstack([np.c_[i, i + 1, i + n_], np.c_[i + 1, i + n_ + 1, i + n_]]); g_ = g_[np.linalg.norm(np.cross(w_[g_[:, 1]] - w_[g_[:, 0]], w_[g_[:, 2]] - w_[g_[:, 0]]), axis=1) > 1e-6]; poe(forro, w_, g_); poe(forro, w_, g_[:, ::-1])
for q, h in (([(182.5, 320), (197.5, 319.5), (192, 243), (177.3, 244)], 5.2), ([(169.8, 226.5), (184.6, 226), (177, 111.5), (162, 112)], 5.2), ([(160, 100), (175.8, 99.5), (173.5, 67.5), (158.8, 68)], 6.), ([(206, 332), (218.5, 331), (218, 323.5), (205.5, 324)], 3.2), ([(141, 390), (154, 389.5), (153.5, 380), (140.5, 380)], 3.4), ([(131, 357), (145.5, 336), (139, 330), (124, 351)], 6.5), ([(157, 280), (164, 280), (162, 257.5), (155.5, 257.5)], 3.2), ([(148.5, 200), (156, 200), (153.5, 177), (146.5, 177)], 3.2), ([(145, 126), (152.5, 126), (151, 96.5), (144, 96.5)], 3.2), ([(22, -255), (29, -255), (28.5, -269.5), (20.5, -269.5)], 3.), ([(174, -158), (182, -165), (174, -173), (167, -165)], 3.4)): predio(q, h)
def bloco(m, c, ang, sx, sy, z0, z1): c = np.asarray(c, float) - O2; z = float(alt(c)[0]); caixa(m, c, (np.cos(ang), np.sin(ang)), sx, sy, z + z0, z + z1)
# torre de controle, pela foto da vistoria de 2016 (tres andares, colunas e escada laranja, beiral quadriculado); planta no satelite, alturas ESTIMADAS
TW = np.array([126.2, -22.6]); tb_ = lambda m, dx, dy, sx, sy, z0, z1: bloco_z(m, TW + (dx, dy), sx, sy, z0, z1)
_zt = float(alt(TW - O2)[0]); bloco_z = lambda m, c, sx, sy, z0, z1: caixa(m, np.asarray(c, float) - O2, (1, 0), sx, sy, _zt + z0, _zt + z1)
tb_('concreto', 0, 0, 6.4, 7.4, -.6, .15); tb_('cinza_esc', 0, 0, 5.4, 6.4, .1, 6.3); tb_('vidro_pr', 0, 0, 5.5, 6.0, 3.7, 5.2); tb_('vidro_pr', 0, 0, 5.0, 6.5, 3.7, 5.2); tb_('porta', -2.74, 1.6, .08, 1., .15, 2.4)
tb_('cinza_esc', 0, 0, 6.2, 7.2, 6.3, 6.9); tb_('vidro_pr', 0, 0, 6.3, 7.3, 6.9, 8.7); tb_('cinza_esc', 0, 0, 8.4, 9.4, 8.7, 8.95)
for k_ in range(24):      # beiral quadriculado
    for r_ in range(2):
        if (k_ + r_) % 2 == 0:
            for sg in (1, -1): tb_('white', -4.2 + .35 * (k_ + .5), sg * 4.72, .35, .05, 8.95 + .22 * r_, 9.17 + .22 * r_); tb_('white', sg * 4.22, -4.7 + .39 * (k_ + .5), .05, .39, 8.95 + .22 * r_, 9.17 + .22 * r_)
tb_('cinza_esc', 0, 0, 8.38, 9.38, 8.9, 9.39); tb_('cinza_esc', .6, .4, 3.2, 3.2, 9.3, 11.6); tb_('vidro_pr', .6, .4, 3.3, 2.8, 10.2, 11.3); tb_('cinza_esc', .6, .4, 3.8, 3.8, 11.6, 11.75)
for a, b in ((-2.75, -3.25), (2.75, -3.25), (2.75, 3.25), (-2.75, 3.25)): tb_('laranja', a, b, .36, .36, 0, 8.7)
for a in (3.6, 6.5):
    for b in (-1.7, 1.7): tb_('laranja', a, b, .22, .22, -.3, 12.2)
for k_, zz in enumerate((2.2, 4.4, 6.6, 8.8, 11.2)):      # patamares, lances e corrimaos
    tb_('laranja', 5.05, 0, 3.1, 3.6, zz - .16, zz); 
    for h_ in (.35, .7, 1.05): tb_('laranja', 6.55, 0, .06, 3.5, zz + h_ - .03, zz + h_ + .03); tb_('laranja', 5.05, 1.75, 3., .06, zz + h_ - .03, zz + h_ + .03); tb_('laranja', 5.05, -1.75, 3., .06, zz + h_ - .03, zz + h_ + .03)
    if zz < 11: hh = (4.4, 6.6, 8.8, 11.2)[k_] - zz; [tb_('laranja', 4.2 + 1.7 * (k_ % 2), (-1.6 + 3.2 * (r_ + .5) / 11) * (1 if k_ % 2 else -1), 1.1, .3, zz + hh * r_ / 11, zz + hh * r_ / 11 + .06) for r_ in range(11)]
def fachada(q, h):      # galpao dos boxes: pilares laranja a cada 6 m, portas de aco e faixa de janelas embaixo do beiral, dos dois lados compridos
    q = np.asarray(q, float); q = q if cruz(q[1] - q[0], q[2] - q[1]) > 0 else q[::-1]; q = q if np.hypot(*(q[1] - q[0])) > np.hypot(*(q[2] - q[1])) else np.roll(q, -1, 0); z = float(np.median(alt(q - O2)))
    for a, b in ((q[0], q[1]), (q[2], q[3])):
        u = b - a; l = np.hypot(*u); u /= l; v = np.array([u[1], -u[0]]); n_ = max(1, int(round(l / 6.))); p_ = l / n_
        for k in range(n_ + 1): caixa('laranja', a + u * np.clip(p_ * k, .2, l - .2) + v * .10 - O2, u, .38, .38, z - .4, z + h)
        for k in range(n_): c = a + u * p_ * (k + .5) + v * .03 - O2; caixa('porta', c, u, p_ - 1.1, .10, z - .3, z + min(3.5, h - 1.3)); caixa('vidro_pr', c, u, p_ - .7, .08, z + h - 1.05, z + h - .25)
for q_ in ([(182.5, 320), (197.5, 319.5), (192, 243), (177.3, 244)], [(169.8, 226.5), (184.6, 226), (177, 111.5), (162, 112)]): fachada(q_, 5.2)
def tabuleiro(m, W, z, larg, esp, guarda, gm, ga):      # piso continuo por uma linha, com laterais, fundo e guarda-corpo
    W = np.asarray(W, float); z = np.asarray(z, float); k = len(W); t_ = np.gradient(W, axis=0); t_ /= np.hypot(*t_.T)[:, None]; n_ = np.c_[-t_[:, 1], t_[:, 0]]; i = np.arange(k - 1); a = larg / 2; s_ = np.r_[0, np.cumsum(np.hypot(*np.diff(W, axis=0).T))]
    for (o, dz), (o2, dz2) in ((( a, 0), (-a, 0)), ((-a, 0), (-a, -esp)), ((-a, -esp), (a, -esp)), ((a, -esp), (a, 0))): v = np.vstack([np.c_[W + n_ * o, z + dz], np.c_[W + n_ * o2, z + dz2]]); poe(m, v, np.vstack([np.c_[i, i + k, i + k + 1], np.c_[i, i + k + 1, i + 1]]), np.vstack([np.c_[s_ / 4, np.zeros(k)], np.c_[s_ / 4, np.ones(k)]]))
    for sg in (1, -1):
        for g_, e_, z0, z1 in ((gm, .05, 0., guarda), ('steel', .09, guarda, guarda + .08)) if ga else ((gm, .2, 0., guarda),):
            q = [(-e_ / 2, z0), (-e_ / 2, z1), (e_ / 2, z1), (e_ / 2, z0)]
            for (o, d0), (o2, d1) in zip(q[:-1], q[1:]): v = np.vstack([np.c_[W + n_ * (sg * (a - .06) + o), z + d0], np.c_[W + n_ * (sg * (a - .06) + o2), z + d1]]); uv = np.vstack([np.c_[s_ / 1.6, np.full(k, 1 - d0 / 1.6)], np.c_[s_ / 1.6, np.full(k, 1 - d1 / 1.6)]]); f = np.vstack([np.c_[i, i + k, i + k + 1], np.c_[i, i + k + 1, i + 1]]); poe(g_, v, f[:, ::-1], uv)
        if ga:
            for r in range(0, k, 2): caixa('steel', W[r] + n_[r] * sg * (a - .06), t_[r], .07, .07, z[r] - .05, z[r] + guarda)
def pilar(m, c, sx, sy, z1, ang=0.): c = np.asarray(c, float); caixa(m, c, (np.cos(ang), np.sin(ang)), sx, sy, float(alt0(c)[0]) - .6, z1)
# passarela: do aterro oeste, por cima da pista e da arrancada, ate a rampa que chega no patio do infield
Wp = _eixo([(55.5, 134.4), (59, 133.2), (63, 131.7), (80, 131.1), (106, 130.2), (113, 130), (130.5, 129.4)]); xp = Wp[:, 0] + O2[0]; f_ = st((xp - 110) / (130.5 - 110)); fz = float(alt(Wp[-1:])[0]) + .03; zp = np.where(xp < 110, TAB, TAB + (fz - TAB) * np.clip((xp - 110) / (130.5 - 110), 0, 1)); tabuleiro('steel', Wp, zp, 2.6, .30, 1.15, 'fence', True)
for x_ in (62.6, 99.9, 109.8):      # pilares fora dos muros; nenhum entre a pista e a arrancada (Raphael, 01/01/2027)
    j = int(np.argmin(abs(xp - x_)))
    for o in (-1.05, 1.05): pilar('steel', np.array([x_ - O2[0], Wp[j][1] + o]), .28, .28, zp[j] - .28)
for x_ in (116., 122.): j = int(np.argmin(abs(xp - x_))); pilar('steel', Wp[j], .22, 2., zp[j] - .28)
# viaduto de servico: tabuleiro entre os dois aterros, encontros de concreto, parapeito
Wv = _eixo([(92.4, -437.5), (92.6, -439.5), (94.2, -459), (95.9, -477), (95.9, -479)]); tabuleiro('concreto', Wv, np.full(len(Wv), TAB + .05), 8.4, .38, 2.6, 'fence', True)
_u = Wv[-1] - Wv[0]; _cv = np.hypot(*_u); _u = _u / _cv; _v = np.array([-_u[1], _u[0]]); _mv = (Wv[0] + Wv[-1]) / 2      # vigas e pilares de aco laranja, como nas fotos
for o in (-3.3, 3.3):
    caixa('laranja', _mv + _v * o, _u, _cv - 1., .34, TAB - 1.02, TAB - .33); caixa('laranja', _mv + _v * o, _u, _cv - 1., .56, TAB - 1.08, TAB - 1.02)
    for k_ in (4.6, 26.5):
        q_ = Wv[0] + _u * k_ + _v * o; caixa('laranja', q_, _u, .5, .5, float(alt0(q_)[0]) - .5, TAB - 1.0)
        for m_, w_ in ((.75, 1.1), (.35, 1.9)): caixa('laranja', q_, _u, w_, .46, TAB - 1.08 - m_, TAB - 1.05)
for k_ in (2.9, _cv - 2.9): caixa('concreto', Wv[0] + _u * k_, _u, .7, 10.4, -.6, TAB - .33)      # na frente do corte do aterro: a malha do chao (2,5 m) aparecia rasgada no lugar do encontro
for W in (_n[-95:], _s[:80]):      # cerca de mouroes nos dois lados da rampa
    g_ = np.gradient(W, axis=0); g_ /= np.hypot(*g_.T)[:, None]; m_ = np.c_[-g_[:, 1], g_[:, 0]]
    for sg in (1, -1):
        for r in range(0, len(W), 3): c_ = W[r] + m_[r] * sg * 4.5; z_ = float(alt(c_)[0]); caixa('concreto', c_, g_[r], .12, .12, z_ - .3, z_ + 1.1)
for q, h in (([(-11.8, 126), (-4.2, 125.2), (-2.6, 152.6), (-10.1, 153.2)], 4.), ([(-10.8, 100.4), (-3.2, 100), (-2, 117.6), (-9.8, 118)], 4.), ([(-13, 262), (-6, 262), (-4.5, 290), (-11.5, 290)], 4.), ([(-22, -11), (-13.5, -11), (-12, 16), (-20.5, 16)], 4.), ([(-38, -66), (-29, -66), (-27.5, -47), (-36, -47)], 4.), ([(-158, -400), (-88, -400), (-68, -241), (-150, -241)], 9.), ([(-37, 418), (-23, 418), (-22, 434), (-36, 434)], 4.), ([(-73, 424), (-60, 424), (-59, 434), (-72, 434)], 3.5), ([(139, 205), (149, 205), (149.5, 226), (139.5, 226)], 3.)): predio(q, h)
DEG = []
def degraus(a, b, larg, n_, alt_, lado):      # arquibancada reta de a ate b, subindo para o lado; acompanha o terreno sem dente entre blocos
    a, b = np.asarray(a, float) - O2, np.asarray(b, float) - O2; DEG.append([a.tolist(), b.tolist(), larg, n_, -lado]); u = b - a; l = np.hypot(*u); u /= l; v = np.array([-u[1], u[0]]) * lado; w = larg / n_; T_ = np.linspace(0, l, max(2, int(round(l / 10.)) + 1)); f_ = np.linspace(0, larg, 5); zz = np.array([max(float(np.max(alt([a + u * (t + d) + v * f for d in (-5, -2.5, 0, 2.5, 5)]))) - alt_ * f / larg for f in f_) for t in T_])
    for k in range(n_):
        V = [(*(a + u * t + v * f), z + h) for t, z in zip(T_, zz) for f, h in ((w * k - .01, -1.5), (w * (k + 1) + .01, -1.5), (w * (k + 1) + .01, alt_ * (k + 1) / n_), (w * k - .01, alt_ * (k + 1) / n_))]; F_ = [q for i in range(len(T_) - 1) for j in range(4) for q in ((4 * i + j, 4 * i + 4 + j, 4 * i + 4 + (j + 1) % 4), (4 * i + j, 4 * i + 4 + (j + 1) % 4, 4 * i + (j + 1) % 4))]; e = 4 * (len(T_) - 1); F_ += [(0, 1, 2), (0, 2, 3), (e, e + 2, e + 1), (e, e + 3, e + 2)]; F_ = F_ if lado < 0 else [q[::-1] for q in F_]
        poe('concreto', V, F_)
degraus((131.5, 326), (119.5, 134), 7.5, 6, 2.6, 1); degraus((118.9, 125.5), (110.5, -9), 7.5, 6, 2.6, 1)
for a, b in ((-13, 50), (64, 187), (208, 330)):      # degraus do lado oeste da reta, medidos a partir da ponta norte
    s0, s1 = (L - 349 + a) % L, (L - 349 + b) % L; i0, i1 = int(s0 / DS) % N, int(s1 / DS) % N; w0, w1 = 16.5, 15.5; degraus(P[i1] - NN[i1] * w1 + O2, P[i0] - NN[i0] * w0 + O2, 12, 8, 4.4, 1 if cruz(P[i0] - P[i1], -NN[i1]) > 0 else -1)
json.dump(DEG, open(os.path.join(R, 'data/velopark/degraus.json'), 'w'))
# ---- arvores: so a posicao vem da foto
F = np.asarray(Image.open(os.path.join(R, 'data/raw/velopark/foto.png')).resize((1400, 2700))).astype(float); lu = gaussian_filter(F.mean(-1), 5); ve = gaussian_filter(F[..., 1] - F[..., 0], 5); rg = np.sqrt(gaussian_filter((F.mean(-1) - lu) ** 2, 5)); mm = (lu < 74) & (ve > 3) & (rg > 5); q = rng.uniform((-158, -598), (398, 478), (120000, 2)); q = q[mm[np.clip(((480 - q[:, 1]) / .4).astype(int), 0, 2699), np.clip(((q[:, 0] + 160) / .4).astype(int), 0, 1399)]]
# So nasce arvore dentro destas areas, marcadas a mao onde a foto mostra mata ou bosque: sombra, vala, cerca e muro enganavam a busca por cor
BOSQUE = [[(-160.0, 480.0), (400.0, 480.0), (400.0, 443.2), (-160.0, 447.2)], [(-2.0, 440.0), (346.0, 440.0), (346.0, 424.0), (-2.0, 424.0)], [(346.0, 442.0), (400.0, 442.0), (400.0, 420.0), (352.0, 420.0)], [(-160.0, 438.0), (-91.2, 438.0), (-91.2, 403.2), (-160.0, 403.2)], [(-56.8, 404.8), (-8.8, 402.0), (-11.2, 370.0), (-55.2, 359.2)], [(10.0, 354.0), (38.0, 352.8), (36.8, 308.0), (8.0, 308.0)], [(4.0, 264.0), (30.0, 264.0), (28.8, 200.0), (12.0, 204.0)], [(-2.4, 182.0), (15.2, 182.0), (15.2, 151.2), (-2.4, 151.2)], [(-0.8, 123.2), (18.4, 123.2), (16.0, 44.0), (9.6, 46.0)], [(-20.8, -14.0), (8.8, -14.0), (4.8, -86.0), (-11.2, -86.0)], [(-160.0, 184.0), (-116.0, 200.0), (-64.0, 188.0), (-28.0, 152.0), (-44.0, 112.0), (-52.0, 80.0), (-100.0, 76.0), (-108.0, 100.0), (-144.0, 96.0), (-160.0, 120.0)], [(344.8, 336.8), (400.0, 339.2), (400.0, 270.0), (348.0, 270.0)], [(343.2, 220.0), (400.0, 230.0), (400.0, -60.0), (332.8, -60.0), (331.2, 80.0), (338.0, 168.0)], [(334.4, -60.0), (400.0, -60.0), (400.0, -136.0), (336.0, -136.0)], [(-44.8, -150.0), (-3.2, -151.2), (-4.8, -188.0), (-28.0, -216.8), (-46.0, -215.2)], [(-94.0, -132.0), (-55.2, -132.0), (-55.2, -168.0), (-94.0, -168.8)], [(-94.0, -420.0), (-75.2, -420.0), (-75.2, -438.0), (-94.0, -438.0)], [(-91.2, -526.0), (-52.0, -528.8), (0.0, -564.8), (74.0, -594.0), (74.0, -600.0), (-8.0, -584.0), (-88.0, -560.0)], [(-160.0, -476.0), (-104.0, -487.2), (-104.0, -504.8), (-160.0, -499.2)], [(-160.0, -534.0), (-140.0, -532.0), (-60.0, -576.0), (-60.0, -600.0), (-160.0, -600.0)], [(146.0, -370.0), (188.0, -344.8), (244.0, -320.0), (288.0, -288.0), (322.0, -266.0), (400.0, -300.0), (400.0, -600.0), (102.0, -600.0), (116.8, -528.8), (144.8, -496.0), (142.8, -456.0), (151.2, -412.0)]]
SOLTAS = [(206, 220), (203.5, 223), (208.5, 217.5), (209, 101), (212.5, 102.5), (226, 308.5)]      # arvores isoladas do patio
fx_ = np.c_[np.arange(24, 340, 5.), 428.5 + 4.5 * rng.random(64)]; q = np.vstack([fx_, q]) - O2; r, i = tr.query(q); l = ((q - P[i]) * NN[i]).sum(1); ok = (r > 15.5) & (np.abs(l) > np.where(l > 0, d['wl'][i], np.minimum(d['wr'][i], 30)) + 1.); ok &= tb.query(q)[0] > 12
for W in list(ASFALTO) + PATIO: ok &= ~dentro(q + O2, W)
ok &= ~V.piso(q + O2) & (np.min([t_.query(q)[0] for t_, _ in _at], 0) > 13) & (cKDTree(Wp).query(q)[0] > 9) & (_bk.query(q)[0] > np.where(q[:, 1] + O2[1] > 412, 5.5, 13.)) & np.any([dentro(q + O2, W) for W in BOSQUE], 0)
fica, ce_ = [], set()
for k in np.flatnonzero(ok):
    c = (int(q[k, 0] // 5), int(q[k, 1] // 5))
    if c not in ce_: ce_.add(c); fica.append(k)
q = np.vstack([np.array(SOLTAS) - O2, q[fica]]); u = rng.random(len(q)); sp = np.where(u < .30, 0, np.where(u < .58, 1, np.where(u < .80, 2, np.where(u < .93, 5, 3)))); np.c_[q[:, 0], alt(q) - .1, -q[:, 1], rng.random(len(q)) * 6.28, rng.uniform(.7, 1.1, len(q)), sp].astype('<f4').tofile(os.path.join(G, 'mato_vel.bin')); na = len(q)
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
B.extend(b'\0' * (-len(B) % 4)); j = json.dumps(dict(asset=dict(version='2.0', generator='modela_velopark.py'), scene=0, scenes=[dict(nodes=list(range(len(nos))))], nodes=nos, meshes=mes, materials=mj, accessors=ac, bufferViews=bv, buffers=[dict(byteLength=len(B))], images=im, textures=[dict(source=k) for k in range(len(im))])).encode(); j += b' ' * (-len(j) % 4)
open(os.path.join(G, 'velopark.glb'), 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(j) + len(B)) + struct.pack('<I4s', len(j), b'JSON') + j + struct.pack('<I4s', len(B), b'BIN\0') + bytes(B))
for m_ in ('asphalt', 'asphalt2', 'line', 'line_am', 'grass', 'conc_claro', 'cascalho'): nn = np.vstack([p[1][np.unique(p[3])] for p in ME[m_]]); print('%-10s normal para baixo %.2f%%' % (m_, 100 * (nn[:, 2] < 0).mean()))
print('triangulos %d, %.1f MB, arvores %d' % (tt, (len(B) + len(j)) / 1e6, na))
