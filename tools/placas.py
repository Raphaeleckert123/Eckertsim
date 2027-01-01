# Acha onde a placa de numero cabe em cada carro: o maior pedaco de pintura liso e virado para fora, nos lados e em cima.
# Escreve engine/src/desenho/placas.h. Rodar de novo so quando entrar carro novo: python3 tools/placas.py [pasta das imagens de conferencia]
import json, re, struct, sys, glob, os
import numpy as np
from scipy.ndimage import uniform_filter, distance_transform_edt
PINTA = re.compile(r'^(paint|livery|accent|lado_cor|bico_cor|num_placa|branco)(\.\d+)?$'); C = .01
def le(f):
    b = open(f, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); B = b[28 + n:]
    def acc(i):
        a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; t = {5126: '<f4', 5125: '<u4', 5123: '<u2', 5121: 'u1'}[a['componentType']]; k = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[a['type']]; o = v.get('byteOffset', 0) + a.get('byteOffset', 0); s = v.get('byteStride', 0); w = np.dtype(t).itemsize * k
        return np.frombuffer(B, t, a['count'] * k, o).reshape(-1, k) if s in (0, w) else np.stack([np.frombuffer(B, t, k, o + s * q) for q in range(a['count'])])
    M = {}
    def m(n):
        if 'matrix' in n: return np.array(n['matrix'], float).reshape(4, 4).T
        x, y, z, w = n.get('rotation', (0, 0, 0, 1)); R = np.array([[1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)], [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)], [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)]]); r = np.eye(4); r[:3, :3] = R * np.array(n.get('scale', (1, 1, 1))); r[:3, 3] = n.get('translation', (0, 0, 0)); return r
    T, P = [], []
    def anda(i, W):
        n = j['nodes'][i]; W = W @ m(n)
        if n.get('name', '').startswith('wheel'): return
        if 'mesh' in n:
            for p in j['meshes'][n['mesh']]['primitives']:
                v = acc(p['attributes']['POSITION']) @ W[:3, :3].T + W[:3, 3]; T.append(v[acc(p['indices']).ravel()].reshape(-1, 3, 3)); P.append(np.full(len(T[-1]), bool(PINTA.match(j['materials'][p['material']]['name']))))
        for c in n.get('children', []): anda(c, W)
    for r in j['scenes'][j.get('scene', 0)]['nodes']: anda(r, np.eye(4))
    return np.concatenate(T), np.concatenate(P)
def vista(T, P, eixo, sinal, u, v):      # mapa do que se ve de um lado: altura, quanto a face olha para ca e se e pintura
    N = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); A = np.linalg.norm(N, axis=1); ok = A > 1e-10; T, P, N, A = T[ok], P[ok], N[ok], A[ok]; N = N / A[:, None]; lo = T.reshape(-1, 3).min(0); hi = T.reshape(-1, 3).max(0); H = int((hi[v] - lo[v]) / C) + 2; W = int((hi[u] - lo[u]) / C) + 2; Z = np.full(H * W, -9.); K = np.zeros(H * W, bool); F = np.zeros(H * W)
    n = np.maximum(3, np.ceil(A * abs(N[:, eixo]) / (C * C) * 3)).astype(int); k = np.repeat(np.arange(len(T)), n); g = np.random.default_rng(1); a, b = np.sqrt(g.random(len(k))), g.random(len(k)); p = T[k, 0] * (1 - a)[:, None] + T[k, 1] * (a * (1 - b))[:, None] + T[k, 2] * (a * b)[:, None]
    c = ((p[:, v] - lo[v]) / C).astype(int) * W + ((p[:, u] - lo[u]) / C).astype(int); z = p[:, eixo] * sinal; o = np.argsort(z, kind='stable'); Z[c[o]] = z[o]; K[c[o]] = P[k[o]]; F[c[o]] = abs(N[k[o], eixo]); return Z.reshape(H, W), K.reshape(H, W), F.reshape(H, W), lo, hi
def busca(V, u, v, tam, meio=None, piso=0, pesa=None, minimo=.93):      # a maior placa (altura em m, largura 1.25x) quase toda sobre pintura lisa
    Z, K, F, lo, hi = V; bom = (K & (F > .62)).astype(float)
    for h in tam:
        s = (int(h / C), int(h * 1.25 / C)); q = uniform_filter(bom, s, mode='constant'); m = uniform_filter(Z * bom, s, mode='constant') / np.maximum(q, .01); d = np.sqrt(np.maximum(0, uniform_filter(Z * Z * bom, s, mode='constant') / np.maximum(q, .01) - m * m)); f = uniform_filter(F * bom, s, mode='constant') / np.maximum(q, .01); y, x = np.mgrid[0:Z.shape[0], 0:Z.shape[1]]; Y = lo[v] + y * C; X = lo[u] + x * C
        vale = (q > minimo) & (d < .22 * h) & (Y > piso + h * .5) if meio is None else (q > minimo) & (d < .25 * h) & (abs(X) < .02)
        if vale.any(): n = q + .6 * f - 2 * d / h + (pesa(X, Y) if pesa else 0); n[~vale] = -9; i = np.unravel_index(n.argmax(), n.shape); return float(X[i]), float(Y[i]), h, float(q[i]), float(m[i])
    return None
