"""Curva 1 de Taruma depois da reforma de 2024: recua o muro e os pneus da escape, sobre o tunel, para onde a foto de 26/09/2025 mostra (Esri/Vantor, 0,34 m por ponto, so para medir).
Muda o .trk (muro do lado direito) e a malha (.glb) juntos. Rodar uma vez so: a marca fica em taruma.box (curva1 2025)."""
import json, os, struct, numpy as np
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); G = os.path.join(R, 'game/pistas/taruma')
# (s, distancia do eixo ate a face do muro), medido na foto, erro tipico 0,5 m
NOVO = [(158., 19.6), (163., 20.6), (166., 21.4), (169., 26.2), (176., 27.4), (183., 28.9), (190., 29.3), (197., 30.1), (205., 31.4), (213., 33.), (222., 34.6), (232., 34.2), (237., 33.)]
def main():
    bx = open(os.path.join(G, 'taruma.box')).read()
    if 'curva1' in bx: raise SystemExit('ja ajustado')
    b = bytearray(open(os.path.join(G, 'taruma.trk'), 'rb').read()); N, M, ds, o0, do = struct.unpack('<ii3f', b[4:24]); c = np.frombuffer(b, '<f4', N * 4, 80).reshape(N, 4); Z = np.frombuffer(b, '<f4', N * M, 80 + 16 * N).reshape(N, M); l = np.frombuffer(b, '<f4', N * 12, 80 + 16 * N + 4 * N * M).reshape(N, 12)
    s = np.arange(N) * ds; x, y = zip(*NOVO); velho = l[:, 2] - c[:, 2]; m = (s >= x[0]) & (s <= x[-1]); novo = np.interp(s, x, y); d = np.where(m, np.maximum(novo - velho, 0), 0)      # c[:, 2]: borda de fora (negativa); l[:, 2]: borda ate o muro
    k = np.ones(3) / 3; d = np.where(m, np.convolve(d, k, 'same'), 0); l2 = l.copy(); l2[:, 2] += d.astype('f4'); b[80 + 16 * N + 4 * N * M:80 + 16 * N + 4 * N * M + 48 * N] = l2.astype('<f4').tobytes()
    P = c[:, :2]; t = np.roll(P, -1, 0) - np.roll(P, 1, 0); t /= np.hypot(*t.T)[:, None]; n = np.c_[-t[:, 1], t[:, 0]]; i0 = np.flatnonzero(m); off = o0 + np.arange(M) * do
    alt = lambda i, a: np.array([np.interp(q, off, Z[j]) for j, q in zip(i, a)])
    g = bytearray(open(os.path.join(G, 'taruma.glb'), 'rb').read()); q = struct.unpack('<I', g[12:16])[0]; j = json.loads(g[20:20 + q]); B = 28 + q; feitos = set(); tot = 0
    for me in j['meshes']:
        for p in me['primitives']:
            nome = j['materials'][p['material']]['name']; ac = p['attributes']['POSITION']
            if nome not in ('white', 'tyres', 'borracha', 'branco') or ac in feitos: continue
            feitos.add(ac); a = j['accessors'][ac]; v = j['bufferViews'][a['bufferView']]; assert v.get('byteStride', 12) == 12; o = B + v.get('byteOffset', 0) + a.get('byteOffset', 0); V = np.frombuffer(g, '<f4', a['count'] * 3, o).reshape(-1, 3).copy(); X = np.c_[V[:, 0], -V[:, 2]]
            r = ((X[:, None] - P[i0][None]) ** 2).sum(-1); i = i0[r.argmin(1)]; la = ((X - P[i]) * n[i]).sum(1); perto = abs(-la - velho[i]) < 3.2; e = (r.min(1) < 45 ** 2) & perto & (abs(((X - P[i]) * t[i]).sum(1)) < 1.2) & (d[i] > .05)
            if not e.any(): continue
            h0, h1 = alt(i[e], la[e]), alt(i[e], la[e] - d[i[e]]); V[e, 0] -= (n[i[e], 0] * d[i[e]]).astype('f4'); V[e, 2] += (n[i[e], 1] * d[i[e]]).astype('f4'); V[e, 1] += (h1 - h0).astype('f4'); tot += int(e.sum()); a['min'], a['max'] = V.min(0).tolist(), V.max(0).tolist(); g[o:o + V.nbytes] = V.tobytes()
    js = json.dumps(j, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4); resto = bytes(g[20 + q:]); s_ = b'glTF' + struct.pack('<II', 2, 20 + len(js) + len(resto)) + struct.pack('<I', len(js)) + b'JSON' + js + resto
    open(os.path.join(G, 'taruma.trk'), 'wb').write(b); open(os.path.join(G, 'taruma.glb'), 'wb').write(s_); open(os.path.join(G, 'taruma.box'), 'w', newline='\n').write(bx.rstrip('\n') + '\ncurva1 2025\n'); print('recuo maximo %.1f m, %d pontos da malha movidos' % (d.max(), tot))
main()
