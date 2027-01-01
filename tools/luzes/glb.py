"""Le e grava GLB sem passar por exportador: so mexe nas pecas pedidas, o resto do carro fica byte a byte igual."""
import json, struct
import numpy as np
TIPO = {5126: 'f4', 5125: 'u4', 5123: 'u2', 5121: 'u1'}; NC = {'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'SCALAR': 1, 'MAT4': 16}


def matriz(n):
    if 'matrix' in n: return np.array(n['matrix'], float).reshape(4, 4).T
    m = np.eye(4); x, y, z, w = n.get('rotation', (0, 0, 0, 1)); R = np.array([[1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)], [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)], [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)]])
    m[:3, :3] = R*np.array(n.get('scale', (1, 1, 1))); m[:3, 3] = n.get('translation', (0, 0, 0)); return m


class Glb:
    def __init__(s, p):
        b = open(p, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; s.j = json.loads(b[20:20+n]); s.b = b[28+n:]; s.tam = len(b); s.mundo = {}
        def anda(i, m):
            m = m@matriz(s.j['nodes'][i]); s.mundo[i] = m
            for k in s.j['nodes'][i].get('children', []): anda(k, m)
        for i in s.j['scenes'][0]['nodes']: anda(i, np.eye(4))
        s.mem = {}                                       # (malha, primitiva) -> dict de vetores ja em coordenadas do carro
    def ac(s, i):
        a = s.j['accessors'][i]; v = s.j['bufferViews'][a['bufferView']]; t = np.dtype(TIPO[a['componentType']]); k = NC[a['type']]; o = v.get('byteOffset', 0)+a.get('byteOffset', 0)
        assert v.get('byteStride', t.itemsize*k) == t.itemsize*k; return np.frombuffer(s.b, t, a['count']*k, o).reshape(-1, k)
    def nome(s, m): return s.j['materials'][m]['name'].split('.')[0]
    def pecas(s, quem=lambda no, mat: True):
        """(no, malha, primitiva, material) das pecas que passam no filtro."""
        return [(i, n['mesh'], k, p['material']) for i, n in enumerate(s.j['nodes']) if 'mesh' in n for k, p in enumerate(s.j['meshes'][n['mesh']]['primitives']) if quem(n.get('name', ''), s.nome(p['material']))]
    def le(s, q):
        i, m, k, _ = q
        if (m, k) not in s.mem:
            p = s.j['meshes'][m]['primitives'][k]; M = s.mundo[i]; a = {x: s.ac(y).astype('f8') for x, y in p['attributes'].items()}; a['POSITION'] = a['POSITION']@M[:3, :3].T+M[:3, 3]; a['NORMAL'] = a['NORMAL']@np.linalg.inv(M[:3, :3]); s.mem[m, k] = {'a': a, 'f': s.ac(p['indices']).ravel().astype('i8').reshape(-1, 3), 'no': i, 'sujo': False}
        return s.mem[m, k]
    def tira(s, no, mats=None, caixa=None):
        """Apaga as pecas antigas: por no, por material e por caixa (x0, y0, z0, x1, y1, z1; x sem sinal)."""
        for q in s.pecas(lambda n, m: n == no and (mats is None or m in mats)):
            d = s.le(q); c = d['a']['POSITION'][d['f']].mean(1); c[:, 0] = abs(c[:, 0]); k = np.ones(len(c), bool) if caixa is None else ((c > caixa[:3]) & (c < caixa[3:])).all(1); d['f'] = d['f'][~k]; d['sujo'] = True
    def material(s, nome, cor, metal=0., aspero=.4, alfa=1., verniz=0., brilho=None):
        for i, m in enumerate(s.j['materials']):
            if m['name'] == nome and m.get('extras', {}).get('luz3d'): return i
        m = {'name': nome, 'doubleSided': True, 'extras': {'luz3d': 1}, 'pbrMetallicRoughness': {'baseColorFactor': [*cor, alfa], 'metallicFactor': metal, 'roughnessFactor': aspero}}
        if alfa < 1: m['alphaMode'] = 'BLEND'
        if verniz: m['extensions'] = {'KHR_materials_clearcoat': {'clearcoatFactor': verniz}}; e = s.j.setdefault('extensionsUsed', []); 'KHR_materials_clearcoat' in e or e.append('KHR_materials_clearcoat')
        if brilho: m['emissiveFactor'] = list(brilho)
        s.j['materials'].append(m); return len(s.j['materials'])-1
    def nova(s, no, mat, P, N, F):
        """Junta uma primitiva nova na malha do no."""
        m = s.j['nodes'][no]['mesh']; l = s.j['meshes'][m]['primitives']; s.mem[m, len(l)] = {'a': {'POSITION': np.asarray(P, float), 'NORMAL': np.asarray(N, float)}, 'f': np.asarray(F), 'no': no, 'sujo': True}; l.append({'attributes': {}, 'material': mat})
    def salva(s, p):
        j = json.loads(json.dumps(s.j)); acs, vis, bl, off, feito = [], [], [], 0, {}
        def vista(b, alvo=None):
            nonlocal off; v = {'buffer': 0, 'byteOffset': off, 'byteLength': len(b)}
            if alvo: v['target'] = alvo
            vis.append(v); b += b'\0'*(-len(b) % 4); bl.append(b); off += len(b); return len(vis)-1
        def velho(i, alvo):
            if i not in feito: a = {k: v for k, v in s.j['accessors'][i].items() if k not in ('bufferView', 'byteOffset')}; a['bufferView'] = vista(s.ac(i).tobytes(), alvo); acs.append(a); feito[i] = len(acs)-1
            return feito[i]
        def novo(A, tipo, ind=False):
            t = ('u2' if A.max(initial=0) < 65535 else 'u4') if ind else 'f4'; A = A.astype(t); a = {'bufferView': vista(A.tobytes(), 34963 if ind else 34962), 'componentType': {'u2': 5123, 'u4': 5125, 'f4': 5126}[t], 'count': len(A), 'type': tipo}
            if tipo == 'VEC3': a['min'] = A.min(0).tolist(); a['max'] = A.max(0).tolist()
            acs.append(a); return len(acs)-1
        for m, malha in enumerate(j['meshes']):
            fica = []
            for k, r in enumerate(malha['primitives']):
                d = s.mem.get((m, k))
                if d and d['sujo']:
                    F = d['f']
                    if not len(F): continue
                    u, inv = np.unique(F, return_inverse=True); F = inv.reshape(-1, 3); I = np.linalg.inv(s.mundo[d['no']]); a = {x: y[u] for x, y in d['a'].items()}; a['POSITION'] = a['POSITION']@I[:3, :3].T+I[:3, 3]; n = a['NORMAL']@s.mundo[d['no']][:3, :3]; a['NORMAL'] = n/(np.linalg.norm(n, axis=1)[:, None]+1e-20)
                    r['attributes'] = {x: novo(y, 'VEC%d' % y.shape[1]) for x, y in a.items()}; r['indices'] = novo(F.ravel(), 'SCALAR', True)
                else: r['attributes'] = {x: velho(i, 34962) for x, i in r['attributes'].items()}; r['indices'] = velho(r['indices'], 34963)
                fica.append(r)
            malha['primitives'] = fica
        vivo = [i for i, m in enumerate(j['meshes']) if m['primitives']]; j['meshes'] = [j['meshes'][i] for i in vivo]; vai = {i: k for k, i in enumerate(vivo)}      # malha que ficou sem peca sai do arquivo
        for n in j['nodes']:
            if 'mesh' in n: k = vai.get(n.pop('mesh')); n.update({'mesh': k} if k is not None else {})
        for im in j.get('images', []):
            if 'bufferView' in im: v = s.j['bufferViews'][im['bufferView']]; o = v.get('byteOffset', 0); im['bufferView'] = vista(s.b[o:o+v['byteLength']])
        assert not j.get('animations') and not j.get('skins'); j['accessors'] = acs; j['bufferViews'] = vis; j['buffers'] = [{'byteLength': off}]
        t = json.dumps(j, separators=(',', ':')).encode(); t += b' '*(-len(t) % 4); B = b''.join(bl); open(p, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28+len(t)+len(B))+struct.pack('<II', len(t), 0x4E4F534A)+t+struct.pack('<II', len(B), 0x004E4942)+B)
