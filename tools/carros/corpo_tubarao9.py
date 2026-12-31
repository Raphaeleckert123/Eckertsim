# MC Tubarao IX: carroceria do zero, por perfis medidos nas fotos (marcas_tubarao9.py). x esquerda, y cima, z tras, metros
import numpy as np, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import frente_tubarao9 as FR      # a frente vem de la, em paineis
I = lambda z, t: np.interp(z, *np.array(t, float).T)
def liso(z, t, s=.05):      # perfil suavizado
    z = np.asarray(z, float); return sum(I(z + d * s, t) * w for d, w in ((-1, .06), (-.6, .15), (-.3, .19), (0, .2), (.3, .19), (.6, .15), (1, .06)))
def smax(a, b, k=.02): return .5 * (a + b + np.sqrt((a - b) ** 2 + k * k))
def degrau(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
CRISTA_D = [(-.86,.05),(-.80,.08),(-.74,.14),(-.67,.23),(-.55,.35),(-.45,.43),(-.32,.505),(-.15,.56),(.06,.578),(.26,.56),(.44,.53),(.62,.50),(.9,.485),(1.4,.47),(2,.46)]
CRISTA_T = [(1.5,.44),(2.0,.465),(2.13,.49),(2.53,.57),(2.79,.612),(3.07,.632),(3.27,.62),(3.36,.595),(3.40,.55)]
NARIZ = [(-.93,.065),(-.915,.10),(-.88,.135),(-.80,.175),(-.7,.222),(-.48,.330),(-.335,.396),(-.1,.47),(.2,.525),(.5,.565),(.75,.605),(.95,.64),(1.2,.69),(1.5,.73),(1.75,.725),(1.95,.69),(2.19,.68),(2.49,.665),(2.98,.60),(3.25,.52)]
MEIA = [(-.90,.075),(-.6,.125),(-.3,.205),(0,.255),(.3,.31),(.5,.375),(.7,.435),(1.2,.455),(1.5,.43),(1.75,.36),(2.1,.27),(2.6,.18),(3.0,.11),(3.25,.06)]
QUEDA = [(-.95,.045),(-.6,.06),(-.3,.065),(0,.07),(.6,.075),(1.2,.10),(1.75,.12),(2.2,.13),(2.6,.15),(3.2,.12)]
VALE = [(-.96,.048),(-.90,.062),(-.86,.075),(-.42,.215),(-.335,.235),(-.325,.36),(0,.43),(.3,.47),(.6,.495),(.9,.485),(1.4,.475),(2.0,.47),(2.6,.47),(3.0,.45),(3.25,.42)]
LARG = [(-.96,.70),(-.90,.785),(-.80,.815),(-.6,.82),(-.3,.825),(0,.825),(.35,.815),(.6,.79),(1.5,.79),(2.3,.80),(2.5,.81),(2.76,.812),(3.1,.80),(3.40,.765)]
BEIRA = [(-.9,.0),(-.5,.02),(0,.03),(.5,.045),(.9,.065),(1.6,.06),(2.2,.045),(2.6,.03),(3.4,.03)]
RP = .258; ARCO = .292; PISO = .055; Z0, Z1 = FR.ZJ, 3.40
def topo(x, z):
    z = np.asarray(z, float); return np.where(z >= FR.ZJ, topo_velho(x, z), FR.alto(x, z, topo_velho)) if np.any(z < FR.ZJ) else topo_velho(x, z)
def topo_velho(x, z):
    ax = np.abs(x); W = liso(z, LARG); y = I(z, VALE)
    cd = liso(z, CRISTA_D, .04); ct = liso(z, CRISTA_T, .04)
    ind = np.where(z < 0, .47 + .06 * degrau(-z, .2, .8), .47)      # face de dentro do para-lama dianteiro
    base = y
    fd = base + (np.maximum(cd - base, 0)) * degrau(ax, ind - .035, ind + .075); y = np.maximum(y, fd)
    it = .44; ft = I(z, VALE) + np.maximum(ct - I(z, VALE), 0) * degrau(ax, it - .04, it + .15) * (1 - .10 * np.clip((ax - .66) / .14, 0, 1) ** 2); y = np.where(z > 1.2, np.maximum(y, ft), y)      # o perfil de tras nao vale na frente
    n, m, q = liso(z, NARIZ, .04), I(z, MEIA), I(z, QUEDA); f_ = degrau(z, -.25, .55); e = np.clip(ax / np.maximum(m + q, .02), 0, 1); redondo = (1 - e ** 3.4) ** .72; reto = (1 - degrau(ax, m, m + q)); v_ = I(z, VALE) - .05; c = n - .035 * np.clip(ax / np.maximum(m, .02), 0, 1) ** 2 * (z < .6); casco = v_ + (n - v_) * redondo * (1 - f_) + (c - v_) * reto * f_; y = smax(y, casco, .016)
    y = y - liso(z, BEIRA) * degrau(ax, .5, .8)      # o alto da lateral cai para a aresta
    return y
def fundo(z):      # barra de baixo da lateral: piso e recorte das rodas
    b = np.full_like(z, PISO)
    for zw in (0, 2.76): d = np.abs(z - zw); a = np.where(d < ARCO, RP + np.sqrt(np.maximum(ARCO ** 2 - d ** 2, 0)), 0); b = np.maximum(b, a)
    return np.where(z > 3.05, np.maximum(b, .22), b)
def malha(nz=330, nu=84, nw=14):
    zs = np.unique(np.concatenate([np.linspace(Z0, 1.4, nz // 2), np.linspace(1.4, Z1, nz // 2), [Z0]] + [zw + s * np.sin(np.linspace(0, np.pi / 2, 14)) * ARCO for zw in (2.76,) for s in (1, -1)])); V, F, Mt = [], [], []; R = .035
    for z in zs:
        W = float(liso(z, LARG)); u = np.linspace(0, 1, nu); xs = (W - R) * u; yt = topo(xs, np.full_like(xs, z)); ye = yt[-1]; b = min(float(fundo(np.array([z]))[0]), ye - R - .005)
        t = np.linspace(0, np.pi / 2, 7)[1:]; xa, ya = W - R + R * np.sin(t), ye - R + R * np.cos(t); yw = np.linspace(ye - R, b, nw)[1:]; bojo = .018 * np.sin(np.clip((yw - PISO) / .42, 0, 1) * np.pi)
        sx = np.concatenate([xs, xa, np.full(nw - 1, W) + bojo * 0]); sy = np.concatenate([yt, ya, yw]); V.append(np.stack([sx, sy, np.full_like(sx, z)], -1))
    V = np.array(V); n = V.shape[1]; k = np.arange(len(zs) * n).reshape(len(zs), n); q = np.stack([k[:-1, :-1], k[1:, :-1], k[1:, 1:], k[:-1, 1:]], -1).reshape(-1, 4); V = V.reshape(-1, 3)
    E = V * [-1, 1, 1]; F = np.concatenate([q, q[:, ::-1] + len(V)]); V = np.concatenate([V, E]); return V, F, zs

# ---------- pecas ----------
class Cena:
    def __init__(s): s.V, s.F, s.M, s.n = [], [], [], 0
    def poe(s, V, F, mat): V = np.asarray(V, float); s.V.append(V); s.F += [[int(i) + s.n for i in f] for f in F]; s.M += [mat] * len(F); s.n += len(V)
    def par(s, V, F, mat): V = np.asarray(V, float); s.poe(V, F, mat); s.poe(V * [-1, 1, 1], [list(f)[::-1] for f in F], mat)
    def pronto(s): return np.concatenate(s.V), s.F, s.M
def extruda(poli, eixo, a, b):      # poligono (dois outros eixos, na ordem) esticado de a ate b
    p = np.array(poli, float); n = len(p); o = [i for i in range(3) if i != eixo]; V = np.zeros((2 * n, 3)); V[:n, o] = p; V[n:, o] = p; V[:n, eixo] = a; V[n:, eixo] = b
    area = .5 * np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1]); vira = (area > 0) ^ (eixo == 1); f0 = list(range(n)); F = [f0[::-1], [i + n for i in f0]] + [[i, (i + 1) % n, (i + 1) % n + n, i + n] for i in range(n)]; return V, F if vira == (b > a) else [f[::-1] for f in F]
def tubo(P, r, lados=12):
    P = np.array(P, float); r = np.broadcast_to(r, len(P)); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None] + 1e-12; ref = np.array([0, 0, 1.]) if abs(T[0][2]) < .8 else np.array([1., 0, 0]); V = []
    for p, t, q in zip(P, T, r): u = np.cross(t, ref if abs(t @ ref) < .95 else np.array([0, 1., 0])); u /= np.linalg.norm(u) + 1e-12; v = np.cross(t, u); a = np.linspace(0, 2 * np.pi, lados, endpoint=False); V.append(p + q * (np.cos(a)[:, None] * u + np.sin(a)[:, None] * v))
    n = len(P); k = np.arange(n * lados).reshape(n, lados); F = [[k[i, j], k[i, (j + 1) % lados], k[i + 1, (j + 1) % lados], k[i + 1, j]] for i in range(n - 1) for j in range(lados)]; F += [list(k[0])[::-1], list(k[-1])]; return np.concatenate(V), F
def aerofolio(c, esp, arq, n=18):      # perfil de asa invertida: corda em z, altura em y
    t = .5 * (1 - np.cos(np.linspace(0, np.pi, n))); e = esp * 5 * (.2969 * np.sqrt(t) - .126 * t - .3516 * t ** 2 + .2843 * t ** 3 - .1036 * t ** 4); a = -arq * 4 * t * (1 - t); return np.concatenate([np.stack([a + e, t], -1), np.stack([a - e, t], -1)[::-1][1:-1]]) * c
def chapa(pts, h, mat, c):      # faixa: pares de pontos (dentro, fora) com espessura para cima
    a = np.array(pts, float); n = len(a); V = a.reshape(-1, 3); V = np.concatenate([V, V + [0, h, 0]]); F = []; m = 2 * n
    for i in range(n - 1): p, q, r, s_ = 2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2; F += [[p, q, r, s_], [p + m, s_ + m, r + m, q + m], [q, q + m, r + m, r], [p, s_, s_ + m, p + m]]
    F += [[0, m, 1 + m, 1], [2 * n - 2, 2 * n - 1, 2 * n - 1 + m, 2 * n - 2 + m]]; c.par(V, F, mat)
def cor(c, V):      # preto na frente, vermelho atras, listras inclinadas como nas fotos de 2017
    x, y, z = c; lado = abs(x) > .74; k = z - (.62 * (y - .06) if lado else .62 * .40 + .25 * (.8 - abs(x)))
    if k < 1.62: return 'preto'
    for a, b in ((1.76, 1.84), (1.97, 2.06), (2.17, 2.25), (2.44, 2.47)):
        if a < k < b: return 'preto'
    return 'vermelho'
def monta(fino=True):
    c = Cena(); V, F, zs = malha(*((900, 190, 26) if fino else (170, 50, 8))); m = V[F].mean(1); nf = len(F) // 2
    ab = lambda z: np.interp(z, [.50, .56, .75, 1.2, 1.55, 1.70, 1.78], [.0, .375, .395, .415, .375, .30, .0]); esc = lambda q: .50 < q[2] < 1.78 and abs(q[0]) < ab(q[2]) and q[1] > .5      # abertura da cabine, medida na foto de cima
    F2 = [list(f) for f, q in zip(F, m) if not esc(q)]; M2 = []
    for f, q in zip(F, m):
        if esc(q): continue
        ax = abs(q[0]); boca = -.338 < q[2] < -.323 and .16 < ax < .52 and q[1] < .37; M2.append('escuro' if boca else cor(q, None))
    c.V.append(V); c.F += F2; c.M += M2; c.n += len(V)
    # cabine: banheira escura
    zb = np.concatenate([[.505], np.linspace(.56, 1.70, 30), [1.775]]); bx = np.concatenate([ab(zb), -ab(zb)[::-1]]); bz = np.concatenate([zb, zb[::-1]]); n = len(bx); A = np.stack([bx, topo(bx, bz) + .001, bz], -1); B = np.stack([bx * .95, np.full(n, .10), 1.14 + (bz - 1.14) * .96], -1); c.poe(np.concatenate([A, B]), [[i, i + n, (i + 1) % n + n, (i + 1) % n] for i in range(n)] + [list(range(n, 2 * n))[::-1]], 'escuro'); c.poe(*tubo(np.concatenate([A, A[:2]]), .008, 8), 'preto')
    FR.monta(c, topo_velho)      # bico, canais, para-lamas dianteiros, farois e lamina
    # saias claras da lateral
    c.par(*extruda([(.030, .30), (.058, .30), (.058, 2.48), (.030, 2.48)], 0, .775, .803), 'cinza')
    # tomada lateral
    tm = [(.17, 2.035), (.33, 2.04), (.352, 2.10), (.352, 2.17), (.33, 2.265), (.20, 2.29), (.13, 2.24), (.125, 2.10)]; c.par(*extruda(tm, 0, .775, float(I(2.15, LARG)) + .003), 'escuro'); c.par(*tubo([(float(I(q[1], LARG)) + .002, q[0], q[1]) for q in tm + tm[:2]], .009, 8), 'vermelho')
    c.par(*extruda([(.07, .315), (.47, .345), (.462, .62), (.07, .63)], 0, .775, .804), 'escuro')
    for y in np.arange(.11, .45, .042): c.par(*extruda([(y, .33), (y + .010, .33), (y + .004, .615), (y - .006, .615)], 0, .800, .812), 'preto')
    # santoantonio do piloto (esquerda) e o do passageiro
    for h, lg, zz, r, pe in ((1.085, .098, 1.56, .024, 1.52), (.99, .078, 1.80, .018, 1.86)):
        P = [(.17 + lg * 1.12, .62, pe)] + [(.17 + lg * np.cos(t), h - lg + lg * np.sin(t), zz) for t in np.linspace(0, np.pi, 24)] + [(.17 - lg * 1.12, .62, pe)]; c.poe(*tubo(P, r, 16), 'preto')
    c.poe(*extruda([(.62, 1.50), (.90, 1.53), (.93, 1.57), (.90, 1.64), (.70, 1.92), (.62, 1.95)], 0, .095, .245), 'preto')
    # bolha na frente do piloto; o fim dela e transparente
    nu, nv = 25, 34; U, W_ = np.meshgrid(np.linspace(-1, 1, nu), np.linspace(0, 1, nv), indexing='ij'); Zb = -.10 + W_ * .84; lb = .045 + .145 * np.sin(np.clip(W_ * 1.15, 0, 1) * np.pi / 2); Xb = .17 + U * lb; bs = topo(Xb, np.minimum(Zb, .50)) + .035 * np.clip((Zb - .5) / .25, 0, 1); Yb = bs - .004 + .078 * W_ ** 1.2 * np.sqrt(np.clip(1 - U ** 2, 0, 1)) ** 1.15; k = np.arange(nu * nv).reshape(nu, nv); Vb = np.stack([Xb, Yb, Zb], -1).reshape(-1, 3); cl = int(nv * .74)
    c.poe(Vb, [[k[i, j], k[i, j + 1], k[i + 1, j + 1], k[i + 1, j]] for i in range(nu - 1) for j in range(cl)], 'preto'); c.poe(Vb, [[k[i, j], k[i, j + 1], k[i + 1, j + 1], k[i + 1, j]] for i in range(nu - 1) for j in range(cl, nv - 1)], 'vidro')
    # piloto, banco, volante e painel
    def bola(o, r, mat, corte=None, n1=20, n2=32):
        V_, Fb = [], []
        for i in range(n1 + 1):
            for j in range(n2): p, q = np.pi * i / n1, 2 * np.pi * j / n2; V_.append((o[0] + r[0] * np.sin(p) * np.cos(q), o[1] + r[1] * np.cos(p), o[2] + r[2] * np.sin(p) * np.sin(q)))
        V_ = np.array(V_)
        for i in range(n1):
            for j in range(n2):
                fq = [i * n2 + j, i * n2 + (j + 1) % n2, (i + 1) * n2 + (j + 1) % n2, (i + 1) * n2 + j]
                if corte is None or corte(V_[fq].mean(0)): Fb.append(fq)
        c.poe(V_, Fb, mat)
    bola((.17, .745, 1.325), (.122, .135, .148), 'branco'); bola((.17, .745, 1.325), (.125, .138, .151), 'vidro', lambda q: q[2] < 1.29 and .705 < q[1] < .80); bola((.17, .745, 1.325), (.1235, .1365, .1495), 'vermelho', lambda q: q[1] > .845)
    bola((.17, .47, 1.38), (.205, .20, .15), 'macacao'); 
    for x in (-.02, .36): c.poe(*tubo([(x, .56, 1.36), (x + (.17 - x) * .1, .46, 1.12), (.17 + (x - .17) * .62, .565, .90)], [.058, .052, .038], 12), 'macacao'); bola((.17 + (x - .17) * .60, .575, .885), (.042, .045, .045), 'escuro')
    c.poe(*extruda([(.12, 1.42), (.66, 1.50), (.86, 1.52), (.86, 1.58), (.12, 1.62)], 0, -.02, .36), 'escuro'); c.poe(*tubo([(.17 + .125 * np.cos(t), .575 + .115 * np.sin(t), .87 - .035 * np.sin(t)) for t in np.linspace(0, 2 * np.pi, 33)] + [(.17 + .125, .575, .87)], .014, 10), 'escuro'); c.poe(*extruda([(.50, .84), (.60, .815), (.60, .83), (.50, .855)], 0, .10, .24), 'escuro'); c.poe(*tubo([(.17, .54, .85), (.17, .48, .62)], .02), 'escuro'); c.poe(*extruda([(.40, .56), (.555, .60), (.555, .66), (.40, .64)], 0, -.36, .38), 'escuro')
    # barbatana, com o rebaixo sobre a asa
    c.poe(*extruda([(.60, 1.70), (.90, 1.80), (.965, 1.86), (.978, 1.93), (.980, 3.49), (.968, 3.56), (.95, 3.555), (.76, 3.33), (.66, 3.28), (.59, 3.33), (.40, 3.33)], 0, -.007, .007), 'vermelho')
    for z in (2.18, 2.42, 2.66, 2.92): c.poe(*extruda([(.68, z), (.68, z + .09), (.9795, z + .23), (.9795, z + .14)], 0, -.0085, .0085), 'preto')
    # asa, laterais e pescocos
    f = aerofolio(.255, .11, .045); f = np.stack([f[:, 0] + .775 + .16 * f[:, 1], f[:, 1] + 3.39], -1); c.poe(*extruda(f, 0, -.785, .785), 'preto'); f = aerofolio(.085, .10, .04); f = np.stack([f[:, 0] + .835 + .55 * f[:, 1], f[:, 1] + 3.625], -1); c.poe(*extruda(f, 0, -.785, .785), 'preto')
    c.par(*extruda([(.70, 3.36), (.86, 3.37), (.862, 3.70), (.70, 3.685)], 0, .783, .791), 'preto')
    for x in (.115,):
        c.par(*extruda([(.44, 3.05), (.60, 3.12), (.70, 3.25), (.775, 3.42), (.79, 3.56), (.755, 3.56), (.70, 3.44), (.58, 3.30), (.44, 3.26)], 0, x - .005, x + .005), 'preto')
    # espelhos
    c.par(*tubo([(.665, .55, .50), (.665, .625, .502)], .007, 8), 'preto'); c.par(*extruda([(.625, .478), (.672, .478), (.676, .52), (.622, .52)], 0, .59, .745), 'preto')
    # venezianas do cofre e bocas dos para-lamas
    for z in np.arange(1.98, 2.62, .075): c.par(*extruda([(float(topo(.19, z)) - .02, z), (float(topo(.19, z)) + .010, z + .045), (float(topo(.19, z)) - .02, z + .05)], 0, .10, .235), 'escuro')
    for z0, z1, x0, x1 in ((.28, .42, .56, .74), (2.10, 2.24, .57, .72), (2.62, 2.98, .55, .73)):
        X, Zf = np.meshgrid(np.linspace(x0, x1, 8), np.linspace(z0, z1, 10), indexing='ij'); k = np.arange(80).reshape(8, 10); c.par(np.stack([X, topo(X, Zf) + .004, Zf], -1).reshape(-1, 3), [[k[i, j], k[i, j + 1], k[i + 1, j + 1], k[i + 1, j]] for i in range(7) for j in range(9)], 'escuro')
    def corte(P, larg=.0035):
        P = np.array(P, float); q = np.linspace(0, len(P) - 1, 60); X, Zz = np.interp(q, range(len(P)), P[:, 0]), np.interp(q, range(len(P)), P[:, 1]); d = np.gradient(np.stack([X, Zz], -1), axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; n_ = np.stack([-d[:, 1], d[:, 0]], -1) * larg; a_, b_ = np.stack([X, Zz], -1) + n_, np.stack([X, Zz], -1) - n_; V_ = np.concatenate([np.stack([w[:, 0], topo(w[:, 0], w[:, 1]) + .0016, w[:, 1]], -1) for w in (a_, b_)]); c.par(V_, [[i, i + 60, i + 61, i + 1] for i in range(59)], 'escuro')
    corte([(.30, .33), (.45, .36), (.785, .36)]); corte([(.45, .36), (.47, -.28)]); corte([(.40, 1.83), (.785, 1.86)]); corte([(.0, 1.90), (.30, 1.86)]); corte([(.50, .52), (.55, 1.0), (.55, 1.84)]); corte([(.46, 2.0), (.44, 3.1)])
    # traseira: fechamento, difusor e aletas
    c.poe(*extruda([(.07, 2.95), (.40, 2.95), (.40, 3.0), (.07, 3.0)], 0, -.46, .46), 'escuro'); c.poe(*extruda([(.05, 2.9), (.20, 3.62), (.215, 3.62), (.065, 2.9)], 0, -.62, .62), 'preto')
    for x in (.14, .38, .62): c.par(*extruda([(.05, 2.95), (.30, 3.05), (.30, 3.52), (.20, 3.66), (.11, 3.62)], 0, x - .004, x + .004), 'preto')
    # rodas: pneu, aro e cubo
    for z, l in ((0, .24), (2.76, .26)):
        xf = .812 if z == 0 else .797; pf = [(-l / 2 + .02, .165), (-l / 2, .20), (-l / 2 + .006, .238), (-l / 2 + .03, .256), (0, .258), (l / 2 - .03, .256), (l / 2 - .006, .238), (l / 2, .20), (l / 2 - .02, .168)]; pn = 64; a = np.linspace(0, 2 * np.pi, pn, endpoint=False)
        def gira(perfil, mat):
            V = [(xf - l / 2 + u, RP + r * np.sin(t), z + r * np.cos(t)) for u, r in perfil for t in a]; n = len(perfil); c.par(V, [[i * pn + j, (i + 1) * pn + j, (i + 1) * pn + (j + 1) % pn, i * pn + (j + 1) % pn] for i in range(n - 1) for j in range(pn)], mat)
        gira(pf, 'pneu'); gira([(l / 2 - .02, .168), (l / 2 - .012, .170), (l / 2 - .016, .158), (l / 2 - .07, .150), (l / 2 - .085, .0)], 'aro')
        for i in range(16): t0 = (i // 2) * np.pi / 4 + (.13 if i % 2 else -.13); w = .045; pts = [(.03, t0 - .5), (.155, t0 - w), (.155, t0 + w), (.03, t0 + .5)]; V = [(xf - .055 + (.02 if r < .1 else .012), RP + r * np.sin(t), z + r * np.cos(t)) for r, t in pts]; V += [(x - .03, y, q) for x, y, q in V]; c.par(V, [[0, 3, 2, 1], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]], 'aro')
        gira([(l / 2 - .07, .034), (l / 2 - .035, .030), (l / 2 - .03, .0)], 'cubo')
    return c.pronto()
