"""Poe na fisica (.trk) a brita que a malha (.glb) mostra: material brita -> classe 2. Uso: python brita_da_malha.py santacruz
O gerador de Santa Cruz so marcava asfalto e grama: a caixa aparecia na tela e o carro passava nela como se fosse grama (31/12/2026)."""
import os, sys, json, struct, numpy as np
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
def triangulos(f, nome):
    b = open(f, 'rb').read(); L = struct.unpack_from('<I', b, 12)[0]; J = json.loads(b[20:20 + L]); B = b[28 + L:]; T = []
    def ac(i):
        a = J['accessors'][i]; v = J['bufferViews'][a['bufferView']]; tp = {5126: '<f4', 5125: '<u4', 5123: '<u2'}[a['componentType']]; n = {'SCALAR': 1, 'VEC3': 3}[a['type']]; o = v.get('byteOffset', 0) + a.get('byteOffset', 0); assert v.get('byteStride', 0) in (0, n * int(tp[2])); return np.frombuffer(B, tp, a['count'] * n, o).reshape(-1, n)
    for m in J['meshes']:
        for p in m['primitives']:
            if J['materials'][p['material']]['name'] == nome: T.append(ac(p['attributes']['POSITION'])[ac(p['indices']).ravel()].reshape(-1, 3, 3))
    return np.concatenate(T).astype(float)
def faz(p):
    f = os.path.join(R, f'game/pistas/{p}/{p}.trk'); b = bytearray(open(f, 'rb').read()); n, m = struct.unpack_from('<2i', b, 4); ds, o0, do = struct.unpack_from('<3f', b, 12); C = np.frombuffer(bytes(b), '<f4', 4 * n, 80).reshape(n, 4).astype(float); o = len(b) - n * m; K = np.frombuffer(bytes(b[o:]), 'u1').reshape(n, m).copy()
    Q = C[:, :2]; t = np.roll(Q, -1, 0) - np.roll(Q, 1, 0); t /= np.hypot(*t.T)[:, None]; N = np.c_[-t[:, 1], t[:, 0]]; lat = o0 + do * np.arange(m); X = (Q[:, None] + N[:, None] * lat[None, :, None]).reshape(-1, 2); dentro = np.zeros(len(X), bool)
    T = triangulos(f[:-3] + 'glb', 'brita'); T = np.stack([T[..., 0], -T[..., 2]], -1); ordem = np.argsort(X[:, 0]); xs = X[ordem, 0]      # glTF: y para cima, z = -norte
    for a, c, d in T:
        i, j = np.searchsorted(xs, (min(a[0], c[0], d[0]), max(a[0], c[0], d[0]))); q = ordem[i:j]; q = q[(X[q, 1] >= min(a[1], c[1], d[1])) & (X[q, 1] <= max(a[1], c[1], d[1]))]
        if len(q): s = np.array([(e[0] - g[0]) * (X[q, 1] - g[1]) - (e[1] - g[1]) * (X[q, 0] - g[0]) for g, e in ((a, c), (c, d), (d, a))]); dentro[q[(s >= 0).all(0) | (s <= 0).all(0)]] = True
    dentro = dentro.reshape(n, m); K[K == 2] = 0; K[dentro & (K != 1)] = 2; b[o:] = K.tobytes(); open(f, 'wb').write(b)
    s = np.flatnonzero((K == 2).any(1)); print(p, 'celulas de brita', int((K == 2).sum()), 'trechos', [(int(x[0] * ds), int(x[-1] * ds)) for x in np.split(s, np.flatnonzero(np.diff(s) > 5) + 1) if len(x)])
def fecha(p, maximo=8):
    """Emenda curta entre dois trechos de muro medidos nao e abertura."""
    from bake_velopark import tapa
    f = os.path.join(R, f'game/pistas/{p}/{p}.trk'); b = bytearray(open(f, 'rb').read()); n, m = struct.unpack_from('<2i', b, 4); o = 80 + 16 * n + 4 * n * m; L = np.frombuffer(bytes(b[o:o + 48 * n]), '<f4').reshape(n, 12).copy()
    for c in (2, 3): a = L[:, c].copy(); L[:, c] = np.maximum(tapa(a, maximo), .3); i = np.flatnonzero(abs(a - L[:, c]) > .01); print(p, 'muro', 'DE'[c - 2], 'fechado em', i.tolist())
    b[o:o + 48 * n] = L.astype('<f4').tobytes(); open(f, 'wb').write(b)
if __name__ == '__main__':
    for p in sys.argv[1:]: faz(p); fecha(p)
