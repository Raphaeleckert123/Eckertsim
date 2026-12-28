"""Box de St. Petersburg -> game/pistas/stpete/stpete_box.trk (superficie) e stpete.box (vagas, limites, ligacao com a pista).
Medido na foto aerea: eixo da faixa de rolagem, linha das vagas, passo de 13,5 m entre vagas, bordas pintadas da entrada e da saida. Estimado: ponto exato das linhas de velocidade."""
import os, struct, json, numpy as np
import bake_stpete as B
from bake_taruma import periodic, frame, speed
R, D = B.R, B.D
loc = lambda x, y: np.array([750+x*.3, 1300-y*.3])
# eixo da faixa de rolagem em pixels da foto, no sentido da corrida
PTS = [(2735, 2514), (2690, 2528), (2640, 2547), (2590, 2560), (2518, 2567), (2465, 2578), (2390, 2609), (2300, 2653), (2100, 2755), (1900, 2857), (1620, 3000), (1400, 3112), (1230, 3199), (1190, 3221), (1150, 3236), (1115, 3238), (1082, 3226), (1020, 3192), (975, 3167), (900, 3122), (832, 3080)]
VAGA0, VAGAN = (2270, 2648), (1130, 3231)           # primeira e ultima vaga em uso, na linha das vagas


