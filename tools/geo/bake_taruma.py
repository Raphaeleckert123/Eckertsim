"""Gera game/data/taruma.trk (TRK2). Eixo, largura, zebras, barreiras e boxes medidos em foto aerea (taruma_tracado.py; a foto nao entra no jogo).
Relevo e inclinacao: terreno de 2,5 m da base cartografica 1:25.000 do RS (fetch_taruma_mdt.py), conferido com curvas de nivel, pontos cotados e carta do Exercito.
ESTIMADOS: altura das zebras. Longe da pista: Copernicus GLO-30 e OpenStreetMap (ODbL)."""
import json, os, struct, xml.etree.ElementTree as E
import sys, types
try: import bpy
except ImportError: sys.modules["bpy"] = bpy = types.ModuleType("bpy")
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); D = os.path.join(R, "data/taruma")
LOOP = [112022834, 260695359, 260695312, 260695362, 260695315, 260695357, 260695325, 260695318, 260695358, 260695368, 260695352, 260695327, 260695361, 260695320, 260695350, 260695322, 260695376]
LAT0, LON0 = -30.0486, -51.0190; KY = 110850.; KX = 111320*np.cos(np.radians(LAT0)); WIDTH = 14.0
# Medidos na foto aerea (metros a partir da chegada, erro tipico +-2 m). Zebras: (inicio, fim, lado, altura, largura); alturas ESTIMADAS em onboards de moto e do MC40.
KERBS = [(128, 252, 1, .13, .75), (306, 512, -1, .045, 1.5), (567, 638, 1, .05, 1.4), (680, 762, -1, .045, 1.5), (850, 880, -1, .04, 1.2), (897, 908, -1, .04, 1.2), (1145, 1300, 1, .05, 1.2), (1345, 1404, -1, .045, 1.6), (1567, 1590, 1, .04, 1.2), (1667, 1692, -1, .05, 1.2), (1742, 1767, 1, .04, 1.2),
         (1811, 1883, -1, .06, 1.4), (1913, 1993, 1, .045, 1.5), (2117, 2141, 1, .045, 1.3), (2299, 2325, -1, .04, 1.2), (2414, 2486, 1, .06, 1.4), (2574, 2642, -1, .05, 1.6)]
# Barreiras: (s, distancia ao eixo). 44 = fora do alcance (grama aberta ou barranco).
MURO_R = [(0, 18.6), (60, 19.6), (128, 20), (165, 21), (172, 25), (190, 26), (205, 28), (220, 33), (237, 33), (256, 28), (290, 27), (300, 27), (350, 23), (400, 17.5), (430, 13.2), (462, 10.6), (500, 10.6), (550, 11), (595, 15.4), (623, 23.5), (640, 44), (1130, 44), (1160, 20), (1176, 17), (1200, 18), (1240, 20), (1290, 14), (1330, 9.4), (1345, 10), (1370, 14), (1420, 16), (1468, 16), (1501, 13), (1530, 11), (1583, 11), (1665, 12), (1747, 11), (1780, 13), (1804, 18), (1840, 20), (1873, 17), (1905, 13), (1938, 11), (1985, 10.4), (2037, 11.2), (2136, 12), (2152, 15),
          (2185, 21.5), (2300, 19.5), (2325, 20), (2342, 15), (2360, 11), (2372, 9), (2444, 9), (2460, 12.5), (2480, 16), (2540, 16.6), (2590, 14), (2638, 13), (2660, 17), (2850, 17.3), (3014, 18.6)]
