"""Troca a imagem embutida num .glb sem mexer em malha nem lugar. Uso: troca_arte.py            (refaz as placas de todas as pistas com a arte atual)"""
import json, os, struct, subprocess, sys
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(R, 'tools/geo')); from patrocinios import atlas, CFG
def troca(p, novas):      # novas: nome da imagem (None: a unica) -> bytes
    b = open(p, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); B = b[28 + n:]; por = {}
    for i in j['images']:
        if i.get('name') in novas: por[i['bufferView']] = novas[i.get('name')]
    assert len(por) == len(novas), (p, len(por)); out = bytearray()
    for k, v in enumerate(j['bufferViews']):
        o = v.get('byteOffset', 0); d = por.get(k) or B[o:o + v['byteLength']]; out.extend(b'\0' * (-len(out) % 4)); v['byteOffset'] = len(out); v['byteLength'] = len(d); out.extend(d)
    out.extend(b'\0' * (-len(out) % 4)); j['buffers'][0]['byteLength'] = len(out); t = json.dumps(j, separators=(',', ':')).encode(); t += b' ' * (-len(t) % 4)
    open(p, 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(t) + len(out)) + struct.pack('<I4s', len(t), b'JSON') + t + struct.pack('<I4s', len(out), b'BIN\0') + bytes(out)); print(os.path.basename(p), len(por), 'imagem(ns)')
if __name__ == '__main__':
    G = os.path.join(R, 'game/pistas'); [subprocess.run([sys.executable, os.path.join(R, 'tools/geo', s)], check=True) for s in ('faixas.py', 'texturas_obras.py')]; le = lambda q: open(os.path.join(G, q), 'rb').read(); a = atlas()
    for p in CFG: troca(f'{G}/{p}/faixas.glb', {None: a})
    troca(f'{G}/stpete/stpete_obras.glb', {'obras_faixas': le('stpete/texturas/obras_faixas.png')}); troca(f'{G}/longbeach/longbeach.glb', {'faixa_' + c: le(f'comum/texturas/faixa_{c}.png') for c in ('preta', 'vermelha', 'azul', 'clara', 'roxa', 'laranja', 'verde', 'amarela')})
