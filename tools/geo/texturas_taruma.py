"""Texturas de Taruma, todas sinteticas -> game/textures/tar_*.png. So a posicao das marcas (linha, freadas, brita) vem das medidas."""
import os, sys, numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bake_taruma as T
OUT = os.path.join(T.R, "game/textures"); rng = np.random.default_rng(11)
def grava(n, a): Image.fromarray(np.clip(np.asarray(a)*255+.5, 0, 255).astype("u1")).save(os.path.join(OUT, n+".png"))
def ruido(h, w, f, s=0):                                      # ruido ciclico com corte em f ciclos
    r = np.random.default_rng(s); q = np.hypot(np.fft.fftfreq(h)[:, None]*h, np.fft.rfftfreq(w)[None]*w*h/w); x = np.fft.irfft2(np.fft.rfft2(r.standard_normal((h, w)))*np.exp(-(q/f)**2), (h, w)); return x/x.std()
def normal(h, k):
    gx = (np.roll(h, -1, 1)-np.roll(h, 1, 1))*k; gy = (np.roll(h, -1, 0)-np.roll(h, 1, 0))*k; n = np.dstack([-gx, gy, np.ones_like(h)]); return n/np.linalg.norm(n, axis=2)[..., None]*.5+.5


def pedras(n, m, r0, r1, s):                                  # pedrinhas (celulas de Voronoi ciclicas): altura e tom de cada uma
    from scipy.spatial import cKDTree
    r = np.random.default_rng(s); p = r.uniform(0, n, (m, 2)); t = cKDTree(p, boxsize=n); g = np.stack(np.meshgrid(np.arange(n), np.arange(n), indexing="ij"), -1).reshape(-1, 2)+.01; d, i = t.query(g, k=2, workers=-1); raio = r.uniform(r0, r1, m)
    alt = np.clip((d[:, 1]-d[:, 0])/raio[i[:, 0]], 0, 1).reshape(n, n); return np.sqrt(alt), r.random(m)[i[:, 0]].reshape(n, n)


def asfalto():                                                # 2 m por ladrilho, 2 mm por ponto
    a, t = pedras(1024, 34000, 1.6, 3.6, 1); f = ruido(1024, 1024, 300, 2); g = ruido(1024, 1024, 9, 3); h = nd.gaussian_filter(a*(.5+.5*t), .6, mode="wrap")
    c = .40+.30*(t-.5)*a-.20*(1-a)+.03*f+.008*g; claro = (t > .95)*a; c += .22*claro; grava("tar_asf", np.dstack([c*1.015, c, c*.975])); grava("tar_asf_n", normal(h, 1.5))


def mapa_pista():
    """Por posicao na volta (2 m) e afastamento (-9..9 m): R borracha da linha, G marcas de freada, B poeira."""
    d = np.load(os.path.join(T.D, "pista.npz")); a, k, hw, KB = d["line"], d["k"], d["hw"], d["KB"]; N = len(a); ds = float(d["ds"]); n, m = 2048, 256; i = (np.arange(n)*N/n).astype(int); y = np.linspace(-9, 9, m)
    vm = np.minimum(np.sqrt(13./np.maximum(abs(nd.gaussian_filter1d(k, 12, mode="wrap")), 1e-4)), 62); v = vm.copy()
    for _ in range(2):
        for j in range(N-1, -1, -1): v[j] = min(v[j], np.sqrt(v[(j+1) % N]**2+2*8.5*ds))
        for j in range(N): v[j] = min(v[j], np.sqrt(v[j-1]**2+2*3.2*ds))
    fr = nd.gaussian_filter1d(np.clip((np.roll(v, 1)**2-v**2)/(2*ds)/8., 0, 1), 8, mode="wrap"); X = y[None]-a[i][:, None]; lat = nd.gaussian_filter1d(np.minimum(abs(k)*v*v/13, 1), 10, mode="wrap")
    R_ = (np.exp(-((X-.72)/.55)**2)+np.exp(-((X+.72)/.55)**2))*.55+.6*np.exp(-(X/2.1)**2); R_ *= (.45+.35*fr[i]+.35*lat[i])[:, None]; G = np.zeros((n, m)); r = np.random.default_rng(5)
    zonas = np.flatnonzero(fr[i] > .35); 
    for _ in range(150):                                      # pares de risco de pneu, na freada e na saida
        j = r.choice(zonas); c = a[i[j]]+r.normal(0, 1.3); L = int(r.uniform(6, 34)/(N*ds/n)); q = r.uniform(.25, .9); de = r.normal(0, .012)
        for b in (-.74, .74):
            if r.random() < .25: continue
            for e in range(L): G[(j+e) % n] = np.maximum(G[(j+e) % n], q*np.sin(np.pi*(e+1)/(L+1))**.5*np.exp(-((y-(a[i[(j+e) % n]]-a[i[j]]+c+b+de*e))/.085)**4))
    fora = np.clip(1-(hw[i][:, None]-abs(y)[None])/2.2, 0, 1)**2; po = nd.gaussian_filter(r.standard_normal((n, m)), (5, 5), mode="wrap"); po /= po.std(); sg = np.where(y > 0, 1, 0); kz = KB[i][:, :2] > 0; kz = nd.maximum_filter1d(kz.astype(float), 25, axis=0, mode="wrap"); kz = nd.gaussian_filter1d(kz, 8, axis=0, mode="wrap")[:, sg]; B = np.clip(fora*(.35+.75*kz)*(1+.45*po)*(1-.8*np.clip(R_, 0, 1)), 0, 1)
    grava("tar_pista", np.dstack([R_, G, B]).transpose(1, 0, 2)); s = np.arange(N)*ds; print("freadas em", [int(s[p]) for p in np.flatnonzero((fr > .35) & (np.roll(fr, 1) <= .35))])