MURO_L = [(0, 22), (62, 24), (90, 26), (128, 18.4), (155, 15.6), (187, 14.4), (214, 14.8), (235, 20), (262, 24), (300, 24.3), (350, 22.6), (381, 21.8), (395, 44), (880, 44), (900, 22.5), (932, 14.4), (966, 12.9), (1000, 14), (1030, 17.5), (1063, 21), (1100, 44), (1406, 44), (1436, 25), (1468, 18.6), (1508, 16.7), (1550, 18), (1600, 21), (1622, 22), (1632, 44), (1752, 44), (1775, 27.5), (1793, 26), (1815, 30), (1835, 36), (1855, 40), (1880, 39), (1900, 38), (1930, 38), (1950, 44), (2085, 44), (2220, 23), (2330, 24), (2400, 44), (2500, 27), (2540, 19), (2580, 13), (2605, 10.6), (2640, 10.6), (2670, 12.4), (2700, 15.4), (2722, 18), (2740, 20), (2790, 20.5), (2815, 24), (2870, 21.8), (3014, 22)]
PNEUS_R = ((172, 466), (1110, 1176), (2305, 2372)); PNEUS_L = ((1740, 1830),); CERCA_VIVA_L = ((880, 1108), (1406, 1632), (2540, 2722)); CONCRETO_R = ((466, 628), (2640, 3014), (0, 172))
MURO_BOX = [(2766, 8.2), (2860, 8.4), (2905, 8.8), (3014, 9.), (35, 9.), (60, 8.7), (90, 8.4), (124, 7.7)]          # face do muro do lado da pista
ASF_L = [(0, 21), (62, 22), (100, 18.6), (128, 17.8), (155, 15.2), (187, 13.6), (214, 13.), (235, 12), (300, 10.6), (356, 9.4), (358, 0), (2690, 0), (2726, 10), (2755, 15.5), (2775, 18.5), (2800, 20), (3014, 21)]   # saida dos boxes colada na zebra da curva 1
ASF_R = [(0, 15.6), (121, 15.6), (123, 0), (2850, 0), (2866, 15), (3014, 15.6)]
VARIANTES = [([(891, -6), (897, -22), (904, -30), (912, -34), (922, -31), (930, -24), (952, -6)], 8), ([(2029, 6), (2043, 18), (2052, 25), (2062, 28), (2073, 25), (2086, 18), (2107, 6)], 11), ([(2402, 6), (2413, 18), (2424, 24), (2441, 26.5), (2456, 24.5), (2470, 19), (2493, 6)], 7)]
# Inclinacao lateral (inicio, fim, graus, transicao); + = sobe para a esquerda, entao curva a esquerda inclinada para dentro e negativa.
# 1, 2, Laco, Tala e 9: valores dados pelo usuario, que conhece a pista (projeto taruma_open_sim, 08/2026). 3, 5, 6 e 8: ESTIMADOS pela media do terreno na curva.
INCL = [(96, 352, -3., 55), (512, 696, -3., 45), (816, 974, .8, 50), (1142, 1330, -3., 50), (1356, 1464, 1.8, 45), (1646, 1750, 1., 45), (1780, 1930, 5., 42), (2034, 2268, -1., 60), (2368, 2570, -6., 58)]
MDT_D = (6., -7.)            # deslocamento do terreno em relacao a foto: curvas de nivel (2,-7), barrancos na foto (4,-5) e declive no leito (10,-8) concordam em +-4 m
XY = lambda la, lo: ((lo-LON0)*KX, (la-LAT0)*KY)


def osm():
    r = E.parse(os.path.join(D, "osm.xml")).getroot(); nd = {n.get("id"): XY(float(n.get("lat")), float(n.get("lon"))) for n in r.iter("node")}
    return {int(w.get("id")): (np.array([nd[x.get("ref")] for x in w.iter("nd") if x.get("ref") in nd]), {x.get("k"): x.get("v") for x in w.iter("tag")}) for w in r.iter("way")}


def dem():
    f = os.path.join(D, "dem.npy")
    if os.path.exists(f): return np.load(f)
    im = bpy.data.images.load(os.path.join(D, "glo30.tif")); im.colorspace_settings.name = "Non-Color"; w, h = im.size; a = np.empty(w*h*im.channels, "f4"); im.pixels.foreach_get(a)
    a = a.reshape(h, w, im.channels)[:, :, 0]; j = int((LAT0+31)*3600); i = int((LON0+52)*3600); a = a[j-80:j+80, i-80:i+80].astype(float); np.save(f, a); return a


