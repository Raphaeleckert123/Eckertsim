"""Mede a pista no eixo novo (eixo.npz, pontos.npz de pista_laser.py) -> data/raw/pista.npz e imagem de conferencia."""
import os, sys, numpy as np
from scipy import ndimage as nd
from fetch import RAW
from pista_laser import DO, DS, O0, O1, OFF, SAFER_T, Eixo, altura_plano, crista, mapa, mediana, muro, plano, suave, trechos


class P: pass


def carrega():
    d = np.load(os.path.join(RAW, "pontos.npz")); e = np.load(os.path.join(RAW, "eixo.npz")); N = P(); N.s, N.l, N.z, N.i, N.c = (d[k].astype(float) for k in "slzic"); N.c = N.c.astype(int); N.L = float(e["L"]); return e["q"], N


def alturas(N, a, b, ext, n):
    """Malha n x OFF: plano + residuo medido. Na pista so ficam ondas > ~40 m; para dentro da linha branca a malha segue o terreno."""
    ds = N.L/n; g = (N.c == 2) & (N.l > O0-1) & (N.l < O1+1); s, l, z = N.s[g], N.l[g], N.z[g]; h = altura_plano(sub(N, g), a, b); f = .25; m = int((O1-O0+2)/f)+1; i = np.round(s/ds).astype(int) % n; j = np.round((l-O0+1)/f).astype(int).clip(0, m-1); q = i*m+j
    e = l-np.interp(s, np.arange(n)*ds, ext, period=N.L); lim = np.where((e > .35) & (l < 9), abs(h) < .12, True); W = np.bincount(q[lim], minlength=n*m).reshape(n, m).astype(float); V = np.bincount(q[lim], h[lim], n*m).reshape(n, m); lat = O0-1+np.arange(m)*f
    def conv(sg, sl): G = lambda A: nd.gaussian_filter(A, (sg, sl), mode=("wrap", "nearest")); w = G(W); return G(V), w
    R = None
    for sg, sl in ((5, 1.4), (6, 2.2), (9, 4), (14, 9), (30, 20)):        # onde ha poucos pontos (sob muro, sob gente nos boxes) usa janela maior
        v, w = conv(sg, sl); r = v/np.maximum(w, 1e-9); lim2 = .02; R = np.where(w > lim2, r, np.nan) if R is None else np.where(np.isnan(R) & (w > lim2), r, R)
    R = np.where(np.isnan(R), 0, R); return R, lat


def sub(N, g): k = P(); k.s, k.l, k.z, k.i, k.c, k.L = N.s[g], N.l[g], N.z[g], N.i[g], N.c[g], N.L; return k


def face(N, h, n, faixa, alto, lado, raio=6., minimo=5):
    """Face de um muro interno: faixa de l, faixa de altura, lado = -1 (face da pista) ou 1 (face de tras)."""
    ds = N.L/n; k = (N.l > faixa[0]) & (N.l < faixa[1]) & (h > alto[0]) & (h < alto[1]); s, l = N.s[k], N.l[k]; o = np.argsort(s); s, l = s[o], l[o]; s3 = np.r_[s-N.L, s, s+N.L]; m = len(s); r = np.full(n, np.nan)
    for q in range(n):
        a, b = np.searchsorted(s3, (q*ds-raio, q*ds+raio)); v = l[np.arange(a, b) % m]
        if len(v) >= minimo: r[q] = np.percentile(v, 8 if lado < 0 else 92)
    return r


# palpites (estacao, distancia do muro) lidos uma vez na faixa de brilho do laser; a posicao final vem da crista medida
LINHA = [(0, 15.2), (292, 14.9), (330, 15.3), (360, 15.8), (400, 16.4), (650, 16.7), (700, 14.7), (750, 15.04), (800, 15.05), (900, 14.8), (950, 15.8), (1000, 16.9), (1050, 16.44), (1250, 16.2), (1300, 14.3), (1350, 14.5), (1395, 15.), (1550, 15.05), (2350, 15.), (2400, 16.2), (2450, 15.85), (2650, 16.35), (2700, 15.1), (2750, 13.45), (2800, 14.5), (2950, 14.5), (3000, 16.3), (3050, 16.75), (3250, 16.7), (3300, 16.1), (3350, 14.2), (3400, 15.15), (3640, 15.4), (4073, 15.2)]
SEM = [(1405, 1505), (2235, 2272), (3645, 330)]                    # sem tinta: emendas da faixa de aquecimento e reta dos boxes (muro)
AUX = {"saida_box_c1": [(655, 22.3), (700, 20.0), (740, 20.3), (845, 20.2)], "aquec_c2": [(1015, 21.9), (1060, 21.9), (1112, 21.6)], "saida_c2": [(1405, 20.8), (1440, 18.7), (1500, 15.3)], "aquec_norte": [(2838, 20.0), (2900, 20.0), (2945, 19.9), (2975, 21.0)], "entrada_box": [(3282, 22.0), (3310, 20.8), (3345, 18.6), (3388, 15.6)], "box_faixa": [(3665, 20.7), (3860, 20.7), (4072, 20.7)], "box_faixa2": [(0, 20.7), (150, 20.7), (268, 20.6)], "box_vel": [(3665, 24.4), (3860, 24.5), (4072, 24.5)], "box_vel2": [(0, 24.4), (150, 24.1), (240, 24.0)]}