def remendos():
    """16 x 16 m: R trinca selada com betume, G tom de emenda e remendo, B trinca aberta (couro de jacare e fissura comprida)."""
    from scipy.spatial import cKDTree
    n = 2048; r = np.random.default_rng(8); im = Image.new("L", (n, n)); D = ImageDraw.Draw(im); px = n/16
    for _ in range(9):
        x, y, a = r.uniform(0, n), r.uniform(0, n), r.choice([0, np.pi/2])+r.normal(0, .25); p = [(x, y)]
        for _ in range(int(r.uniform(12, 50))): a += r.normal(0, .28); x += np.cos(a)*px*.3; y += np.sin(a)*px*.3; p.append((x, y))
        for ox in (-n, 0, n):
            for oy in (-n, 0, n): D.line([(u+ox, w+oy) for u, w in p], fill=int(r.uniform(150, 255)), width=int(r.uniform(3, 6)), joint="curve")
    G = np.full((n, n), .5)
    for _ in range(5): x, y, w, h = r.uniform(.05, .75, 2).tolist()+[r.uniform(.05, .2), r.uniform(.04, .1)]; G[int(y*n):int((y+h)*n), int(x*n):int((x+w)*n)] += r.choice([-.28, -.2, .16])
    R_ = nd.gaussian_filter(np.array(im)/255., 1.); dx, dy = ruido(n, n, 40, 41)*5, ruido(n, n, 40, 42)*5; Y, X = np.mgrid[:n, :n]; g = np.c_[((Y+dy) % n).ravel(), ((X+dx) % n).ravel()]; T_ = np.zeros((n, n))
    for m_, larg, s_ in ((900, 1.5, 1), (26, 1.9, 2)):
        d_, _ = cKDTree(r.uniform(0, n, (m_, 2)), boxsize=n).query(g, k=2, workers=-1); e = np.clip(1.6-(d_[:, 1]-d_[:, 0]).reshape(n, n)/larg/1.4, 0, 1); area = np.clip(ruido(n, n, 3.2, 50+s_)*1.6-(1.15 if s_ == 1 else -.35), 0, 1)*np.clip(ruido(n, n, 60, 60+s_)*.6+.8, 0, 1); T_ = np.maximum(T_, e*area)
    grava("tar_remendo", np.dstack([R_, nd.gaussian_filter(G, 1.5), T_]))


def zebra():                                                  # quatro blocos branco/vermelho (9,6 m) por 4 m
    h, w = 512, 2048; x = np.arange(w)/w*4 % 1; br = np.broadcast_to((x > .42)*1., (h, w)); g = ruido(h, w, 26, 1); f = ruido(h, w, 230, 2); falha = np.clip((f*.55+g*.8-.95)*2.2, 0, 1); risco = np.clip(nd.gaussian_filter(rng.standard_normal((h, w)), (2.2, 60), mode="wrap")*18-.5, 0, 1)
    c = np.where(br[..., None] > .5, (.76, .745, .71), (.56, .085, .06))*(1+.05*g+.05*f)[..., None]; conc = np.array((.36, .345, .32))*(1+.12*f)[..., None]; c = c*(1-falha[..., None]*.8)+conc*falha[..., None]*.8; c *= (1-.62*risco)[..., None]; c = c*(1-.16*np.clip(g, 0, 1)[..., None])+np.array((.30, .17, .10))*.16*np.clip(g, 0, 1)[..., None]; grava("tar_zebra", c)


