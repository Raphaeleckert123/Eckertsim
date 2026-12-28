"""Gera game/pistas/stpete/stpete.trk. Tracado medido na foto aerea NAIP (stpete_tracado.py), relevo USGS 3DEP de 1 m.
Muros: onboard da volta mais rapida de 2025 (colados no asfalto; escapes so em T1, T2, T4, T10, T12, T13 e T14). ESTIMADOS: altura das zebras e posicao exata da chegada."""
import json, os, struct, sys, types
try: import bpy
except ImportError: sys.modules["bpy"] = types.ModuleType("bpy")
import numpy as np
import bake_taruma as T
from bake_taruma import smooth2, periodic, resample, frame, speed
from stpete_tracado import linha
R = T.R; D = os.path.join(R, "data/stpete"); WIDTH = 12.
_G = None


def ground(x, y):
    global _G
    if _G is None:
        f = os.path.join(D, "dem.npy")
        if not os.path.exists(f):
            from PIL import Image
            a = np.array(Image.open(os.path.join(R, "data/raw/stpete/dem.tif"))).astype("f4")[::-1]; np.save(f, np.where(np.isfinite(a) & (a > -5) & (a < 60), a, 0))
        _G = smooth2(np.load(f).astype(float), 1.)
    x, y = np.asarray(x, float), np.asarray(y, float); c, r = np.clip(x-.5, 0, _G.shape[1]-1.01), np.clip(y-.5, 0, _G.shape[0]-1.01); i, j = c.astype(int), r.astype(int); u, v = c-i, r-j
    return _G[j, i]*(1-u)*(1-v)+_G[j, i+1]*u*(1-v)+_G[j+1, i]*(1-u)*v+_G[j+1, i+1]*u*v


# por curva: (nome, lado de dentro, zebra alta, larg.; recuo do muro de fora, antes e depois do meio da curva em m)
CURVAS = [("T1", -1, .085, 1.9, 12, 28, 45), ("T2", 1, .075, 2.4, 6, 28, 32), ("T3", -1, 0, .3, 6, 30, 26), ("T4", -1, .075, 2.4, 1.6, 22, 24), ("T5", 1, .07, 2.4, 3, 22, 24), ("T6", 1, .055, 1.2, 2.2, 16, 14), ("T7", -1, .055, 1.2, 2.5, 14, 16),
          ("T8", -1, .07, 1.4, 1.6, 16, 18), ("T9", -1, .07, 1.4, 3, 16, 20), ("T10", 1, .085, 1.9, 2.4, 24, 24), ("T11", -1, .065, 1.4, 2.4, 17, 16), ("T12", 1, .08, 1.8, 3, 17, 20), ("T13", -1, .085, 2.8, 9, 44, 46), ("T14", -1, 0, .3, 9, 26, 30)]      # T3 e T14 sem zebra; T13 com uma so, longa, por dentro do arco (foto e onboard de 2025)
# zebra do lado de fora na saida: (curva, comeco e fim em m depois do meio da curva, altura, largura); so onde o muro recua
SAIDA = [("T8", 8, 30, .05, 1.2), ("T9", 8, 32, .05, 1.2), ("T10", 10, 40, .06, 1.6), ("T12", 8, 32, .055, 1.4)]      # no onboard as saidas de T1 a T5, T13 e T14 nao tem zebra


def racing(q, n, lim, h=4.):
    """Linha de menor curvatura dentro da pista: minimos quadrados com limites, relinearizados sobre a linha anterior."""
    from scipy.optimize import lsq_linear
    from scipy.sparse import csr_matrix, vstack, identity
    N = len(q); I = np.round(np.linspace(0, N, round(N/h), endpoint=False)).astype(int); P, U, lm = q[I], n[I], lim[I]; m = len(I); i = np.arange(m); a = np.zeros(m)
    for w in range(12):
        X = P+a[:, None]*U; L = np.hypot(*(np.roll(X, -1, 0)-X).T); Lp = np.roll(L, 1); d = (L+Lp)/2; M = np.roll(X, -1, 0)-np.roll(X, 1, 0); M /= np.hypot(*M.T)[:, None]; nn = np.c_[-M[:, 1], M[:, 0]]; W = 1/np.sqrt(d)
        ca, cb, cc = W/Lp, -W*(1/L+1/Lp), W/L; g = lambda V, c: c*(nn*V).sum(1)                   # curvatura = componente normal da 2a derivada
        J = csr_matrix((np.r_[g(np.roll(U, 1, 0), ca), g(U, cb), g(np.roll(U, -1, 0), cc)], (np.r_[i, i, i], np.r_[(i-1) % m, i, (i+1) % m])), (m, m)); r = g(np.roll(P, 1, 0), ca)+g(P, cb)+g(np.roll(P, -1, 0), cc)
        x = lsq_linear(vstack([J, 2e-5*identity(m)]).tocsr(), np.r_[-r, np.zeros(m)], (-lm, lm), tol=1e-9, max_iter=80).x; p = x-a; a = a+p*(.6 if w < 4 else .9)
        if abs(p).max() < .03: break
    print("linha: passos", w+1, "ultima mudanca %.2f m" % abs(p).max()); return periodic(np.interp(np.arange(N), np.r_[I, N], np.r_[a, a[0]]), 10, 1.)


