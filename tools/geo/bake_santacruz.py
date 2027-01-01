"""Gera game/pistas/santacruz: santacruz.trk (TRK2), santacruz_box.trk (box, superficie propria) e santacruz.box. s = 0 na largada, anti-horario, + = esquerda.
Planta: santacruz_tracado.py (satelite e OSM). Altura: ANA e Copernicus, alisada. ESTIMADOS: inclinacao das curvas, altura das zebras, vagas do box, linhas de velocidade."""
import os, sys, json, struct, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scipy.ndimage import gaussian_filter, gaussian_filter1d as g1, map_coordinates as mc
from scipy.interpolate import splprep, splev
from scipy.spatial import cKDTree
from bake_taruma import resample, frame, racing, speed, periodic
import santacruz_tracado as V
from santacruz_muros import MUROS
R, D = V.R, V.D; G = os.path.join(R, 'game/pistas/santacruz')
INCL = .045      # inclinacao para dentro nas curvas de raio ate 62 m, proporcional nas mais abertas (o projeto publicado fala em 1,5 a 8 por cento; a de cada curva e ESTIMADA)
def terreno():
    """Grade de 5 m, x de -1000 a 800 e y de -850 a 1200, metros sobre o nivel do mar: ANA 1:25.000, corrigida perto da pista pela media com o Copernicus GLO-30. A troca de santacruz_relevo.py (so Copernicus perto da pista) foi desfeita a pedido do Raphael em 31/12/2026: nao rodar."""
    return np.load(os.path.join(D, 'mdt5.npy')).astype(float)
def dentro(p, W):
    W = np.asarray(W, float); d = np.zeros(len(p), bool)
    for a, b in zip(W, np.roll(W, -1, 0)): c = (a[1] > p[:, 1]) != (b[1] > p[:, 1]); d ^= c & (p[:, 0] < (b[0] - a[0]) * (p[:, 1] - a[1]) / (b[1] - a[1] + 1e-12) + a[0])
    return d
# Sobe e desce da pista: a grade de satelite (30 m) punha ondas de 1 a 2 m no asfalto. Sentido de cada trecho pelo passeio do Nobres do Grid (artigo 1927, texto e fotos do chao):
# reta caindo de leve; da curva 1 ao S "suave descida", que aumenta na saida do S ate a ferradura; dali uma subida so; descida no miolo; e uma subida so, pelos esses e por cima do tunel, ate a curva da reta.
# (s0, s1, rampa minima %, rampa maxima %). A altura vem da grade; os limites de rampa sao ESTIMADOS
TRECHOS = [(0, 40, -3, .5), (40, 560, -1.6, 0), (560, 720, -2.9, -.6), (720, 820, -3.6, -2), (820, 1060, -4.8, -3.2), (1060, 1130, -4.8, -1), (1130, 1260, -3, 1), (1260, 1840, 0, 4.5), (1840, 1910, -3.5, 3), (1910, 2360, -4.5, 0), (2360, 2430, -2, 2), (2430, 3090, 0, 4.2), (3090, 3180, -1, 3), (3180, 3600, -1.5, 0)]
def perfil(zt, ds, firme=400.):
    from scipy.optimize import lsq_linear
    N = len(zt); K = N // 10; h = N * ds / K; u = (np.arange(K) * h / ds).astype(int); zk = periodic(zt, 30, ds)[u]; x = (np.arange(K) + .5) * h; lim = np.array([next((a, b) for s0, s1, a, b in TRECHOS if s0 <= v < s1) for v in x]) / 100
    C = np.tril(np.ones((K, K)), -1) * h; A = np.vstack([np.c_[np.ones(K), C], np.c_[np.zeros(K), np.roll(np.eye(K), 1, 1) - np.eye(K)] * firme, np.r_[0, np.full(K, 100 * h)][None]]); r = lsq_linear(A, np.r_[zk, np.zeros(K + 1)], (np.r_[-1e4, lim[:, 0]], np.r_[1e4, lim[:, 1]])); z = r.x[0] + C @ r.x[1:]
    z = periodic(np.interp(np.arange(N) * ds, np.r_[np.arange(K) * h, K * h], np.r_[z, z[0]]), 40, ds, 3); print(f'perfil: a {np.std(z - zt):.2f} m da grade em media, {abs(z - zt).max():.1f} no pior ponto'); return z