def main():
    d = np.load(os.path.join(D, "pista.npz")); q, n, t, hw, org, Z, off, ds = d["q"], d["n"], d["t"], d["hw"], d["org"], d["Z"], d["off"], float(d["ds"]); N = len(q); L = N*ds
    p = np.array([loc(*x) for x in PTS])-org[:2]
    near = lambda x: (lambda i: (i, float((x-q[i])@n[i]), float((x-q[i])@t[i])))(int(((q-x)**2).sum(1).argmin()))
    i0, i1 = near(p[0])[0], near(p[-1])[0]
    pre = [q[(i0-k) % N]+n[(i0-k) % N]*(-hw[(i0-k) % N]+2.2+(1.6 if k > 40 else 0)) for k in (100, 80, 60, 40, 22)]; pos = [q[(i1+k) % N]+n[(i1+k) % N]*(-hw[(i1+k) % N]+2.2) for k in (30, 45, 60, 80, 100)]
    p = np.vstack([pre, p, pos]); from scipy.interpolate import splprep, splev
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; tck, _ = splprep(p.T, u=s, s=len(p)*.25, k=3); u = np.arange(0, s[-1], .25); c = np.array(splev(u, tck)).T; a = np.r_[0, np.cumsum(np.hypot(*np.diff(c, axis=0).T))]; M = int(a[-1]); S = np.arange(M)*1.; P = np.c_[np.interp(S, a, c[:, 0]), np.interp(S, a, c[:, 1])]
    T = np.gradient(P, axis=0); T /= np.hypot(*T.T)[:, None]; NN = np.c_[-T[:, 1], T[:, 0]]; k = np.gradient(np.unwrap(np.arctan2(T[:, 1], T[:, 0]))); k = np.convolve(np.pad(k, 6, "edge"), np.ones(13)/13, "valid")
    sp = lambda x: float(((P-x)**2).sum(1).argmin()); v0, vn = sp(loc(*VAGA0)-org[:2]), sp(loc(*VAGAN)-org[:2]); nb = int((vn-v0)/13.5)+1
    ml = np.array([near(x)[1]+hw[near(x)[0]] for x in P])                     # distancia da borda direita da pista (negativo = fora dela)
    fora = np.nonzero(ml < -6.5)[0]; g0, g1 = float(fora[0]), float(fora[-1])  # bico dos muros: 6,5 m entre o eixo do box e a borda da pista
    e0, e1 = float(np.nonzero(ml < 0)[0][0]), float(np.nonzero(ml < 0)[0][-1])
    # larguras: esquerda 4 m; direita 4 m na faixa e 5,8 m a mais onde ha vagas
    w = np.clip(np.minimum((S-(v0-14))/12, ((vn+14)-S)/12), 0, 1); w = w*w*(3-2*w); hr = 4+5.8*w; hl = np.full(M, 4.)
    X = P[:, None]+NN[:, None]*off[None, :, None]; G = B.ground(X[..., 0]+org[0], X[..., 1]+org[1]); m = (off > -10) & (off < 5); z = G[:, m].mean(1); f = np.exp(-.5*(np.arange(-36, 37)/12)**2); f /= f.sum(); z = np.convolve(np.pad(z, 36, "edge"), f, "valid")
    b = np.clip(np.median((G[:, m]-z[:, None])/np.where(abs(off[m]) < 1, 1e9, off[m]), 1).mean(), -.02, .02); Zp = z[:, None]+b*off
    # onde encosta na pista, usa a mesma altura dela (nenhum degrau ao trocar de superficie)
    for i in range(M):
        j, la, _ = near(P[i])
        if ml[i] < -26: Zp[i] -= org[2]; continue
        for h, o in enumerate(off):
            y = X[i, h]; r = ((q[np.arange(j-45, j+46) % N]-y)**2).sum(1); jj = (j-45+int(r.argmin())) % N; dl = y-q[jj]; l_ = float(dl@n[jj]); fr = float(dl@t[jj])/ds; j2 = (jj+(1 if fr > 0 else -1)) % N; zz = np.interp(l_, off, Z[jj])*(1-abs(fr))+np.interp(l_, off, Z[j2])*abs(fr) if abs(fr) < 1 else np.interp(l_, off, Z[jj])
            x_ = np.clip((-hw[jj]-1.5-l_)/9, 0, 1); x_ = x_*x_*(3-2*x_); Zp[i, h] = zz*(1-x_)+(Zp[i, h]-org[2])*x_
    lim0, lim1 = v0-28, vn+22; v = np.minimum(speed(np.r_[k, np.zeros(400)], 1., np.zeros(M+400))[:M]*.9, 60); v = np.where((S > lim0) & (S < lim1), np.minimum(v, 20.1), v)       # 45 mph
    for i in range(M-2, -1, -1): v[i] = min(v[i], np.sqrt(v[i+1]**2+2*11.))
    for i in range(1, M): v[i] = min(v[i], np.sqrt(v[i-1]**2+2*7.))
    wl = np.where((S > g0) & (S < g1), 4.4, 99)-0*S; wr = np.full(M, .8); wr = np.where((S > g1), 1.2, wr); wl = np.where(wl < 90, wl-3.6, wl)
    assert (hl+np.where(wl < 90, wl, 0) < 28).all()
    for x in (g0, g1): assert ml[int(x)] < -5
    KB = np.zeros((M, 4)); KB[:, 2:] = .3
    with open(os.path.join(R, "game/pistas/stpete/stpete_box.trk"), "wb") as f:
        f.write(b"TRK2"+struct.pack("<ii3f3d", M, len(off), 1., off[0], 1., *org)); f.write(struct.pack("<8f", 13., 13., .9, .9, 1, 0, 0, 0)); f.write(np.c_[P, -hr, hl].astype("<f4").tobytes()); f.write(Zp.astype("<f4").tobytes()); f.write(np.c_[np.zeros(M), v, wr, wl, np.full(M, 1.), np.full(M, 1.), KB, np.zeros((M, 2))].astype("<f4").tobytes())
    ma = lambda x: (lambda i: (i+near(P[int(x)])[2]/ds)*ds % L)(near(P[int(x)])[0]); s0, s1 = ma(e0), ma(e1)
    info = dict(via=1, s_in=round(ma(20), 1), p_in=20, s_sai=round(s0, 1), p_sai=e0, s_volta=round(s1, 1), p_volta=e1, p_bico0=g0, p_bico1=g1, lim0=lim0, lim1=lim1, vlim=20.1, vagas=nb, vaga0=v0, passo=13.5, lat_vaga=-6.9, lat_via=0, lat_muro=-10.6, eco0=round(L-420), eco1=60, eco2=1883, eco3=2008)      # eco: trechos com arquibancada (s), para o som
    open(os.path.join(R, "game/pistas/stpete/stpete.box"), "w", newline="\n").write("rug 2.0\n"+"".join(f"{a} {b}\n" for a, b in info.items())); np.savez(os.path.join(D, "box.npz"), P=P, NN=NN, T=T, Z=Zp, off=off, hr=hr, hl=hl, wr=wr, wl=wl, ml=ml, v=v); print("box: %d m, %d vagas," % (M, nb), info, "raio min %.0f" % (1/abs(k).max()))
    k_t = d["k"]
    # muro direito da pista aberto onde o box sai e volta
    dt = np.load(os.path.join(D, "pista.npz")); ab = np.zeros(N, bool); i_ = lambda x: near(P[int(x)])[0]
    for a_, b_ in ((max(0, e0-14), g0), (g1, min(M-1, e1+14))):
        j = i_(a_)
        while j != i_(b_): ab[j] = True; j = (j+1) % N
    # reta e T1: por dentro nao ha muro proprio; e aberto (faixa de asfalto e grama) ate a mureta do box. T1 a T2: patio aberto ate a saida do box
    from curvas_stpete import marcas
    sT = marcas(D); ss = np.arange(N)*ds; dd = lambda c: (ss-sT[c]+L/2) % L-L/2; zona = (ss > sT["T13"]-85) | (ss < sT["T2"]+10); nariz = np.zeros(N, bool); x = np.arange(.5, 34.1, .25); so_box = np.zeros(N, bool); wr_, gr_ = dt["wr"].copy(), dt["gr"].copy(); P2 = P[int(g0):int(g1)+1]; N2 = NN[int(g0):int(g1)+1]
    for j in np.flatnonzero(zona & ~ab):
        X_ = q[j]-n[j]*(hw[j]+x)[:, None]; D2 = X_[:, None]-P2[None]; e = (D2**2).sum(2); k_ = e.argmin(1); r_ = np.sqrt(e.min(1)); la = (D2[np.arange(len(x)), k_]*N2[k_]).sum(1); dentro = (k_ > 0) & (k_ < len(P2)-1); b_ = np.flatnonzero((la < 5.2) & dentro & (r_ < 40))
        cap = 34. if ss[j] > sT["T14"]+20 or ss[j] < sT["T2"]+20 else hw[j]+.8+13*np.clip((ss[j]-sT["T13"]+85)/30, 0, 1); fc = -k_t[j]
        if fc > .004: cap = min(cap, .78/fc)                      # por dentro da curva o leque de afastamentos nao pode passar do centro
        if dd("T1")[j] > 12 and ss[j] < sT["T2"]+10: cap = min(cap, hw[j]+11*np.clip((dd("T1")[j]-12)/14, 0, 1)*np.clip((sT["T2"]+10-ss[j])/25, 0, 1)+1.2)
        w_ = hw[j]+x[b_[0]] if len(b_) else 99.; wr_[j] = max(hw[j]+1., min(w_, cap)); so_box[j] = w_ <= cap
        if dd("T1")[j] < 12: gr_[j] = max(2.4, float(dt["KB"][j, 2])+.5) if wr_[j]-hw[j] > 3 else wr_[j]-hw[j]+1
        else: gr_[j] = wr_[j]-hw[j]+1
    livre = zona & ~ab & ~so_box; wr_[livre] = np.minimum(wr_, periodic(wr_, 10, ds, 2))[livre]
    print("por dentro: mureta do box em %d m, muro proprio em %d m; afastamento na reta %.1f a %.1f m" % (so_box.sum()*ds, livre.sum()*ds, wr_[so_box].min(), wr_[so_box].max()))
    o = dict(dt); o["aberto"] = ab; o["so_box"] = so_box; o["wr"], o["gr"] = wr_, gr_; np.savez(os.path.join(D, "pista.npz"), **o)
    f = os.path.join(R, "game/pistas/stpete/stpete.trk"); raw = bytearray(open(f, "rb").read()); nn, mm = struct.unpack("<ii", raw[4:12]); o_ = 80+4*nn*(4+mm); L_ = np.frombuffer(raw, "<f4", nn*12, o_).reshape(nn, 12).copy(); sem = np.convolve(ab, np.ones(9), "same") > 0; L_[sem & (L_[:, 11] == 1), 11] = 0; L_[:, 2] = wr_-hw-.95*(L_[:, 11] == 1);      # nada de pneu na boca do box: a barreira da T2 fechava a saida
    L_[:, 4] = gr_; L_[ab, 2] = 12; L_[ab, 4] = 12; raw[o_:o_+L_.nbytes] = L_.astype("<f4").tobytes(); open(f, "wb").write(raw); print("abertura no muro: %d m" % (ab.sum()*ds))


if __name__ == "__main__": main()