# Ondulacoes curtas (menos de 7 m), que a grade do laser nao pega: lugar citado pelos pilotos, altura ESTIMADA. O resto do asfalto sai do laser (rugas).
# (curva, desvio em m, comprimento da onda, quantas, altura em m, centro lateral, meia largura)
ONDAS = [("T1", 24, 5, 1, .016, 0, 9), ("T3", -6, 5.5, 2, .018, -2, 5), ("T9", 2, 6, 2, .014, -1.5, 5), ("T12", 6, 6, 2, .014, 1, 5), ("T14", 60, 6, 1, .014, 0, 9)]


FORCA = .7      # fracao da rugosidade medida usada fora do calombo: inteira, o piloto automatico escapa na saida da T10


def rugas(q, n, hw, off, road, ds, sg=(2., 1.2), minimo=2.5):
    """Asfalto de verdade: altura media dos pontos do laser em celulas de 1 x 1 m, menos o plano liso da pista. Vale so onde ha pontos dos dois lados da celula; some perto do meio-fio."""
    from scipy.ndimage import gaussian_filter as gf
    from scipy.spatial import cKDTree
    a = np.load(os.path.join(R, "data/raw", os.path.basename(D), "laser.npz")); m = a["c"] == 2; x = np.c_[a["x"][m], a["y"][m]].astype(float); z = a["z"][m].astype(float); d, k = cKDTree(q).query(x, distance_upper_bound=11); o = np.isfinite(d); x, z, k = x[o], z[o], k[o]
    l = ((x-q[k])*n[k]).sum(1); j = np.round(l-off[0]).astype(int); g = (j > 0) & (j < len(off)-1); f = k[g]*len(off)+j[g]; res = z[g]-(road[k[g], j[g]]+(l[g]-off[j[g]])*(road[k[g], j[g]+1]-road[k[g], j[g]])); b = abs(res) < .16
    c = np.bincount(f[b], minlength=road.size).reshape(road.shape).astype(float); h = np.bincount(f[b], res[b], minlength=road.size).reshape(road.shape); w = gf(c, sg, mode=("wrap", "nearest")); r = gf(h, sg, mode=("wrap", "nearest"))/np.maximum(w, 1e-3); tem = w > minimo; lon = gf(r*tem, (18, 0), mode=("wrap", "nearest"))/np.maximum(gf(tem*1., (18, 0), mode=("wrap", "nearest")), 1e-3); tem = gf(tem*1., (1.5, .7), mode=("wrap", "nearest"))**2      # peso macio: buraco nos dados nao vira degrau
    fade = np.clip((hw[:, None]-abs(off)[None]+.3)/1.2, 0, 1); return np.clip((r-lon)*tem, -.09, .09)*fade


# escape de pista de rua: a rua segue reto depois da curva, na mesma largura, ate os pneus na frente do concreto (foto aerea): curva, m antes do meio da curva onde a rua ainda e reta, m alem da borda de fora
RETO = [("T1", 45, 18, 9.), ("T4", 22, 13, 3.6), ("T8", 20, 22, 3.6), ("T10", 26, 22, 4.5)]      # ultimo numero: quanto a boca abre no lado da saida, pelo raio do meio-fio da esquina


