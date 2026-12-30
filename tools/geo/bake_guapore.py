"""Gera game/pistas/guapore/guapore.trk (TRK2) e guapore.box. Eixo, bordas, zebras, brita e muros medidos na foto (guapore_eixo.py; a foto nao entra no jogo). Relevo: ANA (guapore_relevo.py), alisado.
Altura, inclinacao e largura: referencia indicada pelo usuario. ESTIMADOS: altura de zebra e barranco, escape nova do Tunel, pista dos boxes. s = 0 na largada, sentido anti-horario; + = esquerda."""
import os, sys, json, struct, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scipy.ndimage import gaussian_filter, gaussian_filter1d as g1, map_coordinates as mc
from scipy.interpolate import splprep, splev
from bake_taruma import resample, frame, racing, speed, periodic
from fetch_taruma_mdt import geo2sad, albers
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); D = os.path.join(R, 'data/guapore'); G = os.path.join(R, 'game/pistas/guapore'); LA0, LO0 = -28.8465, -51.8525; KX, KY = np.cos(np.radians(LA0)) * 111320, 110850.
# Bordas do asfalto lidas na faixa retificada: (s, esquerda, direita) em relacao ao eixo automatico
BORDA = [(0, 3., -9.), (50, 3.2, -8.), (100, 3.2, -9.9), (150, 2.1, -12.5), (185, 2.1, -13.5), (215, 6., -9.5), (250, 6.5, -8), (300, 5.9, -6.1), (400, 4., -5.6), (500, 4., -5.6), (550, 6.1, -5.9), (640, 8., -7.4), (700, 6.7, -9.3), (780, 6., -8.), (850, 5.5, -6.6), (900, 5.3, -6.6), (1000, 7.9, -7.4), (1050, 7., -6.), (1100, 5.3, -6.7), (1200, 5.5, -6.4), (1300, 5.8, -6.4), (1400, 5.3, -6.6), (1480, 7.9, -8.), (1550, 9.2, -8.), (1610, 7., -7.),
         (1650, 5.3, -6.7), (1800, 5.3, -6.7), (1900, 8., -6.4), (2000, 9., -7.), (2050, 10.5, -4.2), (2200, 10.5, -4.2), (2300, 10., -4.8), (2350, 4., -10.5), (2400, 5., -9.), (2450, 9.5, -5.5), (2510, 11., -4.6), (2550, 10., -5.4), (2610, 8.7, -5.3), (2700, 5.3, -9.2), (2750, 3., -10.8), (2800, 5.2, -9.3), (2850, 3., -9.2), (2900, 4., -8.), (2950, 4., -8.)]
