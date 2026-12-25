"""Move os vertices do tracado ate a linha passar pelo meio da rua medido no laser (meio-fio dos dois lados). Uso: encaixa.py <pista> [grava]
Trechos sem os dois meios-fios (aeroporto, estacionamento, cruzamento) ficam como na foto. Imprime o erro antes e depois e quanto cada vertice andou."""
import importlib, os, re, sys
import numpy as np
from scipy.ndimage import map_coordinates as mc
from scipy.optimize import least_squares
from scipy.spatial import cKDTree
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(R, "tools/geo")); nome = sys.argv[1]; T = importlib.import_module(nome+"_tracado"); LARG = {"stpete": (11., 16.), "longbeach": (11.5, 20.5)}[nome]; C = .25
g = np.load(os.path.join(R, "data", nome, "laser_grade.npz")); ch, dist = g["chao"], g["dist"]; V0 = [tuple(v) for v in T.V]


def curva(xy):
    T.linha.__globals__["V"][:] = [(x, y, *v[2:]) for (x, y), v in zip(xy, V0)]; q, w, nm = T.linha(1.); ok = np.r_[True, np.hypot(*np.diff(q, axis=0).T) > .05]; q = q[ok]; s = np.r_[0, np.cumsum(np.hypot(*np.diff(np.vstack([q, q[:1]]), axis=0).T))]; u = np.arange(0, s[-1], 1.); a = np.vstack([q, q[:1]]); return np.c_[np.interp(u, s, a[:, 0]), np.interp(u, s, a[:, 1])], nm, q, w[ok]


def normal(q): t = np.roll(q, -1, 0)-np.roll(q, 1, 0); t /= np.hypot(*t.T)[:, None]; return np.c_[-t[:, 1], t[:, 0]]


def meios(q):
    n = normal(q); o = np.arange(0, 17, .125); L = []
    for e in (1, -1):
        X = q[:, None]+n[:, None]*(e*o)[None, :, None]; c = [X[..., 1]/C-.5, X[..., 0]/C-.5]; z = mc(ch, c, order=1, mode="nearest"); d = mc(dist.astype("f4"), c, order=0, mode="nearest"); z = np.stack([np.roll(z, k, 1) for k in (-1, 0, 1)]).mean(0); k = (z[:, 4:]-z[:, :-4] > .06) & (d[:, 2:-2] < .7) & (o[2:-2] > 1.); k[:, -3:] = False; L.append(np.where(k.any(1), o[2:-2][k.argmax(1)], np.nan))
    la = L[0]+L[1]; de = (L[0]-L[1])/2; ok = np.isfinite(la) & (la > LARG[0]) & (la < LARG[1]); f = np.zeros(len(q), bool)      # so vale onde a largura se repete nos vizinhos
    for i in np.flatnonzero(ok): j = np.arange(i-8, i+9) % len(q); m = ok[j] & (abs(la[j]-la[i]) < .7) & (abs(de[j]-de[i]) < .9); f[i] = m.sum() >= 8
    return q+n*np.nan_to_num(de)[:, None], la, f


xy = np.array([v[:2] for v in V0], float); esc = np.hypot(*(T.px2m((0, 0))-T.px2m((1, 0)))); ini = xy.copy()
for volta in range(4):
    q, *_ = curva(xy); M, la, f = meios(q); M = M[f]
    def res(p):
        c, *_ = curva(p.reshape(-1, 2)); n = normal(c); k = cKDTree(c).query(M)[1]; r = ((M-c[k])*n[k]).sum(1); r = np.sign(r)*np.sqrt(2*(np.sqrt(1+(r/.35)**2)-1)); return np.r_[r, (p-ini.ravel())*esc*.12]
    antes = np.median(abs(res(xy.ravel())[:len(M)])*.35); s = least_squares(res, xy.ravel(), diff_step=2e-4, max_nfev=8); xy = s.x.reshape(-1, 2); print(f"volta {volta}: {len(M)} estacoes medidas, erro mediano {antes:.2f} -> {np.median(abs(s.fun[:len(M)])*.35):.2f} m")
q, nm, raw, w = curva(xy); M, la, f = meios(q); print("comprimento", len(q)); s0 = np.hypot(*(xy-ini).T)*esc; txt = []
cv = cKDTree(q); vi = [cv.query(T.px2m(p))[1] for p in xy]
for i, (p, v) in enumerate(zip(xy, V0)):
    a, b = vi[i], vi[(i+1) % len(vi)]; j = np.arange(a, b if b > a else b+len(q)) % len(q); m = la[j][f[j]]; ml = np.median(m) if len(m) > max(8, .15*len(j)) else np.nan; print(f"{i:2d} {v[4]:4s} andou {s0[i]:4.1f} m -> ({p[0]:.0f}, {p[1]:.0f}) | rua {ml:5.1f}  pista usada {v[3]}"); txt.append((round(p[0]), round(p[1]), v[2], v[3], v[4]))
if "grava" in sys.argv: open(os.path.join(R, "build/tmp", nome+"_V.txt"), "w").write(",\n".join(map(repr, txt)))
