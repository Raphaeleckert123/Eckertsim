"""Faixas de patrocinio (marcas INVENTADAS) nos muros e alambrados das pistas do RS -> game/pistas/<id>/faixas.glb. Uso: python tools/geo/patrocinios.py velopark taruma guapore santacruz
Muro liso: a faixa vai colada nele, achado por raio na malha da pista. Onde ha pneus, barranco ou alambrado: placa acima do muro, na grade ou em dois postes. So visual: nao muda a fisica nem a assinatura do online."""
import io, json, os, struct, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.spatial import cKDTree
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); F = lambda n, f='bahnschrift': ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % f, n)
MARCAS = [('ECKERT SIM', '#15171c', '#f3b61f'), ('BAGUAL TURBO', '#c8141e', '#ffffff'), ('CUIA LUBRIFICANTES', '#0f5a32', '#f4efdc'), ('GALPAO PNEUS', '#f2c100', '#111111'), ('MINUANO AR', '#f2f0ea', '#0b3a8f'), ('PAMPA FREIOS', '#0b3a8f', '#ffffff'),
          ('COXILHA TINTAS', '#e8671b', '#ffffff'), ('PELEIA EMBREAGENS', '#f2f0ea', '#b3121d'), ('RADIO BOXE FM', '#5a1f7a', '#ffffff'), ('ENTREVERO LANCHES', '#8c1a10', '#ffd77a'), ('TCHE PARAFUSOS', '#dfe3e6', '#15171c'), ('ECKERT MOTOR', '#0c6b78', '#ffffff')]
# B: afastamento da placa alta a partir da face do muro; pend: lado em que ela vem antes da faixa no muro; fora: materiais que nao levam faixa
CFG = dict(velopark=dict(B=.03, pend=(-1,), fora=()), santacruz=dict(B=.03, pend=(), fora=('muro_vd', 'conc_reta')), taruma=dict(B=1.5, pend=(), fora=('pitwall',)), guapore=dict(B=1.3, pend=(), fora=('muro_it', 'guard_it', 'alvenaria')))
LIVRE = ('fence', 'folha', 'flor', 'mata', 'copa', 'hedge', 'water', 'agua', 'vidro', 'refletor', 'luz', 'line')
LOGO = {'ECKERT SIM': ('logo', .82), 'ECKERT MOTOR': ('simbolo', .84)}      # a marca do jogo entra com o logotipo (game/marca), sempre em fundo preto
def cola(im, cx, nome, ocupa, fundo='#000000'):
    x, y, w, h = cx; q = Image.open(os.path.join(R, 'game/marca', nome + '.png')); k = min(w * .94 / q.width, h * ocupa / q.height); q = q.resize((round(q.width * k), round(q.height * k)), Image.LANCZOS); ImageDraw.Draw(im).rectangle((x, y, x + w - 1, y + h - 1), fundo); im.paste(q, (round(x + (w - q.width) / 2), round(y + (h - q.height) / 2)), q)
