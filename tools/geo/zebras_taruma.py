"""Zebras de Taruma com lugar, largura, altura e perfil proprios: saida da 2, interna e saida do Tala, saida da 9 (Raphael, 31/12/2026: perfil de altura e largura diferente das outras; saida do Tala tem asfalto depois da zebra).
Muda o .trk (fisica), o .box (perfil) e as pecas kerb_NN/conc do .glb (desenho) juntos. Rodar uma vez so, sobre a pista recem-assada: a marca fica em taruma.box.
Lugar e largura: foto aerea de 26/09/2025 (Esri/Vantor, 0,34 m por ponto, so para medir), erro tipico 1 m no comprimento e 20 cm na largura; as larguras das saidas batem com as fotos de chao de 2016. ALTURAS: ESTIMADAS."""
import json, os, struct, numpy as np
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); G = os.path.join(R, 'game/pistas/taruma')
# peca, inicio, fim, lado, altura, largura, perfil (1 rampa que sobe para fora, 0 calombo), peca de tras, inicio, fim e largura dela, asfalto (1) ou concreto (0)
ZEBRAS = [(4, 680, 780, -1, .060, 1.30, 1, 'conc0_1', 700, 800, 1., 0), (12, 1820, 1908, -1, .075, .65, 0, None, 0, 0, 0, 0), (13, 1914, 1986, 1, .065, 1.25, 1, 'conc1_0', 1915, 1996, 1.3, 1), (17, 2593, 2669, -1, .080, 1.40, 1, 'conc0_3', 2595, 2690, 1., 0)]
VELHO = {4: (680, 762), 12: (1811, 1883), 13: (1913, 1993), 17: (2574, 2642)}; VELHO_C = {'conc0_1': (690, 790, .6), 'conc1_0': (1925, 2005, .6), 'conc0_3': (2574, 2652, .7)}
st = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1))
def perfil(u, rampa): return np.clip(u / .86, 0, 1) * st((1 - u) / .14) if rampa else st(u / .35) * st((1 - u) / .35)
def main():
    b = bytearray(open(os.path.join(G, 'taruma.trk'), 'rb').read()); N, M, ds, o0, do = struct.unpack('<ii3f', b[4:24]); c = np.frombuffer(b, '<f4', N * 4, 80).reshape(N, 4).astype(float); Z = np.frombuffer(b, '<f4', N * M, 80 + 16 * N).reshape(N, M).astype(float); pl = 80 + 16 * N + 4 * N * M; l = np.frombuffer(b, '<f4', N * 12, pl).reshape(N, 12).copy(); velho = l.copy()
    s = np.arange(N) * ds; P = c[:, :2]; t = np.roll(P, -1, 0) - np.roll(P, 1, 0); t /= np.hypot(*t.T)[:, None]; n = np.c_[-t[:, 1], t[:, 0]]
    d = bytearray(open(os.path.join(G, 'taruma.glb'), 'rb').read()); q = struct.unpack('<I', d[12:16])[0]; j = json.loads(d[20:20 + q]); bin0 = 28 + q; nos = {x['name']: x for x in j['nodes'] if 'mesh' in x}
    from scipy.spatial import cKDTree
    A = cKDTree(P)
    def mexe(nome, f, estica=1.):
        x = nos[nome]; assert not any(k in x for k in ('matrix', 'translation', 'rotation', 'scale')), nome
        for p in j['meshes'][x['mesh']]['primitives']:
            def dado(at, c_): a = j['accessors'][p['attributes'][at]]; v = j['bufferViews'][a['bufferView']]; assert v.get('byteStride', 4 * c_) == 4 * c_; return a, bin0 + v.get('byteOffset', 0) + a.get('byteOffset', 0)
            a, o = dado('POSITION', 3); X = np.frombuffer(d, '<f4', a['count'] * 3, o).reshape(-1, 3).astype(float); E = X[:, [0, 2]] * [1, -1]; i = A.query(E)[1]; r = E - P[i]; al = (r * t[i]).sum(1); la = (r * n[i]).sum(1); s_, la_, z_ = f(X, i * ds + al, la)
            i2 = np.round(s_ / ds).astype(int); Q = P[i2] + t[i2] * (s_ - i2 * ds)[:, None] + n[i2] * la_[:, None]; W = np.c_[Q[:, 0], z_, -Q[:, 1]].astype('<f4'); d[o:o + a['count'] * 12] = W.tobytes(); a['min'], a['max'] = W.min(0).tolist(), W.max(0).tolist()
            if estica != 1: a, o = dado('TEXCOORD_0', 2); U = np.frombuffer(d, '<f4', a['count'] * 2, o).reshape(-1, 2).copy(); U[:, 0] *= estica; d[o:o + a['count'] * 8] = U.tobytes()
    def chao(s_, la): i = np.round(s_ / ds).astype(int); q_ = (la - o0) / do; k_ = np.clip(q_.astype(int), 0, M - 2); return Z[i, k_] * (1 - q_ + k_) + Z[i, k_ + 1] * (q_ - k_)
    pulso = lambda a, e: st((s - a + 2) / 4) * st((e + 2 - s) / 4)
    texto = open(os.path.join(G, 'taruma.box'), encoding='utf-8').read()
    if 'zebras2025' in texto: raise SystemExit('ja ajustado')
    bx = [x for x in texto.split('\n') if x]; nr = 0; pm = pl + 48 * N; mask = np.frombuffer(b, 'u1', N * M, pm).reshape(N, M).copy(); off = o0 + do * np.arange(M)
    for num, a, e, sg, h, w, ra, conc, ca, ce, cw, asf in ZEBRAS:
        k = int(sg > 0); hw = c[:, 3]; a0, e0 = VELHO[num]; w0 = velho[(s > a0 + 5) & (s < e0 - 5), 8 + k].max(); la_ = off[None] * sg
        faixa = (s > min(a, a0, ca or a) - 6) & (s < max(e, e0, ce) + 6); mask[faixa[:, None] & (mask == 1) & (la_ > hw[:, None] + .3)] = 0
        f = pulso(a, e); l[faixa, 6 + k] = (h * f)[faixa]; l[faixa, 8 + k] = np.where(f > 0, w, .0)[faixa]; fc = pulso(ca, ce) * cw if conc else 0 * s; larg = np.where(f * h > .003, w, .35) + fc; l[faixa, 4 + k] = larg[faixa]
        mask[faixa[:, None] & (mask == 0) & (la_ > 0) & (la_ <= (hw + np.where(f > 0, w, 0) + fc)[:, None] + .3)] = 1; H = lambda x, v: np.interp(x, s, v)
        def zebra(X, s_, la): u = np.clip((sg * la - H(s_, hw)) / w0, -.05, 1.05); s2 = a - 2 + (s_ - a0 + 2) * (e - a + 4) / (e0 - a0 + 4); L = H(s2, hw) + u * w; return s2, sg * L, chao(s2, sg * L) + h * H(s2, f) * perfil(np.clip(u, 0, 1), ra) + .012
        def atras(X, s_, la): c0, d0, cw0 = VELHO_C[conc]; s2 = ca - 2 + (s_ - c0 + 2) * (ce - ca + 4) / (d0 - c0 + 4); dentro = H(s_, hw) + np.where(H(s_, velho[:, 6 + k]) > .003, H(s_, velho[:, 8 + k]), 0); u = np.clip((sg * la - dentro + .05) / np.maximum(H(s_, pulso(c0, d0)) * cw0 + .05, .06), 0, 1); L = H(s2, hw) + np.where(H(s2, f) > .02, w, 0) - .05 + u * (H(s2, fc) + .05); return s2, sg * L, chao(s2, sg * L) + .035
        mexe(f'kerb_{num:02d}', zebra, (e - a) / (e0 - a0))
        if conc: mexe(conc, atras, (ce - ca) / (VELHO_C[conc][1] - VELHO_C[conc][0]))
        if asf:
            for p in j['meshes'][nos[conc]['mesh']]['primitives']: p['material'] = next(i for i, m in enumerate(j['materials']) if m['name'] == 'asphalt2')
        if ra: bx += [f'rampa{nr}_a {a - 6}', f'rampa{nr}_b {e + 6}', f'rampa{nr}_lado {sg}']; nr += 1
        print(f'peca {num}: {a0} a {e0} -> {a} a {e} m; largura {w0:.2f} -> {w:.2f} m; altura -> {1000 * h:.0f} mm')
    b[pm:pm + N * M] = mask.tobytes()
    b[pl:pl + 48 * N] = l.astype('<f4').tobytes(); open(os.path.join(G, 'taruma.trk'), 'wb').write(b); open(os.path.join(G, 'taruma.box'), 'w', newline='\n', encoding='utf-8').write('\n'.join(bx + [f'rampas {nr}', 'zebras2025 1']) + '\n')
    J = json.dumps(j, separators=(',', ':'), ensure_ascii=False).encode(); J += b' ' * (-len(J) % 4); corpo = bytes(d[20 + q:]); open(os.path.join(G, 'taruma.glb'), 'wb').write(b'glTF' + struct.pack('<II', 2, 20 + len(J) + len(corpo)) + struct.pack('<I', len(J)) + b'JSON' + J + corpo)
if __name__ == '__main__': main()