def segue_reto(q, n, t, hw, ds, sT, lado, wr, wl):
    """Abre o muro de fora so no corredor da rua que segue reto. Devolve onde fica o fundo do corredor (curva, lado, de, ate em m do meio da curva)."""
    N = len(q); lt = np.arange(0, 35, .25); fundo = []
    for c, a, prof, boca in RETO:
        ic = int(round(sT[c]/ds)); i0 = (ic-int(a/ds)) % N; u, m, w = t[i0], n[i0], hw[i0]+.8; sg = -lado[c]; W = wl if sg > 0 else wr; I = (ic+np.arange(-int(a/ds), int(60/ds))) % N
        X = q[I][:, None]+n[I][:, None]*(sg*lt)[None, :, None]-q[i0]; al, la = X@u, X@m; j = np.clip(np.searchsorted(lt, hw[I]), 0, len(lt)-1); alc = al[np.arange(len(I)), j]; ap = (q[I]-q[i0])@u; borda = (ap+hw[I]*np.abs(n[I]@u)).max(); den = (la*sg < w) & (la*sg > -w-boca) & (al < borda+prof) & (n[I]@u*sg > .25)[:, None]
        den |= lt[None] < hw[I][:, None]+.8; k = np.where(den.all(1), len(lt)-1, (~den).argmax(1)-1); f = lt[k]; bom = f > hw[I]+2.; W[I] = np.where(bom, np.maximum(W[I], f), W[I]); g = np.flatnonzero(f > hw[I]+prof*.6)
        print("rua segue reto", c, "abre", int(bom.sum()), "m, fundo", (len(g) and ((g[0]-int(a/ds))*ds, (g[-1]-int(a/ds))*ds)), "alem da borda %.1f m" % (f-hw[I]).max()); fundo += [(c, int(sg > 0), float((g[0]-int(a/ds))*ds), float((g[-1]-int(a/ds))*ds))] if len(g) else []
    return fundo


# barreira de pneu na frente do muro de fora: (curva, 1 = esquerda, comeco e fim em m a partir do meio da curva); 0,75 m de fundura
PNEUS = (("T1", 1, -22, 44), ("T2", 0, -14, 34), ("T3", 1, -12, 28), ("T4", 1, -2, 9), ("T5", 0, -12, 22), ("T7", 1, -6, 14), ("T8", 1, 1, 9), ("T9", 1, -10, 18), ("T10", 0, 3, 13), ("T11", 1, -8, 12), ("T12", 0, -10, 22), ("T13", 1, -26, 44), ("T14", 1, -18, 30))


def ondas(ss, off, sT, L):
    Z = np.zeros((len(ss), len(off)))
    for c, d, w, m, h, lc, lw in ONDAS:                               # onda inclinada em relacao ao rumo: um lado do carro bate antes do outro
        x = (ss-sT[c]-d+L/2) % L-L/2; y = x[:, None]+.12*(off[None]-lc); j = (y > -w*.5) & (y < w*(m-.5)); Z += np.where(j, h*.5*(1+np.cos(2*np.pi*y/w)), 0)*np.exp(-((off[None]-lc)/lw)**4)
    return Z