def concreto():                                               # placas de 4 m, 8 x 2 m
    h, w = 512, 2048; x = np.arange(w)[None]/w*8; y = np.arange(h)[:, None]/h*2; g = ruido(h, w, 7, 4); f = ruido(h, w, 200, 5); esc = nd.gaussian_filter(rng.standard_normal((h, w)), (70, 3), mode="wrap"); esc = np.clip(esc/esc.std()-.3, 0, 2)
    c = .60+.035*g+.022*f-.06*esc*np.clip(y/2+.1, 0, 1); junta = np.exp(-((x % 4-2)/.012)**2); c *= 1-.65*junta; pe = np.exp(-(2-y)/.22); C = np.dstack([c*1.01, c, c*.95]); C = C*(1-.6*pe[..., None])+np.array((.33, .20, .13))*.6*pe[..., None]; ra = np.clip(nd.gaussian_filter(rng.standard_normal((h, w)), (1.4, 90), mode="wrap")*25-1.7, 0, 1)*((y > 1.2) & (y < 1.8)); C *= (1-.7*ra)[..., None]; grava("tar_muro", C)
    s = ruido(512, 512, 60, 9); grava("tar_brita_n", normal(pedras(1024, 7000, 4, 10, 6)[0], 2.2)); a, t = pedras(1024, 7000, 4, 10, 6); k = (.62+.42*(t-.5))*(.45+.55*a); grava("tar_brita", np.dstack([k*1.05, k*.95, k*.80]))


