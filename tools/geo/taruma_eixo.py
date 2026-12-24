"""Eixo limpo de Taruma: retas, arcos e transicoes ajustados ao eixo medido na foto (medidas.npz). A curvatura e livre, mas cada curva so vira para o seu lado
e a taxa de variacao muda em poucos pontos (regularizacao L1 da 2a diferenca), como numa pista projetada. Saida: data/taruma/eixo_limpo.npz. Uso: taruma_eixo.py [lambda]"""
import os, sys
import numpy as np
import scipy.sparse as sp
from scipy.sparse.linalg import spsolve
import bake_taruma as T
from bake_taruma import resample, frame

# trechos (s medido) e lado: +1 esquerda, -1 direita, 0 reta
LADOS = [(0, 40, 0), (40, 385, 1), (385, 470, 0), (470, 745, 1), (745, 775, 0), (775, 1075, -1), (1075, 1115, 0), (1115, 1350, 1), (1350, 1368, 0), (1368, 1560, -1), (1560, 1610, 0), (1610, 1965, -1), (1965, 1985, 0), (1985, 2600, 1), (2600, 3016, 0)]
H = 5.


def curvatura(X):
    L = np.hypot(*(np.roll(X, -1, 0)-X).T); Lp = np.roll(L, 1); d = (L+Lp)/2; M = np.roll(X, -1, 0)-np.roll(X, 1, 0); M /= np.hypot(*M.T)[:, None]; nn = np.c_[-M[:, 1], M[:, 0]]; ca, cb, cc = 1/(Lp*d), -(1/L+1/Lp)/d, 1/(L*d)
    return ((np.roll(X, 1, 0)*ca[:, None]+X*cb[:, None]+np.roll(X, -1, 0)*cc[:, None])*nn).sum(1), nn, ca, cb, cc


def ajusta(q, lam, voltas=60):
    """Variavel: deslocamento lateral de cada ponto. A curvatura e linear nele, entao cada volta e um sistema esparso; lado errado da curva e punido ate zerar."""
    P, L = resample(q, H); n = len(P); h = L/n; s = np.arange(n)*h; lado = np.zeros(n); U = frame(P)[1]; i = np.arange(n); a = np.zeros(n); wd = np.ones(n); wr = np.ones(n)
    for x, y, g in LADOS: lado[(s >= x) & (s < y)] = g
    D2 = sp.csr_matrix((np.r_[np.ones(n), -2*np.ones(n), np.ones(n)], (np.r_[i, i, i], np.r_[(i-1) % n, i, (i+1) % n])), (n, n))
    for it in range(voltas):
        X = P+a[:, None]*U; k, nn, ca, cb, cc = curvatura(X); g = lambda V, c: c*(nn*V).sum(1); J = sp.csr_matrix((np.r_[g(np.roll(U, 1, 0), ca), g(U, cb), g(np.roll(U, -1, 0), cc)], (np.r_[i, i, i], np.r_[(i-1) % n, i, (i+1) % n])), (n, n)); k0 = k-J@a
        ruim = np.where(lado == 0, 1., (k*lado < 0)*1.); w3 = (3e4*ruim)**2; w2 = (lam*1e3)**2*wd*1e-2; DJ = D2@J; A = sp.diags(wr)+DJ.T@sp.diags(w2)@DJ+J.T@sp.diags(w3)@J; b = -(DJ.T@(w2*(D2@k0)))-J.T@(w3*k0); z = spsolve(A.tocsc(), b); p = z-a; a = a+(.5 if it < 15 else .8)*p
        k = curvatura(P+a[:, None]*U)[0]; wd = 1/np.maximum(abs(D2@k)/3e-4, .03); wr = 1/(1+(a/1.)**2)
        if it > 20 and abs(p).max() < .01: break
    return P+a[:, None]*U, k, h, a, it+1, abs(p).max()


def main():
    lam = float(sys.argv[1]) if len(sys.argv) > 1 else 15.; q = np.load(os.path.join(T.D, "medidas.npz"))["q"]; Q, k, h, r, it, fe = ajusta(q, lam); s = np.arange(len(k))*h
    print("lambda %g: %d passos, ultima mudanca %.3f m, desvio do medido rms %.2f p95 %.2f max %.2f (s %.0f)" % (lam, it, fe, r.std(), np.percentile(abs(r), 95), abs(r).max(), s[abs(r).argmax()]))
    for a, b, g in LADOS:
        if g: m = (s >= a) & (s < b); i = np.flatnonzero(m); p = [(int(s[j]), int(1/abs(k[j]))) for j in i[1:-1] if abs(k[j]) > abs(k[j-1]) and abs(k[j]) >= abs(k[j+1]) and abs(k[j]) > 1/500]; print("  %d-%d %+d giro %.0f graus, raios (s, m) %s, desvio max %.2f" % (a, b, g, np.degrees(k[m].sum()*h), p, abs(r[i]).max()))
    from scipy.interpolate import splev, splprep
    t, _ = splprep(np.vstack([Q, Q[:1]]).T, s=0, per=1); fino, L = resample(np.array(splev(np.linspace(0, 1, 60001)[:-1], t)).T, 1.); np.savez(os.path.join(T.D, "eixo_limpo_%g.npz" % lam if len(sys.argv) > 2 else "eixo_limpo.npz") if len(sys.argv) <= 2 else os.path.join(T.R, "build/tmp/eixo_%g.npz" % lam), q=fino, k=k, h=h, r=r)


if __name__ == "__main__": main()