def atlas():
    im = Image.new('RGB', (2048, 1536)); d = ImageDraw.Draw(im)
    for k, (t, a, b) in enumerate(MARCAS):
        x, y = (k % 2) * 1024, (k // 2) * 256; d.rectangle((x, y, x + 1023, y + 255), a); n = 190
        if t in LOGO: cola(im, (x, y, 1024, 256), *LOGO[t]); continue
        while d.textlength(t, F(n)) > 900: n -= 4
        d.rectangle((x + 26, y + 208, x + 998, y + 218), b); d.rectangle((x + 26, y + 36, x + 998, y + 46), b); d.text((x + 512, y + 128), t, b, F(min(n, 150)), 'mm')
    b = io.BytesIO(); im.save(b, 'JPEG', quality=92); return b.getvalue()
def trk(p):
    b = open(p, 'rb').read(); n, m = struct.unpack('<2i', b[4:12]); ds, o0, do = struct.unpack('<3f', b[12:24]); f = np.frombuffer(b, '<f4', n * (4 + m + 12), 80); return ds, o0, do, f[:4 * n].reshape(n, 4).astype(float), f[4 * n:4 * n + n * m].reshape(n, m).astype(float), f[4 * n + n * m:].reshape(n, 12).astype(float)
def malha(p, so=None):      # triangulos em x, y, z da pista e o material de cada um; so: apenas estes materiais
    b = open(p, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); B = b[28 + n:]; V, M = [], []; nm = [m['name'] for m in j['materials']]
    def ac(i): a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; c = {'SCALAR': 1, 'VEC3': 3}[a['type']]; return np.frombuffer(B, {5126: '<f4', 5125: '<u4', 5123: '<u2'}[a['componentType']], a['count'] * c, v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, c)
    livre = LIVRE + (('steel',) if 'velopark' in p or 'santacruz' in p else ())      # la o aco e o alambrado em cima do muro
    for me in j['meshes']:
        for q in me['primitives']:
            if not nm[q['material']].startswith(so) if so else nm[q['material']].startswith(livre): continue
            v = ac(q['attributes']['POSITION']).astype(float); t = v[ac(q['indices']).ravel().astype(int)].reshape(-1, 3, 3)[..., [0, 2, 1]] * [1, -1, 1]; V.append(t); M += [q['material']] * len(t)
    return np.vstack(V), np.array(M), nm
class Raios:
    def __init__(s, T): s.T = T; c = T.mean(1); r = np.linalg.norm(T - c[:, None], axis=2).max(1); s.n = [(hi, i, cKDTree(c[i])) for lo, hi in ((0, 1.5), (1.5, 6), (6, 25), (25, 120), (120, 1e9)) for i in [np.flatnonzero((r > lo) & (r <= hi))] if len(i)]
    def __call__(s, o, d, L):      # primeira batida: distancia, triangulo
        a = [i[k.query_ball_point(o + d * L / 2, L / 2 + hi)] if hi > 7 else i[np.unique(np.concatenate([k.query_ball_point(o + d * u, hi + .6) for u in np.arange(0, L + 1, 1.)])).astype(int)] for hi, i, k in s.n if hi < 1e8] + [i for hi, i, _ in s.n if hi >= 1e8]; c = np.concatenate(a).astype(int); t = s.T[c]; e1, e2 = t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]; h = np.cross(d, e2); q = (e1 * h).sum(1); f = 1 / np.where(abs(q) < 1e-12, np.inf, q); w = o - t[:, 0]; u = f * (w * h).sum(1); g = np.cross(w, e1); v = f * (g @ d); x = f * (e2 * g).sum(1); ok = (abs(q) > 1e-12) & (u >= 0) & (v >= 0) & (u + v <= 1) & (x > 1e-4) & (x < L)
        if not ok.any(): return 1e9, -1
        k = int(np.argmin(np.where(ok, x, 1e9))); return float(x[k]), int(c[k])
