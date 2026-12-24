"""Ajusta a geometria construtiva do oval (reta, transicao, arco, transicao) aos pontos medidos.
Cada curva: inicio, comprimento de entrada, arco, saida e curvatura; retas podem ter curvatura residual."""
import numpy as np


def curvature(p, s):
    k = np.zeros_like(s)
    for c in range(4):
        a, li, la, lo, kk = p[3+5*c:8+5*c]; li, lo = abs(li)+1, abs(lo)+1
        k += kk*np.interp(s, [a, a+li, a+li+la, a+li+la+lo], [0, 1, 1, 0])
    return k


def integrate(p, L, ds=1.0):
    n = int(round(L/ds)); h = L/n; s = np.arange(n+1)*h; k = curvature(p, s); th = p[2]+np.r_[0, np.cumsum((k[1:]+k[:-1])/2*h)]
    m = (th[1:]+th[:-1])/2; return s, np.c_[p[0]+np.r_[0, np.cumsum(np.cos(m)*h)], p[1]+np.r_[0, np.cumsum(np.sin(m)*h)]], th


def fit(q, w, verbose=True):
    """q: pontos do eixo medido (fechado), w: confianca 0..1. Devolve eixo fechado e residuos."""
    N = len(q); org = q.mean(0); q = q-org; L = np.hypot(*(np.roll(q, -1, 0)-q).T).sum(); ds = L/N
    t = np.roll(q, -3, 0)-np.roll(q, 3, 0); th = np.unwrap(np.arctan2(t[:, 1], t[:, 0])); k = np.gradient(th)/ds; k[[0, 1, -1, -2]] = 0
    kk = np.convolve(np.pad(k, 20, "wrap"), np.ones(41)/41, "valid"); on = kk > 1/550; e = np.flatnonzero(np.diff(on.astype(int))); st, en = e[on[e+1]]*ds, e[~on[e+1]]*ds
    if len(st) == len(en) and len(st) > 4 and st[0] < en[0]: g = en-st > 150; st, en = st[g], en[g]          # degraus do muro parecem curvas curtas
    if len(st) != 4 or len(en) != 4 or st[0] > en[0]: raise RuntimeError(f"esperava 4 curvas, achei {st} {en}")
    p = [q[0, 0], q[0, 1], np.arctan2(*(q[8]-q[0])[::-1])]
    for a, b in zip(st, en): p += [a-40, 90, b-a-100, 90, 1/257]
    p = np.r_[p, L]; idx = np.arange(0, N, 4); D, W = q[idx], w[idx]
    sc = np.r_[1, 1, .002, np.tile([5, 5, 5, 5, 2e-5], 4), 1]

    def res(p):
        s, x, h = integrate(p, p[-1]); i0 = (idx*ds/p[-1]*(len(s)-1)).astype(int); off = np.arange(-40, 41, 2); J = np.clip(i0[:, None]+off, 0, len(s)-1)
        j = J[np.arange(len(idx)), ((x[J]-D[:, None])**2).sum(2).argmin(1)]; n = np.c_[-np.sin(h[j]), np.cos(h[j])]
        r = ((D-x[j])*n).sum(1); return r, np.r_[(x[-1]-x[0])*8, (h[-1]-h[0]-2*np.pi)*4000]
    lam = 1e-2; r, c = res(p); cost = lambda r, c: (W*np.minimum(r*r, 2*.8*abs(r)-.64)).sum()+(c*c).sum()
    for it in range(40):
        rw = np.sqrt(W*np.minimum(1, .8/np.maximum(abs(r), 1e-9))); f0 = np.r_[r*rw, c]; J = np.empty((len(f0), len(p)))
        for i in range(len(p)):
            d = p.copy(); d[i] += sc[i]*.2; a, b = res(d); J[:, i] = (np.r_[a*rw, b]-f0)/.2
        A = J.T@J; g = J.T@f0; best = cost(r, c)
        for _ in range(6):
            q2 = p-sc*np.linalg.solve(A+lam*np.diag(np.diag(A)+1e-9), g); a, b = res(q2)
            if cost(a, b) < best: break
            lam *= 6
        else: break
        done = best-cost(a, b) < 1e-5*best; p, r, c, lam = q2, a, b, max(lam/5, 1e-7)
        if done: break
    s, x, h = integrate(p, p[-1])
    if verbose:
        print(f"ajuste: {it+1} iteracoes, desvio rms {np.sqrt((W*r*r).sum()/W.sum()):.2f} m, p95 {np.percentile(abs(r[W > .5]), 95):.2f} m, fecho {np.hypot(*(x[-1]-x[0])):.3f} m")
        for c_ in range(4): a, li, la, lo, kk = p[3+5*c_:8+5*c_]; print(f"  curva {c_+1}: raio {1/kk:.1f} m, entrada {abs(li)+1:.0f}, arco {la:.0f}, saida {abs(lo)+1:.0f} m")
    x = x-(x[-1]-x[0])*np.linspace(0, 1, len(x))[:, None]; return x[:-1]+org, r, idx
