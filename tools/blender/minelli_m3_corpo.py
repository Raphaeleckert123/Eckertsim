"""Carroceria do Minelli M3 feita do zero por secoes, medida nas fotos (minelli_fotos/feixe.py e minelli_cam.py). Nada do Tripo.
f a frente do eixo dianteiro, l esquerda, z do chao, em m. Cada tabela tem poucas estacoes; entre elas a curva e suave (C2) e a secao e feita de cantos arredondados."""
import math, numpy as np
from scipy.interpolate import PchipInterpolator, CubicSpline


def curva(T, monot=False):
    """T: linhas (f, valores...). Devolve funcao suave de f; fora da tabela fica no valor da ponta."""
    T = np.array(sorted(T), float); C = (PchipInterpolator if monot else CubicSpline)(T[:, 0], T[:, 1:]); return lambda f: C(np.clip(f, T[0, 0], T[-1, 0]))


def secao(P, R, B=None, na=9, nb=7):
    """Poligonal aberta com cantos arredondados (R por canto interno) e lados abaulados (B por lado). Numero fixo de pontos."""
    P = np.array(P, float); n = len(P); B = B or [0]*(n-1); d = np.diff(P, axis=0); L = np.maximum(np.linalg.norm(d, axis=1), 1e-9); u = d/L[:, None]; t = [0]*n
    for k in range(1, n-1): t[k] = min(R[k-1], .48*L[k-1], .48*L[k])
    S = []
    for k in range(n-1):
        a, b = P[k]+u[k]*t[k], P[k+1]-u[k]*t[k+1]; s = np.linspace(0, 1, nb)[:, None]; m = np.array([-u[k][1], u[k][0]]); E = a+(b-a)*s+m*B[k]*min(1, np.linalg.norm(b-a)/.12)**2*(16*s*s*(1-s)**2); S.append(E if k == n-2 else E[:-1])
        if k < n-2:
            c = P[k+1]; e = c+u[k+1]*t[k+1]; s = np.linspace(0, 1, na)[:, None]; S.append(((1-s)**3*b+3*s*(1-s)**2*(b+(c-b)*.72)+3*s*s*(1-s)*(e+(c-e)*.72)+s**3*e)[:-1])
    return np.concatenate(S)


# ---- casco: bico, flancos e borda do cockpit numa peca so ----
#           f, quina l, quina z, flanco l, flanco z, baixo l, baixo z
CASCO = [(.745, .098, .268, .106, .245, .107, .222), (.60, .104, .345, .113, .310, .115, .247), (.45, .112, .410, .122, .365, .125, .290), (.25, .119, .497, .133, .430, .137, .343), (.08, .123, .567, .146, .480, .148, .366), (-.10, .127, .614, .163, .495, .166, .362), (-.30, .134, .641, .194, .500, .197, .325), (-.50, .152, .653, .221, .515, .223, .286), (-.70, .188, .656, .236, .535, .238, .264), (-.90, .212, .655, .248, .550, .250, .262), (-1.10, .226, .654, .259, .560, .262, .262), (-1.30, .232, .660, .272, .570, .276, .262), (-1.50, .240, .690, .288, .580, .294, .262)]
F_BOCA, F_FIM = -.548, -1.500
def boca(f): x = np.clip((F_BOCA-f)/.42, 0, 1); return (.192*(1-(1-x)**3.2)**(1/2.1))-.016*np.clip((-1.0-f)/.4, 0, 1)**2
def aba(f): x = np.clip((-1.315-f)/.150, 0, 1); return x*x*(3-2*x)      # a borda sobe para a carenagem do santantonio
casco_c = curva(CASCO)
def casco(f):
    ql, qz, wl, wz, bl, bz = casco_c(f); o = float(boca(f)); h = float(aba(f)); fechado = f > F_BOCA; g = .012*min(1, o/.05)
    P = [(0, qz), (1e-4, qz), (2e-4, qz)] if fechado else [(o+g, qz-.050), (o+g/3, qz-.018), (o, qz)]
    q = min(max(ql, o+.030), wl-.012); zt = qz
    if h > 0: zt = qz+(.800-qz)*h; q = ql+(.212-ql)*h; P = [(o+.012, qz-.050), (o+.010, zt-.030), (o+.012+.006*h, zt)]
    P += [(q, zt), (wl, wz), (bl, bz), (bl-.016, bz-.004)]
    S = secao(P, [.012 if not fechado else 1e-5, .012 if o > 0 else 1e-5, .030+.010*np.clip((f+.1)/-.4, 0, 1), .14, .010], [0, 0, 0, .003, .002, 0])
    if fechado: S[:, 1] += .007*np.cos(np.clip(S[:, 0]/q, 0, 1)*math.pi/2)**2*(S[:, 1] > qz-.004)*np.clip((f-F_BOCA)/.25, 0, 1)      # topo levemente abaulado
    return S