def main():
    raw, w0, nm = linha(.5); marcos = {k: raw[i] for k, i in nm.items()}; ok = np.r_[True, np.hypot(*np.diff(raw, axis=0).T) > .01]; raw, w0 = raw[ok], w0[ok]; sr = np.r_[0, np.cumsum(np.hypot(*np.diff(np.vstack([raw, raw[:1]]), axis=0).T))]; q, L0 = resample(raw, 1.); q = periodic(q, 16, 1.); q, L = resample(q, 1.); ds = L/len(q); N = len(q)
    wd = periodic(np.interp(np.arange(N)/N*sr[-1], sr, np.r_[w0, w0[0]]), 30, ds, 2)       # largura pela distancia percorrida: o ponto mais perto no mapa pode ser de outra curva
    i1 = ((q-marcos["T1"])**2).sum(1).argmin(); s0 = i1-round(185/ds); q, wd = np.roll(q, -s0, 0), np.roll(wd, -s0); t, n, k = frame(q); k = periodic(k, 6, ds); ss = np.arange(N)*ds; hw = wd/2
    sT = {c: float(((q-p)**2).sum(1).argmin()*ds) for c, p in marcos.items()}; off = np.arange(-36., 36.01, 1.); X = q[:, None]+n[:, None]*off[None, :, None]; G = ground(X[..., 0], X[..., 1])
    m = abs(off)[None] < hw[:, None]+.5; w = m.astype(float)
    for _ in range(6):                                            # ajuste robusto: canteiro, muro e carro parado que o laser misturou num lado da pista perdem peso
        mz = (G*w).sum(1)/w.sum(1); mo = (off*w).sum(1)/w.sum(1); b = (((off-mo[:, None])*(G-mz[:, None]))*w).sum(1)/(((off-mo[:, None])**2)*w).sum(1)
        z = periodic(mz-b*mo, 26, ds, 4); b = np.clip(periodic(b, 40, ds, 4), -.05, .05); road = z[:, None]+b[:, None]*off; w = m/(1+((G-road)/.04)**2)
    res = (G-road)[m]
    st5 = lambda x: np.clip(x, 0, 1)**2*(3-2*np.clip(x, 0, 1)); dd = lambda a, c: (a-c+L/2) % L-L/2; pulse = lambda c, a, d, r: st5((dd(ss, c)+a)/r)*st5((d-dd(ss, c))/r)
    wr, wl = hw+.8, hw+.8; KB = np.zeros((N, 4)); KB[:, 2:] = .3
    for c, sg, h, wk, fora, a, d in CURVAS:
        s = sT[c]; e = int(sg > 0); p = pulse(s, a*.75, d*.75, 4); KB[:, e] = np.maximum(KB[:, e], h*p); on = (dd(ss, s) > -a*.75-3) & (dd(ss, s) < d*.75+3); KB[:, 2+e] = np.where(on, wk, KB[:, 2+e]); o = pulse(s, a+22, d+22, 22); i = pulse(s, a+6, d+6, 6)
        if sg > 0: wr = np.maximum(wr, hw+.8+(fora-.8)*o); wl = np.maximum(wl, hw+(wk+.7)*i)
        else: wl = np.maximum(wl, hw+.8+(fora-.8)*o); wr = np.maximum(wr, hw+(wk+.7)*i)
    lado = {c[0]: c[1] for c in CURVAS}
    for c, a, f, h, wk in SAIDA:
        sg = -lado[c]; e = int(sg > 0); x = dd(ss, sT[c]); p = st5((x-a)/5)*st5((f-x)/5); novo = h*p > KB[:, e]; KB[:, e] = np.where(novo, h*p, KB[:, e]); KB[:, 2+e] = np.where(novo, wk, KB[:, 2+e]); o = st5((x-a+14)/14)*st5((f+14-x)/14)
        if sg > 0: wl = np.maximum(wl, hw+(wk+.6)*o)
        else: wr = np.maximum(wr, hw+(wk+.6)*o)
    x = (ss-sT["T14"]) % L; reta = st5((x-70)/40)*st5(((sT["T1"]-sT["T14"]) % L-55-x)/40); wr = np.maximum(wr, hw+.8+1.7*reta)      # reta do aerodromo: o muro de dentro fica afastado, alem da faixa de borda da pista de pouso
    far = np.full((N, 2), 99.)
    for i in range(N):
        r = q-q[i]; al, la = r@t[i], r@n[i]; g = abs(ss-ss[i]); g = np.minimum(g, L-g) > 90
        for e, sg in enumerate((-1, 1)):
            c = g & (abs(al) < 4) & (la*sg > 0) & (la*sg < 70)
            if c.any(): far[i, e] = (la*sg)[c].min()/2
    gl_ = np.load(os.path.join(D, "laser_grade.npz")); C_ = float(gl_["c"]); lt = np.arange(0, 26, .5)      # recuo so ate o primeiro obstaculo fixo (predio, poste, tronco) visto pelo laser
    for e, W_ in ((-1, wr), (1, wl)):
        X_ = q[:, None]+n[:, None]*(e*lt)[None, :, None]; oc = gl_["alt"][(X_[..., 1]/C_).astype(int).clip(0, gl_["alt"].shape[0]-1), (X_[..., 0]/C_).astype(int).clip(0, gl_["alt"].shape[1]-1)] > 3.; oc &= lt[None] > hw[:, None]+2.; oc = oc & np.roll(oc, 1, 1); livre = np.where(oc.any(1), lt[oc.argmax(1)]-1.4, 99.); from scipy.ndimage import minimum_filter1d; W_[:] = np.minimum(W_, np.maximum(minimum_filter1d(livre, 7, mode="wrap"), hw+.8))
    wr, wl = periodic(wr, 10, ds, 2), periodic(wl, 10, ds, 2); wr, wl = np.maximum(wr, hw+.7), np.maximum(wl, hw+.7); segue_reto(q, n, t, hw, ds, sT, lado, wr, wl); print("recuo do muro de fora (m):", {c[0]: round(float((wr if c[1] > 0 else wl)[(abs(dd(ss, sT[c[0]])) < 30)].max()-hw[abs(dd(ss, sT[c[0]])) < 30].mean()), 1) for c in CURVAS}); assert (wr < far[:, 0]).all() and (wl < far[:, 1]).all(), "muros se cruzam"
    lar = np.where(off[None] < 0, wr[:, None], wl[:, None]); u = st5((abs(off)[None]-lar-.5)/6); aberto = (ss > sT["T13"]-90) | (ss < sT["T1"]+12); lar = np.where(aberto[:, None] & (off[None] < 0), hw[:, None]+2.5, lar); u = st5((abs(off)[None]-lar-.5)/6); Z = road*(1-u)+periodic(G, 14, ds, 2)*u; RG = FORCA*np.clip(rugas(q, n, hw, off, road, ds), -.05, .05); xb = dd(ss, sT["T3"]+135); pb = (st5((xb+45)/20)*st5((45-xb)/20))[:, None]; RG = RG*(1-pb)+rugas(q, n, hw, off, road, ds, (.9, .7), 1.)*pb;      # no calombo da segunda reta vale a medida menos filtrada
    Z = Z+(ondas(ss, off, sT, L)+RG)*(1-u); Zr = Z.min()      # reta: grama no nivel do terreno ate o muro do box
    x = dd(ss, sT["T3"]); cal = (x > 60) & (x < 230); jc = (off > 1) & (off < hw.min()); pior = np.abs(RG[:, jc]).max(1)*cal; ic = int(pior.argmax()); print(f"calombo da segunda reta: s {ss[ic]:.0f} ({x[ic]:.0f} m depois da T3), {RG[ic][jc].min()*100:.0f}..{RG[ic][jc].max()*100:.0f} cm na metade esquerda, {np.abs(RG[ic][(off < -1) & (off > -5)]).max()*100:.0f} cm na direita")
    xc = dd(ss, ss[ic]); foge = st5((xc+45)/30)*st5((45-xc)/30); a = T.racing(q, n, (hw-1.5)*(1-foge)+np.minimum(hw-1.5, .6)*foge, lim_dir=hw-1.5); lq = q+n*a[:, None]; lk = periodic(frame(lq)[2], 12, ds); slope = (np.roll(z, -1)-np.roll(z, 1))/(2*ds); v = speed(lk, ds, slope); org = np.array([*q.mean(0), Zr])
    # grama so onde existe perto da pista: entre a pista do aeroporto e os boxes, e por dentro/fora das curvas 13 e 14
    gr = np.maximum(wr-hw+1, 1.); gl = np.maximum(wl-hw+1, 1.); h = (dd(ss, sT["T13"]) > -20) & (dd(ss, sT["T14"]) < 25); gr = np.where(h, KB[:, 2]+.1, gr); gl = np.where(h, 1.5, gl)
    fr, fl = wr.copy(), wl.copy()                                     # para a fisica a parede comeca no pneu
    PN = np.zeros(N)
    for c, e, a_, b_ in PNEUS: x = dd(ss, sT[c]); m_ = (x > a_) & (x < b_); f_ = fl if e else fr; f_[m_] -= .95; PN = np.maximum(PN, m_*(2. if e else 1.))
    with open(os.path.join(R, "game/pistas/stpete/stpete.trk"), "wb") as f:
        f.write(b"TRK2"+struct.pack("<ii3f3d", N, len(off), ds, off[0], 1., *org)); f.write(struct.pack("<8f", 13., 13., .9, .9, 1, 0, 0, 0))
        f.write(np.c_[q-org[:2], -hw, hw].astype("<f4").tobytes()); f.write((Z-org[2]).astype("<f4").tobytes()); f.write(np.c_[a, v, fr-hw, fl-hw, gr, gl, KB, np.zeros(N), PN].astype("<f4").tobytes())
    np.savez(os.path.join(D, "pista.npz"), q=q-org[:2], n=n, t=t, k=k, Z=Z-org[2], off=off, wr=wr, wl=wl, far=far, line=a, KB=KB, gl=gl, gr=gr, ds=ds, org=org, hw=hw); json.dump({"L": L, "curvas": sT}, open(os.path.join(D, "curvas.json"), "w"), indent=1)
    tl = np.hypot(*(np.roll(lq, -1, 0)-lq).T); print(f"L {L:.0f} m, desnivel {np.ptp(z):.1f} m, rampa max {abs(slope).max()*100:.1f}%, inclinacao {b.min()*100:.1f}..{b.max()*100:.1f}%, resto do relevo {res.std()*100:.1f} cm, raio min {1/abs(k).max():.0f} m; volta prevista {np.sum(tl/v):.1f} s, {v.min()*3.6:.0f}-{v.max()*3.6:.0f} km/h")
    print({c: (round(s), round(v[np.arange(int(s/ds)-12, int(s/ds)+13) % N].min()*3.6)) for c, s in sT.items()})


if __name__ == "__main__": main()
