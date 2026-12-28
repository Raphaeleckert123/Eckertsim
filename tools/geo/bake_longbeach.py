"""Gera game/pistas/longbeach/longbeach.trk e .box. Tracado medido na foto NAIP (longbeach_tracado.py), relevo USGS 3DEP de 1 m.
ESTIMADOS (primeira versao): altura e largura das zebras, recuo dos muros, ondulacoes e linha de chegada. A pista de box sai de bake_longbeach_box.py, que roda depois deste."""
import json, os, struct
import numpy as np
import bake_stpete as B
from bake_taruma import periodic, resample, frame, speed
from longbeach_tracado import linha
R = B.R; D = os.path.join(R, "data/longbeach"); WIDTH = 13.; os.makedirs(D, exist_ok=True); B.D = D
if not os.path.exists(os.path.join(D, "dem.npy")):
    from PIL import Image
    a = np.array(Image.open(os.path.join(R, "data/raw/longbeach/dem.tif"))).astype("f4")[::-1]; np.save(os.path.join(D, "dem.npy"), np.where(np.isfinite(a) & (a > -20) & (a < 120), a, 0))
ground = B.ground; smooth2 = B.smooth2
# (nome, lado de dentro: 1 esquerda, zebra alta, larg.; recuo do muro de fora; antes e depois do meio da curva em m)
CURVAS = [("T1", 1, .06, 1.3, 6, 22, 26), ("T2", 1, 0, .3, 1.6, 8, 8), ("T3", -1, .05, 1., 1.6, 62, 26), ("T4", -1, .06, 2.2, 2.5, 18, 20), ("T5", -1, .05, 1.5, 5, 18, 22), ("T6", 1, .06, 1.2, 3, 20, 22), ("T7", -1, 0, .3, 1.2, 20, 20), ("T8", -1, .06, 1.2, 3, 20, 22),
          ("T9", -1, .06, 1.4, 5, 32, 62), ("T10", 1, .07, 1.8, 4, 46, 70), ("T11", -1, .06, 1.1, 2.4, 12, 14)]
ATRAS = {"T1": .4, "T3": 1.3, "T4": 1.6, "T5": 5., "T6": .5, "T8": .6, "T9": 1., "T10": 1.8, "T11": .3}      # distancia da zebra ao muro de dentro, estimada na onboard de 2026
SAIDA = []
# rua que segue reto depois da curva (foto aerea e onboard): curva, m antes do meio, m alem da borda, abertura da boca. T5 e T11 nao tem.
B.RETO = [("T1", 34, 22, 6.), ("T6", 34, 12, 4.), ("T8", 24, 20, 3.6), ("T9", 42, 27, 6.)]
B.ONDAS = [("T1", -120, 11, 4, .010, 0, 8), ("T1", -40, 8, 3, .011, 0, 7), ("T5", 40, 9, 3, .011, 0, 7), ("T6", -30, 7, 2, .012, 0, 7), ("T8", 30, 8, 3, .012, 0, 6), ("T9", -90, 10, 4, .012, 0, 7), ("T9", 25, 7, 2, .013, 0, 6), ("T11", -22, 6, 2, .014, 0, 6), ("T11", 90, 12, 4, .010, 0, 8)]
PNEUS = B.PNEUS = (("T4", 1, -8, 10), ("T5", 1, -10, 14), ("T10", 0, -10, 28), ("T11", 1, -8, 10))      # as das escapes saem do fundo medido em segue_reto


