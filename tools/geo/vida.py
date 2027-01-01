"""Publico denso, tendas e convivencia das pistas do RS -> game/pistas/<id>/vida.glb, vida_publico.bin, vida_ambiente.bin. Uso: python tools/geo/vida.py santacruz velopark taruma guapore
Rodar depois de refazer a malha da pista. Lugar das pracas: foto aerea; quantidade, cores e moveis ESTIMADOS. So visual: nao muda a fisica nem a assinatura do online. Coordenadas em metros do mundo (x leste, y norte)."""
import io, json, os, struct, sys
import numpy as np, shapely
from scipy.spatial import cKDTree
from patrocinios import trk, malha, R
# arquibancada: (frente a, frente b, fundura, degraus, lotacao, afastado da borda); sobe para a direita de a-b (sinal 1) ou esquerda (-1). praca: linha por onde se espalham os modulos, de costas para o lado dado
CFG = dict(
    santacruz=dict(pessoas='scs', arq=[((104, 14.5), (127, 65.5), 10., 11, .88, 1), ((231, 353.5), (247.2, 404.5), 10., 11, .88, 1)], coberto=[((104, 14.5), (127, 65.5), 11.2, 16.6), ((231, 353.5), (247.2, 404.5), 11.2, 16.6)],
        praca=[((146, 92), (212, 300), -1, 1.), ((97, -22), (76, -112), 1, .9), ((262, 306), (292, 440), -1, .8)], beira=[(96, 330, .42), (3330, 3438, .30)], tenda_teto=[((-52, -152), (18, 10), 8)]),
    velopark=dict(pessoas='vel', arq='deg', praca=[((139, 0), (146, 200), -1, 1.), ((149, 232), (152, 318), -1, 1.), ((26, 18), (29, 112), 1, 1.), ((34, 152), (39, 256), 1, 1.), ((43, 288), (46, 334), 1, 1.), ((196, 90), (203, 215), -1, .6)], beira=[], fixo=[((146, 216), .05, 10, 20)], tenda_teto=[]),
    taruma=dict(pessoas='tar', arq='tar', praca=[((178, -92), (148, -18), 1, 1.), ((214, -44), (240, 62), -1, 1.), ((232, 104), (150, 146), -1, 1.), ((42, -168), (138, -138), 1, .8), ('s', 2962, 3120, -33, -1, 1.)], beira=[], tenda_teto=[]),
    guapore=dict(pessoas='gua', arq=[], praca=[((38, 130), (132, 120), 1, 1.), ((12, -18), (196, -12), 1, 1.), ('s', -150, 200, -34, -1, .9)], beira=[(-150, 200, .55), (2010, 2240, .35)], tenda_teto=[]))
COR = dict(lona=(.84, .84, .82), lona_az=(.05, .13, .42), lona_vm=(.52, .05, .05), lona_am=(.78, .55, .05), lona_vd=(.05, .26, .12), ferro=(.50, .52, .54), madeira=(.34, .20, .10), balcao=(.16, .17, .19), plast=(.80, .80, .78), wc=(.06, .22, .50), truck=(.62, .12, .07), escuro=(.03, .03, .035))
CORES = ['lona', 'lona', 'lona', 'lona_az', 'lona_vm', 'lona_am', 'lona_vd']
class Chao:      # altura por raio vertical, em lote
    def __init__(s, T):
        a = T[:, 1] - T[:, 0]; b = T[:, 2] - T[:, 0]; n = np.cross(a, b); k = abs(n[:, 2]) > .25 * np.linalg.norm(n, axis=1); s.T = T[k]; s.a = shapely.STRtree(shapely.box(*s.T[:, :, :2].min(1).T, *s.T[:, :, :2].max(1).T))
    def __call__(s, p, teto=1e9):
        p = np.asarray(p, float).reshape(-1, 2); r = np.full(len(p), np.nan); i, j = s.a.query(shapely.points(p)); t = s.T[j]; a = t[:, 0, :2]; e, f = t[:, 1, :2] - a, t[:, 2, :2] - a; w = p[i] - a; d = e[:, 0] * f[:, 1] - e[:, 1] * f[:, 0]; d = np.where(abs(d) < 1e-12, np.inf, d); u = (w[:, 0] * f[:, 1] - w[:, 1] * f[:, 0]) / d; v = (e[:, 0] * w[:, 1] - e[:, 1] * w[:, 0]) / d
        z = t[:, 0, 2] + u * (t[:, 1, 2] - t[:, 0, 2]) + v * (t[:, 2, 2] - t[:, 0, 2]); k = (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6) & np.isfinite(d); k &= z < np.broadcast_to(teto, r.shape)[i]; r[:] = -np.inf; np.maximum.at(r, i[k], z[k]); return np.where(np.isfinite(r), r, np.nan)
