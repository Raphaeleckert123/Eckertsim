"""Tubarao IX: frente em paineis por secoes medidas (metodo do MRX: surf.curve, quinas com raio), sobre as curvas de curvas_tubarao9.py.
Vai da ponta ate a emenda do capo (z = ZJ); dali para tras vale corpo_tubarao9.py. x esquerda, y cima, z tras, metros. (E) = estimado."""
import os, sys, numpy as np
from scipy.interpolate import PchipInterpolator as Pch
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'blender')); import surf
ZJ = .335
def cur(t): a = np.array(t, float); return Pch(a[:, 2], a[:, 0]), Pch(a[:, 2], a[:, 1])      # curva por z -> x(z), y(z)
BICO = cur([(.067,.172,-.744),(.113,.249,-.588),(.172,.352,-.334),(.248,.451,.025),(.305,.512,.335)])
DENTRO = cur([(.612,.055,-.628),(.609,.10,-.612),(.605,.150,-.585),(.585,.235,-.525),(.556,.365,-.445),(.538,.465,-.335),(.528,.545,-.185),(.530,.572,-.04),(.538,.566,.15),(.545,.548,.335)])
FORA = cur([(.712,.055,-.628),(.714,.10,-.612),(.718,.150,-.585),(.740,.240,-.525),(.768,.365,-.445),(.790,.465,-.335),(.803,.545,-.185),(.806,.568,-.04),(.804,.550,.15),(.795,.520,.335)])
PE_F = cur([(.665,.05,-.80),(.612,.05,-.70),(.567,.05,-.63),(.535,.05,-.56),(.510,.05,-.49),(.497,.05,-.36),(.491,.05,-.25),(.470,.05,.0),(.440,.05,.335)])      # so x
PE_B = cur([(.128,.05,-.80),(.140,.05,-.60),(.189,.05,-.39),(.205,.05,-.30),(.265,.05,.025),(.325,.05,.335)])
PISO = Pch([-.80,-.69,-.49,-.36,-.25,-.05], [.062,.085,.155,.215,.262,.30])      # piso do canal
ABA = [(.178,.322,-.333),(.262,.343,-.313),(.390,.351,-.262),(.500,.346,-.250)]      # borda do capo sobre o canal
def capo(x, z):      # alto do capo entre o bico e o para-lama
    a = np.array(ABA); za = np.interp(x, a[:, 0], a[:, 2]); ya = np.interp(x, a[:, 0], a[:, 1]); t = np.clip((z - za) / (ZJ - za), 0, 1); return ya + (.470 - ya) * (1 - (1 - t) ** 1.75)
