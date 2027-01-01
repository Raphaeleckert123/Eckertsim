"""Postos de fiscais, placas de frenagem e mastros de luz do Velopark e de Santa Cruz. Uso: python tools/geo/postos.py velopark|santacruz (depois do modela_*.py)
Escreve postos_*.json (posto: s, lado, x, altura, -y, 1 = sem cabine; placa: idem + metros), luzes_*.bin (6 float por projetor: lugar e alvo) e, no Velopark, mastros.glb.
MEDIDO: mastros da reta do Velopark pela base e sombra na foto aerea (um a cada 128 m, 14 m a direita). Santa Cruz: lugar dos postes do modela_santacruz.py.
PASSEIO (Nobres do Grid): cabine alta com mastro antes da primeira chicane, posto na saida do tunel e cabine da Curva da Vitoria no Velopark; placa vertical branca em Santa Cruz. O resto dos postos e as distancias das placas: ESTIMADOS."""
import os, sys, json, struct, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from patrocinios import trk, malha
from vida import Chao
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
POSTOS = dict(velopark=[(300, 1, 1), (560, -1, 1), (690, -1, 1), (790, 1, 1), (950, -1, 1), (1540, -1, 1), (1610, 1, 1), (1800, -1, 1)],
    santacruz=[(560, -1, 1), (735, 1, 1), (905, -1, 1), (1060, 1, 1), (1210, -1, 1), (1400, -1, 1), (1640, 1, 1), (1800, -1, 1), (1990, 1, 1), (2260, -1, 1), (2590, 1, 1), (2890, -1, 1), (3150, -1, 1)])
PLACAS = dict(santacruz=[(500, -1, (150, 100, 50)), (1040, 1, (100, 50)), (1755, -1, (100, 50)), (2225, -1, (50,)), (3150, -1, (50,))])      # ponto de virada, lado de fora
def main(nome):
    g = os.path.join(R, 'game/pistas', nome); ds, _, _, Lx, Z, A = trk(os.path.join(g, nome + '.trk')); P = Lx[:, :2]; N = len(P); t = np.roll(P, -1, 0) - np.roll(P, 1, 0); t /= np.hypot(*t.T)[:, None]; n = np.c_[-t[:, 1], t[:, 0]]
    T, _, _ = malha(os.path.join(g, nome + '.glb')); ch = Chao(T); O = np.array(json.load(open(os.path.join(g, nome + '_org.json')))[:2]); ix = lambda s: int(round(s / ds)) % N; em = lambda s, l: P[ix(s)] + n[ix(s)] * l; alt = lambda p, teto=1e9: float(ch([p], teto)[0])
    muro = lambda s, sd: abs(Lx[ix(s), 3 if sd > 0 else 2]) + A[ix(s), 3 if sd > 0 else 2]; borda = lambda s, sd: abs(Lx[ix(s), 3 if sd > 0 else 2]); r3 = lambda *v: [round(float(x), 3) for x in v]
    po = []
    for s, sd, cab in POSTOS[nome]:
        m = muro(s, sd); l = min(m + 2.2, 42.) if m < 41 else 30.; p = em(s, sd * l); z = alt(p, Z[ix(s)].max() + 4); po.append([s, sd] + r3(p[0], z, -p[1]) + ([] if cab else [1])); print('posto %d lado %+d: muro a %.1f, posto a %.1f, chao %+.1f da pista' % (s, sd, m, l, z - Z[ix(s)].mean()))
    if nome == 'velopark': j = json.load(open(os.path.join(g, 'placas.json'))); j['postos'] = po; json.dump(j, open(os.path.join(g, 'placas.json'), 'w'))
    else:
        pl = []
        for s, sd, ms in PLACAS[nome]:
            for m in ms: q = s - m; l = min(borda(q, sd) + 3.2, muro(q, sd) - .6); p = em(q, sd * l); pl.append([q, sd] + r3(p[0], alt(p, Z[ix(q)].max() + 3), -p[1]) + [m])
        json.dump(dict(postos=po, placas=pl, so_alta=1), open(os.path.join(g, 'postos_scs.json'), 'w'))
    LZ, V, F = [], {'poste': [], 'refletor': []}, {'poste': [], 'refletor': []}
    def caixa(m, c, u, lx, ly, z0, z1):
        u = np.asarray(u, float); v = np.array([-u[1], u[0]]); k = [(*(c + u * a * lx / 2 + v * b * ly / 2), z) for z in (z0, z1) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)): o = len(V[m]); V[m] += [k[i] for i in f]; F[m] += [(o, o + 1, o + 2), (o, o + 2, o + 3)]
    def mastro(c, alvo, h, zc, za, faz=True):
        u = (alvo - c) / np.hypot(*(alvo - c)); LZ.append((c[0] + u[0] * .8, zc + h - .2, -(c[1] + u[1] * .8), alvo[0], za, -alvo[1]))
        if faz:
            caixa('poste', c, u, .26, .26, zc - 1, zc + h * .5); caixa('poste', c, u, .17, .17, zc + h * .5, zc + h); w = np.array([-u[1], u[0]]); caixa('poste', c, w, 2.6, .12, zc + h - .1, zc + h + .05)
            for a in (-1., 0., 1.): caixa('poste', c + w * a + u * .25, u, .5, .6, zc + h - .05, zc + h + .3); caixa('refletor', c + w * a + u * .27, u, .44, .5, zc + h - .1, zc + h - .05)
    if nome == 'velopark':
        for s in (1885, 2013, 2140, 23, 152, 281): c, a = em(s, -14), em(s + 6, 0); mastro(c, a, 15., alt(c, Z[ix(s)].max() + 3), Z[ix(s)].mean())
        for s in (560, 944, 1554, 1700, 1821): sd = -1; l = muro(s, sd) + 3.5; l = min(l, 42); c, a = em(s, sd * l), em(s, 0); mastro(c, a, 13., alt(c, Z[ix(s)].max() + 6), Z[ix(s)].mean())      # curvas: ESTIMADO, para a noite ter a mesma luz das outras
        grava(os.path.join(g, 'mastros.glb'), V, F)
    else:
        b = np.load(os.path.join(R, 'data/santacruz/pista.npz')); L = N * ds
        for s in range(-200, 1, 40): c, a = em((s % L), 10.4), em((s % L), 2); mastro(c, a, 10., Z[ix(s % L)].mean(), Z[ix(s % L)].mean(), False)
        for q in [(-36, -92), (-105, -120), (62, 90), (94, 172), (108, 212)]: c = np.array(q, float) - O; i = int(np.argmin(np.hypot(*(P - c).T))); z = alt(c, Z[i].max() + 5); d = P[i] - c; a = c + d / np.hypot(*d) * min(12, np.hypot(*d)); mastro(c, a, 10., z, z, False)
    np.array(LZ, '<f4').tofile(os.path.join(g, 'luzes_%s.bin' % ('vel' if nome == 'velopark' else 'scs'))); print(nome, len(po), 'postos,', len(LZ), 'luzes')
