"""Silhueta de contato de cada carro, medida no proprio modelo 3D: meia largura a cada 10 cm de comprimento, entre 5 e 60 cm do chao (sem espelho).
Grava native/src/carro/silhueta_dados.h. Rodar de novo quando o modelo de um carro mudar: python tools/silhueta.py"""
import glob, json, os, struct
import numpy as np
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); DX, Z0, Z1 = .10, .05, .60
T = {5120: 'i1', 5121: 'u1', 5122: '<i2', 5123: '<u2', 5125: '<u4', 5126: '<f4'}
def mat(o):
    if 'matrix' in o: return np.array(o['matrix'], float).reshape(4, 4).T
    x, y, z, w = o.get('rotation', [0, 0, 0, 1]); M = np.eye(4); M[:3, :3] = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]) * np.array(o.get('scale', [1, 1, 1])); M[:3, 3] = o.get('translation', [0, 0, 0]); return M
def triangulos(f):
    b = open(f, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; J = json.loads(b[20:20 + n]); B = b[28 + n:]; S, W = [], {}
    def le(k):
        a = J['accessors'][k]; v = J['bufferViews'][a['bufferView']]; c = {'SCALAR': 1, 'VEC3': 3}[a['type']]; d = np.dtype(T[a['componentType']]); return np.ndarray((a['count'], c), d, B, v.get('byteOffset', 0) + a.get('byteOffset', 0), (v.get('byteStride', d.itemsize * c), d.itemsize))
    def anda(i, M):
        o = J['nodes'][i]; M = M @ mat(o); W[o.get('name', '')] = M[:3, 3]
        for p in J['meshes'][o['mesh']]['primitives'] if 'mesh' in o else []:
            X = le(p['attributes']['POSITION']).astype(float) @ M[:3, :3].T + M[:3, 3]; S.append(X[le(p['indices'])[:, 0].astype(int)].reshape(-1, 3, 3) if 'indices' in p else X.reshape(-1, 3, 3))
        for c in o.get('children', []): anda(c, M)
    for r in J['scenes'][J.get('scene', 0)]['nodes']: anda(r, np.eye(4))
    return np.concatenate(S), W
def perfil(f):
    t, W = triangulos(f); p = []      # pontos sobre cada triangulo, ao menos a cada 4 cm
    lado = np.sqrt(((t - np.roll(t, 1, 1)) ** 2).sum(2)).max(1)
    for lo, hi, k in ((0, .04, 1), (.04, .12, 3), (.12, .4, 10), (.4, 99, 40)):
        q = t[(lado >= lo) & (lado < hi)]
        for i in range(k + 1):
            for j in range(k + 1 - i): p.append(q[:, 0] * (i / k) + q[:, 1] * (j / k) + q[:, 2] * ((k - i - j) / k))
    p = np.concatenate(p); p = p[(p[:, 1] > Z0) & (p[:, 1] < Z1)]; x, y = -p[:, 2], np.abs(p[:, 0]); x1, x0 = np.quantile(x, [.9999, .0001]); i = np.floor((x - x0) / DX).astype(int); n = int(np.ceil((x1 - x0) / DX)); w = np.zeros(n)
    ok = (i >= 0) & (i < n); np.maximum.at(w, i[ok], y[ok]); e = np.pad(w, 1); w = np.maximum(w, np.minimum(e[:-2], e[2:])); return x0, x1, np.maximum(w, .05), -W['wheel_FL'][2]      # fatia isolada mais estreita que as duas vizinhas: fresta da malha
if __name__ == '__main__':
    L = []
    for f in sorted(glob.glob(os.path.join(R, 'game/carros/*/*.glb'))):
        nome = os.path.splitext(os.path.basename(f))[0]
        try: x0, x1, w, ro = perfil(f)
        except KeyError as e: print(nome, 'sem', e); continue
        if nome in ('ambulancia', 'pace', 'resgate'): continue
        L.append((nome, x0, x1, w)); print('%-20s %.2f a %.2f, roda dianteira %.2f, largura %.2f' % (nome, x0, x1, ro, 2 * w.max()), ' '.join('%.0f' % (100 * v) for v in w))
    with open(os.path.join(R, 'native/src/carro/silhueta_dados.h'), 'w', encoding='utf-8', newline='\n') as h:
        h.write('// Gerado por tools/silhueta.py a partir dos modelos 3D; nao editar a mao. Traseira e frente (m, a partir do centro de massa) e meia largura a cada 10 cm, da traseira para a frente (cm).\n#pragma once\nstruct SilhuetaDados { const char *id; float tras, frente; int n; unsigned char w[64]; };\ninline const SilhuetaDados SILHUETAS[] = {\n')
        for nome, x0, x1, w in L: h.write('    {"%s", %.3ff, %.3ff, %d, {%s}},\n' % (nome, x0, x1, len(w), ', '.join('%d' % round(100 * v) for v in w)))
        h.write('};\n')