def faz(nome):
    g = os.path.join(R, 'game/pistas', nome); ds, o0, do, L, Z, A = trk(os.path.join(g, nome + '.trk')); T, M, nm = malha(os.path.join(g, nome + '.glb')); ra = Raios(T); c = CFG[nome]; rng = np.random.default_rng(len(nome) * 7); N = len(L); P = L[:, :2]; t = np.roll(P, -1, 0) - np.roll(P, 1, 0); t /= np.hypot(*t.T)[:, None]; n = np.c_[-t[:, 1], t[:, 0]]; S = np.arange(N) * ds; V, U, I, V2, I2 = [], [], [], [], []
    bx = os.path.join(g, nome + '_box.trk'); BX = cKDTree(trk(bx)[3][:, :2]) if os.path.exists(bx) else None; conta = {'muro': 0, 'alta': 0}; lugar = []; apoio = None
    if c['B'] < .5:      # faixa alta sem poste proprio: tem de haver alambrado ou muro desenhado nas duas pontas (01/01/2027: havia faixa solta no ar)
        Q = malha(os.path.join(g, nome + '.glb'), ('fence', 'steel', 'muro', 'conc_reta', 'white', 'parede'))[0]; r_ = np.linalg.norm(Q - Q.mean(1)[:, None], axis=2).max(1); Q = Q[r_ < 12]; w_ = np.array([(a_, b_, 7 - a_ - b_) for a_ in range(8) for b_ in range(8 - a_)]) / 7; apoio = cKDTree(np.einsum('wk,tkx->twx', w_, Q).reshape(-1, 3))
    def solo(i, l): x = np.clip((l - o0) / do, 0, Z.shape[1] - 1.001); k = int(x); return Z[i, k] * (1 - x + k) + Z[i, k + 1] * (x - k)
    def painel(a, b, za, zb, alto, marca, fora):      # a, b: esquerda e direita de quem olha da pista
        x, y = (marca % 2) / 2, (marca // 2) / 6; e = .004; k = 4 * len(V); nz = np.array([-fora[0], -fora[1], 0.]); V.append((np.array([[*a, za], [*b, zb], [*b, zb + alto], [*a, za + alto]]), nz)); U.append([(x + e, y + 1 / 6 - e), (x + .5 - e, y + 1 / 6 - e), (x + .5 - e, y + e), (x + e, y + e)]); I.extend([(k, k + 1, k + 2), (k, k + 2, k + 3)])
    def caixa(c0, ax, hx, hy, z0, z1):
        ay = np.array([-ax[1], ax[0]]); q = [c0 + ax * hx * u + ay * hy * w for u, w in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for r in range(4):
            a, b = q[r], q[(r + 1) % 4]; e = b - a; e = e / np.hypot(*e); k = 4 * len(V2); V2.append((np.array([[*a, z0], [*b, z0], [*b, z1], [*a, z1]]), np.array([e[1], -e[0], 0]))); I2.extend([(k, k + 1, k + 2), (k, k + 2, k + 3)])
    for lado in (-1, 1):
        s = 20. * rng.random(); resta = 0; marca = int(rng.integers(12)); na_marca = 0
        while s < N * ds - 8:
            if resta <= 0: resta = int(rng.integers(6, 12)); marca = (marca + 5) % 12; na_marca = 0
            i = int(s / ds) % N; W = A[i, 2] if lado < 0 else A[i, 3]; e = -L[i, 2] if lado < 0 else L[i, 3]; pn = int(A[i, 11]) & (1 if lado < 0 else 2); solido = e + W + (.95 if pn else 0); o = n[i] * lado
            if W > 30 or solido > 42: s += 6; continue
            def tenta(modo):
                larg, alto = (2.8, .70) if modo == 'muro' else (3.4, .85); j = i
                while np.hypot(*(P[j % N] + n[j % N] * lado * solido - P[i] - o * solido)) < larg and j < i + 30: j += 1
                j %= N; W2 = A[j, 2] if lado < 0 else A[j, 3]; e2 = -L[j, 2] if lado < 0 else L[j, 3]; pn2 = int(A[j, 11]) & (1 if lado < 0 else 2); sol2 = e2 + W2 + (.95 if pn2 else 0)
                if bool(pn) != bool(pn2) or abs(sol2 - solido) > 1.: return None
                if modo == 'muro':
                    if pn: return None
                    q = []; h = []
                    for k, so in ((i, solido), (j, sol2)):
                        zb = solo(k, lado * (so - .3)); o3 = np.array([*(n[k] * lado), 0.])
                        for z in (.26, .88): x, tr = ra(np.array([*(P[k] + n[k] * lado * max(so - 2.5, 0)), zb + z]), o3, 5.5); q.append(x + max(so - 2.5, 0)); h.append((tr, zb))
                    if max(q) > 1e8 or abs(q[0] - q[1]) > .07 or abs(q[2] - q[3]) > .07 or any(nm[M[tr]] in c['fora'] for tr, _ in h): return None
                    a, b, za, zb = P[i] + o * (min(q[:2]) - .025), P[j] + n[j] * lado * (min(q[2:]) - .025), h[0][1] + .22, h[2][1] + .22
                else:
                    so = [solido + c['B'], sol2 + c['B']]; a, b = P[i] + o * so[0], P[j] + n[j] * lado * so[1]; zs = []
                    for p, k, x_ in ((a, i, so[0]), (b, j, so[1])): z0 = solo(k, lado * min(x_, 43)); x, tr = ra(np.array([*p, z0 + 6.]), np.array([0, 0, -1.]), 12.); zs.append((z0 + 6 - x if x < 1e8 else z0, solo(k, lado * (e + .2))))
                    if abs(zs[0][0] - zs[1][0]) > .5 or max(z[0] - z[1] for z in zs) > 3.2: return None
                    za, zb = (max(z[0] + .12, z[1] + 1.15) for z in zs)
                    if apoio is not None and max(apoio.query([*u_, z_ + .45])[0] for u_, z_ in ((a, za), (b, zb))) > .75: return None
                    if c['B'] > .5:      # em cima de barranco ou atras do guard-rail: dois postes
                        ax = (b - a) / np.hypot(*(b - a))
                        for p, z, zt in ((a * .85 + b * .15, za, zs[0][0]), (a * .15 + b * .85, zb, zs[1][0])): postes.append((p + o * .05, ax, zt, z + alto))
                L_ = np.hypot(*(b - a))
                if not .75 * larg < L_ < 1.25 * larg: return None
                m = (a + b) / 2; d_ = np.hypot(*(P - m).T); perto = np.minimum(abs(S - s), N * ds - abs(S - s)) > 60
                if (d_ - np.maximum(L[:, 3], -L[:, 2]))[perto].min() < (.6 if modo == 'muro' else 2.): return None
                if BX is not None and BX.query(m)[0] < (2. if modo == 'muro' else 6.5): return None
                if lugar and min(np.hypot(*(m - q_)) for q_ in lugar[-400:]) < larg * .9: return None
                return a, b, za, zb, alto, j, m
            r = None
            for modo in (('alta', 'muro') if lado in c['pend'] else ('muro', 'alta')):
                postes = []; r = tenta(modo)
                if r: break
            if not r: s += 3; continue
            a, b, za, zb, alto, j, m = r; lugar.append(m); conta[modo] += 1
            e_, d_, ze, zd = (a, b, za, zb) if lado > 0 else (b, a, zb, za)      # quem olha para fora, na direita da pista, tem a frente do carro a sua esquerda
            painel(e_, d_, ze, zd, alto, marca, o)
            if modo == 'alta':
                ax = (d_ - e_) / np.hypot(*(d_ - e_)); k = 4 * len(V2); q = o * .03; V2.append((np.array([[*(d_ + q), zd], [*(e_ + q), ze], [*(e_ + q), ze + alto], [*(d_ + q), zd + alto]]), np.array([*o, 0.]))); I2.extend([(k, k + 1, k + 2), (k, k + 2, k + 3)])
                for p, ax, z0, z1 in postes: caixa(p, ax, .035, .035, z0 - .2, z1)
            na_marca += 1; resta -= 1
            if na_marca == 3: marca = (marca + 1) % 12; na_marca = 0
            s += ((j - i) % N) * ds + .3 + (rng.uniform(14, 34) if resta == 0 else 0)
    B = bytearray(); bv, ac = [], []
    def poe(a, ct, ty, alvo=None): B.extend(b'\0' * (-len(B) % 4)); bv.append(dict(buffer=0, byteOffset=len(B), byteLength=a.nbytes, **({'target': alvo} if alvo else {}))); B.extend(a.tobytes()); x = dict(bufferView=len(bv) - 1, componentType=ct, count=len(a) if ty != 'SCALAR' else a.size, type=ty); x.update(dict(min=a.min(0).tolist(), max=a.max(0).tolist()) if ty == 'VEC3' else {}); ac.append(x); return len(ac) - 1
    def prim(V, I, U, mt): v = np.vstack([a for a, _ in V])[:, [0, 2, 1]] * [1, 1, -1]; no = np.vstack([np.tile(b, (4, 1)) for _, b in V])[:, [0, 2, 1]] * [1, 1, -1]; at = dict(POSITION=poe(v.astype('<f4'), 5126, 'VEC3', 34962), NORMAL=poe(no.astype('<f4'), 5126, 'VEC3', 34962)); at.update(TEXCOORD_0=poe(np.array(U if U else np.zeros((len(v), 2)), '<f4').reshape(-1, 2), 5126, 'VEC2', 34962)); return dict(primitives=[dict(attributes=at, indices=poe(np.array(I, '<u4').ravel(), 5125, 'SCALAR', 34963), material=mt)])
    me = [prim(V, I, U, 0)] + ([prim(V2, I2, None, 1)] if V2 else []); im = atlas(); B.extend(b'\0' * (-len(B) % 4)); bv.append(dict(buffer=0, byteOffset=len(B), byteLength=len(im))); B.extend(im); B.extend(b'\0' * (-len(B) % 4))
    j = json.dumps(dict(asset=dict(version='2.0', generator='patrocinios.py'), scene=0, scenes=[dict(nodes=list(range(len(me))))], nodes=[dict(name=('faixas', 'faixas_costas')[k], mesh=k) for k in range(len(me))], meshes=me, materials=[dict(name='patrocinio', pbrMetallicRoughness=dict(baseColorTexture=dict(index=0), metallicFactor=0, roughnessFactor=.65)), dict(name='patrocinio_costas', pbrMetallicRoughness=dict(baseColorFactor=[.10, .10, .11, 1], metallicFactor=0, roughnessFactor=.8))], accessors=ac, bufferViews=bv, buffers=[dict(byteLength=len(B))], images=[dict(bufferView=len(bv) - 1, mimeType='image/jpeg')], textures=[dict(source=0)])).encode(); j += b' ' * (-len(j) % 4)
    open(os.path.join(g, 'faixas.glb'), 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(j) + len(B)) + struct.pack('<I4s', len(j), b'JSON') + j + struct.pack('<I4s', len(B), b'BIN\0') + bytes(B)); print(nome, conta)
if __name__ == '__main__': [faz(a) for a in sys.argv[1:] or CFG]