def assenta(M, q, dz, perto=60., longe=170.):
    """Leva o terreno junto com a pista: a correcao da pista mais proxima, inteira ate 60 m e sumindo em 170 m."""
    X, Y = np.meshgrid(np.arange(-1000, 801, 5.), np.arange(-850, 1201, 5.)); p = np.c_[X.ravel(), Y.ravel()]; d, i = cKDTree(q[::5]).query(p, k=24); w = np.exp(-(d - d[:, :1]) / 12); c = (w * dz[::5][i]).sum(1) / w.sum(1); return M + (c * (1 - st((d[:, 0] - perto) / (longe - perto)))).reshape(M.shape)
st = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1))
def main():
    os.makedirs(G, exist_ok=True); M = gaussian_filter(terreno(), 1.2); chao = lambda x, y: mc(M, [(np.asarray(y) + 850) / 5, (np.asarray(x) + 1000) / 5], order=1, mode='nearest')
    q, _, _, _ = V.eixo(); q, L = resample(q, 1.); N = len(q); ds = L / N; s = np.arange(N) * ds; t, n, k = frame(q); k = periodic(k, 14, ds); perto = lambda p: int(np.argmin(np.hypot(*(q - p).T)))
    E, Q = V.bordas(); hl, hr = (np.clip(periodic(V.raio(q, sg * n, W, 14, True), 5, ds, 4), 4., 13.) for sg, W in ((1, E), (-1, Q)))
    # borda como curva propria: onde a pista e reta ou arco aberto, a linha pintada nao pode serpentear (alisa no plano, com alcance de 13 m; nas curvas fechadas fica a medida)
    for sg, h in ((1, hl), (-1, hr)):
        W = q + sg * n * h[:, None]; A = np.c_[g1(W[:, 0], 13, mode='wrap'), g1(W[:, 1], 13, mode='wrap')]; ab_k = g1(np.abs(k), 12, mode='wrap'); p_ = np.clip((1 / 70 - ab_k) / (1 / 70 - 1 / 220), 0, 1); d_ = np.clip(((A - W) * n).sum(1) * sg, -.7, .7); h += g1(d_ * p_, 4, mode='wrap')
    off = np.arange(-44., 44.01, 1.); X = q[:, None] + n[:, None] * off[None, :, None]; tr = cKDTree(q)
    zt = np.median(chao(*(q[:, None] + n[:, None] * np.arange(-6, 6.1, 2.)[None, :, None]).transpose(2, 0, 1)), 1); z = perfil(zt, ds); M = assenta(M, q, z - zt); np.save(os.path.join(D, 'mdt5_pista.npy'), M.astype('f4')); b = periodic(-INCL * np.clip(k / .016, -1, 1), 40, ds, 2)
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
    for a, c, sg, h, wd, *cor in (V.ZEBRAS_M or V.ZEBRAS):
        i0, i1 = perto(a), perto(c); m = ((i1 - i0) % N) + 1; ix = (i0 + np.arange(m)) % N; u = np.arange(m) * ds; f = st(np.minimum(u, u[-1] - u) / 4); j = int(sg > 0); KB[ix, j] = np.maximum(KB[ix, j], h * f); KB[(i0 - 5 + np.arange(m + 10)) % N, 2 + j] = wd; ZC[(i0 - 5 + np.arange(m + 10)) % N, j] = bool(cor); ZB.append((round(i0 * ds, 1), round(i1 * ds, 1), sg, h, wd))
    lim = 43.6; mur = lambda sg, tp=None: np.min([V.raio(q, sg * n, w[::2] if len(w) > 9 else w, lim, False, 2.) for l_, t_, w in MUROS if l_ == sg and (tp is None or t_ == tp)] + [np.full(N, lim)], 0); wl, wr = mur(1), mur(-1); pne = {1: abs(mur(1, 'pneus') - wl) < .05, -1: abs(mur(-1, 'pneus') - wr) < .05}
    hl, hr = np.minimum(hl, wl - .45), np.minimum(hr, wr - .45)      # onde o asfalto encosta no muro, a borda para na frente dele: o muro fica no lugar medido
    wl, wr = (np.maximum(np.minimum(a, np.maximum(far[:, j] - .4, h + 2.5)), h + np.where(KB[:, j] > .003, KB[:, 2 + j], 0) + .35) for a, j, h in ((wl, 1, hl), (wr, 0, hr)))
    wl, wr = np.maximum(wl, hl + .3), np.maximum(wr, hr + .3)
    pts = X.reshape(-1, 2); a_ = np.zeros(len(pts), bool)
    a_ |= V.piso(pts); a_ = a_.reshape(N, -1); OO = off[None]; mask = ((OO <= hl[:, None] + KB[:, 3:4] + .3) & (OO >= -hr[:, None] - KB[:, 2:3] - .3)) | a_; _s = np.arange(N) * ds; mask |= ((_s > 60) & (_s < 176))[:, None] & (OO > 0) & (OO <= np.interp(_s, *V.SAIDA_FORA.T)[:, None] + .3); mask = mask.astype('u1')
    road = z[:, None] + b[:, None] * off; ter = gaussian_filter(chao(X[..., 0], X[..., 1]), (6, 1), mode=('wrap', 'nearest')); ab = np.abs(OO); mu = np.where(OO > 0, wl[:, None], wr[:, None]); fx = st((ab - mu - 1) / 14); lim_ = z[:, None] + b[:, None] * np.sign(OO) * np.minimum(ab, 16); Z = lim_ * (1 - fx) + np.clip(ter, lim_ - 5, lim_ + 5) * fx; Z = np.where(ab < 16, road, Z)
    aq = racing(q, n, hl - 1.1, lim_dir=hr - 1.1); lq = q + n * aq[:, None]; lk = periodic(frame(lq)[2], 14, ds); sl = (np.roll(z, -1) - np.roll(z, 1)) / (2 * ds); v = speed(lk, ds, sl); org = np.array([*q.mean(0), Z.min()]); Z = Z - org[2]
    # pneu so onde a linha final do muro e mesmo a da pilha medida: sem isto o miolo das curvas, onde nao ha barreira nenhuma, ganhava pneus em laco (31/12/2026)
    def pilha(sg, w, h):
        e = mur(sg, 'pneus'); m = (e < lim - .5) & (abs(e - w) < .25) & (w < 40) & (w - h > 2.2); X = q + sg * n * w[:, None]; passo_ = np.hypot(*(np.roll(X, -1, 0) - X).T); m &= (passo_ < 2.2) & (np.roll(passo_, 1) < 2.2); r = m.copy(); i0 = int(np.argmin(m)); v = np.roll(m, -i0); k = 0
        while k < N:
            j = k
            while j < N and v[j]: j += 1
            if 0 < j - k < 6: r[(np.arange(k, j) + i0) % N] = False      # pedaco de menos de 6 m: sobra de quina
            k = max(j, k + 1)
        return r
    PN = 1. * pilha(-1, wr, hr) + 2. * pilha(1, wl, hl)
    # fim de cerca no miolo: o limite nao salta do nada para dentro (degrau de 6 m em s 1970 arremessava o carro); fecha em diagonal, so longe da pista
    for w_, h_ in ((wl, hl), (wr, hr)): d_ = np.min([np.roll(w_, o) + .3 * abs(o) * ds for o in range(-45, 46)], 0); w_[:] = np.where(w_ - h_ > 14, np.maximum(d_, np.minimum(w_, h_ + 14)), w_)
    # ---- box: superficie propria
    p = np.array(V.BOX, float); se = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; tck, _ = splprep(p.T, u=se, s=len(p) * .03, k=3); c = np.array(splev(np.arange(0, se[-1], .25), tck)).T; a = np.r_[0, np.cumsum(np.hypot(*np.diff(c, axis=0).T))]; K = int(a[-1]); S = np.arange(K) * 1.; P = np.c_[np.interp(S, a, c[:, 0]), np.interp(S, a, c[:, 1])]; T = np.gradient(P, axis=0); T /= np.hypot(*T.T)[:, None]; NN = np.c_[-T[:, 1], T[:, 0]]; kb = g1(np.gradient(np.unwrap(np.arctan2(T[:, 1], T[:, 0]))), 3)
    d_, i_ = tr.query(P); la = ((P - q[i_]) * n[i_]).sum(1); ml = la - hl[i_]      # quanto o eixo do box esta fora da borda esquerda da pista
    sp = lambda x: float(np.argmin(np.hypot(*(P - x).T))); meio = K // 2; e0 = float(np.nonzero(ml > 0)[0][0]); e1 = float(np.nonzero(ml > 0)[0][-1]); f = ml > 6.; g0 = float(np.nonzero(f)[0][0]); g1_ = float(np.nonzero(f)[0][-1])
    NV, PASSO = 21, 8.; f0, f1 = (np.array(x, float) for x in V.BOXES); u_ = (f1 - f0) / np.hypot(*(f1 - f0)); v0 = sp(f0 + u_ * 7); bhl = np.full(K, 3.9); bhr = np.full(K, 3.9); est = np.array([V.raio(P, sg * NN, W, 20., False) for sg in (1, -1) for l_, t_, W in MUROS]).reshape(2, len(MUROS), K).min(1); bhl, bhr = (np.minimum(a, np.maximum(g1(np.min([np.roll(e, o) for o in range(-8, 9)], 0), 5) - .35, 1.8)) for a, e in ((bhl, est[0]), (bhr, est[1]))); print('box: menor distancia do eixo ao muro %.2f m' % est.min())      # faixa entre os boxes e o muro
    bo = np.arange(-24., 24.01, 1.); XB = P[:, None] + NN[:, None] * bo[None, :, None]; zb = g1(np.median(chao(*(P[:, None] + NN[:, None] * np.arange(-3, 3.1, 1.)[None, :, None]).transpose(2, 0, 1)), 1), 18, mode='nearest') - org[2]; Zb = np.repeat(zb[:, None], len(bo), 1)
    dd, ii = tr.query(XB.reshape(-1, 2)); lt = ((XB.reshape(-1, 2) - q[ii]) * n[ii]).sum(1); al = ((XB.reshape(-1, 2) - q[ii]) * t[ii]).sum(1); alt = mc(np.vstack([Z, Z, Z]), [N + ii + al / ds, np.clip(lt, -43.9, 43.9) + 44], order=1); fora = np.abs(lt) - np.where(lt > 0, hl[ii], hr[ii]); u = st((fora - 1.5) / 14).reshape(XB.shape[:2]); Zb = alt.reshape(XB.shape[:2]) * (1 - u) + Zb * u      # perto da pista, a mesma altura dela
    lim0, lim1 = sp((-62, -234.8)), sp((62.6, 62.5))      # linhas de velocidade: posicao ESTIMADA (fim da curva de entrada e fim do muro do box)
    vb = np.minimum(speed(np.r_[kb, np.zeros(400)], 1., np.zeros(K + 400))[:K] * .88, 45); vb = np.where((S > lim0) & (S < lim1), np.minimum(vb, 16.7), vb)
    for i in range(K - 2, -1, -1): vb[i] = min(vb[i], np.sqrt(vb[i + 1] ** 2 + 2 * 7.))
    for i in range(1, K): vb[i] = min(vb[i], np.sqrt(vb[i - 1] ** 2 + 2 * 5.))
    livre = (S > g0) & (S < g1_); bl = np.where(livre, 1.6, 99.); br = np.where(livre, 1.6, 99.); bl, br = (np.where(livre, np.clip(e - h, .3, 1.6), 99.) for e, h in ((est[0], bhl), (est[1], bhr))); Kz = np.zeros((K, 4)); Kz[:, 2:] = .3
    with open(os.path.join(G, 'santacruz_box.trk'), 'wb') as h: h.write(b'TRK2' + struct.pack('<ii3f3d', K, len(bo), 1., bo[0], 1., *org) + struct.pack('<8f', 13., 13., .9, .9, 1, 0, 0, 0)); h.write(np.c_[P - org[:2], -bhr, bhl].astype('<f4').tobytes()); h.write(Zb.astype('<f4').tobytes()); h.write(np.c_[np.zeros(K), vb, br, bl, np.full(K, 1.), np.full(K, 1.), Kz, np.zeros((K, 2))].astype('<f4').tobytes())
    ma = lambda x: float(((i_[int(x)] * ds) + float((P[int(x)] - q[i_[int(x)]]) @ t[i_[int(x)]])) % L)
    ab_ = np.zeros(N, bool)
    for x0, x1 in ((max(0, e0 - 16), g0 + 2), (g1_ - 2, min(K - 1, e1 + 16))): j0, j1 = i_[int(x0)], i_[int(x1)]; ab_[(j0 + np.arange((j1 - j0) % N + 1)) % N] = True
    fb = np.where(ab_)[0]; lb = np.full(N, 0.); jb = cKDTree(P).query(q[fb])[1]; lb[fb] = ((P[jb] - q[fb]) * n[fb]).sum(1) + est[0][jb]      # muro que fica do outro lado da faixa do box, medido a partir dela
    wl = np.where(ab_, np.maximum(wl, np.minimum(hl + 12.5, lb - .1)), wl)      # vao no muro onde o box sai e volta
    info = dict(via=1, via_esq=1, s_in=round(ma(20), 1), p_in=20, s_sai=round(ma(e0), 1), p_sai=e0, s_volta=round(ma(e1), 1), p_volta=e1, p_bico0=g0, p_bico1=g1_, lim0=lim0, lim1=lim1, vlim=16.7, vagas=NV, vaga0=v0, passo=PASSO, lat_vaga=2.4, lat_via=-1.5, lat_muro=4.2, eco0=round(L - 300), eco1=60)
    sz = [z for z in V.ZEB if z['larga']]; info['salsichas'] = len(sz)      # S em descida: lombada branca continua atras dos blocos; lugar e largura da foto, altura ESTIMADA
    for i_, w_ in enumerate(sz): info.update({f'sal{i_}_ini': round(perto(w_['ini']) * ds + 1.5, 1), f'sal{i_}_fim': round(perto(w_['fim']) * ds - 1.5, 1), f'sal{i_}_lado': w_['lado'], f'sal{i_}_pos': 1.6, f'sal{i_}_larg': .7, f'sal{i_}_alt': .08})
    open(os.path.join(G, 'santacruz.box'), 'w', newline='\n').write('rug 0.7\nsorteio 1\n' + ''.join(f'{a} {b_}\n' for a, b_ in info.items()))
    gl, gr = (np.where(KB[:, j] > .003, KB[:, 2 + j], .35) for j in (1, 0))
    with open(os.path.join(G, 'santacruz.trk'), 'wb') as h: h.write(b'TRK2' + struct.pack('<ii3f3d', N, len(off), ds, off[0], 1., *org) + struct.pack('<8f', 13., 13., .9, .9, 1, 2, 0, 0)); h.write(np.c_[q - org[:2], -hr, hl].astype('<f4').tobytes()); h.write(Z.astype('<f4').tobytes()); h.write(np.c_[aq, v, wr - hr, wl - hl, gr, gl, KB, np.zeros(N), PN].astype('<f4').tobytes()); h.write(mask.tobytes())
    json.dump(org.tolist(), open(os.path.join(G, 'santacruz_org.json'), 'w')); np.savez(os.path.join(D, 'pista.npz'), q=q - org[:2], n=n, t=t, Z=Z, off=off, wr=wr, wl=wl, far=far, KB=KB, hl=hl, hr=hr, mask=mask, line=aq, v=v, ds=ds, org=org, P=P - org[:2], NN=NN, T=T, Zb=Zb, bo=bo, bhl=bhl, bhr=bhr, g0=g0, g1=g1_, aberto=ab_, zc=ZC)
    tl = np.hypot(*(np.roll(lq, -1, 0) - lq).T); print(f'volta {L:.0f} m, desnivel {np.ptp(z):.1f} m, rampa {sl.min()*100:.1f}..{sl.max()*100:.1f}%, largura {(hl+hr).min():.1f}..{(hl+hr).max():.1f}, raio min {1/abs(k).max():.0f}; folga ao muro dir {(wr-hr).min():.1f} esq {(wl-hl).min():.1f}; degrau {abs(np.diff(Z,axis=1)).max():.2f}\nlinha: {np.sum(tl/v):.1f} s, {v.min()*3.6:.0f}-{v.max()*3.6:.0f} km/h; box {K} m, raio min {1/abs(kb).max():.0f}', info)
if __name__ == '__main__':
    main(); import anticorte; anticorte.faz('santacruz')