# ---- tampa do motor ---- f, topo, espinha l,z, ombro l,z, flanco l,z, baixo l,z
TAMPA = [(-1.500, .803, .212, .800, .286, .605, .294, .440, .295, .262), (-1.70, .833, .165, .824, .283, .688, .316, .480, .319, .272), (-1.90, .834, .112, .827, .264, .690, .325, .498, .329, .284), (-2.10, .795, .078, .789, .224, .645, .312, .498, .318, .325), (-2.30, .712, .062, .707, .170, .578, .266, .490, .273, .415), (-2.52, .600, .055, .596, .122, .517, .198, .468, .204, .428), (-2.79, .487, .050, .484, .078, .465, .114, .448, .118, .428)]
tampa_c = curva(TAMPA)
def tampa(f): t, sl, sz, ol, oz, fl, fz, bl, bz = tampa_c(f); return secao([(0, t), (sl, sz), (ol, oz), (fl, fz), (bl, bz), (bl-.014, bz-.002)], [.055, .140, .16, .010], [.002, .006, -.004, .003, 0])


# ---- laterais ---- f, topo junto da parede, borda l,z, barriga l,z, baixo l,z
LATERAL = [(-.66, .372, .522, .352, .550, .280, .490, .170), (-.80, .366, .545, .345, .576, .275, .515, .160), (-1.05, .352, .565, .335, .598, .265, .535, .152), (-1.35, .332, .558, .315, .594, .250, .530, .152), (-1.70, .300, .495, .288, .530, .232, .490, .165), (-2.08, .272, .400, .262, .432, .222, .405, .185)]
lateral_c = curva(LATERAL); F_POD, R_POD = -.640, .150
def lateral(f):
    zi, ol, oz, wl, wz, bl, bz = lateral_c(f); x = np.clip((F_POD-f)/R_POD, 0, 1); e = math.sqrt(max(0, 1-(1-x)**2.2)); c = .292; g = lambda z: c+(z-c)*e; k = .90+.10*e; p = float(casco_c(f)[4] if f > -1.5 else tampa_c(f)[7])-.004
    zb = bz+(.235-bz)*np.clip((f+1.05)/.25, 0, 1)      # na frente a barriga e mais alta: por baixo entra o ar do radiador
    return secao([(p, g(zi)+.050*e), (p+.002, g(zi)), (ol*k, g(oz)), (wl*k, g(wz)), (bl*k, g(bz)), (p, g(zb))], [.055, .060, .10, .050], [0, .004, .003, .003, 0])


def na_altura(S, z, k=0): i = np.flatnonzero(np.diff(np.sign(S[:, 1]-z)))[k]; a, b = S[i], S[i+1]; t = (z-a[1])/(b[1]-a[1]+1e-12); return a[0]+(b[0]-a[0])*t      # l da secao na altura z


def malha(sec, fs, espelho=True):
    """Grade (V, F) das secoes; espelhada em l, soldada no meio."""
    S = [sec(f) for f in fs]; k = len(S[0]); V, F = [], []
    for s in ((1, -1) if espelho else (1,)):
        o = len(V); V += [(f, s*p[0], p[1]) for f, q in zip(fs, S) for p in q]; F += [tuple(o+x for x in ((i*k+j, i*k+j+1, (i+1)*k+j+1, (i+1)*k+j)[::s])) for i in range(len(fs)-1) for j in range(k-1)]
    return V, F


def passo(a, b, d, extras=()):
    """Estacoes de a ate b a cada d, mais as extras."""
    return np.array(sorted(set(np.round(np.r_[np.linspace(a, b, int(abs(b-a)/d)+1), list(extras)], 5)), reverse=True))


BOCA_FS = [F_BOCA-.42*(1-(1-y**2.1)**(1/3.2)) for y in np.linspace(0, .97, 30)]+[F_BOCA+1e-4]      # adensa na curva da frente da boca


def bico_ponta(n=9, h=.034):
    """Ponta do bico: a primeira secao fecha em arco."""
    A = casco(CASCO[0][0]); f0 = CASCO[0][0]; c = np.array([0, .240]); return [(f0+h*math.sin(t), c+(A-c)*np.array([.80+.20*math.cos(t), .30+.70*math.cos(t)])) for t in np.linspace(0, math.pi/2*.97, n)]
