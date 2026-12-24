"""Tracado de St. Petersburg medido na foto aerea NAIP de 30 cm: vertices (pixel da foto), raio da curva (m) e largura (m).
Pixel -> metro local: x = 750+px*0,3, y = 1300-py*0,3 a partir do canto da extensao."""
import math, os, sys
import numpy as np
RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
V = [  # px, py, raio, largura depois do vertice, nome
    (812, 3540, 25, 13.5, "T1"), (812, 3085, 34, 14, "T2"), (600, 2972, 60, 15.5, ""), (443, 2835, 60, 15, ""), (353, 2700, 42, 13, "T3"), (353, 2270, 400, 13, ""),
    (361, 1404, 13, 12.5, "T4"), (632, 1390, 20, 12.5, "T5"), (636, 1270, 26, 11.5, "T6"), (556, 1160, 24, 10.5, "T7"), (590, 765, 12.5, 12, "T8"), (955, 752, 14, 11.5, "T9"), (890, 1300, 500, 11.5, ""), (862, 1735, 70, 11.5, ""),
    (1405, 2600, 13, 11, "T10"), (2225, 2370, 22, 11, "T11"), (2400, 2452, 20, 11.5, "T12"), (3017, 2122, 42, 14, "T13"), (3017, 2408, 25, 14.8, "T14")]      # reta do aerodromo: muro de fora a ~3,3 m da linha central da pista de pouso (onboard de 2025), por isso a pista fica quase toda do lado de dentro dela
px2m = lambda p: np.array([750+p[0]*.3, 1300-p[1]*.3]); m2px = lambda q: np.c_[(q[:, 0]-750)/.3, (1300-q[:, 1])/.3]


def linha(passo=.5):
    P = [px2m(v) for v in V]; n = len(P); out, w, nomes = [], [], {}
    def tang(i): a, b, c = P[i-1], P[i], P[(i+1) % n]; return V[i][2]/math.tan(math.acos(np.clip((a-b)@(c-b)/np.hypot(*(a-b))/np.hypot(*(c-b)), -1, 1))/2)
    tg = [tang(i) for i in range(n)]
    for i in range(n):
        a, b, c = P[i-1], P[i], P[(i+1) % n]; u, v = (a-b)/np.hypot(*(a-b)), (c-b)/np.hypot(*(c-b)); ang = math.acos(np.clip(u@v, -1, 1)); r = V[i][2]; d = r/math.tan(ang/2)
        for j, k_, t in ((i-1, i, d), (i, (i+1) % n, d)):              # a soma das tangentes de dois cantos vizinhos cabe no trecho entre eles
            f = .98*np.hypot(*(P[k_]-P[j]))/(tg[j]+tg[k_])
            if f < 1: d = min(d, t*f)
        r = d*math.tan(ang/2)
        o = b+(u+v)/np.hypot(*(u+v))*r/math.sin(ang/2); p0, p1 = b+u*d, b+v*d; a0 = math.atan2(*(p0-o)[::-1]); da = math.remainder(math.atan2(*(p1-o)[::-1])-a0, 2*math.pi); m = max(3, int(abs(da)*r/passo))
        if V[i][4]: nomes[V[i][4]] = len(out)+m//2
        for k in range(m+1): out.append(o+r*np.array([math.cos(a0+da*k/m), math.sin(a0+da*k/m)])); w.append(V[i-1][3]+(V[i][3]-V[i-1][3])*k/m)
    return np.array(out), np.array(w), nomes


def main():
    from PIL import Image, ImageDraw
    q, w, nm = linha(); L = np.hypot(*(np.roll(q, -1, 0)-q).T).sum(); print("comprimento %.0f m (publicado 2897)" % L); t = np.roll(q, -1, 0)-np.roll(q, 1, 0); t /= np.hypot(*t.T)[:, None]; n = np.c_[-t[:, 1], t[:, 0]]
    I = Image.open(os.path.join(RAIZ, "data/raw/stpete/foto_v.png")); W = Image.new("RGB", (3400, 4000)); W.paste(I, (0, 0)); [W.paste(Image.open(os.path.join(RAIZ, "data/raw/stpete/v_3_%d.png" % j)).convert("RGB"), (3000, 3000-1000*j)) for j in range(4)]; D = ImageDraw.Draw(W)
    for s, c in ((-1, "red"), (1, "cyan")): a = m2px(q+n*w[:, None]/2*s); D.line([tuple(p) for p in a]+[tuple(a[0])], fill=c, width=5)
    for k, i in nm.items(): D.text(tuple(m2px(q[i:i+1])[0]), k, fill="yellow", font_size=60)
    W.crop((200, 600, 3400, 3800)).resize((1600, 1600)).save(os.path.join(RAIZ, "build/tmp/tr.png")); W.save(os.path.join(RAIZ, "build/tmp/tr_grande.png"))


if __name__ == "__main__": main()