# Lugares escolhidos a mao: numero que ja vem moldado no carro, lateral de outro material, IR-18 fora da asa
MAO = {'tubarao9': ((-.196, .278, .38), (0, -1.636, .46)), 'vettore': ((-.26, .57, .46), (0, -1.05, .42)), 'mrx': ((-.45, .30, .40), None), 'ir18_road': ((.05, .376, .30), (0, -1.95, .24)), 'ir18_short': ((.05, .376, .30), (0, -1.95, .24)), 'ir18_speedway': ((.05, .376, .30), (0, -1.95, .24))}
def fundura(V, r, u, v):      # o ponto mais recuado da pintura debaixo da chapa, com folga: nada mais para dentro recebe numero
    Z, K, F, lo, hi = V; y, x = int((r[1] - lo[v]) / C), int((r[0] - lo[u]) / C); a, b = int(r[2] / 2 / C), int(r[2] * .625 / C); z = Z[max(y - a, 0):y + a, max(x - b, 0):x + b]; z = z[z > -5]; return float(np.percentile(z, 4)) - .10
if __name__ == '__main__':
    saida = []; img = sys.argv[1] if len(sys.argv) > 1 else None
    for f in sorted(glob.glob('game/carros/*/*.glb')):
        nome = os.path.basename(f)[:-4]
        if '/apoio/' in f: continue
        T, P = le(f); V = vista(T, P, 0, 1, 2, 1); C_ = (V[3] + V[4]) / 2; L = busca(V, 2, 1, [.42, .38, .34, .30, .27, .24, .21, .18, .15], pesa=lambda X, Y: -.25 * abs(X - C_[2])); U = vista(T, P, 1, 1, 0, 2); Fz = V[3][2]; Tt = busca(U, 0, 2, [.46, .42, .38, .34, .30, .27, .24, .21, .18, .15, .12], 1, pesa=lambda X, Y: -.35 * abs(Y - Fz - .6))
        if nome in MAO: L, Tt = (MAO[nome][0] or L), (MAO[nome][1] or Tt)
        print(nome, 'lado', L, 'topo', Tt, 'caixa', V[3].round(2), V[4].round(2)); l, t = L or (0, 0, 0), Tt or (0, 0, 0); saida.append((nome, l[1], l[0], l[2], fundura(V, l, 2, 1) if L else 9, 0. if abs(t[0]) < .03 else t[0], t[1], t[2], fundura(U, t, 0, 2) if Tt else 9))
        if img:
            from PIL import Image, ImageDraw
            for tag, vv, r, u, v in (('lado', V, L, 2, 1), ('topo', U, Tt, 0, 2)):
                Z, K, F, lo, hi = vv; a = np.zeros(Z.shape + (3,), 'u1'); a[...] = (np.clip(F, 0, 1) * 170)[..., None]; a[K] = np.stack([F[K] * 90 + 40, F[K] * 160 + 40, F[K] * 240], -1).astype('u1'); im = Image.fromarray(a)
                if r: x, y = (r[0] - lo[u]) / C, (r[1] - lo[v]) / C; ImageDraw.Draw(im).rectangle([x - r[2] * .625 / C, y - r[2] / 2 / C, x + r[2] * .625 / C, y + r[2] / 2 / C], outline=(255, 60, 0), width=2)
                (im.transpose(Image.FLIP_TOP_BOTTOM) if tag == 'lado' else im.rotate(90, expand=True)).save(f'{img}/{nome}_{tag}.png')
    c = '// Gerado por tools/placas.py: onde a placa de numero cabe em cada carro (m, no eixo do carro). Lado: altura, comprimento, tamanho e onde a lataria comeca; cima: x, comprimento, tamanho e altura.\n#pragma once\n#include <string>\nstruct LugarPlaca { const char *glb; float ly, lz, lh, lx, tx, tz, th, ty; };\ninline const LugarPlaca *lugar_placa(const std::string &glb) { static const LugarPlaca L[] = {\n' + ',\n'.join('    {"%s", %.3ff, %.3ff, %.2ff, %.2ff, %.3ff, %.3ff, %.2ff, %.2ff}' % x for x in saida) + '};\n    for (auto &l : L) if (glb == l.glb) return &l; return nullptr; }\n'; open('engine/src/desenho/placas.h', 'w', encoding='utf-8').write(c)