def main():
    raw, w0, nm = linha(.5); marcos = {k: raw[i] for k, i in nm.items()}; ok = np.r_[True, np.hypot(*np.diff(raw, axis=0).T) > .01]; raw, w0 = raw[ok], w0[ok]; sr = np.r_[0, np.cumsum(np.hypot(*np.diff(np.vstack([raw, raw[:1]]), axis=0).T))]
    q, L0 = resample(raw, 1.); q = periodic(q, 6, 1.); q, L = resample(q, 1.); ds = L/len(q); N = len(q); wd = periodic(np.interp(np.arange(N)/N*sr[-1], sr, np.r_[w0, w0[0]]), 24, ds, 2)
    i1 = ((q-marcos["T1"])**2).sum(1).argmin(); s0 = i1-round(420/ds); q, wd = np.roll(q, -s0, 0), np.roll(wd, -s0); t, n, k = frame(q); k = periodic(k, 4, ds); ss = np.arange(N)*ds; hw = wd/2; dd = lambda a, c: (a-c+L/2) % L-L/2
    sT = {c: float(((q-p)**2).sum(1).argmin()*ds) for c, p in marcos.items()}; off = np.arange(-36., 36.01, 1.); X = q[:, None]+n[:, None]*off[None, :, None]; G = ground(X[..., 0], X[..., 1]); m = abs(off)[None] < hw[:, None]+.5; w = m.astype(float)
    for _ in range(6):                                            # plano da pista por ajuste robusto: canteiro e muro perdem peso
        mz = (G*w).sum(1)/w.sum(1); mo = (off*w).sum(1)/w.sum(1); b = (((off-mo[:, None])*(G-mz[:, None]))*w).sum(1)/(((off-mo[:, None])**2)*w).sum(1); z = periodic(mz-b*mo, 26, ds, 4); b = np.clip(periodic(b, 40, ds, 4), -.05, .05); road = z[:, None]+b[:, None]*off; w = m/(1+((G-road)/.04)**2)
    res = (G-road)[m]; st5 = lambda x: np.clip(x, 0, 1)**2*(3-2*np.clip(x, 0, 1)); pulse = lambda c, a, d, r: st5((dd(ss, c)+a)/r)*st5((d-dd(ss, c))/r); wr, wl = hw+.8, hw+.8; KB = np.zeros((N, 4)); KB[:, 2:] = .3
    for c, sg, h, wk, fora, a, d in CURVAS:
        s = sT[c]; e = int(sg > 0); p = pulse(s, a*.75, d*.75, 4); KB[:, e] = np.maximum(KB[:, e], h*p); on = (dd(ss, s) > -a*.75-3) & (dd(ss, s) < d*.75+3); KB[:, 2+e] = np.where(on, wk, KB[:, 2+e]); o = pulse(s, a+14, d+14, 14); i = pulse(s, a+5, d+5, 5)
        if sg > 0: wr = np.maximum(wr, hw+.8+(fora-.8)*o); wl = np.maximum(wl, hw+(wk+ATRAS.get(c, .3))*i)
        else: wl = np.maximum(wl, hw+.8+(fora-.8)*o); wr = np.maximum(wr, hw+(wk+ATRAS.get(c, .3))*i)
    lado = {c[0]: c[1] for c in CURVAS}
    for c, a, f, h, wk in SAIDA:
        sg = -lado[c]; e = int(sg > 0); x = dd(ss, sT[c]); p = st5((x-a)/5)*st5((f-x)/5); novo = h*p > KB[:, e]; KB[:, e] = np.where(novo, h*p, KB[:, e]); KB[:, 2+e] = np.where(novo, wk, KB[:, 2+e]); o = st5((x-a+14)/14)*st5((f+14-x)/14)
        if sg > 0: wl = np.maximum(wl, hw+(wk+.6)*o)
        else: wr = np.maximum(wr, hw+(wk+.6)*o)
    far = np.full((N, 2), 99.)
    for i in range(N):
        r = q-q[i]; al, la = r@t[i], r@n[i]; g = abs(ss-ss[i]); g = np.minimum(g, L-g) > 45
        for e, sg in enumerate((-1, 1)):
            c = g & (abs(al) < 4) & (la*sg > 0) & (la*sg < 70)
            if c.any(): far[i, e] = (la*sg)[c].min()/2
    wr, wl = periodic(wr, 8, ds, 2), periodic(wl, 8, ds, 2); kc = periodic(k, 3, ds)      # muro de dentro nunca passa do centro da curva
    for W_, f, s_ in ((wr, far[:, 0], -1), (wl, far[:, 1], 1)):
        W_[:] = np.minimum(W_, np.where(kc*s_ > .004, .93/np.maximum(kc*s_, 1e-6), 99)); x = W_ > f-.35; W_[x] = f[x]-.35
        if (W_ < hw+.2).any(): print("  muro apertado em", ss[W_ < hw+.2].round().astype(int)[::4], "folga", (W_-hw).min().round(2))
    wr, wl = np.maximum(wr, hw+.15), np.maximum(wl, hw+.15); fundo = B.segue_reto(q, n, t, hw, ds, sT, lado, wr, wl)
    for W_, f in ((wr, far[:, 0]), (wl, far[:, 1])): W_[:] = np.minimum(W_, np.maximum(f-.35, hw+.15))
    pneus = [*PNEUS, *((c, e, a_-1, b_+1) for c, e, a_, b_ in fundo)]
    lar = np.where(off[None] < 0, wr[:, None], wl[:, None]); u = st5((abs(off)[None]-lar-.5)/6); Z = road*(1-u)+periodic(G, 14, ds, 2)*u+B.ondas(ss, off, sT, L)*(1-u); Zr = Z.min()
    a = B.T.racing(q, n, hw-1.5); lq = q+n*a[:, None]; lk = periodic(frame(lq)[2], 12, ds); slope = (np.roll(z, -1)-np.roll(z, 1))/(2*ds); v = speed(lk, ds, slope); org = np.array([*q.mean(0), Zr]); gr = np.maximum(wr-hw+1, 1.); gl = np.maximum(wl-hw+1, 1.); fr, fl = wr.copy(), wl.copy()
    PN = np.zeros(N)
    for c, e, a_, b_ in pneus: x = dd(ss, sT[c]); m_ = (x > a_) & (x < b_); f_ = fl if e else fr; m_ &= f_-hw > 1.; f_[m_] -= .95; PN = np.maximum(PN, m_*(2. if e else 1.))
    with open(os.path.join(R, "game/pistas/longbeach/longbeach.trk"), "wb") as f:
        f.write(b"TRK2"+struct.pack("<ii3f3d", N, len(off), ds, off[0], 1., *org)); f.write(struct.pack("<8f", 13., 13., .9, .9, 1, 0, 0, 0)); f.write(np.c_[q-org[:2], -hw, hw].astype("<f4").tobytes()); f.write((Z-org[2]).astype("<f4").tobytes()); f.write(np.c_[a, v, fr-hw, fl-hw, gr, gl, KB, np.zeros(N), PN].astype("<f4").tobytes())
    open(os.path.join(R, "game/pistas/longbeach/longbeach.box"), "w", newline="\n").write(f"rug 2.0\neco0 {round(L-260)}\neco1 {round(sT['T1']-30)}\neco2 {round(sT['T8'])}\neco3 {round(sT['T9'])}\n")
    np.savez(os.path.join(D, "pista.npz"), q=q-org[:2], n=n, t=t, k=k, Z=Z-org[2], off=off, wr=wr, wl=wl, far=far, line=a, KB=KB, gl=gl, gr=gr, ds=ds, org=org, hw=hw); json.dump({"L": L, "curvas": sT, "pneus": pneus}, open(os.path.join(D, "curvas.json"), "w"), indent=1); tl = np.hypot(*(np.roll(lq, -1, 0)-lq).T)
    print(f"L {L:.0f} m, desnivel {np.ptp(z):.1f} m, rampa max {abs(slope).max()*100:.1f}%, inclinacao {b.min()*100:.1f}..{b.max()*100:.1f}%, resto {res.std()*100:.1f} cm, raio min eixo {1/abs(k).max():.1f} linha {1/abs(lk).max():.1f} m; volta prevista {np.sum(tl/v):.1f} s, {v.min()*3.6:.0f}-{v.max()*3.6:.0f} km/h"); print({c: (round(s), round(v[np.arange(int(s/ds)-12, int(s/ds)+13) % N].min()*3.6)) for c, s in sT.items()}); print("cota a cada 200 m", (z[::200]-Zr).round(1))


if __name__ == "__main__": main()