def rampa(z, a, b): t = np.clip((z - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def grade(S): S = np.array(S); n, m = S.shape[:2]; k = np.arange(n * m).reshape(n, m); return S.reshape(-1, 3), np.stack([k[:-1, :-1], k[1:, :-1], k[1:, 1:], k[:-1, 1:]], -1).reshape(-1, 4).tolist()
def sec(P, n, cr): return surf.curve(np.array(P, float), n, cr, nf=5)
def s_bico(z, base):      # meia secao: centro, quina, parede, pe
    x, y = float(BICO[0](z)), float(BICO[1](z)); p = float(PE_B[0](z)); b = base; h = y - b
    P = [(0, y + .012, z), (x * .55, y + .008, z), (x, y, z), (x + (p - x) * .45, y - h * .55, z), (p, b, z)]; return sec(P, [12, 10], {2: min(.007, h * .3)})
def s_lama(z, base, fim):      # pe de dentro, quina de dentro, testa, quina de fora, lateral
    xi, yi, xo, yo, p = (float(f(z)) for f in (*DENTRO, *FORA, PE_F[0])); b = min(base, yi - .004); fi = min(fim, yo - .02); h = yi - b
    P = [(p, b, z), (p + (xi - p) * .62, b + h * .35, z), (xi, yi, z), ((xi + xo) / 2, (yi + yo) / 2 + .010, z), (xo, yo, z), (xo + (.822 - xo) * .5, yo + (fi - yo) * .45, z), (xo + (.826 - xo) * .8, fi, z)]; r = lambda q: max(min(q, h * .3, (yo - fi) * .3), .001)
    return sec(P, [10, 14, 12], {2: r(.016), 4: r(.022)})
def fundo(z, RP=.258, ARCO=.292): d = abs(z); return max(.05, RP + np.sqrt(ARCO ** 2 - d * d) if d < ARCO else 0)
_cache = {}
def alto(x, z, velho):      # altura do lado de cima, para pousar as pecas
    x, z = np.broadcast_arrays(np.abs(np.asarray(x, float)), np.asarray(z, float)); y = np.zeros(x.shape)
    for i in np.ndindex(x.shape):
        q, w = x[i], min(max(z[i], -.743), ZJ); xb, yb, xi, yi, xo, yo, p = (float(f(w)) for f in (*BICO, *DENTRO_, *FORA_, PE_F[0])); pb = float(PE_B[0](w)); c = float(capo(q, w)) if w > -.25 else float(PISO(min(w, -.05)))
        y[i] = np.interp(q, [0, xb * .55, xb, pb + .001, p - .001, xi, (xi + xo) / 2, xo, .83], [yb + .012, yb + .008, yb, c, c, yi, (yi + yo) / 2 + .010, yo, yo - .03])
    m = rampa(z, .02, .30); return y * (1 - m) + velho(x, z) * m
DENTRO_ = [lambda z, f=f: f(max(z, -.62)) for f in DENTRO]; FORA_ = [lambda z, f=f: f(max(z, -.62)) for f in FORA]
def face(u, z):      # ponto da testa do para-lama: u 0 dentro, 1 fora
    xi, yi, xo, yo = DENTRO[0](z), DENTRO[1](z), FORA[0](z), FORA[1](z); return np.stack([xi + (xo - xi) * u, yi + (yo - yi) * u + .010 * (1 - (2 * u - 1) ** 2), z * np.ones_like(u)], -1)
def z_da(y): Z = np.linspace(-.60, -.2, 400); return np.interp(y, DENTRO[1](Z), Z)
def monta(c, velho):
    def solda(V, mat=None): m = rampa(V[..., 2], .02, .30) * rampa(V[..., 1], .40, .46); V = V.copy(); V[..., 1] = V[..., 1] * (1 - m) + velho(np.abs(V[..., 0]), V[..., 2]) * m; return V
    aba = np.array(ABA); zaba = lambda x: np.interp(x, aba[:, 0], aba[:, 2])
    # bico
    zs = np.concatenate([np.linspace(-.744, -.333, 60), np.linspace(-.333, ZJ, 70)[1:]]); V, F = grade([s_bico(z, float(PISO(z)) - .01 if z < -.30 else float(capo(PE_B[0](z), z)) - .012) for z in zs]); c.par(solda(V), F, 'preto')
    t = s_bico(-.744, float(PISO(-.744)) - .01); pt = [tuple(q) for q in t]; b = [(q[0], q[1], q[2] + .006) for q in pt]; n = len(b); c.par(b + [(0, b[-1][1], b[0][2])], [[n, i + 1, i] for i in range(n - 1)], 'escuro')
    for x in np.arange(.0, .11, .012): yt = float(np.interp(x, t[:, 0], t[:, 1])) - .003; c.par([(x, .06, -.7405), (x + .003, .06, -.7405), (x + .003, yt - .002, -.7405), (x, yt - .002, -.7405)], [[0, 1, 2, 3], [3, 2, 1, 0]], 'aro')
    for y in np.arange(.075, .160, .012): xx = float(np.interp(-y, -t[12:, 1], t[12:, 0])) - .004; c.par([(0, y, -.741), (xx, y, -.741), (xx, y + .003, -.741), (0, y + .003, -.741)], [[0, 1, 2, 3], [3, 2, 1, 0]], 'aro')
    # canal: piso preto ate debaixo do capo, com o fundo escuro da entrada de ar
    S = [[(x, float(PISO(z)) + .012 * ((2 * u - 1) ** 4), z) for u in np.linspace(0, 1, 22) for x in [float(PE_B[0](z)) - .012 + (float(PE_F[0](min(z, ZJ))) + .03 - float(PE_B[0](z))) * u]] for z in np.linspace(-.80, -.05, 60)]; V, F = grade(S); m = V[np.array(F)].mean(1); c.par(V, [f for f, q in zip(F, m) if q[2] < -.27], 'preto'); c.par(V, [f for f, q in zip(F, m) if q[2] >= -.27], 'escuro')
    c.par([(.17, .20, -.06), (.55, .20, -.06), (.55, .36, -.06), (.17, .36, -.06)], [[0, 1, 2, 3], [3, 2, 1, 0]], 'escuro')
    # capo sobre o canal, com bordo dobrado
    S = []
    for v in np.linspace(0, 1, 46):
        L = []
        for u in np.linspace(0, 1, 30):
            z0 = zaba(.178 + (.50 - .178) * u); z = z0 + (ZJ - z0) * v; a, b_ = float(PE_B[0](z)) - .006, float(PE_F[0](z)) + .012; x = a + (b_ - a) * u; L.append((x, float(capo(x, z)) + .018 * max(0, (u - .86) / .14) ** 2 + .010 * max(0, (.12 - u) / .12) ** 2, z))
        S.append(L)
    V, F = grade(S); c.par(solda(V), F, 'preto'); p = np.array(S[0]); n = len(p); V = np.concatenate([p, p + [0, -.006, -.004], p + [0, -.014, .004], p + [0, -.012, .06]]); c.par(V, [[j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i] for j in range(3) for i in range(n - 1)], 'preto')
    # para-lama
    zs = np.unique(np.concatenate([np.linspace(-.628, -.585, 10), np.linspace(-.585, -.18, 80), np.linspace(-.18, ZJ, 60), -.292 * np.sin(np.linspace(0, np.pi / 2, 14)), .292 * np.sin(np.linspace(0, np.pi / 2, 14))])); S = []
    for z in zs: S.append(s_lama(z, float(PISO(min(z, -.05))) - .01 if z < -.25 else float(capo(.49, z)) - .012, fundo(z)))
    V, F = grade(S); c.par(solda(V), F, 'preto'); k = [tuple(q) for q in S[0]]; c.par(k, [list(range(len(k)))], 'preto')
    # caixa de roda por dentro
    a = np.linspace(-.12, np.pi + .12, 40); P = np.stack([np.zeros(40), .258 + .29 * np.sin(a), .29 * np.cos(a)], -1); V = np.concatenate([P + [.825, 0, 0], P + [.53, 0, 0]]); F = [[i, i + 1, i + 41, i + 40] for i in range(39)]; c.par(V, F + [f[::-1] for f in F] + [list(range(40, 80)), list(range(40, 80))[::-1]], 'escuro')
    # farol: tampa amarela que ocupa a testa, lampada grande em cima e pequena embaixo
    def pele(y0, y1, u0, u1, h, mat, ny=26, nu=12):
        Z = np.linspace(z_da(y0), z_da(y1), ny); G = np.array([face(np.linspace(u0, u1, nu), z) for z in Z]); N = surf.normals(G); N *= np.sign(N[..., 1].mean()); V, F = grade(G + N * h); c.par(V, F, mat)
    def disco(u, y, r, h, mat, ax=1.):
        z = z_da(y); o = face(np.array([u]), z)[0]; d = 1e-3; tu = face(np.array([u + d]), z)[0] - o; tz = face(np.array([u]), z + d)[0] - o; tu /= np.linalg.norm(tu); nn = np.cross(tz, tu); nn /= np.linalg.norm(nn); nn *= np.sign(nn[1]); tz = np.cross(tu, nn); an = np.linspace(0, 2 * np.pi, 40, endpoint=False); V = np.concatenate([[o + nn * (h + r * .18)], o + nn * h + r * (np.cos(an)[:, None] * tu + np.sin(an)[:, None] * tz * ax)]); f = [[0, 1 + i, 1 + (i + 1) % 40] for i in range(40)]; c.par(V, f, mat)
    pele(.165, .412, .07, .93, .0015, 'escuro'); pele(.171, .406, .10, .90, .003, 'lente'); disco(.5, .338, .058, .004, 'aro'); disco(.5, .338, .051, .006, 'farol'); disco(.5, .222, .027, .004, 'aro'); disco(.5, .222, .022, .006, 'ambar')
    # labio vermelho em L: prateleira na frente da testa e cerca do lado de fora, afinando para tras
    L = np.array([(.578, .195, -.585, .012), (.590, .150, -.622, .030), (.615, .125, -.632, .052), (.665, .120, -.632, .058), (.715, .125, -.628, .058), (.745, .145, -.605, .056), (.770, .200, -.560, .052), (.788, .275, -.500, .047), (.803, .350, -.435, .041), (.813, .420, -.365, .034), (.816, .455, -.325, .028)])
    t = np.arange(len(L)); q = np.linspace(0, len(L) - 1, 70); from scipy.interpolate import CubicSpline as Cs; L = Cs(t, L)(q); T = np.gradient(L[:, :3], axis=0); D = np.stack([-T[:, 2], T[:, 0] * 0, T[:, 0]], -1); D = np.stack([T[:, 2], 0 * T[:, 0], -T[:, 0]], -1); D /= np.linalg.norm(D, axis=1)[:, None] + 1e-9; w = L[:, 3:4]; P = L[:, :3]; up = np.array([0, 1., 0])
    A = [P - D * .012 + up * .004, P + D * w * .55 + up * .001, P + D * w + up * .014, P + D * w + up * .021, P + D * (w * .55) + up * .008, P - D * .012 + up * .012]; V = np.concatenate(A); n = len(P); m = len(A); c.par(V, [[j * n + i, j * n + i + 1, ((j + 1) % m) * n + i + 1, ((j + 1) % m) * n + i] for j in range(m) for i in range(n - 1)] + [[j * n for j in range(m)][::-1], [j * n + n - 1 for j in range(m)]], 'vermelho')
    # lamina: preta por baixo, bordo vermelho com os degraus lidos nas fotos (alta nos canais, baixa no meio e nas pontas)
    xs = np.array([0, .06, .125, .155, .19, .3, .42, .50, .53, .57, .65, .72, .77, .805, .83, .845]); yb = np.interp(xs, [0, .125, .165, .515, .565, .845], [.034, .034, .062, .062, .036, .036]); zf = np.interp(xs, [0, .125, .165, .515, .565, .72, .77, .805, .83, .845], [-.815, -.815, -.805, -.80, -.81, -.795, -.775, -.745, -.70, -.63])
    def faixa(a, b, h, mat): V = np.concatenate([a, b, b + [0, h, 0], a + [0, h, 0]]); n = len(a); c.par(V, [[j * n + i, j * n + i + 1, ((j + 1) % 4) * n + i + 1, ((j + 1) % 4) * n + i] for j in range(4) for i in range(n - 1)] + [[0, n, 2 * n, 3 * n][::-1], [n - 1, 2 * n - 1, 3 * n - 1, 4 * n - 1]], mat)
    a = np.stack([xs, yb, zf], -1); faixa(np.stack([xs, yb, np.full(len(xs), -.31)], -1), a, .010, 'preto'); faixa(a + [0, .0095, .052], a + [0, -.004, -.004], .013, 'vermelho')
    s = np.array([(.805, .036, z) for z in (-.66, -.5, -.31)]); faixa(s, s + [.043, 0, 0], .014, 'vermelho')
