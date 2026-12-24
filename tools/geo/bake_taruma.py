"""Gera game/data/taruma.trk (formato TRK2). Tracado: OpenStreetMap (ODbL). Relevo: Copernicus GLO-30.
ESTIMADOS por falta de dado publico: inclinacao lateral e posicao da linha de chegada."""
import json, os, struct, xml.etree.ElementTree as E
import bpy, numpy as np
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); D = os.path.join(R, "data/taruma")
LOOP = [112022834, 260695359, 260695312, 260695362, 260695315, 260695357, 260695325, 260695318, 260695358, 260695368, 260695352, 260695327, 260695361, 260695320, 260695350, 260695322, 260695376]
LAT0, LON0 = -30.0486, -51.0190; KY = 110850.; KX = 111320*np.cos(np.radians(LAT0)); WIDTH = 14.0
# Medidos em onboard de moto (R3, jul/2026), tempo -> distancia; erro tipico +-15 m. (inicio, fim, lado, altura, largura)
KERBS = [(70, 150, -1, .04, 1.2), (300, 420, 1, .13, .75), (555, 665, -1, .045, 1.7), (745, 832, 1, .05, 1.8), (1370, 1482, 1, .05, 1.8), (1530, 1590, -1, .04, 1.3), (1985, 2062, -1, .06, 1.7), (2108, 2165, 1, .045, 1.5), (2600, 2700, 1, .06, 1.6)]
BANKS = [(690, 900, 1, 1.8), (1560, 1835, 1, 3.), (1840, 1990, -1, 1.8), (2190, 2470, 1, 5.), (2690, 2865, 1, 4.)]
# Inclinacao lateral por curva, em %: + = lado esquerdo mais baixo. ESTIMADA (nenhuma fonte publica): curva apoiada onde o terreno ajuda, quase plana onde ele cai para fora.
CAMBER = [(0, .5), (250, .5), (360, 4.), (420, 4.), (520, 1), (680, 1), (740, 1.5), (860, 1.5), (930, 0), (1010, -1.5), (1150, -1.5), (1240, 0), (1350, 2), (1490, 2), (1540, 0), (1590, -1.5), (1660, -1.5), (1760, -1.), (1840, -3), (1890, -3), (1960, -3), (2005, -4), (2045, -4), (2120, 0), (2200, 1), (2390, 1), (2480, 1), (2580, 2.5), (2720, 2.5), (2820, 1), (3020, .5)]
ESC_R = [(0, 5.5), (150, 5), (230, 3.2), (400, 4.), (500, 5), (560, 8.5), (620, 7), (690, 4), (760, 3), (880, 3), (940, 4.5), (1000, 11), (1150, 11), (1230, 7), (1330, 4.5), (1430, 3.5), (1500, 2), (1545, 2.5), (1620, 7), (1750, 7), (1830, 12), (2070, 12), (2115, 6.5), (2300, 5.5), (2430, 5), (2530, 4), (2600, 2.6), (2710, 2.8), (2760, 6), (2830, 11), (2900, 7), (3020, 5.5)]
ESC_L = [(0, 12), (900, 12), (985, 9), (1050, 4.6), (1230, 4.6), (1330, 11), (1500, 12), (1790, 12), (1850, 5), (1960, 4), (2060, 4.5), (2130, 10), (3020, 12)]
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
def ground(x, y):
    """Relevo suave (B-spline cubica sobre o modelo de 30 m)."""
    global _G
    if _G is None: _G = smooth2(dem(), 1.1)
    j0, i0 = int((LAT0+31)*3600)-80, int((LON0+52)*3600)-80
    r = (np.asarray(y)/KY+LAT0+31)*3600-j0-.5+.5; c = (np.asarray(x)/KX+LON0+52)*3600-i0; r, c = np.clip(r, 2, _G.shape[0]-3.01), np.clip(c, 2, _G.shape[1]-3.01); j, i = r.astype(int), c.astype(int); t, u = r-j, c-i
    w = lambda t: ((1-t)**3/6, (3*t**3-6*t**2+4)/6, (3*(1-t)**3-6*(1-t)**2+4)/6, t**3/6); a, b = w(t), w(u)
    return sum(a[m]*b[n]*_G[j+m-1, i+n-1] for m in range(4) for n in range(4))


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