def smooth2(a, s):
    r = int(3*s+1); k = np.exp(-.5*(np.arange(-r, r+1)/s)**2); k /= k.sum(); p = np.pad(a, r, "edge")
    return np.apply_along_axis(lambda v: np.convolve(v, k, "valid"), 1, np.apply_along_axis(lambda v: np.convolve(v, k, "valid"), 0, p))


_G = None
def longe(x, y):
    """Relevo suave (B-spline cubica sobre o modelo de 30 m)."""
    global _G
    if _G is None: _G = smooth2(dem(), 1.1)
    j0, i0 = int((LAT0+31)*3600)-80, int((LON0+52)*3600)-80
    r = (np.asarray(y)/KY+LAT0+31)*3600-j0-.5+.5; c = (np.asarray(x)/KX+LON0+52)*3600-i0; r, c = np.clip(r, 2, _G.shape[0]-3.01), np.clip(c, 2, _G.shape[1]-3.01); j, i = r.astype(int), c.astype(int); t, u = r-j, c-i
    w = lambda t: ((1-t)**3/6, (3*t**3-6*t**2+4)/6, (3*(1-t)**3-6*(1-t)**2+4)/6, t**3/6); a, b = w(t), w(u)
    return sum(a[m]*b[n]*_G[j+m-1, i+n-1] for m in range(4) for n in range(4))


_M = None
def ground(x, y):
    """Terreno oficial de 2,5 m (tools/geo/fetch_taruma_mdt.py) em volta do autodromo; fora dele, o modelo de 30 m."""
    global _M
    def bil(g, r, c): r, c = np.clip(r, 0, g.shape[0]-1.001), np.clip(c, 0, g.shape[1]-1.001); i, j = r.astype(int), c.astype(int); u, v = r-i, c-j; return (g[i, j]*(1-v)+g[i, j+1]*v)*(1-u)+(g[i+1, j]*(1-v)+g[i+1, j+1]*v)*u
    if _M is None:
        f = os.path.join(D, "mdt25_limpo.npy")
        if not os.path.exists(f):                                    # tira as faixas do arquivo original (precisa de scipy; o Blender so le o resultado)
            from scipy.ndimage import median_filter
            g = np.load(os.path.join(D, "mdt25.npy")).astype(float); m = median_filter(g, 5); np.save(f, smooth2(np.where(abs(g-m) > .12, m, g), .7).astype("f4"))
        g = np.load(f).astype(float); X, Y = np.meshgrid(np.arange(-1000., 1001, 100), np.arange(-900., 901, 100)); _M = g, float(np.median(bil(g, (Y+1000)/2.5, (X+1100)/2.5)-longe(X, Y)))
    x, y = np.asarray(x, float), np.asarray(y, float); w = np.clip(np.minimum(1080-abs(x), 980-abs(y))/150, 0, 1); w = w*w*(3-2*w)
    return bil(_M[0], (y+MDT_D[1]+1000)/2.5, (x+MDT_D[0]+1100)/2.5)*w+(longe(x, y)+_M[1])*(1-w)


def periodic(a, wl, ds, p=6):                                   # passa-baixa suave na distancia
    f = np.fft.rfftfreq(len(a), ds); return np.fft.irfft(np.fft.rfft(a, axis=0)/(1+(f*wl)**p).reshape(-1, *[1]*(a.ndim-1)), len(a), axis=0)


def resample(p, step):
    p = np.vstack([p, p[:1]]); s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; n = round(s[-1]/step); q = np.arange(n)*s[-1]/n; return np.c_[np.interp(q, s, p[:, 0]), np.interp(q, s, p[:, 1])], s[-1]


def frame(q):
    t = np.roll(q, -1, 0)-np.roll(q, 1, 0); t /= np.hypot(*t.T)[:, None]; n = np.c_[-t[:, 1], t[:, 0]]; h = np.unwrap(np.arctan2(t[:, 1], t[:, 0])); L = np.hypot(*(np.roll(q, -1, 0)-q).T)
    dh = np.angle(np.exp(1j*(np.roll(h, -1)-np.roll(h, 1)))); return t, n, dh/(L+np.roll(L, 1))