def grava(f, V, F):
    B, bv, ac, pr = bytearray(), [], [], []
    def poe(a, tipo, alvo, **k): B.extend(b'\0' * (-len(B) % 4)); bv.append(dict(buffer=0, byteOffset=len(B), byteLength=a.nbytes, target=alvo)); B.extend(a.tobytes()); ac.append(dict(bufferView=len(bv) - 1, componentType=5126 if a.dtype == '<f4' else 5125, count=len(a), type=tipo, **k)); return len(ac) - 1
    mats = [dict(name='poste', pbrMetallicRoughness=dict(baseColorFactor=[.40, .41, .42, 1], metallicFactor=.6, roughnessFactor=.5)), dict(name='refletor', pbrMetallicRoughness=dict(baseColorFactor=[.95, .95, .90, 1], metallicFactor=0, roughnessFactor=.4))]
    for k, m in enumerate(('poste', 'refletor')):
        v = np.array(V[m], float); v = v[:, [0, 2, 1]] * [1, 1, -1]; i = np.array(F[m]); nf = np.cross(v[i[:, 1]] - v[i[:, 0]], v[i[:, 2]] - v[i[:, 0]]); nf /= np.linalg.norm(nf, axis=1)[:, None]; nv = np.zeros_like(v); nv[i.ravel()] = np.repeat(nf, 3, 0); v = v.astype('<f4')
        pr.append(dict(attributes=dict(POSITION=poe(v, 'VEC3', 34962, min=v.min(0).tolist(), max=v.max(0).tolist()), NORMAL=poe(nv.astype('<f4'), 'VEC3', 34962), TEXCOORD_0=poe(np.zeros((len(v), 2), '<f4'), 'VEC2', 34962)), indices=poe(i.ravel().astype('<u4'), 'SCALAR', 34963), material=k))
    J = json.dumps(dict(asset=dict(version='2.0'), scene=0, scenes=[dict(nodes=[0])], nodes=[dict(mesh=0, name='mastros')], meshes=[dict(primitives=pr)], materials=mats, accessors=ac, bufferViews=bv, buffers=[dict(byteLength=len(B))])).encode(); J += b' ' * (-len(J) % 4); B += b'\0' * (-len(B) % 4)
    open(f, 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(J) + len(B)) + struct.pack('<I4s', len(J), b'JSON') + J + struct.pack('<I4s', len(B), b'BIN\0') + bytes(B))
if __name__ == '__main__': main(sys.argv[1])