KERBS = [(628, 784, 1, .07, .45), (828, 866, -1, .07, .45), (908, 918, 1, .07, .45), (965, 1050, -1, .07, .45), (1083, 1151, 1, .035, [(1083, 2.), (1118, 1.8), (1148, .8)]), (1455, 1607, 1, .07, .45), (1590, 1640, -1, .07, .45), (1950, 2020, -1, .07, .45), (2107, 2125, 1, .07, .45), (2368, 2415, 1, .07, .45), (2479, 2525, -1, .07, .45), (2656, 2794, 1, .07, .45), (2826, 2915, -1, .035, [(2826, .8), (2845, 1.9), (2885, 1.9), (2898, 1.), (2915, .5)])]      # so a saida da 2 e a ultima curva sao largas; o resto e estreito e meio alto (usuario)
BRITA = [[(612, -9.5), (640, -11), (700, -11.5), (760, -11), (768, -16), (712, -22), (690, -30), (662, -31), (645, -27)], [(985, 9.5), (1070, 9.2), (1160, 8.8), (1165, 10.5), (1100, 17), (1050, 25), (1005, 25), (985, 16)], [(1430, -9.3), (1500, -10), (1590, -9.8), (1592, -14), (1560, -20), (1480, -21), (1440, -16)], [(1970, 14.6), (1985, 13), (2040, 13.6), (2062, 11.5), (2085, 10), (2125, 9.6), (2148, 14), (2140, 23), (2122, 31.5), (2100, 35), (2060, 33.5), (2020, 31), (2000, 27.5), (1985, 21.5)]]
MURO_R = [(0, 17), (90, 21), (180, 24), (210, 18), (340, 12), (420, 11), (605, 11), (640, 27), (655, 33), (692, 32.5), (712, 24.5), (770, 18), (850, 12.5), (875, 15), (885, 43), (1005, 43), (1015, 31), (1115, 25), (1150, 12.5), (1200, 10.5), (1345, 9), (1395, 9), (1425, 14), (1445, 20), (1480, 24), (1560, 23), (1600, 15), (1640, 10.5), (1760, 10.5), (1880, 11.5), (2000, 13.), (2100, 15.), (2200, 18.), (2270, 22), (2310, 43), (2480, 43), (2540, 16), (2620, 12.5), (2700, 12), (2800, 13), (2838, 15), (2850, 22), (2950, 19)]
MURO_L = [(0, 29.8), (228, 29.8), (234, 20.2), (268, 20.2), (274, 21.4), (290, 21.6), (332, 20.8), (355, 18.6), (372, 16.6), (384, 43), (430, 43), (960, 43), (985, 30), (1055, 29), (1110, 20), (1165, 13), (1230, 10.5), (1370, 9.5), (1395, 43), (1700, 43), (1712, 32), (1760, 13.5), (1845, 10), (1900, 12.5), (1944, 14.4), (1970, 16.4), (1985, 23), (2000, 28.8), (2020, 32.2), (2060, 34.7), (2100, 36.2), (2150, 37.5), (2164, 43), (2895, 43), (2920, 24), (2935, 23), (2948, 26), (2965, 27.6), (2985, 27.6), (2996, 29.8)]
PIT = [(3012, 11.7)]; ENTRA = [(2850, 4.6), (2870, 5.1), (2885, 6.), (2905, 8.4), (2920, 11.4), (2935, 15.2), (2945, 18.), (2955, 20.9), (2965, 21.4), (2975, 19.8), (2985, 17.4), (2995, 14.9), (3005, 13.), (3018, 11.9), (3028, 11.7)]; GRADE = [(2957, 17.4), (2967, 17.6), (2985, 13.8), (3003, 9.6), (3016, 9.3)]      # entrada do box com a chicane e o guard-rail pintado do lado de dentro (foto)
PIT0 = [(0, 11.7), (232, 11.7)]; MURO_BOX = 9.3
SAIDA = [(222, 13.4), (240, 14.2), (264, 15.8), (290, 16.7), (320, 15.9), (350, 13.4), (374, 10.6), (400, 7.3), (430, 4.3), (455, 3.8)]; ALARGA = [(2790, 6.), (2797, 7.3), (2812, 9.3), (2830, 8.7), (2850, 8.1), (2870, 8.3), (2890, 9.7), (2905, 11.6)]; RENTE = [(0, 9.02), (206, 9.02), (236, 5.5), (400, 5.4), (2905, 5.6), (2912, 5.6), (3012, 9.02), (3040, 9.02)]; LARG_SAIDA = 6.4      # pista de saida do box, separada da pista por um canteiro (foto)
BARR_R = [(612, 0), (640, .5), (850, .5), (875, 0), (1640, 0), (1665, .45), (1850, .5), (2000, .55), (2100, .5), (2250, .45), (2285, 0), (2610, 0), (2640, .45), (2830, .45), (2850, 0)]      # barranco de terra rasteiro (usuario), na linha do muro
# Altura (m, relativa), inclinacao (graus, + sobe para a esquerda) e largura: numeros medidos na referencia que o usuario indicou como a mais proxima (guapore_ref.py), arredondados.
COTA = [(0, 12.3), (80, 12.6), (160, 12.8), (240, 12.1), (320, 11.2), (400, 10.4), (480, 9.8), (560, 9.7), (640, 10.), (720, 11.), (800, 11.4), (880, 10.7), (960, 10.8), (1040, 12.2), (1120, 12.9), (1200, 13.2), (1280, 13.1), (1360, 12.4), (1440, 11.9), (1520, 12.1), (1600, 12.4), (1700, 12.6), (1850, 12.7), (1990, 12.8), (2070, 13.4), (2150, 13.2), (2230, 12.8), (2310, 12.), (2390, 12.), (2470, 11.7), (2550, 11.6), (2630, 12.2), (2700, 12.9), (2790, 12.), (2870, 11.7), (2950, 12.)]
INCL = [(590, 850, -4., 60), (920, 1080, 3.5, 45), (1405, 1630, -4., 55), (1905, 2045, 2.5, 45), (2310, 2435, -2.7, 40), (2475, 2600, 1., 40), (2615, 2840, -3.7, 60)]      # metade do lido: o usuario achou excessiva. Antes:      # 30/12/2026: refeito pela velocidade de um onboard (guapore_onboard.py), erro tipico 3 graus; Nobres do Grid da mais de 10 na 1 e no Tunel, a malha de referencia dava 4,5 e 5,8
LARG = [(0, 11), (580, 11), (640, 14.8), (780, 15.4), (860, 12), (920, 12.4), (985, 16), (1020, 16.4), (1060, 14), (1130, 12.6), (1200, 11.8), (1300, 12.4), (1390, 13.4), (1460, 16), (1510, 14), (1570, 15.6), (1650, 14), (1800, 11.8), (1880, 13), (1950, 12.8), (2030, 14), (2100, 13.4), (2270, 12.8), (2350, 15), (2500, 15), (2600, 14), (2720, 14.6), (2800, 14.6), (2860, 13.4), (2920, 11.6), (2960, 11)]      # lida na foto esticada ao longo da pista
FUNDO_BRITA = .35      # brita funda (usuario)