def racing_line(q, n, lim):
    """Minimiza a curvatura dentro da pista (Gauss-Seidel projetado) em passo de 6 m."""
    k = 3; P, U = q[::k], n[::k]; m = len(P); a = np.zeros(m)
    for w in range(1500):
        for c in range(3):                                       # atualizacao em cores, vetorizada
            X = P+a[:, None]*U; r = lambda o: np.roll(X, -o, 0); g = r(-2)-4*r(-1)+6*X-4*r(1)+r(2); d = (g*U).sum(1)/6; i = np.arange(m) % 3 == c; a[i] = np.clip(a[i]-d[i]*.9, -lim, lim)
    a = np.interp(np.arange(len(q)), np.r_[np.arange(m)*k, len(q)], np.r_[a, a[0]]); return periodic(a, 30, 2.)


def speed(k, ds, slope):
    """Perfil de velocidade com aero de circuito misto; 90% da aderencia do modelo de pneu."""
    M, CL, CD, MU, RHO, PW = 900, 4., 1.08, 1.55, 1.17, 470e3; G = 9.81; g_ = lambda v: MU*.86*(G+.5*RHO*CL*v*v/M); v = np.full(len(k), 85.)
    for _ in range(60): v = np.minimum(85, np.sqrt(g_(v)/np.maximum(abs(k), 1e-5)))
    for _ in range(2):
        for i in list(range(len(k)-1, -1, -1)):                   # freada
            j = (i+1) % len(k); u = v[j]; ay = u*u*abs(k[j]); ax = .72*np.sqrt(max(0, g_(u)**2-ay**2))+.5*RHO*CD*u*u/M; v[i] = min(v[i], np.sqrt(u*u+2*ax*ds))
        for i in range(len(k)):
            j = (i+1) % len(k); u = v[i]; ay = u*u*abs(k[i]); ax = min(.6*np.sqrt(max(0, g_(u)**2-ay**2)), PW/max(u, 20)/M)-.5*RHO*CD*u*u/M-G*slope[i]; v[j] = min(v[j], np.sqrt(max(25, u*u+2*ax*ds)))
    return v


def racing(q, n, lim, h=5.):
    """Linha de menor curvatura com limites: conjunto ativo primal-dual (sistemas de banda), relinearizado sobre a linha anterior."""
    from scipy.sparse import csr_matrix, identity
    from scipy.sparse.linalg import spsolve
    N = len(q); I = np.round(np.linspace(0, N, round(N/h), endpoint=False)).astype(int); P, U, lm = q[I], n[I], lim[I]; m = len(I); i = np.arange(m); a = np.zeros(m)
    for w in range(25):
        X = P+a[:, None]*U; L = np.hypot(*(np.roll(X, -1, 0)-X).T); Lp = np.roll(L, 1); d = (L+Lp)/2; M = np.roll(X, -1, 0)-np.roll(X, 1, 0); M /= np.hypot(*M.T)[:, None]; nn = np.c_[-M[:, 1], M[:, 0]]; W = 1/np.sqrt(d); ca, cb, cc = W/Lp, -W*(1/L+1/Lp), W/L; g = lambda V, c: c*(nn*V).sum(1)
        J = csr_matrix((np.r_[g(np.roll(U, 1, 0), ca), g(U, cb), g(np.roll(U, -1, 0), cc)], (np.r_[i, i, i], np.r_[(i-1) % m, i, (i+1) % m])), (m, m)); r = g(np.roll(P, 1, 0), ca)+g(P, cb)+g(np.roll(P, -1, 0), cc); H = (J.T@J+1e-9*identity(m)).tocsr(); f = -(J.T@r); at = np.zeros(m, int); x = a.copy()
        for _ in range(60):
            fr = at == 0; x = np.where(at > 0, lm, np.where(at < 0, -lm, 0.)); x[fr] = spsolve(H[fr][:, fr].tocsc(), (f-H@x)[fr]); mu = f-H@x; nv = np.where(fr, (x > lm).astype(int)-(x < -lm), np.where(mu*at > 0, at, 0))
            if (nv == at).all(): break
            at = nv
        x = np.clip(x, -lm, lm); p = x-a; a = a+p*(.6 if w < 4 else .85)
        if abs(p).max() < .03: break
    print("linha: passos", w+1, "ultima mudanca %.3f m" % abs(p).max()); return periodic(np.interp(np.arange(N), np.r_[I, N], np.r_[a, a[0]]), 10, 1.)


