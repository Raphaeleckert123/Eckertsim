"""Fardos de pneu anticorte (opcional do jogo, desligado de fabrica): escreve no .box onde cada um fica. Um fardo por zebra de dentro de curva lenta, atras dela, no ponto de maior curvatura.
Posicao CALCULADA pela regra abaixo, nao medida: nas pistas do RS os organizadores poem e tiram os fardos a cada prova. Uso: python anticorte.py [pista...]"""
import os, sys, struct, numpy as np
from scipy.ndimage import gaussian_filter1d as g1
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); RAIO, FOLGA, N = 80., 1.0, 4      # raio maximo da curva, distancia atras da zebra, pilhas por fardo
def faz(p):
    b = open(os.path.join(R, f'game/pistas/{p}/{p}.trk'), 'rb').read(); n, m = struct.unpack('<ii', b[4:12]); ds = struct.unpack('<f', b[12:16])[0]; C = np.frombuffer(b[80:80 + n * 16], '<f4').reshape(n, 4).astype(float); o = 80 + n * 16 + n * m * 4; K = np.frombuffer(b[o:o + n * 48], '<f4').reshape(n, 12).astype(float)
    q = C[:, :2]; t = np.roll(q, -1, 0) - np.roll(q, 1, 0); a = np.unwrap(np.arctan2(t[:, 1], t[:, 0])); d = np.angle(np.exp(1j * (np.roll(a, -1) - np.roll(a, 1)))) / (2 * ds); k = g1(d, 5, mode='wrap'); f = os.path.join(R, f'game/pistas/{p}/{p}.box'); L = [x for x in open(f, encoding='utf-8').read().split('\n') if x.strip() and not x.startswith('ant')]; B = {x.split()[0]: float(x.split()[1]) for x in L if len(x.split()) == 2 and x.split()[1].replace('.', '').replace('-', '').isdigit()}; r = []
    for j, sg in ((0, -1), (1, 1)):
        on = K[:, 6 + j] > .003; c = np.flatnonzero(on); 
        if not len(c): continue
        g = np.split(c, np.flatnonzero(np.diff(c) > 3) + 1)
        for x in g:
            u = k[x] * sg; i = x[int(np.argmax(u))]; w = K[i, 8 + j]; vao = K[i, 2 + j]; s = i * ds
            if u.max() < 1 / RAIO or vao < w + FOLGA + 2.2: continue
            if any(abs((s - B[e] + n * ds / 2) % (n * ds) - n * ds / 2) < 45 for e in ('s_sai', 's_volta') if e in B) and sg == (1 if B.get('via_esq') else -1): continue      # nao fecha a boca do box
            r.append((round(s - N * .32, 1), sg, round(w + FOLGA, 2), N))
    r.sort(); L += [f'anti {len(r)}'] + [f'ant{i}_{c} {v}' for i, z in enumerate(r) for c, v in zip(('s', 'lado', 'pos', 'n'), z)]; open(f, 'w', encoding='utf-8', newline='\n').write('\n'.join(L) + '\n'); print(p, len(r), 'fardos:', [z[0] for z in r])
if __name__ == '__main__':
    for p in sys.argv[1:] or ('taruma', 'guapore', 'velopark', 'santacruz'): faz(p)