def faz(nome):
    c = CFG[nome]; g = os.path.join(R, 'game/pistas', nome); ds, o0, do, Lx, Z, A = trk(os.path.join(g, nome + '.trk')); T, _, _ = malha(os.path.join(g, nome + '.glb')); ch = Chao(T); O = np.array(json.load(open(os.path.join(g, nome + '_org.json')))[:2]); N = len(Lx); P = Lx[:, :2]; t_ = np.roll(P, -1, 0) - np.roll(P, 1, 0); t_ /= np.hypot(*t_.T)[:, None]; NN = np.c_[-t_[:, 1], t_[:, 0]]; rg = np.random.default_rng(4 + len(nome)); AK = cKDTree(P)
    bx = os.path.join(g, nome + '_box.trk'); BX = cKDTree(trk(bx)[3][:, :2]) if os.path.exists(bx) else None; GP, AM = [], []; ME = {k: ([], []) for k in COR}; ocup = [np.zeros((1, 2)) + 1e6]; le6 = lambda f: np.fromfile(f, '<f4').reshape(-1, 6) if os.path.exists(f) else np.zeros((0, 6), 'f4')
    s3 = c['pessoas']; mt = le6(os.path.join(g, 'mato_%s.bin' % s3)); AR = cKDTree(np.c_[mt[:, 0], -mt[:, 2]][mt[:, 4] > .5]) if len(mt) else None; ja = le6(os.path.join(g, 'publico_%s.bin' % s3)); JA = cKDTree(np.c_[ja[:, 0], -ja[:, 2]]) if len(ja) else None; am = le6(os.path.join(g, 'ambiente_%s.bin' % s3)); AJ = cKDTree(np.c_[am[:, 0], -am[:, 2]]) if len(am) else None
    def gente(p, z, olha, pose): d = np.asarray(olha, float) - p; GP.append((p[0], z, -p[1], np.arctan2(-d[0], d[1]) + rg.normal(0, .25), pose, rg.random()))
    def tri(m, V, F, dois=False): V = np.asarray(V, float); F = np.asarray(F, int); F = np.vstack([F, F[:, ::-1]]) if dois else F; ME[m][0].append(V[F].reshape(-1, 3))
    def caixa(m, o, u, x, y, lx, ly, z0, z1):      # centro local (x ao longo de u, y a esquerda de u)
        v = np.array([-u[1], u[0]]); q = [o + u * (x + a * lx / 2) + v * (y + b * ly / 2) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; V = [(*p, z) for z in (z0, z1) for p in q]; tri(m, V, [(0, 2, 1), (0, 3, 2), (4, 5, 6), (4, 6, 7)] + [f for i in range(4) for f in ((i, (i + 1) % 4, (i + 1) % 4 + 4), (i, (i + 1) % 4 + 4, i + 4))])
    def cabe(o, u, lx, ly, tol=.7, longe=9.):      # terreno firme, sem predio, pista, box, arvore ou outro movel
        v = np.array([-u[1], u[0]]); q = np.array([o + u * a * lx / 2 + v * b * ly / 2 for a in (-1, 0, 1) for b in (-1, 0, 1)]); z = ch(q); raio = np.hypot(lx, ly) / 2
        if np.isnan(z).any() or np.ptp(z) > tol: return None
        a = np.linspace(0, 2 * np.pi, 13)[:-1]; e = ch(o + np.c_[np.cos(a), np.sin(a)] * (raio + 5)); e = e[~np.isnan(e)]
        if not len(e) or z.mean() - np.median(e) > 1.3 or min(np.hypot(*(o - p[:2])) - p[2] for p in ocup_) < raio * .8: return None
        d, i = AK.query(q); lado = ((q - P[i]) * NN[i]).sum(1); h = np.where(lado > 0, Lx[i, 3] + A[i, 3], -Lx[i, 2] + A[i, 2]); h = np.where(h > 60, 30, h)
        if (d < h + 2.5).any() or (d < 14).any() or (BX is not None and BX.query(q)[0].min() < 9) or (AR is not None and AR.query(o)[0] < raio * .7 + 1.5) or (AJ is not None and AJ.query(o)[0] < raio + 1.6): return None
        return z
    ocup_ = [(1e6, 1e6, 0.)]
    def tenda(o, u, lx, ly, cor, z, h=2.6, fundo=False):      # modulos de 5 ou 10 m, cada um com o bico
        v = np.array([-u[1], u[0]]); M = 10. if min(lx, ly) >= 10 else 5.; nx, ny = max(1, round(lx / M)), max(1, round(ly / M)); mx, my = lx / nx, ly / ny; zt = float(np.nanmax(z)) + h; zb = float(np.nanmin(z)) - .3
        for i in range(nx + 1):
            for j in range(ny + 1): caixa('ferro', o, u, -lx / 2 + i * mx, -ly / 2 + j * my, .09, .09, zb, zt)
        for i in range(nx):
            for j in range(ny):
                c0 = o + u * (-lx / 2 + (i + .5) * mx) + v * (-ly / 2 + (j + .5) * my); V = []; pf = [(1., 0.), (.62, .10), (.30, .30), (.06, .62)]; n = 8; an = [(-1, -1), (0, -1), (1, -1), (1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0)]
                for r, hh in pf: V += [(*(c0 + u * a * r * mx / 2 + v * b * r * my / 2), zt + hh * min(mx, my) * .42 - .05 * (1 if a == 0 or b == 0 else 0) * (r > .5)) for a, b in an]
                V.append((*c0, zt + .70 * min(mx, my) * .42)); F = [f for k in range(3) for e in range(n) for f in ((k * n + e, k * n + (e + 1) % n, (k + 1) * n + (e + 1) % n), (k * n + e, (k + 1) * n + (e + 1) % n, (k + 1) * n + e))] + [(3 * n + e, 3 * n + (e + 1) % n, 4 * n) for e in range(n)]; tri(cor, V, F, True)
        q = [o + u * a * lx / 2 + v * b * ly / 2 for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for i in range(4):
            a, b = q[i], q[(i + 1) % 4]; tri(cor, [(*a, zt - .32), (*b, zt - .32), (*b, zt), (*a, zt)], [(0, 1, 2), (0, 2, 3)], True)
            if fundo and i == 2: tri(cor, [(*a, zb + .3), (*b, zb + .3), (*b, zt), (*a, zt)], [(0, 1, 2), (0, 2, 3)], True)
        ocup_.append((*o, np.hypot(lx, ly) / 2 * .85)); return zt - h
    def balcao(o, u, z, l=3.2):
        v = np.array([-u[1], u[0]]); caixa('balcao', o, u, 0, 0, l, .6, z - .3, z + 1.02); caixa('madeira', o, u, 0, 0, l + .1, .72, z + 1.02, z + 1.08); caixa('plast', o, u, 0, 2., l, .5, z - .3, z + 1.9)
        for k in range(rg.integers(1, 3)): p = o + u * rg.uniform(-l / 2.6, l / 2.6) + v * 1.1; gente(p, z, p - v, 0)
        for k in range(rg.integers(3, 8)): p = o + u * rg.uniform(-l / 2, l / 2) - v * rg.uniform(.8, 2.6); gente(p, z, p + v, 0)
    def roda(o, z, n, r=.95, pose=0):      # roda de conversa
        a0 = rg.random() * 6.28
        for k in range(n): a = a0 + 6.283 * k / n + rg.normal(0, .18); p = o + np.array([np.cos(a), np.sin(a)]) * (r + rg.normal(0, .08)); gente(p, z, o, pose)
    def mesa_alta(o, u, z): a = np.linspace(0, 6.283, 11)[:-1]; V = [(*(o + np.array([np.cos(x), np.sin(x)]) * .36), z + h) for h in (1.05, 1.09) for x in a]; tri('plast', V, [(0, i + 1, i) for i in range(1, 9)] + [(10, 10 + i, 11 + i) for i in range(1, 9)] + [f for i in range(10) for f in ((i, (i + 1) % 10, (i + 1) % 10 + 10), (i, (i + 1) % 10 + 10, i + 10))]); caixa('ferro', o, u, 0, 0, .06, .06, z - .05, z + 1.05); caixa('ferro', o, u, 0, 0, .45, .45, z - .05, z + .03); roda(o, z, int(rg.integers(2, 5)), .72)
    def sol(o, u, z, cor, usa=True):      # mesa de plastico com guarda-sol e cadeiras
        a = np.linspace(0, 6.283, 9)[:-1]; cs = np.c_[np.cos(a), np.sin(a)]; tri(cor, [(*(o + q * 1.35), z + 2.15) for q in cs] + [(*o, z + 2.62)], [(i, (i + 1) % 8, 8) for i in range(8)], True); caixa('ferro', o, u, 0, 0, .05, .05, z - .05, z + 2.6); caixa('plast', o, u, 0, 0, .8, .8, z + .68, z + .72)
        for k in range(4):
            d = np.array([np.cos(k * np.pi / 2), np.sin(k * np.pi / 2)]); w = np.array([-u[1], u[0]]); q = u * d[0] + w * d[1]; p = o + q * .82; caixa('plast', p, q, 0, 0, .44, .44, z + .38, z + .42); caixa('plast', p, q, .22, 0, .04, .44, z + .42, z + .84)
            for x, y in ((-.18, -.18), (.18, -.18), (-.18, .18), (.18, .18)): caixa('plast', p, q, x, y, .035, .035, z - .05, z + .38)
            if usa and rg.random() < .72: gente(p + q * .02, z, o, int(rg.integers(3, 5)))
    def banheiros(o, u, z, n):
        for k in range(n): x = (k - (n - 1) / 2) * 1.2; caixa('wc', o, u, x, 0, 1.1, 1.1, z - .2, z + 2.15); caixa('plast', o, u, x, 0, 1.16, 1.16, z + 2.15, z + 2.3); caixa('plast', o, u, x, -.56, .7, .03, z + .1, z + 1.95)
        v = np.array([-u[1], u[0]])
        for k in range(rg.integers(2, 7)): p = o + u * rg.uniform(-n * .5, n * .5) - v * rg.uniform(1.2, 3); gente(p, z, p + v, 0)
    def trailer(o, u, z, cor):
        caixa(cor, o, u, 0, 0, 5.2, 2.2, z + .45, z + 2.75); caixa('escuro', o, u, .2, -1.11, 3., .04, z + 1.2, z + 2.2); caixa('ferro', o, u, .2, -1.3, 3.1, .4, z + 1.12, z + 1.18); v = np.array([-u[1], u[0]]); a, b = o + u * -1.4 - v * 1.1, o + u * 1.8 - v * 1.1; tri('lona_am', [(*a, z + 2.35), (*b, z + 2.35), (*(b - v * 1.3), z + 2.15), (*(a - v * 1.3), z + 2.15)], [(0, 1, 2), (0, 2, 3)], True)
        for x in (-1.5, 1.5): caixa('escuro', o, u, x, 0, .66, 2.0, z, z + .62)
        for k in range(rg.integers(4, 10)): p = o + u * rg.uniform(-1.4, 2.2) - v * rg.uniform(1.7, 4.2); gente(p, z, p + v * 2 + u * rg.normal(0, 1), 0)
    def vela(o, u, z, cor): v = [(0, 0), (.0, 3.6), (.25, 3.95), (.6, 3.8), (.72, 3.3), (.72, .9)]; caixa('ferro', o, u, 0, 0, .05, .05, z - .2, z + 3.7); tri(cor, [(*(o + u * x), z + .5 + y * .93) for x, y in v], [(0, i, i + 1) for i in range(1, 5)], True)
    bom = lambda p: float(ch(p)[0])
    def praca(a, b, sg, dens):
        a, b = np.asarray(a, float) - O, np.asarray(b, float) - O; u = (b - a) / np.hypot(*(b - a)); l = np.hypot(*(b - a)); u_ = u * sg; v = np.array([-u_[1], u_[0]]); x = 3.; n = 0      # frente do modulo: -v
        while x < l - 3:
            k = rg.choice(8, p=(.20, .20, .14, .16, .08, .08, .10, .04)); lx, ly = ((10, 10), (10, 5), (6, 4), (8, 6), (5, 2), (7, 7), (6, 6), (9, 5))[k]; o = a + u * (x + lx / 2) + v * rg.uniform(-2, 2)
            if rg.random() > dens: x += 6; continue
            z = cabe(o, u_, lx, ly)
            if z is None: x += 3.; continue
            cor = CORES[rg.integers(len(CORES))]; zm = float(np.median(z)); n += 1
            if k == 0:
                zc = tenda(o, u_, 10, 10, 'lona', z, 2.9); balcao(o + v * 2.4, u_, bom(o + v * 2.4), 5.)
                for p in ((-3, -2.5), (0, -3), (3, -2.2), (-3.2, .2), (3.2, .4)): q = o + u_ * p[0] + v * p[1]; mesa_alta(q, u_, bom(q)) if rg.random() < .8 else None
            elif k == 1:
                tenda(o, u_, 10, 5, cor, z, 2.5, True); q = o - u_ * 2.5 + v * .2; balcao(q, u_, bom(q)); q = o + u_ * 2.6; roda(q, bom(q), int(rg.integers(3, 6)))
            elif k == 2: trailer(o, u_, zm, ('truck', 'plast', 'lona_vd')[rg.integers(3)]); ocup_.append((*o, 3.2))
            elif k == 3:
                for p in ((-2.4, -1.6), (2.2, -1.9), (-2.1, 1.9), (2.6, 1.6)): q = o + u_ * p[0] + v * p[1]; sol(q, u_, bom(q), cor)
                ocup_.append((*o, 4.4))
            elif k == 4: banheiros(o, u_, zm, 4); ocup_.append((*o, 2.8))
            elif k == 5:
                for _ in range(3): q = o + rg.uniform(-2.6, 2.6, 2); roda(q, bom(q), int(rg.integers(3, 7)), rg.uniform(.8, 1.15))
                ocup_.append((*o, 3.))
            elif k == 6:
                tenda(o, u_, 5, 5, cor, z, 2.35); AM.append((*(o + v * 1.2), 5)); roda(o - v * .8, bom(o - v * .8), int(rg.integers(3, 6))); q = o + u_ * 3.3; AM.append((*q, 4)); roda(q, bom(q), 2, .95)
            else:
                for d in (-3, 0, 3): AM.append((*(o + u_ * d), int(rg.integers(0, 3))))
                ocup_.append((*o, 4.6))
            if rg.random() < .3: q = o + u_ * (lx / 2 + .8) - v * ly / 2; vela(q, u_, bom(q), CORES[rg.integers(3, 7)])
            for _ in range(rg.poisson(3)):      # gente passando
                q = o - v * rg.uniform(ly / 2 + .5, ly / 2 + 4) + u_ * rg.uniform(-lx / 2, lx / 2); zq = bom(q); abs(zq - zm) < .8 and AK.query(q)[0] > 18 and gente(q, zq, q + u_ * rg.choice((-1, 1)) + v * rg.normal(0, .4), 0)
            x += lx + rg.uniform(1.2, 4.5)
        return n
    def degrau(a, b, larg, nd, lot, sg, rot=''):      # senta gente em cada degrau, pela altura da malha
        a, b = np.asarray(a, float), np.asarray(b, float); u = (b - a) / np.hypot(*(b - a)); l = np.hypot(*(b - a)); v = np.array([u[1], -u[0]]) * sg; w = larg / nd; n0 = len(GP); gr = rg.random(200)
        for k in range(1 if nome == 'santacruz' else 0, nd):      # la o primeiro degrau e o corredor
            x = np.cumsum(rg.uniform(.50, .68, int(l / .5))) + .3; x = x[x < l - .4]; x = x[(rg.random(len(x)) < lot * (.72 + .36 * gr[(x / 7).astype(int) + 3 * (k // 3)])) & (abs((x % 14.) - 13.5) > .55)]; p = a + np.outer(x, u) + v * w * (k + .5); z = ch(p); q = np.array([np.nanmedian(z[max(0, i - 4):i + 5]) for i in range(len(z))]); bo = abs(z - q) < .25; oc = JA.query(p)[0] if JA is not None else np.full(len(p), 9.)
            for p_, z_, ok, d in zip(p, z, bo, oc):
                if not ok or d < .5: continue
                sen = rg.random() < (.70 if k else .62); q_ = p_ - v * (w / 2 - .16) if sen else p_ + v * rg.uniform(-.1, .2); gente(q_, z_ - (.40 if sen else 0), p_ - v * 30 - u * rg.normal(6, 5), int(rg.integers(3, 5)) if sen else int(rg.choice(3, p=(.45, .15, .40))))
        print('   arquibancada', rot, round(l), 'm', len(GP) - n0, 'pessoas')
    def lat(s, l): i = int(round(s / ds)) % N; return P[i] + NN[i] * l
    arq = c['arq']
    if arq == 'deg': arq = [(np.array(q[0]) + O, np.array(q[1]) + O, *q[2:4], .78, q[4]) for q in json.load(open(os.path.join(R, 'data', nome, 'degraus.json')))]
    if arq == 'tar':
        for a_, b_ in ((2957, 3014), (0, 61), (61, 121)): degrau(lat(a_, -20.4), lat(b_, -20.4), 6.25, 5, .92, 1, 'reta')
        arq = [((97.3, 62.4), (97.3, 20.2), 4.2, 5, .92, -1)]
    for a, b, larg, nd, lot, sg in arq: degrau(np.asarray(a, float) - O, np.asarray(b, float) - O, larg, nd, lot, sg)
    for a, b, v0, v1 in c.get('coberto', []):      # mesas e balcoes debaixo do telhado, atras da arquibancada
        a, b = np.asarray(a, float) - O, np.asarray(b, float) - O; u = (b - a) / np.hypot(*(b - a)); v = np.array([u[1], -u[0]]); l = np.hypot(*(b - a)); teto = float(np.nanmedian(ch([a + u * x + v * (v0 + v1) / 2 for x in np.arange(3, l, 5)]))) - .5
        for x in np.arange(3, l - 2, 3.1):
            q = a + u * x + v * (v0 + 3.6 + rg.uniform(-.3, .3)); z = float(ch(q, teto)[0]); AM.append((*q, 5, z)); [gente(q + u * d + v * s * .95, z, q + u * d, int(rg.integers(3, 5)) if False else 0) for d in (-.5, .4) for s in (-1, 1) if rg.random() < .6]
        for x in (8., l / 2, l - 8): q = a + u * x + v * (v0 + .9); balcao(q, -u if True else u, float(ch(q, teto)[0]), 4.)
    for q in c['praca']:
        if q[0] == 's': _, s0, s1, l_, sg, de = q; p = [lat(s, l_) + O for s in np.arange(s0, s1 + 1, 40)]; n = sum(praca(x, y, sg, de) for x, y in zip(p, p[1:]))
        else: n = praca(*q)
        print('   praca', q[:2], n, 'modulos')
    for o, an, lx, ly in c.get('fixo', []):
        o = np.array(o, float) - O; u = np.array([np.cos(an), np.sin(an)]); z = cabe(o, u, lx, ly, 1.2)
        if z is not None: tenda(o, u, lx, ly, 'lona', z, 3.2); [roda(o + np.array([rg.uniform(-4, 4), rg.uniform(-9, 9)]), float(np.median(z)), int(rg.integers(3, 6))) for _ in range(7)]
    for a, b, lg in c['tenda_teto']:      # fileira de tendas em cima dos boxes (camarotes)
        a, b = np.asarray(a, float) - O, np.asarray(b, float) - O; u = (b - a) / np.hypot(*(b - a)); l = np.hypot(*(b - a))
        for x in np.arange(lg / 2, l - lg / 2, lg):
            o = a + u * x; v = np.array([-u[1], u[0]]); z = ch([o, o + u * 2, o - u * 2, o + v * 2, o - v * 2])
            if np.isnan(z).any() or np.ptp(z) > .3: continue
            tenda(o, u, lg, 5, 'lona', z, 2.4); [roda(o + u * rg.uniform(-3, 3) + v * rg.uniform(-1.5, 1.5), float(z[0]), int(rg.integers(2, 5)), .7) for _ in range(2)]
    for s0, s1, de in c['beira']:      # em pe atras da cerca, no alto do barranco
        for s in np.arange(s0, s1, .62):
            for f in range(3):
                if rg.random() > de * (1, .7, .45)[f] * (.5 + np.sin(s * .13) * .5 + .25): continue
                i = int(round(s / ds)) % N; l = -(-Lx[i, 2] + A[i, 2] + (6.2 if nome == 'santacruz' else 2.) + f * .8 + rg.uniform(-.2, .2)); p = P[i] + NN[i] * l + t_[i] * rg.uniform(-.3, .3); z = bom(p)
                if np.isnan(z) or min(np.hypot(*(p - q[:2])) - q[2] for q in ocup_) < .3 or (AJ is not None and AJ.query(p)[0] < 1.6) or (AR is not None and AR.query(p)[0] < 1.): continue
                gente(p, z, p + NN[i] * 30 - t_[i] * 8, int(rg.choice(3, p=(.55, .2, .25))))
    amb = [(q[0], q[3] if len(q) > 3 else bom(q[:2]), -q[1], rg.random() * 6.28 if q[2] < 4 else rg.uniform(-.2, .2), q[2], rg.random()) for q in AM]
    GA = np.array(GP, '<f4'); GA = GA[~np.isnan(GA).any(1)]; GA.tofile(os.path.join(g, 'vida_publico.bin')); np.array([q for q in amb if q[1] == q[1]], '<f4').reshape(-1, 6).tofile(os.path.join(g, 'vida_ambiente.bin'))
    B = bytearray(); bv, ac, pr, ml = [], [], [], []; tt = 0
    def grava(a, ty, alvo=34962): B.extend(b'\0' * (-len(B) % 4)); bv.append(dict(buffer=0, byteOffset=len(B), byteLength=a.nbytes, target=alvo)); B.extend(a.tobytes()); x = dict(bufferView=len(bv) - 1, componentType=5126 if a.dtype == '<f4' else 5125, count=len(a), type=ty); x.update(dict(min=a.min(0).tolist(), max=a.max(0).tolist()) if ty == 'VEC3' else {}); ac.append(x); return len(ac) - 1
    for k, (V, _) in ME.items():
        if not V: continue
        V = np.vstack(V); V = np.c_[V[:, 0], V[:, 2], -V[:, 1]]; q = V.reshape(-1, 3, 3); n = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); h = np.linalg.norm(n, axis=1); q, n = q[h > 1e-9], (n[h > 1e-9] / h[h > 1e-9, None]); tt += len(q)
        pr.append(dict(attributes=dict(POSITION=grava(q.reshape(-1, 3).astype('<f4'), 'VEC3'), NORMAL=grava(np.repeat(n, 3, 0).astype('<f4'), 'VEC3'), TEXCOORD_0=grava(np.zeros((3 * len(q), 2), '<f4'), 'VEC2')), indices=grava(np.arange(3 * len(q), dtype='<u4'), 'SCALAR', 34963), material=len(ml))); ml.append(dict(name='vida_' + k, pbrMetallicRoughness=dict(baseColorFactor=[*COR[k], 1], metallicFactor=.5 if k == 'ferro' else 0, roughnessFactor=.45 if k == 'ferro' else .8)))
    f = os.path.join(g, 'vida.glb')
    J = json.dumps(dict(asset=dict(version='2.0'), scene=0, scenes=[dict(nodes=[0])], nodes=[dict(mesh=0, name='vida')], meshes=[dict(primitives=pr)], materials=ml, accessors=ac, bufferViews=bv, buffers=[dict(byteLength=len(B))])).encode(); J += b' ' * (-len(J) % 4); B += b'\0' * (-len(B) % 4)
    open(f, 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(J) + len(B)) + struct.pack('<I4s', len(J), b'JSON') + J + struct.pack('<I4s', len(B), b'BIN\0') + B); print(nome, 'pessoas', len(GA), 'ambiente', len(amb), 'triangulos', tt)
if __name__ == '__main__': [faz(n) for n in sys.argv[1:]]