def pneus():                                                  # 4 x 1 m: seis pneus de largura, quatro de altura
    h, w = 512, 2048; x = np.arange(w)[None]/w*6 % 1*2-1; y = np.arange(h)[:, None]/h*4 % 1*2-1; al = np.sqrt(np.clip(1-x**2*.97, 0, 1))*np.clip(1-abs(y)**6, 0, 1)**.5; r = np.random.default_rng(3); tom = np.kron(r.uniform(.78, 1.1, (4, 6)), np.ones((h//4, w//6+1)))[:, :w]; f = ruido(h, w, 160, 7); g = ruido(h, w, 14, 8)
    cor = np.where((np.arange(w)[None, :, None]//(w//2)) == 0, (.50, .055, .04), (.72, .71, .67))*tom[..., None]; gasto = np.clip(f*.5+g*.6-.7, 0, 1)[..., None]; cor = cor*(1-gasto*.75)+np.array((.05, .05, .05))*gasto*.75; cor = cor*(.10+.90*np.clip(al*1.3, 0, 1)**1.4)[..., None]; grava("tar_pneu", cor); hh = np.sqrt(np.clip(1-x**2, 0, 1))*np.clip(1-abs(y)**4, 0, 1)**.5*np.ones((h, w)); grava("tar_pneu_n", normal(nd.gaussian_filter(hh, 1.5)*26, .5))


def brita():                                                  # caixa de brita na malha do chao, 0,5 m por ponto
    d = np.load(os.path.join(T.D, "pista.npz")); q = d["q"]+d["org"][:2]; im = Image.new("L", (2240*2, 1960*2)); D = ImageDraw.Draw(im)
    for V in T.BRITA:
        V = np.array(V, float); p = np.concatenate([np.linspace(a, b, 30, endpoint=False) for a, b in zip(V, np.roll(V, -1, 0))]); i = np.round(p[:, 0]/float(d["ds"])).astype(int) % len(q); g = q[i]+d["n"][i]*p[:, 1:]; D.polygon([((x+560)*4, (460-y)*4) for x, y in g], fill=255)
    im.resize((2240, 1960), Image.BOX).save(os.path.join(OUT, "tar_caixa.png"))


def folhas():
    """Quatro ramos (512 cada): eucalipto, pinus, copa larga, arbusto. O galho nasce embaixo, no meio."""
    q, SS = 512, 3; A = np.zeros((q, 4*q, 4)); r = np.random.default_rng(21)
    def folha(D, x, y, a, L, w, c):
        t = np.linspace(0, 1, 9); m = w*np.sin(np.pi*t**.8); cur = .25*L*(t-.5)**2; ca, sa = np.cos(a), np.sin(a); pt = [(L*u, s_+k) for u, s_, k in zip(t, m, cur)]+[(L*u, -s_+k) for u, s_, k in zip(t[::-1], m[::-1], cur[::-1])]; D.polygon([(x+ca*u-sa*v, y+sa*u+ca*v) for u, v in pt], fill=c)
    pal = [((94, 112, 72), .22), ((58, 82, 44), .2), ((62, 92, 34), .28), ((78, 100, 44), .28)]
    for e in range(4):
        n = q*SS; im = Image.new("RGBA", (n, n)); D = ImageDraw.Draw(im); base, var = np.array(pal[e][0]), pal[e][1]; ramos = []
        def ramo(x, y, a, L, nivel):
            k = 14; p = [(x, y)]
            for _ in range(k): a += r.normal(0, .07)+(0. if e == 1 else .012*np.cos(a)); x += np.cos(a)*L/k; y += np.sin(a)*L/k; p.append((x, y)); ramos.append((x, y, a, nivel))
            D.line(p, fill=(74, 58, 42, 255), width=int((7, 4, 3)[nivel]*SS*.6))
            if nivel < 2:
                for j in range(3, k, 2 if nivel == 0 else 3): ramo(*p[j], a+r.choice([-1, 1])*r.uniform(.5, 1.05), L*(.52 if nivel == 0 else .45)*(1.1-j/k*.6), nivel+1)
        ramo(n/2, n*.985, -np.pi/2, n*.74, 0); o = [c for c in ramos if c[3] > 0 or c[1] < n*.72]; 
        nf = (900, 0, 1500, 1700)[e]
        if e == 1:
            for x, y, a, nv in o:                              # tufos de agulhas compridas
                for _ in range(26): b = a+r.normal(0, .75); L = r.uniform(34, 62)*SS; c = np.clip(base*(1+var*r.normal()), 0, 255).astype(int); D.line([(x, y), (x+np.cos(b)*L, y+np.sin(b)*L+.05*L)], fill=(*c, 255), width=int(1.5*SS))
        for _ in range(nf):
            x, y, a, nv = o[r.integers(len(o))]; pr = r.uniform(0, 1); c = np.clip(base*(.62+.62*pr)*(1+var*.5*r.normal(size=3)*(1, .7, 1)), 0, 255).astype(int)
            if e == 0: folha(D, x, y, np.pi/2+r.normal(0, .55), r.uniform(44, 74)*SS, r.uniform(3.6, 5.6)*SS, (*c, 255))
            else: folha(D, x+r.normal(0, 7)*SS, y+r.normal(0, 7)*SS, a+r.normal(0, 1.), r.uniform(17, 29)*SS*(1 if e == 2 else .8), r.uniform(5, 8.5)*SS*(1 if e == 2 else .75), (*c, 255))
        f = np.array(im).astype(float)/255; f[..., :3] *= f[..., 3:]; f = f.reshape(q, SS, q, SS, 4).mean((1, 3)); al = f[..., 3:]; m = f[..., :3].sum((0, 1))/al.sum(); f[..., :3] = np.where(al > .02, f[..., :3]/np.maximum(al, .02), m); f[:3] = f[-1:, :, :]*0; f[:, :3, 3] = f[:, -3:, 3] = 0; f[:3, :, :3] = m; A[:, e*q:(e+1)*q] = f; print("ramo", e, "cobre %.0f%%" % (al.mean()*100))
    grava("tar_folhas", A)


def casca():                                                  # metade esquerda eucalipto (lisa, manchada), direita casca grossa
    h, w = 1024, 512; f = ruido(h, w, 120, 31); g = ruido(h, w, 6, 32); v = nd.gaussian_filter(np.random.default_rng(33).standard_normal((h, w)), (26, 3), mode="wrap"); v /= v.std(); man = np.clip(g*1.4+.3*v, -1, 1)[..., None]; a = np.array((.50, .45, .38))*(1-man*.5+.5*man*0)+np.array((.12, .06, .02))*man; a = a*(1+.05*f+.08*v)[..., None]; s = np.clip(v*.6+f*.2, -1.2, 1.2)[..., None]; b = np.array((.215, .155, .115))*(1+.55*s); grava("tar_casca", np.hstack([a, b]))


if __name__ == "__main__":
    for f in (asfalto, mapa_pista, remendos, zebra, concreto, pneus, brita, folhas, casca):
        if len(sys.argv) < 2 or f.__name__ in sys.argv[1:]: f()
