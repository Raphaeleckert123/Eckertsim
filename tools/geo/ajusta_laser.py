"""Encaixa as retas do tracado nos meios-fios vistos pelo laser. Uso: ajusta_laser.py <pista>
Para cada trecho entre vertices procura, do meio para fora, o primeiro degrau que sobe (>= 6 cm em 0,5 m) de cada lado, ajusta uma reta robusta e imprime: afastamento do meio da rua no comeco e no fim, largura entre meios-fios e largura usada."""
import importlib, os, sys
import numpy as np
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(R, "tools/geo")); nome = sys.argv[1] if len(sys.argv) > 1 else ""


def mede(T):
    g = np.load(os.path.join(R, "data", nome, "laser_grade.npz")); C = float(g["c"]); ch, dist = g["chao"], g["dist"]; P = [T.px2m(v) for v in T.V]; n = len(P); out = []; off = np.arange(0, 16, .125)
    from scipy.ndimage import map_coordinates as mc
    pega = lambda a, q, o=1: mc(a.astype("f4"), [q[..., 1]/C-.5, q[..., 0]/C-.5], order=o, mode="nearest")
    for i in range(n):
        a, b = P[i], P[(i+1) % n]; L = np.hypot(*(b-a)); t = (b-a)/L; nn = np.array([-t[1], t[0]]); u = np.arange(min(14, .3*L), L-min(14, .3*L), .5); lados = []
        for e in (1, -1):
            q = a+t*u[:, None, None]+nn*e*off[None, :, None]; z = pega(ch, q); d = pega(dist, q, 0); z = np.apply_along_axis(lambda v: np.convolve(np.pad(v, 1, mode="edge"), np.ones(3)/3, "valid"), 0, z); s = z[:, 4:]-z[:, :-4]; cam = (s > .06) & (d[:, 2:-2] < .7) & (off[2:-2] > 1.2); tem = cam.any(1); o = np.where(tem, off[2:-2][cam.argmax(1)], np.nan); m = tem
            if m.sum() < max(12, .2*len(u)): lados.append(None); continue
            melhor = (0, 0, 0); r = np.random.default_rng(1); U, O = u[m], o[m]
            for _ in range(400):                                  # consenso: maior numero de pontos a menos de 25 cm da reta
                j, k = r.integers(0, len(U), 2)
                if abs(U[j]-U[k]) < .25*L: continue
                c1 = (O[j]-O[k])/(U[j]-U[k])
                if abs(c1) > .09: continue
                c0 = O[j]-c1*U[j]; v = (abs(O-c0-c1*U) < .25).sum()
                if v > melhor[0]: melhor = (v, c0, c1)
            v, c0, c1 = melhor
            if v < max(10, .12*len(u)): lados.append(None); continue
            k = abs(O-c0-c1*U) < .3; c1, c0 = np.polyfit(U[k], O[k], 1); lados.append((e*c0, e*(c0+c1*L), v/len(u)))
        out.append((i, L, lados))
    return out


if __name__ == "__main__":
    T = importlib.import_module(nome+"_tracado")
    for i, L, (e, d) in mede(T):
        v = T.V[i]; f = lambda x: "      --      " if x is None else f"{x[0]:5.1f}->{x[1]:5.1f} {x[2]:3.0%}"; r = f"{i:2d} {v[4]:4s} L {L:4.0f} larg {v[3]:4.1f} | esq {f(e)} | dir {f(d)}"
        if e and d: r += f" | meio {(e[0]+d[0])/2:5.1f}->{(e[1]+d[1])/2:5.1f}  rua {e[0]-d[0]:4.1f}->{e[1]-d[1]:4.1f}"
        print(r)