def main():
    W = osm(); line = [tuple(p) for p in W[LOOP[0]][0]]; gaps = []
    for w in LOOP[1:]: g = W[w][0]; gaps.append(float(np.hypot(*(g[0]-line[-1])))); line += [tuple(p) for p in g[int(gaps[-1] < .01):]]
    gaps.append(float(np.hypot(*np.subtract(line[0], line[-1])))); print("emendas (m)", np.round(gaps, 2)); raw = np.array(line[:-1] if gaps[-1] < .01 else line)
    fine, L0 = resample(raw, 1.); q = periodic(fine, 55, 1.); q, L = resample(q, 2.); ds = L/len(q); q = periodic(q, 45, ds)
    d = np.array([np.hypot(*(q-p).T).min() for p in raw]); print(f"OSM {L0:.0f} m, suavizado {L:.0f} m; desvio dos nos: medio {d.mean():.2f}, max {d.max():.2f} m")
    s0 = np.hypot(*(q-W[LOOP[0]][0][0]).T).argmin()-round(270/ds); q = np.roll(q, -s0, 0); t, n, k = frame(q)   # chegada ~270 m antes da curva 1 (E)
    off = np.arange(-28., 28.01, 1.); hw = WIDTH/2; z = periodic(ground(*q.T), 160, ds, 4); slope = (np.roll(z, -1)-np.roll(z, 1))/(2*ds)
    bank = periodic(np.interp(np.arange(len(q))*ds, *zip(*CAMBER))/100, 50, ds); X = q[:, None]+n[:, None]*off[None, :, None]
    G = ground(X[..., 0], X[..., 1]); road = z[:, None]-bank[:, None]*off; u = np.clip((abs(off)-hw-1.5)/11, 0, 1); u = u*u*(3-2*u); Z = road*(1-u)+G*u
    ss = np.arange(len(q))*ds; st5 = lambda x: np.clip(x, 0, 1)**2*(3-2*np.clip(x, 0, 1))
    pulse = lambda a, b, r: st5((ss-a)/r)*st5((b-ss)/r)
    for a_, b_, sg, H in BANKS:                                   # barrancos (onboard de moto): comecam a ~4 m do asfalto
        x = off*sg; Z = Z+pulse(a_, b_, 45)[:, None]*H*(st5((x-hw-3.5)/7.5)*st5((27.5-x)/6))
    KB = np.zeros((len(q), 4))                                    # altura d/e, largura d/e
    for a_, b_, sg, h, w in KERBS: p = pulse(a_, b_, 5); e = int(sg > 0); KB[:, e] = np.maximum(KB[:, e], h*p); KB[:, 2+e] = np.where((ss > a_-6) & (ss < b_+6), w, KB[:, 2+e])
    KB[:, 2:] = np.maximum(KB[:, 2:], .3)
    ap = lambda *p: np.interp(ss, *zip(*p))                       # asfalto a esquerda: reta colada no muro e saida dos boxes colada na zebra
    gl = np.maximum(np.where(ss > 1500, ap((0, 0), (2760, 0), (2850, 5), (2950, 4.6), (L, 4.6)), ap((0, 4.6), (283, 4.6), (296, 14), (440, 13), (520, 9), (625, 0), (L, 0))), np.where(KB[:, 1] > .003, KB[:, 3], .35)); gr = np.where(KB[:, 0] > .003, KB[:, 2], .35)
    far = np.full((len(q), 2), 99.)      # metade da distancia ate o trecho vizinho, por lado
    for i in range(len(q)):
        r = q-q[i]; al, la = r@t[i], r@n[i]; g = abs(ss-ss[i]); g = np.minimum(g, L-g) > 150
        for e, sg in enumerate((-1, 1)):
            c = g & (abs(al) < 6) & (la*sg > 0) & (la*sg < 70)
            if c.any(): far[i, e] = (la*sg)[c].min()/2
    lo = lambda f: np.min([np.roll(f, o) for o in range(-6, 7)], 0); wr, wl = hw+np.interp(ss, *zip(*ESC_R)), hw+np.interp(ss, *zip(*ESC_L))
    st = (ss > L-140) | (ss < 262); wl[(ss > L-70) | (ss < 285)] = 11.6; wl[(ss >= 285) & (ss < 560) | (ss > L-190) & (ss <= L-70)] = 23.  # reta: muro e boxes
    wr, wl = np.minimum(wr, lo(far[:, 0])-.25), np.minimum(wl, lo(far[:, 1])-.25); wr, wl = periodic(wr, 14, ds, 2), periodic(wl, 14, ds, 2)
    a = racing_line(q, n, hw-1.35); lq = q+n*a[:, None]; lk = periodic(frame(lq)[2], 25, ds); v = speed(lk, ds, slope); org = np.array([*q.mean(0), Z.min()])
    with open(os.path.join(R, "game/data/taruma.trk"), "wb") as f:
        f.write(b"TRK2"+struct.pack("<ii3f3d", len(q), len(off), ds, off[0], 1., *org)); f.write(struct.pack("<8f", 13., 13., .9, .9, 1, 0, 0, 0))
        f.write(np.c_[q-org[:2], np.full(len(q), -hw), np.full(len(q), hw)].astype("<f4").tobytes()); f.write((Z-org[2]).astype("<f4").tobytes()); f.write(np.c_[a, v, wr-hw, wl-hw, gr, gl, KB, np.zeros((len(q), 2))].astype("<f4").tobytes())
    np.savez(os.path.join(D, "pista.npz"), q=q-org[:2], n=n, t=t, k=k, Z=Z-org[2], off=off, wr=wr, wl=wl, far=lo(far.T.copy().T) if 0 else np.c_[lo(far[:, 0]), lo(far[:, 1])], line=a, KB=KB, gl=gl, ds=ds, org=org)
    json.dump({"org": org.tolist()}, open(os.path.join(D, "org.json"), "w"))
    print(f"desnivel {z.max()-z.min():.1f} m (publicado: 23 m), rampa max {abs(slope).max()*100:.1f}%  raio min {1/abs(k).max():.0f} m")
    tl = np.hypot(*(np.roll(lq, -1, 0)-lq).T); print(f"volta prevista {np.sum(tl/v):.1f} s, v {v.min()*3.6:.0f}-{v.max()*3.6:.0f} km/h")
    for w in LOOP:
        g, tg = W[w]; nm = tg.get("name")
        if nm: i = np.hypot(*(q-g[len(g)//2]).T).argmin(); j = np.arange(i-20, i+21) % len(q); print(f"  {nm:20s} s={i*ds:5.0f} raio {1/abs(k[j]).max():4.0f} m {'esq' if k[i] > 0 else 'dir'}  altura {z[i]-z.min():4.1f} m  {v[j].min()*3.6:.0f} km/h")


if __name__ == "__main__": main()
