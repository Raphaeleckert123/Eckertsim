"""Gera game/pistas/velopark: velopark.trk (TRK2), velopark_box.trk (box do infield, superficie propria) e velopark.box. s = 0 na largada, anti-horario, + = esquerda.
Planta: velopark_tracado.py (satelite e OSM). Altura: grade de 2,5 m da ANA, alisada. ESTIMADOS: inclinacao das curvas, altura das zebras, vagas do box, linhas de velocidade."""
import os, sys, json, struct, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scipy.ndimage import gaussian_filter, gaussian_filter1d as g1, map_coordinates as mc
from scipy.interpolate import splprep, splev
from scipy.spatial import cKDTree
from bake_taruma import resample, frame, racing, speed, periodic
import velopark_tracado as V
from velopark_muros import MUROS
R, D = V.R, V.D; G = os.path.join(R, 'game/pistas/velopark')
# Asfalto fora da pista (x, y): areas de escape, patio do grampo, faixa da arrancada, ligacoes
ASFALTO = [[(318, 335), (322, 365), (318, 385), (305, 398), (282, 402), (281, 372), (286, 358)], [(287, 359), (250, 371), (243, 384), (262, 378), (275, 373), (283, 372)], [(60, -472), (10, -496), (-5, -504), (-22, -506), (-20, -535), (68, -540), (72, -480), (88, -460)], [(35, -297), (28, -313.5), (5, -319), (-8, -329), (-21, -352), (-5, -336), (22, -327), (33, -318)],
           [(48, -318), (20, -340), (-3, -350), (8, -372), (-8, -405), (20, -405), (44, -388)], [(24, -410), (25, -470), (60, -452), (62, -440), (42, -438), (42.5, -400)], [(98, 384), (116, 382), (113, 330), (103, 130), (84, -120), (92, -126), (82, -134), (76, -200), (59.5, -440), (41, -438), (48, -320), (67, -17), (78, 130), (93, 340)], [(268, -240), (282, -234), (291, -215), (297, -190), (297, -172), (291, -157), (285, -156), (283, -200)], [(54, 400), (48, 372), (13, 380), (13, 419), (62, 419), (62, 409)], [(75, 350), (80, 385), (84, 381), (97, 399), (102, 402), (98, 384), (94, 345)], V.ENTRADA_E + [(298, 279), (288.4, 112)]]      # a ultima: boca do box
INCL = 1.5      # graus para dentro nas curvas (ESTIMADO: o relevo publico nao resolve a secao da pista)
def terreno():
    """Grade de 5 m do relevo publico (ANA, 1:25.000), x de -600 a 700 e y de -800 a 700, metros sobre o nivel do mar."""
    f = os.path.join(D, 'mdt5.npy')
    if os.path.exists(f): return np.load(f).astype(float)
    from concurrent.futures import ThreadPoolExecutor
    from tif_remoto import Tif
    from fetch_taruma_mdt import geo2sad, albers
    t = Tif('https://metadados.snirh.gov.br/files/c83db2c2-bc0c-4a52-ac63-5cebe91e856f/dem_me_02m.tif'); q = t.g(33550)[0]; ox, oy = t.g(33922)[3:5]; X, Y = np.meshgrid(np.arange(-600, 701, 5.), np.arange(-800, 701, 5.)); ax, ay = albers(*geo2sad(V.LA0 + Y / V.KY, V.LO0 + X / V.KX)); c, r = (ax - ox) / q - .5, (oy - ay) / q - .5; c0, c1, r0, r1 = int(c.min()) - 3, int(c.max()) + 4, int(r.min()) - 3, int(r.max()) + 4; of = t.g(273, r0, r1 - r0).astype(np.int64)
    with ThreadPoolExecutor(12) as ex: Z = np.array(list(ex.map(lambda o: np.frombuffer(t.r(int(o) + c0 * 4, (c1 - c0) * 4), '<f4'), of))).astype(float)
    M = mc(gaussian_filter(Z, 1), [r - r0, c - c0], order=1); np.save(f, M.astype('f4')); return M