def segue(A, S, pts, meia=.75, custo=250, passo=.1):
    """Crista clara numa banda de +-meia em volta do palpite."""
    n, m = A.shape; j = (np.arange(m)+.5)*passo; p = np.interp(S, *np.array(pts, float).T); o = np.arange(-25, 26)*passo; G = np.stack([np.interp(p+x, j, np.zeros(m)) for x in o], 1); i = np.arange(n)[:, None]; u = (p[:, None]+o)/passo-.5; k = np.clip(np.floor(u).astype(int), 0, m-2); w = u-k; G = A[i, k]*(1-w)+A[i, k+1]*w
    l, f = crista(G, passo, 2.55-meia, 2.55+meia, custo); return p+l-2.55, f


def main():
    q, N = carrega(); n = len(q); ds = N.L/n; S = np.arange(n)*ds; st = lambda s: int(round(s/ds)) % n; dentro = lambda t: np.any([(S >= x) & (S <= y) if x <= y else (S >= x) | (S <= y) for x, y in t], 0)
    a, b = plano(N, n); h = altura_plano(N, a, b); ext, esp, ru = muro(N, h, n, np.full(n, -7.62)); ext, esp, ru = muro(N, h, n, ext); saf = trechos(esp > 1.12, ds, 20); print(f"muro externo {ext.min():+.2f} a {ext.max():+.2f} m do eixo, ruido {ru*100:.1f} cm; SAFER", [(round(x), round(y)) for x, y in saf])
    k = N.l > ext[np.round(N.s/ds).astype(int) % n]; A, w = mapa(sub(N, k), ext, n, 0, 37, .1, ss=2.5, sl=.8); lin, f = segue(A, S, LINHA); sem = dentro(SEM); fr = (f < 500) | sem; lin = np.interp(np.arange(n), np.flatnonzero(~fr), lin[~fr], period=n); m1 = face(N, h, n, (6., 9.8), (.6, 1.5), -1); m2 = face(N, h, n, (6., 10.4), (.35, 1.5), 1); tem = np.isfinite(m1); r = trechos(tem, ds, 8)[0]; mw = dentro([r]); cheio = lambda v: np.interp(np.arange(n), np.flatnonzero(np.isfinite(v)), v[np.isfinite(v)], period=n); m1 = suave(cheio(mediana(m1, 9)), 4); m2 = suave(cheio(mediana(np.where(mw, m2, np.nan), 12)), 6)
    lin = np.where(mw, m1-ext, lin); lin = suave(mediana(lin, 2), 2.5); print("muro da reta", [round(x) for x in r], "largura %.2f m, pista %.2f m" % (np.nanmedian((m2-m1)[mw]), np.nanmedian((m1-ext)[mw]))); print("largura muro -> linha: retas %.2f, curvas %.2f" % (np.median(lin[dentro([(1560, 2300)])]), np.median(lin[dentro([(400, 650), (1050, 1250), (2450, 2650), (3050, 3250)])])))
    # grama, zebra e asfalto por dentro da linha branca
    X = lambda x: A[np.arange(n), np.clip(((lin+x)/.1).astype(int), 0, A.shape[1]-1)]; I = suave(np.mean([X(x) for x in np.arange(1.05, 1.66, .1)], 0), 1.5); far = suave(np.mean([X(x) for x in np.arange(2.3, 3.1, .1)], 0), 1.5); zeb = (I > 9300) & (I < 16200) & (far > 17500) & ~mw; print("zebras:", [(round(x), round(y)) for x, y in trechos(zeb, ds, 25)]); print("grama colada na linha:", [(round(x), round(y)) for x, y in trechos((I > 16200) & ~mw, ds, 10)]); print("asfalto por dentro:", [(round(x), round(y)) for x, y in trechos((far < 13000) & ~mw, ds, 8)])
    aux = {}
    for nm, p in AUX.items(): e, fa = segue(A, S, p, .6, 200); i = np.arange(st(p[0][0]), st(p[-1][0])+1 if p[-1][0] < 4070 else n); aux[nm] = (i, ext[i]+suave(e[i], 2, False)); print("  %-14s %4.0f-%4.0f m, crista clara em %.0f%%" % (nm, S[i[0]], S[i[-1]], 100*(fa[i] > 300).mean()))
    np.savez(os.path.join(RAW, "medidas2.npz"), q=q, L=N.L, a=a, b=b, ext=ext, inn=ext+lin, esp=esp, A=A.astype("f4"), I=I, far=far, zeb=zeb, m1=m1, m2=m2, mw=mw, sem=sem, forca=f, **{"aux_"+k: np.c_[S[i], l] for k, (i, l) in aux.items()})


if __name__ == "__main__": main()