def terreno():
    """Grade de 5 m do relevo publico, 1.900 m de lado, em metros sobre o nivel do mar."""
    f = os.path.join(D, 'mdt5.npy')
    if os.path.exists(f): return np.load(f)
    from concurrent.futures import ThreadPoolExecutor
    from tif_remoto import Tif
    t = Tif('https://metadados.snirh.gov.br/files/c83db2c2-bc0c-4a52-ac63-5cebe91e856f/dem_me_02m.tif'); q = t.g(33550)[0]; ox, oy = t.g(33922)[3:5]; g = np.arange(-950, 951, 5.); X, Y = np.meshgrid(g, g); ax, ay = albers(*geo2sad(LA0 + Y / KY, LO0 + X / KX)); c, r = (ax - ox) / q - .5, (oy - ay) / q - .5; c0, c1, r0, r1 = int(c.min()) - 3, int(c.max()) + 4, int(r.min()) - 3, int(r.max()) + 4
    of = t.g(273, r0, r1 - r0).astype(np.int64)
    with ThreadPoolExecutor(12) as ex: Z = np.array(list(ex.map(lambda o: np.frombuffer(t.r(int(o) + c0 * 4, (c1 - c0) * 4), '<f4'), of))).astype(float)
    M = mc(gaussian_filter(Z, 1), [r - r0, c - c0], order=1); np.save(f, M.astype('f4')); return M