def dentro(p, W):
    W = np.asarray(W, float); d = np.zeros(len(p), bool)
    for a, b in zip(W, np.roll(W, -1, 0)): c = (a[1] > p[:, 1]) != (b[1] > p[:, 1]); d ^= c & (p[:, 0] < (b[0] - a[0]) * (p[:, 1] - a[1]) / (b[1] - a[1] + 1e-12) + a[0])
    return d
def tapa(w, maximo):
    """Fecha buraco de ate `maximo` metros (passo de 1 m) em que o muro some e volta quase na mesma distancia."""
    w = w.copy(); N = len(w); i = 0
    while i < N:
        if w[(i + 1) % N] - w[i] > 4:
            j = next((j for j in range(i + 2, i + maximo + 2) if w[j % N] < w[i] + 4), None)
            if j: w[np.arange(i, j + 1) % N] = np.linspace(w[i], w[j % N], j + 1 - i); i = j; continue
        i += 1
    return w
st = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1))
def main():
    os.makedirs(G, exist_ok=True); M = gaussian_filter(terreno(), 1.2); chao = lambda x, y: mc(M, [(np.asarray(y) + 800) / 5, (np.asarray(x) + 600) / 5], order=1, mode='nearest')
    q, _, _, _ = V.eixo(); q, L = resample(q, 1.); N = len(q); ds = L / N; s = np.arange(N) * ds; t, n, k = frame(q); k = periodic(k, 14, ds); perto = lambda p: int(np.argmin(np.hypot(*(q - p).T)))
    E, Q = V.bordas(); hl, hr = (np.clip(periodic(V.raio(q, sg * n, W, 14, True), 5, ds, 4), 4., 13.) for sg, W in ((1, E), (-1, Q)))
    off = np.arange(-44., 44.01, 1.); X = q[:, None] + n[:, None] * off[None, :, None]; tr = cKDTree(q)
    zt = np.median(chao(*(q[:, None] + n[:, None] * np.arange(-6, 6.1, 2.)[None, :, None]).transpose(2, 0, 1)), 1); z = periodic(zt, 220, ds, 3); b = periodic(-np.tan(np.radians(INCL)) * np.clip(k / .012, -1, 1), 45, ds, 2)
    far = np.full((N, 2), 99.)
    for i in range(N):
        r = q - q[i]; al, la = r @ t[i], r @ n[i]; g = abs(s - s[i]); g = np.minimum(g, L - g) > 60
        for j, sg in enumerate((-1, 1)):
            c = g & (abs(al) < 6) & (la * sg > 0) & (la * sg < 90)
            if c.any(): far[i, j] = (la * sg)[c].min() / 2
    far = np.c_[[np.min([np.roll(far[:, j], o) for o in range(-9, 10, 3)], 0) for j in (0, 1)]].T
    # por dentro das curvas fechadas a faixa nao pode passar do centro do raio
    kk = periodic(k, 10, ds); cen = [np.where(sg * kk > 1 / 60, .85 / np.maximum(sg * kk, 1e-4), 99.) for sg in (-1, 1)]; cen = [np.min([np.roll(c, o) for o in range(-6, 7, 2)], 0) for c in cen]; far = np.minimum(far, np.array(cen).T)
    KB = np.zeros((N, 4)); KB[:, 2:] = .3; ZB = []; ZC = np.zeros((N, 2), bool)
    for a, c, sg, h, wd, *cor in V.ZEBRAS:
        i0, i1 = perto(a), perto(c); m = ((i1 - i0) % N) + 1; ix = (i0 + np.arange(m)) % N; u = np.arange(m) * ds; f = st(np.minimum(u, u[-1] - u) / 4); j = int(sg > 0); KB[ix, j] = np.maximum(KB[ix, j], h * f); KB[(i0 - 5 + np.arange(m + 10)) % N, 2 + j] = wd; ZC[(i0 - 5 + np.arange(m + 10)) % N, j] = bool(cor); ZB.append((round(i0 * ds, 1), round(i1 * ds, 1), sg, h, wd))
    lim = 43.6; mur = lambda sg, tp=None: np.min([V.raio(q, sg * n, w[::2] if len(w) > 9 else w, lim, False, 2.) for l_, t_, w in MUROS if l_ == sg and (tp is None or t_ == tp)] + [np.full(N, lim)], 0); wl, wr = mur(1), mur(-1); pne = {1: abs(mur(1, 'pneus') - wl) < .05, -1: abs(mur(-1, 'pneus') - wr) < .05}
    sr_ = np.arange(N) * ds; rt_ = np.clip((sr_ - 1886) / 16, 0, 1); hr = np.where(sr_ > 1886, hr * (1 - rt_) + np.interp(sr_, [1902, 2120, 2200], [7.25, 7.1, 6.97]) * rt_, hr)      # borda direita da reta principal: reta, da ponta da zebra a largada (ondulava 1,6 m; foto, 01/01/2027)
    hl, hr = np.minimum(hl, wl - .45), np.minimum(hr, wr - .45)      # onde o asfalto encosta no muro, a borda para na frente dele: o muro fica no lugar medido
    wl, wr = (np.maximum(np.minimum(a, np.maximum(far[:, j] - .4, h + 2.5)), h + np.where(KB[:, j] > .003, KB[:, 2 + j], 0) + .35) for a, j, h in ((wl, 1, hl), (wr, 0, hr)))
    wl, wr = np.maximum(wl, hl + .3), np.maximum(wr, hr + .3)
    pts = X.reshape(-1, 2); a_ = np.zeros(len(pts), bool)
    for W in ASFALTO: a_ |= dentro(pts, W)
    a_ |= V.piso(pts) & ~V.piso(pts, 'terra'); a_ = a_.reshape(N, -1); OO = off[None]; mask = ((OO <= hl[:, None] + KB[:, 3:4] + .3) & (OO >= -hr[:, None] - KB[:, 2:3] - .3)) | a_; mask = mask.astype('u1')
    road = z[:, None] + b[:, None] * off; ter = gaussian_filter(chao(X[..., 0], X[..., 1]), (6, 1), mode=('wrap', 'nearest')); ab = np.abs(OO); mu = np.where(OO > 0, wl[:, None], wr[:, None]); fx = st((ab - mu - 1) / 14); lim_ = z[:, None] + b[:, None] * np.sign(OO) * np.minimum(ab, 16); Z = lim_ * (1 - fx) + np.clip(ter, lim_ - 5, lim_ + 5) * fx; Z = np.where(ab < 16, road, Z)
    aq = racing(q, n, hl - 1.1, lim_dir=hr - 1.1); lq = q + n * aq[:, None]; lk = periodic(frame(lq)[2], 14, ds); sl = (np.roll(z, -1) - np.roll(z, 1)) / (2 * ds); v = speed(lk, ds, sl); org = np.array([*q.mean(0), Z.min()]); Z = Z - org[2]
    # reta principal: centro mais alto, cai para os dois muros (Raphael, 31/12/2026; so nela). 1,5% e estimativa. Bordas alisadas: o degrau de 0,65 m da borda em s 61 virava 1 cm de degrau no asfalto
    fr = st(np.minimum((s - 1905) / 45, 1)) + st(np.minimum((262 - s) / 45, 1)); sh, sr = periodic(hl, 40, ds, 2), periodic(hr, 40, ds, 2); c_ = (sh - sr)[:, None] / 2; H_ = (sh + sr)[:, None] / 2; e_ = np.sqrt((OO - c_) ** 2 + .8 ** 2); Z = Z + .015 * np.maximum(H_ - e_, 0) * fr[:, None]
    # pneu so onde a linha final do muro e mesmo a da pilha medida: sem isto o miolo das curvas, onde nao ha barreira nenhuma, ganhava pneus em laco (31/12/2026)
    def pilha(sg, w, h):
        e = mur(sg, 'pneus'); m = (e < lim - .5) & (abs(e - w) < .25) & (w < 40) & (w - h > 1.6); X = q + sg * n * w[:, None]; passo_ = np.hypot(*(np.roll(X, -1, 0) - X).T); m &= (passo_ < 2.2) & (np.roll(passo_, 1) < 2.2); r = m.copy(); i0 = int(np.argmin(m)); v = np.roll(m, -i0); k = 0
        while k < N:
            j = k
            while j < N and v[j]: j += 1
            if 0 < j - k < 6: r[(np.arange(k, j) + i0) % N] = False      # pedaco de menos de 6 m: sobra de quina
            k = max(j, k + 1)
        return r
    wr0, wl0 = wr, wl; esc_ = (np.hypot(*(q - (56, 402)).T) < 24) | (np.hypot(*(q - (275, 385)).T) < 45); wr = np.where(esc_, wr, np.maximum(tapa(wr, 20), hr + .4)); wl = np.maximum(tapa(wl, 9), hl + .4)      # emenda curta entre dois trechos medidos nao e abertura: o carro passava por dentro do muro (encontro do viaduto, portao da reta)
    em = []
    for sg, a0, a1 in ((-1, wr0, wr), (1, wl0, wl)):
        g = np.flatnonzero(a0 - a1 > .5)
        for u in np.split(g, np.flatnonzero(np.diff(g) > 1) + 1):
            if len(u): u = np.arange(u[0] - 1, u[-1] + 2) % N; em.append(q[u] + sg * n[u] * a1[u][:, None])
    PN = 1. * pilha(-1, wr, hr) + 2. * pilha(1, wl, hl)
    wr, wl = wr - 1.10 * ((PN.astype(int) & 1) > 0), wl - 1.10 * ((PN.astype(int) & 2) > 0)      # onde ha pneus a medida do .trk e a FRENTE deles; o muro fica PNEU_FUNDO (0,95) atras, mais meia espessura. Sem isto as pilhas nasciam atras do muro (Raphael, 01/01/2027)
    # ---- box: superficie propria
    p = np.array(V.BOX, float); se = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; tck, _ = splprep(p.T, u=se, s=len(p) * .03, k=3); c = np.array(splev(np.arange(0, se[-1], .25), tck)).T; a = np.r_[0, np.cumsum(np.hypot(*np.diff(c, axis=0).T))]; K = int(a[-1]); S = np.arange(K) * 1.; P = np.c_[np.interp(S, a, c[:, 0]), np.interp(S, a, c[:, 1])]; T = np.gradient(P, axis=0); T /= np.hypot(*T.T)[:, None]; NN = np.c_[-T[:, 1], T[:, 0]]; kb = g1(np.gradient(np.unwrap(np.arctan2(T[:, 1], T[:, 0]))), 3)
    d_, i_ = tr.query(P); la = ((P - q[i_]) * n[i_]).sum(1); ml = la - hl[i_]      # quanto o eixo do box esta fora da borda esquerda da pista
    sp = lambda x: float(np.argmin(np.hypot(*(P - x).T))); meio = K // 2; e0 = float(np.nonzero(ml > 0)[0][0]); e1 = float(np.nonzero(ml > 0)[0][-1]); f = ml > 6.; g0 = float(np.nonzero(f)[0][0]); g1_ = float(np.nonzero(f)[0][-1])
    NV, PASSO = 24, 10.; v0 = sp((167.6, 311)); vn = v0 + (NV - 1) * PASSO; w = st(np.minimum((S - (v0 - 16)) / 12, ((vn + 16) - S) / 12)); bhl = 3.6 + 3.1 * w; bhr = np.full(K, 3.6); est = np.array([V.raio(P, sg * NN, W, 20., False) for sg in (1, -1) for l_, t_, W in MUROS]).reshape(2, len(MUROS), K).min(1); aperto = st(np.minimum((S - sp((139, -118))) / 12, (sp((79, -136)) - S) / 5)); bhl, bhr = (np.minimum(a * (1 - aperto) + 2.45 * aperto, np.maximum(g1(np.min([np.roll(e, o) for o in range(-8, 9)], 0), 5) - .35, 1.8)) for a, e in ((bhl, est[0]), (bhr, est[1]))); print('box: menor distancia do eixo ao muro %.2f m' % est.min())      # faixa de 7 m e, a esquerda, o patio na frente dos galpoes (o segundo fica a 6,8 m do eixo da faixa)
    bo = np.arange(-24., 24.01, 1.); XB = P[:, None] + NN[:, None] * bo[None, :, None]; zb = g1(np.median(chao(*(P[:, None] + NN[:, None] * np.arange(-3, 3.1, 1.)[None, :, None]).transpose(2, 0, 1)), 1), 18, mode='nearest') - org[2]; Zb = np.repeat(zb[:, None], len(bo), 1)
    dd, ii = tr.query(XB.reshape(-1, 2)); lt = ((XB.reshape(-1, 2) - q[ii]) * n[ii]).sum(1); al = ((XB.reshape(-1, 2) - q[ii]) * t[ii]).sum(1); alt = mc(np.vstack([Z, Z, Z]), [N + ii + al / ds, np.clip(lt, -43.9, 43.9) + 44], order=1); fora = np.abs(lt) - np.where(lt > 0, hl[ii], hr[ii]); u = st((fora - 1.5) / 14).reshape(XB.shape[:2]); Zb = alt.reshape(XB.shape[:2]) * (1 - u) + Zb * u      # perto da pista, a mesma altura dela
    lim0, lim1 = sp((294.9, 280)), sp((86, -128.8))      # o limitador vale ate entrar na faixa da arrancada; dali em diante, livre
    arr0, arr1 = sp((80.5, -133)), sp((44.2, -394.4)); vb = np.minimum(speed(np.r_[kb, np.zeros(400)], 1., np.zeros(K + 400))[:K] * .88, 45); vb = np.where((S > lim0) & (S < lim1), np.minimum(vb, 16.7), vb)
    for i in range(K - 2, -1, -1): vb[i] = min(vb[i], np.sqrt(vb[i + 1] ** 2 + 2 * 7.))
    for i in range(1, K): vb[i] = min(vb[i], np.sqrt(vb[i - 1] ** 2 + 2 * 5.))
    ret = 1 - .6 * st((S - arr1) / 20) / 3.6; bhl, bhr = bhl * ret, bhr * ret; ent = V.raio(P, NN, V.ENTRADA_E, 9., False); an = st(np.minimum((S - lim0 + 4) / 14, (v0 - 24 - S) / 14)); bhl, bhr = bhl * (1 - an) + np.minimum(bhl, 2.8) * an, bhr * (1 - an) + np.minimum(bhr, 2.8) * an; bhl = np.where(S < lim0 + 12, np.minimum(bhl, np.clip(ent, 1.2, 9)), bhl); bhl = np.where(S < lim0 + 30, np.minimum(g1(bhl, 4, mode='nearest'), bhl + .05), bhl)      # a faixa da saida e mais estreita (6 m entre a linha e o muro)
    livre = (S > g0) & (S < g1_); bl = np.where(livre, 1.6, 99.); br = np.where(livre, 1.6, 99.); bl, br = (np.where(livre, np.clip(e - h, .3, 1.6), 99.) for e, h in ((est[0], bhl), (est[1], bhr))); na_arr = (S > arr0) & (S < arr1); bl, br = (np.where(na_arr, np.clip(e - h, .3, 12.), a) for a, e, h in ((bl, est[0], bhl), (br, est[1], bhr))); Kz = np.zeros((K, 4)); Kz[:, 2:] = .3
    with open(os.path.join(G, 'velopark_box.trk'), 'wb') as h: h.write(b'TRK2' + struct.pack('<ii3f3d', K, len(bo), 1., bo[0], 1., *org) + struct.pack('<8f', 13., 13., .9, .9, 1, 0, 0, 0)); h.write(np.c_[P - org[:2], -bhr, bhl].astype('<f4').tobytes()); h.write(Zb.astype('<f4').tobytes()); h.write(np.c_[np.zeros(K), vb, br, bl, np.full(K, 1.), np.full(K, 1.), Kz, np.zeros((K, 2))].astype('<f4').tobytes())
    ma = lambda x: float(((i_[int(x)] * ds) + float((P[int(x)] - q[i_[int(x)]]) @ t[i_[int(x)]])) % L)
    ab_ = np.zeros(N, bool)
    for x0, x1 in ((max(0, e0 - 16), g0 + 2), (g1_ - 2, min(K - 1, e1 + 16))): j0, j1 = i_[int(x0)], i_[int(x1)]; ab_[(j0 + np.arange((j1 - j0) % N + 1)) % N] = True
    wl = np.where(ab_, np.maximum(wl, hl + 12.5), wl)      # vao no muro onde o box sai e volta
    info = dict(via=1, via_esq=1, s_in=round(ma(20), 1), p_in=20, s_sai=round(ma(e0), 1), p_sai=e0, s_volta=round(ma(e1), 1), p_volta=e1, p_bico0=g0, p_bico1=g1_, lim0=lim0, lim1=lim1, vlim=16.7, vagas=NV, vaga0=v0, passo=PASSO, lat_vaga=4.9, lat_via=0, lat_muro=6.9, eco0=round(L - 330), eco1=60)
    info['placas'] = len(V.PLACAS)
    for i_, (x_, y_, px_, py_, l_, h_) in enumerate(V.PLACAS): info.update({f'pla{i_}_x': round(x_ - org[0], 3), f'pla{i_}_y': round(y_ - org[1], 3), f'pla{i_}_ang': round(float(np.arctan2(py_ - y_, px_ - x_)), 4), f'pla{i_}_comp': round(2 * float(np.hypot(px_ - x_, py_ - y_)), 2), f'pla{i_}_larg': l_, f'pla{i_}_alt': h_})
    cx = os.path.join(G, 'velopark.box'); dren = [x for x in open(cx).read().split('\n') if x.startswith(('dren', 'vem_'))] if os.path.exists(cx) else []      # drenagem: escrita por drenagem.py, nao se perde aqui
    open(cx, 'w', newline='\n').write('rug 0.8\nsorteio 1\n' + ''.join(f'{a} {b_}\n' for a, b_ in info.items()) + ''.join(x + '\n' for x in dren))
    gl, gr = (np.where(KB[:, j] > .003, KB[:, 2 + j], .35) for j in (1, 0))
    with open(os.path.join(G, 'velopark.trk'), 'wb') as h: h.write(b'TRK2' + struct.pack('<ii3f3d', N, len(off), ds, off[0], 1., *org) + struct.pack('<8f', 13., 13., .9, .9, 1, 2, 0, 0)); h.write(np.c_[q - org[:2], -hr, hl].astype('<f4').tobytes()); h.write(Z.astype('<f4').tobytes()); h.write(np.c_[aq, v, wr - hr, wl - hl, gr, gl, KB, np.zeros(N), PN].astype('<f4').tobytes()); h.write(mask.tobytes())
    json.dump(org.tolist(), open(os.path.join(G, 'velopark_org.json'), 'w')); np.savez(os.path.join(D, 'pista.npz'), PN=PN, q=q - org[:2], n=n, t=t, Z=Z, off=off, wr=wr, wl=wl, far=far, KB=KB, hl=hl, hr=hr, mask=mask, line=aq, v=v, ds=ds, org=org, P=P - org[:2], NN=NN, T=T, Zb=Zb, bo=bo, bhl=bhl, bhr=bhr, g0=g0, g1=g1_, aberto=ab_, emenda=np.array([np.vstack([e - org[:2], np.full((40 - len(e), 2), np.nan)]) for e in em]), zc=ZC, arr0=arr0, arr1=arr1)
    tl = np.hypot(*(np.roll(lq, -1, 0) - lq).T); print(f'volta {L:.0f} m, desnivel {np.ptp(z):.1f} m, rampa {sl.min()*100:.1f}..{sl.max()*100:.1f}%, largura {(hl+hr).min():.1f}..{(hl+hr).max():.1f}, raio min {1/abs(k).max():.0f}; folga ao muro dir {(wr-hr).min():.1f} esq {(wl-hl).min():.1f}; degrau {abs(np.diff(Z,axis=1)).max():.2f}\nlinha: {np.sum(tl/v):.1f} s, {v.min()*3.6:.0f}-{v.max()*3.6:.0f} km/h; box {K} m, raio min {1/abs(kb).max():.0f}', info)
if __name__ == '__main__':
    main(); import anticorte; anticorte.faz('velopark')