def main():
    from scipy.ndimage import gaussian_filter1d
    m = np.load(os.path.join(D, "medidas.npz")); q = np.load(os.path.join(D, "eixo_limpo.npz"))["q"]; m = {x: np.interp(np.arange(len(q))/len(q), np.arange(len(m[x]))/len(m[x]), m[x]) for x in ("l", "e")}; N = len(q); q, L = resample(q, 1.) if len(q) != round(N) else (q, float(np.hypot(*(np.roll(q, -1, 0)-q).T).sum())); N = len(q); ds = L/N; ss = np.arange(N)*ds; t, n, k = frame(q); k = periodic(k, 10, ds)
    ap = lambda T_: np.interp(ss, *zip(*sorted(T_)), period=L); st5 = lambda x: np.clip(x, 0, 1)**2*(3-2*np.clip(x, 0, 1)); pulse = lambda a, b, r: st5((ss-a)/r+.5)*st5((b-ss)/r+.5)
    hw = (m["l"]+m["e"])/2; hw = np.where((ss > 2715) | (ss < 60), 6.1, np.clip(hw, 5.4, 7.8)); hw = np.where((ss > 120) & (ss < 200), np.minimum(hw, 7.4), hw); hw = periodic(np.r_[[np.median(np.take(hw, range(i-7, i+8), mode="wrap")) for i in range(N)]], 80, ds, 2)      # abaixo de 80 m as duas bordas medidas na foto nao concordam (0,04 a 0,35): e ruido
    lc = np.arange(-5, 5.1, 1.); Zc = ground(*(q[:, None]+n[:, None]*lc[None, :, None]).transpose(2, 0, 1)); li = np.arange(3, 12.1, 1.); Zi = ground(*(q[:, None]+n[:, None]*li[None, :, None]).transpose(2, 0, 1)); wi = np.clip(pulse(385, 565, 40)+pulse(1295, 1490, 40), 0, 1)     # barranco externo colado na pista: usa o lado de dentro, plano
    z = periodic(np.median(Zc, 1)*(1-wi)+np.median(Zi, 1)*wi, 210, ds, 3)          # rampa longa de pista: o mapa tem degraus que o asfalto nao tem
    b = sum(np.tan(np.radians(g_))*pulse(a_, b_, tr) for a_, b_, g_, tr in INCL); b = periodic(b, 40, ds, 2)      # o terreno de 2,5 m mistura barranco e ondula dentro da curva; nao serve para a inclinacao
    off = np.arange(-44., 44.01, 1.); X = q[:, None]+n[:, None]*off[None, :, None]; G = ground(X[..., 0], X[..., 1]); road = z[:, None]+b[:, None]*off
    asl, asr = np.maximum(ap(ASF_L), hw), np.maximum(ap(ASF_R), hw); lar = np.where(off[None] < 0, asr[:, None], asl[:, None]); u = st5((abs(off)[None]-lar-1.)/8); Z = road*(1-u)+G*u
    KB = np.zeros((N, 4))
    for a_, b_, sg, h, w in KERBS: e = int(sg > 0); KB[:, e] = np.maximum(KB[:, e], h*pulse(a_, b_, 5)); KB[:, 2+e] = np.where((ss > a_-6) & (ss < b_+6), w, KB[:, 2+e])
    KB[:, 2:] = np.maximum(KB[:, 2:], .3); far = np.full((N, 2), 99.)
    for i in range(N):
        r = q-q[i]; al, la = r@t[i], r@n[i]; g = abs(ss-ss[i]); g = np.minimum(g, L-g) > 150
        for e, sg in enumerate((-1, 1)):
            c = g & (abs(al) < 6) & (la*sg > 0) & (la*sg < 70)
            if c.any(): far[i, e] = (la*sg)[c].min()/2
    lo = lambda f: np.min([np.roll(f, o) for o in range(-9, 10, 3)], 0); far = np.c_[lo(far[:, 0]), lo(far[:, 1])]; wr, wl = (np.maximum(periodic(np.minimum(np.minimum(ap(T_), 43.6), far[:, e]-.25), 12, ds, 2), hw+KB[:, 2+e]+.6) for e, T_ in enumerate((MURO_R, MURO_L))); bx = (ss >= 2766) | (ss <= 124); mid = np.where(bx, ap(MURO_BOX), 0)
    asl, asr = np.minimum(asl, wl), np.minimum(asr, wr); mask = (off[None] <= np.maximum(asl, hw+KB[:, 3])[:, None]+.3) & (off[None] >= -np.maximum(asr, hw+KB[:, 2])[:, None]-.3); SS, OO = np.meshgrid(ss, off, indexing="ij"); mv = np.zeros_like(mask)
    for V, w in VARIANTES:
        for (s0, l0), (s1, l1) in zip(V[:-1], V[1:]): dx, dy = s1-s0, l1-l0; f = np.clip(((SS-s0)*dx+(OO-l0)*dy)/(dx*dx+dy*dy), 0, 1); mv |= np.hypot(SS-s0-f*dx, OO-l0-f*dy) < w/2
    mask |= mv; gl, gr = np.maximum(asl-hw, np.where(KB[:, 1] > .003, KB[:, 3], .35)), np.maximum(asr-hw, np.where(KB[:, 0] > .003, KB[:, 2], .35))
    a = racing(q, n, hw-1.3); lq = q+n*a[:, None]; lk = periodic(frame(lq)[2], 14, ds); slope = (np.roll(z, -1)-np.roll(z, 1))/(2*ds); v = speed(lk, ds, slope); org = np.array([*q.mean(0), Z.min()])
    with open(os.path.join(R, "game/data/taruma.trk"), "wb") as f:
        f.write(b"TRK2"+struct.pack("<ii3f3d", N, len(off), ds, off[0], 1., *org)); f.write(struct.pack("<8f", 13., 13., .9, .9, 1, 1, 0, 0))
        f.write(np.c_[q-org[:2], -hw, hw].astype("<f4").tobytes()); f.write((Z-org[2]).astype("<f4").tobytes()); f.write(np.c_[a, v, wr-hw, wl-hw, gr, gl, KB, mid, np.zeros(N)].astype("<f4").tobytes()); f.write(mask.astype("u1").tobytes())
    np.savez(os.path.join(D, "pista.npz"), q=q-org[:2], n=n, t=t, k=k, Z=Z-org[2], off=off, wr=wr, wl=wl, far=far, line=a, KB=KB, gl=gl, gr=gr, hw=hw, mid=mid, mask=mask, var=mv, b=b, ds=ds, org=org); json.dump({"org": org.tolist()}, open(os.path.join(D, "org.json"), "w"))
    json.dump(org.tolist(), open(os.path.join(R, "game/data/taruma_org.json"), "w")); open(os.path.join(R, "game/data/taruma.box"), "w").write("via 0\ns_in 2570\ns_ent 2790\ns_volta 365\nlim0 2768\nlim1 122\nvlim 16.7\nvagas 20\nvaga0 2793\npasso 15.6\nlat_vaga 18.4\nlat_via 14.6\nsai_off 3.6\n")
    print(f"L {L:.0f} m (oficial 3016), desnivel {np.ptp(z):.1f} m, rampa {slope.min()*100:.1f}..{slope.max()*100:.1f}%, inclinacao {b.min()*100:.1f}..{b.max()*100:.1f}%, largura {2*hw.min():.1f}..{2*hw.max():.1f}, raio min {1/abs(k).max():.0f} m, muros {wr.min():.1f}/{wl.min():.1f}"); tl = np.hypot(*(np.roll(lq, -1, 0)-lq).T); print(f"volta prevista {np.sum(tl/v):.1f} s, v {v.min()*3.6:.0f}-{v.max()*3.6:.0f} km/h")


if __name__ == "__main__": main()