def main():
    M = terreno(); chao = lambda x, y: mc(M, [(np.asarray(y) + 950) / 5, (np.asarray(x) + 950) / 5], order=1, mode='nearest')
    e = np.load(os.path.join(D, 'eixo.npz')); q0 = e['eixo']; L0 = float(e['comprimento']); s0 = np.arange(len(q0)) * L0 / len(q0); B = np.array(BORDA); n0 = frame(q0)[1]; ip = lambda x, c: np.interp(x, B[:, 0], B[:, c], period=L0); q = q0 + n0 * ((ip(s0, 1) + ip(s0, 2)) / 2)[:, None]
    p = q[::8]; sp = s0[::8]; w = np.where((sp > 2900) | (sp < 560), .35, 1.); tck, _ = splprep(np.vstack([p, p[:1]]).T, w=np.r_[w, w[0]], s=len(p) * .50, per=1); q = np.array(splev(np.linspace(0, 1, 6001)[:-1], tck)).T; q, L = resample(q, 1.)
    x = np.arange(len(q)) * L0 / len(q); x = np.where(x > L0 / 2, x - L0, x); m_ = (x > -50) & (x < 490); c_ = q[m_].mean(0); d_ = np.linalg.svd(q[m_] - c_, full_matrices=False)[2][0]; w_ = np.clip((x + 85) / 70, 0, 1) * np.clip((540 - x) / 70, 0, 1); w_ = w_ * w_ * (3 - 2 * w_); q = q + w_[:, None] * (c_ + ((q - c_) @ d_)[:, None] * d_ - q); q, L = resample(q, 1.)      # reta dos boxes: reta de verdade (a borda lida da foto ondulava 2 m)

    N = len(q); ds = L / N; ss = np.arange(N) * ds; f = L0 / L; sm = ss * f      # sm: s medido na faixa
    t, n, k = frame(q); k = periodic(k, 25, ds); P = lambda T: np.interp(sm, *zip(*sorted(T)), period=L0); st = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1)); pu = lambda a, b, r: st((sm - a) / r + .5) * st((b - sm) / r + .5)
    hw = periodic(P(LARG) / 2, 85, ds, 2); lc = np.arange(-6, 6.1, 1.); zt = np.median(chao(*(q[:, None] + n[:, None] * lc[None, :, None]).transpose(2, 0, 1)), 1); z = periodic(P(COTA), 120, ds, 3); z += zt.mean() - z.mean()      # nivel medio do relevo publico, forma da referencia
    b = periodic(sum(np.tan(np.radians(g)) * pu(a, c, r) for a, c, g, r in INCL), 40, ds, 2); off = np.arange(-44., 44.01, 1.); X = q[:, None] + n[:, None] * off[None, :, None]; road = z[:, None] + b[:, None] * off
    far = np.full((N, 2), 99.)
    for i in range(N):
        r = q - q[i]; al, la = r @ t[i], r @ n[i]; g = abs(ss - ss[i]); g = np.minimum(g, L - g) > 150
        for j, sg in enumerate((-1, 1)):
            c = g & (abs(al) < 6) & (la * sg > 0) & (la * sg < 90)
            if c.any(): far[i, j] = (la * sg)[c].min() / 2
    far = np.c_[[np.min([np.roll(far[:, j], o) for o in range(-9, 10, 3)], 0) for j in (0, 1)]].T
    KB = np.zeros((N, 4))
    for a, c, sg, h, wd in KERBS: j = int(sg > 0); KB[:, j] = np.maximum(KB[:, j], h * pu(a, c, 5)); KB[:, 2 + j] = np.where((sm > a - 6) & (sm < c + 6), np.interp(sm, *zip(*wd)) if isinstance(wd, list) else wd, KB[:, 2 + j])
    KB[:, 2:] = np.maximum(KB[:, 2:], .3); wr, wl = (np.maximum(periodic(np.minimum(np.minimum(P(T), 43.6), far[:, j] - .4), 10, ds, 2), hw + KB[:, 2 + j] + .8) for j, T in ((0, MURO_R), (1, MURO_L)))
    box = (sm >= 3003) | (sm <= 232); pl = P(PIT + PIT0); patio = (sm >= 3003) | (sm <= 232); asl = np.where(box, np.where(patio, 19.8, pl + 4.), hw); asl = np.maximum(asl, hw); asl = np.where(box, np.minimum(np.maximum(g1(asl, 6, mode='wrap'), hw), wl), hw); asr = hw.copy(); mid = np.where((sm >= 2957) | (sm <= 208), np.where(sm > 2900, np.interp(sm, *zip(*GRADE)), MURO_BOX), 0.); se = np.interp(sm, *zip(*ENTRA)); en = (sm >= 2850) & (sm <= 3020); sc = P(SAIDA); sd = (sm >= 222) & (sm <= 452); bh = P(BARR_R)
    # secao: a escape segue o plano da pista ate o muro (usuario: sem degrau que jogue o carro para cima); so atras dele assenta no terreno
    A = np.abs(off)[None]; ter = gaussian_filter(chao(X[..., 0], X[..., 1]), (6, 1), mode=('wrap', 'nearest')); Z = road.copy(); OO, SS = np.meshgrid(off, sm); bri = np.zeros_like(OO, bool)
    for V in BRITA:
        V = np.array(V, float); c_ = np.zeros_like(bri)
        for (ax, ay), (bx, by) in zip(V, np.roll(V, -1, 0)): c_ ^= ((ay > OO) != (by > OO)) & (SS < (bx - ax) * (OO - ay) / (by - ay + 1e-9) + ax)
        bri |= c_
    for j, sg in enumerate((-1, 1)):
        a = off[None] * sg; as_ = (np.maximum(np.where((sm >= 2985) | (sm <= 270), 31., asl), np.maximum(np.where((sm >= 215) & (sm <= 455), sc + 4.2, 0), np.where(en, se + 4.5, np.where((sm > 2790) & (sm < 2905), np.interp(sm, *zip(*ALARGA)) + 1, 0)))) if sg > 0 else asr)[:, None]; mu = (wl if sg > 0 else wr)[:, None]; lb = np.where(bri & (a > 0), a, 0).max(1)[:, None]; lb = g1(np.maximum(np.maximum(as_, hw[:, None] + KB[:, 2 + j][:, None]), lb), 4, axis=0, mode='wrap') + 1.5; pz = hw[:, None] + np.maximum(2, KB[:, 2 + j][:, None] + 1.5); bo = z[:, None] + b[:, None] * sg * np.minimum(a, pz); plano = np.where(a > pz, bo + b[:, None] * sg * (a - pz), road); lb = np.maximum(lb, mu + .5); fx = st((a - lb) / 12); teto = 9 - (8 - np.minimum(8, .2 * np.maximum(a - mu, 0))) * (pu(1880, 2190, 60)[:, None] if sg < 0 else 0); alvo = np.clip(ter, plano - 9, plano + teto);      # morro do Radiador: sobe devagar atras do muro (usuario)
        rp = (pu(2860, L0 + 60, 50) + pu(-60, 470, 60))[:, None] if sg < 0 else 0.; alvo = alvo * (1 - rp) + (z[:, None] - .15) * rp      # direita da reta: plana, com o camping (usuario)
        Z = np.where(a > 0, plano * (1 - fx) + alvo * fx + (bh[:, None] * st((a - mu - .1) / 1.3) if sg < 0 else 0), Z)
    mask = (off[None] <= np.maximum(asl, hw + KB[:, 3])[:, None] + .3) & (off[None] >= -(np.maximum(asr, hw + KB[:, 2]))[:, None] - .3); mask = mask.astype('u1'); mask[bri & (mask == 0)] = 2; mask[(np.abs(OO - sc[:, None]) < LARG_SAIDA / 2) & sd[:, None]] = 1; mask[(np.abs(OO - se[:, None]) < 3.5) & en[:, None]] = 1; mask[(OO > hw[:, None] - .5) & (OO < 17.6) & ((sm >= 205) & (sm <= 240))[:, None]] = 1      # fim do patio do box emenda na faixa de saida
    mask[(OO > 0) & (OO < np.interp(sm, *zip(*RENTE))[:, None] + .3) & ((sm > 2905) | (sm < 236))[:, None]] = 1      # a pista vai ate o muro dos boxes, sem folga (usuario)
    mask[(OO > 0) & (OO < np.interp(sm, *zip(*ALARGA))[:, None]) & ((sm > 2790) & (sm < 2905))[:, None]] = 1      # boca da entrada do box: asfalto mais largo por fora da linha
    from scipy.spatial import cKDTree
    from guapore_mapa import VIAS, passo
    for mt_, lg_, pt_, firme in VIAS.values():
        if firme: mask[(cKDTree(passo(pt_, 1.)).query(X.reshape(-1, 2))[0].reshape(X.shape[:2]) < lg_ / 2) & (mask == 0)] = 1
    from scipy.ndimage import distance_transform_edt as edt; m3 = np.vstack([mask == 2] * 3); cova = st(edt(m3)[N:2 * N] / 5); Z = Z - FUNDO_BRITA * .5 * cova      # afunda e sobe em 5 m: borda de brita sem rampa
    gl, gr = np.maximum(asl - hw, np.where(KB[:, 1] > .003, KB[:, 3], .35)), np.where(KB[:, 0] > .003, KB[:, 2], .35)
    a = racing(q, n, hw - 1.1, lim_dir=hw - 1.1); r0, r1 = int(np.argmin(abs(sm - 2965))), int(np.argmin(abs(sm - 515))); ir = np.r_[r0:N, 0:r1 + 1]; la_ = q + n * a[:, None]; A0_, B0_ = la_[r0], la_[r1]; dv = B0_ - A0_; al = np.array([np.cross([*dv, 0], [*(A0_ - q[i]), 0])[2] / np.cross([*dv, 0], [*n[i], 0])[2] for i in ir]); a = a.copy(); a[ir] = np.clip(al, -hw[ir] + 1.1, hw[ir] - 1.1); a = periodic(a, 25, ds)      # reta dos boxes: a 8 e a 1 sao a esquerda, entao fica a direita em linha reta
    lq = q + n * a[:, None]; lk = periodic(frame(lq)[2], 14, ds); sl = (np.roll(z, -1) - np.roll(z, 1)) / (2 * ds); v = speed(lk, ds, sl); org = np.array([*q.mean(0), Z.min()]); PN = np.zeros(N); f_ = lambda x: round(x / f, 1)
    for a0, a1, m in ((600, 880, 1), (1420, 1640, 1), (2610, 2850, 1), (985, 1230, 2), (1930, 2110, 2)): PN += m * ((sm >= a0) & (sm <= a1))
    os.makedirs(G, exist_ok=True)
    with open(os.path.join(G, 'guapore.trk'), 'wb') as h:
        h.write(b'TRK2' + struct.pack('<ii3f3d', N, len(off), ds, off[0], 1., *org) + struct.pack('<8f', 13., 13., .9, .9, 1, 2, 0, 0)); h.write(np.c_[q - org[:2], -hw, hw].astype('<f4').tobytes()); h.write((Z - org[2]).astype('<f4').tobytes()); h.write(np.c_[a, v, wr - hw, wl - hw, gr, gl, KB, mid, PN].astype('<f4').tobytes()); h.write(mask.tobytes())
    open(os.path.join(G, 'guapore.box'), 'w', newline='\n').write(f'rug 2.0\nsorteio 1\nvia 0\ns_in {f_(2800)}\ns_ent {f_(2965)}\ns_volta {f_(455)}\nlim0 {f_(2925)}\nlim1 {f_(228)}\nvlim 16.7\nvagas 20\nvaga0 {L - 3:.1f}\npasso 10\ngaragem 1\nlat_vaga 16.6\nlat_via 11.7\nsai_ini 77\nsai_len 150\nresg_s {f_(870)}\nresg_lat 14\n' + ''.join(f'ent_s{k} {f_(a)}\nent_l{k} {l}\n' for k, (a, l) in enumerate(ENTRA)) + ''.join(f'sai_s{k} {f_(a)}\nsai_l{k} {l}\n' for k, (a, l) in enumerate([(200, 11.7)] + SAIDA)))
    json.dump(org.tolist(), open(os.path.join(G, 'guapore_org.json'), 'w')); np.savez(os.path.join(D, 'pista.npz'), q=q - org[:2], n=n, t=t, k=k, Z=Z - org[2], off=off, wr=wr, wl=wl, far=far, line=a, KB=KB, gl=gl, gr=gr, hw=hw, mid=mid, asl=asl, asr=asr, mask=mask == 1, bri=mask == 2, b=b, sc=np.where(sd, sc, 0), bh=bh, se=np.where(en, se, 0), ds=ds, org=org, sm=sm, v=v)
    print(f'L {L:.0f} m, desnivel {np.ptp(z):.1f} m, rampa {sl.min()*100:.1f}..{sl.max()*100:.1f}%, inclinacao {np.degrees(np.arctan(b)).min():.1f}..{np.degrees(np.arctan(b)).max():.1f} graus, largura {2*hw.min():.1f}..{2*hw.max():.1f}, raio min {1/abs(k).max():.0f}, muro mais perto da borda {(wr-hw).min():.1f}/{(wl-hw).min():.1f}, degrau max entre celulas {abs(np.diff(Z,axis=1)).max():.2f}'); tl = np.hypot(*(np.roll(lq, -1, 0) - lq).T); print(f'volta prevista {np.sum(tl/v):.1f} s, v {v.min()*3.6:.0f}-{v.max()*3.6:.0f} km/h')

if __name__ == '__main__': main()
