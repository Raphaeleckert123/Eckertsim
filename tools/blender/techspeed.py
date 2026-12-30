"""Techspeed (Formula 1.6) por secoes, simetrico: roda.py -- techspeed.py <saida.glb> [n17|n33|n08|n05|n21|n12|n44|n77] [cinza]. Os cortes do rascunho serviram so de medida; nenhuma malha dele entra.
f a frente do eixo dianteiro, l esquerda, z do chao, em m. Escala pelos pneus do regulamento; entre-eixos, bitola e alturas ESTIMADOS."""
import math, os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI, os.path.join(os.path.dirname(AQUI), "tripo")]
import comum as Q; from comum import *
from minelli_m3_corpo import curva, secao, malha, passo
from minelli_m3 import perfil, asa, cantos, lamina, decalque, numero
WB, T, RF, RR = 2.49, 1.47, .2475, .2665
CINZA = "cinza" in sys.argv; NUM = next((a[1:] for a in sys.argv if a[:1] == "n" and a[1:].isdigit()), "17")
# carroceria, ponta do bico, asas, laterais (None = carroceria), numero, capacete, bico em agulha. 17 e 33 pelas fotos; as outras cores sao nossas
AM, BR, PR, AZ, VM, VD, LJ = (.80, .50, .006), (.84, .85, .86), (.012, .012, .013), (.006, .050, .46), (.50, .008, .010), (.008, .22, .045), (.80, .16, .006)
CORES = {"17": (AM, BR, BR, None, PR, VD, 0), "33": (AM, PR, PR, None, PR, BR, 1), "08": (AZ, BR, BR, BR, BR, AZ, 0), "05": (VM, BR, PR, None, BR, VM, 0), "21": (VD, AM, AM, AZ, BR, AM, 0), "12": (BR, VM, VM, AZ, AZ, VM, 1), "44": (LJ, PR, PR, PR, PR, LJ, 1), "77": (PR, (.62, .36, .05), (.62, .36, .05), None, (.80, .55, .15), PR, 0)}
COR = CORES[NUM]; N33 = bool(COR[6])

# ---- casco: bico em cupula e borda do cockpit ---- f, topo, ombro l, flanco l, flanco z, baixo l, baixo z
TRAS = [(0, .604, .150, .186, .350, .194, .068), (-.16, .636, .162, .198, .370, .198, .063), (-.32, .660, .174, .212, .390, .202, .060), (-.48, .668, .186, .228, .400, .206, .058), (-.65, .660, .200, .242, .410, .220, .056), (-.85, .640, .214, .256, .420, .240, .056), (-1.05, .632, .224, .266, .420, .255, .056), (-1.25, .650, .230, .274, .420, .262, .056), (-1.46, .690, .234, .280, .420, .268, .056)]
# frente do no 17: bico de pato, fino e levantado, que alarga depressa; frente do no 33: agulha baixa e pontuda (lidas nas fotos)
CASCO = ([(1.000, .252, .010, .014, .236, .015, .226), (.90, .296, .034, .044, .258, .046, .222), (.78, .346, .054, .070, .268, .074, .216), (.63, .410, .076, .098, .282, .106, .206), (.47, .472, .098, .128, .300, .140, .180), (.31, .530, .118, .152, .320, .166, .110), (.15, .572, .136, .172, .340, .184, .080)] if N33 else
         [(.875, .314, .068, .083, .284, .085, .268), (.80, .346, .072, .094, .286, .098, .262), (.72, .381, .078, .110, .286, .118, .238), (.62, .422, .088, .130, .284, .148, .168), (.50, .470, .104, .148, .292, .166, .108), (.34, .526, .122, .164, .310, .180, .082), (.17, .572, .138, .176, .330, .188, .074)])+TRAS
F_BOCA, F_FIM = -.60, -1.46; baixo_c = curva([(q[0], q[6]) for q in CASCO], True); casco_ = curva(CASCO)
def casco_c(f): v = np.array(casco_(f)); v[5] = baixo_c(f)[0]; return v
F_CEU = .36      # daqui para a frente o casco e aberto embaixo
BOCA_FS = [F_BOCA-.42*(1-(1-y**2.1)**(1/3.2)) for y in np.linspace(0, .97, 30)]+[F_BOCA+1e-4]
def boca(f): x = np.clip((F_BOCA-f)/.42, 0, 1); return .200*(1-(1-x)**3.2)**(1/2.1)-.020*np.clip((-1.05-f)/.36, 0, 1)**2
def aba(f): x = np.clip((-1.16-f)/.27, 0, 1); return x*x*(3-2*x)      # a borda sobe em curva ate a carenagem do santantonio
def casco(f):
    t, ql, wl, wz, bl, bz = casco_c(f); o = float(boca(f)); h = float(aba(f)); fech = f > F_BOCA; g = .012*min(1, o/.05); q = min(max(ql, o+.030), wl-.010); zt = t+(.885-t)*h; q += (.196-q)*h
    P = [(0, t), (1e-4, t), (2e-4, t)] if fech else [(o+g, zt-.050), (o+g/3, zt-.018), (o, zt)]; m = np.clip((F_BOCA+.25-f)/.35, 0, 1)
    S = secao(P+[(q, zt), (wl, wz), (bl, bz), (0, bz-.004) if f < F_CEU else (bl-.010, bz+.001)], [.012 if not fech else 1e-5, .012 if o > 0 else 1e-5, .115-.075*m, .16, .030 if f < F_CEU else .004], [0, 0, 0, .008, .004 if f < F_CEU else 0, 0])
    if fech: S[:, 1] += (.016-.010*m)*np.cos(np.clip(S[:, 0]/max(q, .01), 0, 1)*math.pi/2)**2*(S[:, 1] > t-.006)
    return S


# ---- tampa do motor: espinha do santantonio ate o cambio ---- f, topo, espinha l,z, ombro l,z, flanco l,z, baixo l,z
TAMPA = [(-1.463, .887, .186, .884, .2445, .640, .281, .420, .272, .20), (-1.62, .888, .150, .868, .258, .690, .286, .440, .280, .20), (-1.80, .862, .100, .835, .258, .700, .284, .450, .280, .21), (-2.00, .812, .074, .786, .250, .680, .276, .440, .270, .23), (-2.20, .748, .064, .728, .232, .640, .252, .430, .246, .26), (-2.40, .680, .058, .664, .200, .590, .214, .420, .208, .30), (-2.60, .612, .050, .600, .160, .545, .170, .420, .166, .35), (-2.74, .566, .044, .556, .128, .515, .136, .425, .132, .38)]
tampa_c = curva(TAMPA)
def tampa(f): t, sl, sz, ol, oz, fl, fz, bl, bz = tampa_c(f); return secao([(0, t), (sl, sz), (ol, oz), (fl, fz), (bl, bz), (bl-.014, bz-.002)], [.060, .085, .14, .010], [.002, -.010, .004, .003, 0])


# ---- laterais ---- f, topo na parede, borda l,z, barriga l,z, baixo l,z
LATERAL = [(-.50, .402, .520, .352, .545, .270, .528, .058), (-.70, .408, .556, .362, .582, .270, .560, .056), (-1.00, .410, .570, .366, .596, .262, .572, .056), (-1.35, .408, .556, .360, .582, .255, .560, .056), (-1.70, .398, .510, .340, .540, .245, .525, .058), (-2.00, .378, .430, .312, .478, .225, .470, .062), (-2.26, .350, .330, .285, .400, .200, .400, .068)]
lateral_c = curva(LATERAL); F_POD = -.500
def parede(f, z=.40): S = casco(f) if f >= F_FIM else tampa(f); k = np.argmax(S[:, 0]); q = S[k:] if z < S[k, 1] else S[:k+1]; q = q[np.argsort(q[:, 1])]; return float(np.interp(z, q[:, 1], q[:, 0]))
def lateral(f):
    zi, ol, oz, wl, wz, bl, bz = lateral_c(f); x = np.clip((F_POD-f)/.10, 0, 1); e = .93+.07*math.sqrt(max(0, 1-(1-x)**2)); c = .21; g = lambda z: c+(z-c)*e; p = parede(f, zi+.03)-.004
    return secao([(p-.004, g(zi)+.060), (p+.008, g(zi)), (ol*e, g(oz)), (wl*e, g(wz)), (bl*e, g(bz)), (.18, g(bz))], [.070, .055, .12, .030], [0, .006, .004, .006, 0])


# ---- cone da suspensao: nasce em ponta no lado do bico, engorda para tras e acaba cortado, com os bracos saindo do buraco ---- f, l do meio, z do meio, raio l, raio z
CONE = [(.60, .094, .292, .012, .014), (.50, .132, .298, .030, .030), (.36, .184, .306, .054, .048), (.22, .214, .314, .074, .060), (.10, .236, .320, .086, .066), (.045, .243, .322, .086, .066)]
cone_c = curva(CONE, True)
def anel(c, f, k=1., n=40): l, z, a, h = c(f); t = np.linspace(-math.pi, math.pi, n); return np.array([(l+k*a*math.cos(x), z+k*h*math.copysign(abs(math.sin(x))**.92, math.sin(x))) for x in t])
# calombo da haste, mais alto e atras do cone
CALOMBO = [(.20, .122, .420, .010, .012), (.12, .158, .430, .034, .034), (.02, .172, .440, .050, .044), (-.08, .182, .446, .052, .044), (-.13, .186, .448, .048, .042)]
calombo_c = curva(CALOMBO, True)
# ---- aba: sai da parede atras dos bracos e abre ate a borda da lateral ---- f, l de fora, z do meio, meia altura
OMBRO = [(-.13, .200, .352, .020), (-.22, .236, .354, .032), (-.33, .318, .356, .036), (-.44, .440, .355, .038), (-.505, .515, .350, .040), (-.56, .530, .345, .040)]
ombro_c = curva(OMBRO, True)
def ombro(f): l, z, h = ombro_c(f); p = parede(f, z)-.03; t = np.linspace(math.pi/2, -math.pi/2, 26); r = min(.075, max(l-p, .01)*.8); return np.array([(p, z+h*1.25)]+[(l-r+r*math.cos(a), z+h*math.copysign(abs(math.sin(a))**.85, math.sin(a))) for a in t]+[(p, z-h*1.25)])


def pecas():
    comeca(WB, .40); m = I.mat; cz = (.36, .37, .38); m("livery", cz if CINZA else COR[0], .30, 0, 1.); m("bico_cor", cz if CINZA else COR[1], .30, 0, 1.); m("lado_cor", cz if CINZA or not COR[3] else COR[3], .30, 0, 1.); m("num_cor", COR[4], .35); m("num_placa", COR[4], .35); m("white", BR if CINZA else COR[5], .25); m("rim", (.70, .70, .71) if not N33 else (.03, .03, .032), .36, .3); m("branco", (.84, .85, .86), .32, 0, 1.); m("braco", (.030, .030, .032), .42, .4); m("caixa", (.22, .22, .225), .5, .6); m("suit", (.02, .02, .025), .85); m("gap", (.01, .01, .012), .6); m("escuro", (.014, .014, .015), .62); m("asa_cor", cz if CINZA else COR[2], .30, 0, 1.)
    rodas(RF, RR, T, T, .178, .203, .1745, ("raios", 6), li=.60)
    for s in (1, -1):
        e = "d" if s > 0 else "e"; L = lambda n, a, b, *k: lamina(n+e, (a[0], s*a[1], a[2]), (b[0], s*b[1], b[2]), *k); z = -WB
        L("f_sup_f", (.10, .235, .330), (0, .625, .345)); L("f_sup_t", (-.30, .19, .335), (-.01, .625, .345)); L("f_inf_f", (.21, .13, .125), (.01, .635, .135)); L("f_inf_t", (-.34, .175, .110), (0, .635, .135)); L("f_push", (-.10, .190, .440), (0, .60, .165), .012); L("f_dir", (.095, .235, .305), (.085, .63, .215), .009)
        plate("f_manga"+e, [(-.035, .115), (.035, .115), (.045, .24), (.03, .365), (-.03, .365), (-.045, .24)], "l", *sorted((s*.615, s*.650)), "caixa", .006)
        L("t_sup", (z+.24, .20, .420), (z+.045, .600, .385), .015); L("t_esc", (z-.10, .125, .400), (z+.012, .600, .368), .016); L("t_push", (z+.10, .200, .470), (z+.03, .595, .180), .012); L("t_inf_f", (z+.42, .24, .125), (z+.030, .615, .140)); L("t_inf_t", (z-.150, .100, .165), (z-.030, .615, .140))
        tube("semieixo"+e, [(z, s*.13, RR+.005), (z, s*.62, RR)], .014, "metal", 14); tube("coifa"+e, [(z, s*.125, RR+.005), (z, s*.165, RR+.005), (z, s*.205, RR+.004)], [.050, .042, .026], "rubber", 18)
        plate("t_manga"+e, [(z-.05, .125), (z+.05, .125), (z+.06, .27), (z+.045, .40), (z-.02, .40), (z-.06, .27)], "l", *sorted((s*.600, s*.632)), "caixa", .006)
        tube("mola_t"+e, [(z+.06, s*.165, .505), (z-.20, s*.120, .455)], .028, "metal", 16)
        tube("escape"+e, [(z+.30, s*.19, .30), (z+.02, s*.17, .32), (z-.24, s*.15, .335)], .030, "metal", 18) if s > 0 else None
    z = -WB; tube("caixa_seca", [(z+.34, 0, .255), (z+.12, 0, .260), (z+.06, 0, .265)], [.180, .160, .130], "caixa", 28); plate("cambio", [(z+.08, .13), (z-.33, .15), (z-.36, .20), (z-.36, .32), (z-.10, .385), (z+.08, .39)], "l", -.115, .115, "caixa", .018); plate("macaco", [(z-.36, .19), (z-.42, .19), (z-.42, .23), (z-.36, .23)], "l", -.05, .05, "metal", .004)
    # asa traseira: plano alto, placas grandes, segundo plano embaixo (nº 17); nº 33 com placas mais largas e um plano so. Regra: ate 90 cm de largura, 95 de altura, 80 atras do eixo
    f0 = z-.42
    for s in (1, -1):
        plate("pilar%d" % s, [(z-.22, .34), (z-.34, .32), (f0-.17, .790 if N33 else .455), (f0-.05, .780 if N33 else .455)], "l", s*.065-.004, s*.065+.004, "escuro", .001)
        C_ = [(f0+.02, .900), (f0-.33, .900), (f0-.35, .600), (f0+.02, .600)] if N33 else [(f0+.02, .915), (f0-.30, .915), (f0-.33, .420), (f0+.01, .400)]
        plate("placa_t%d" % s, [tuple(p) for p in cantos(C_, [.03]*4)], "l", s*.436-.0025, s*.436+.0025, "livery", .001)
    asa("asa_t2", perfil((f0, .805), (f0-.285, .885), .11, .08), .435, "escuro" if N33 else "asa_cor")
    if not N33: asa("asa_t1", perfil((f0, .455), (f0-.25, .500), .10, .07), .435, "asa_cor")
    # asa dianteira
    asa("asa_d1", perfil((.800, .086), (.500, .112), .07, .05) if N33 else perfil((.950, .078), (.715, .110), .10, .08), .640, "escuro" if N33 else "asa_cor")
    for s in (1, -1): plate("placa_d%d" % s, [tuple(p) for p in cantos([(.825, .058), (.825, .136), (.480, .170), (.480, .058)] if N33 else [(.965, .048), (.965, .108), (.725, .208), (.700, .208), (.700, .048)], [.015]*5)], "l", *sorted((s*.640, s*.645)), "livery" if N33 else "asa_cor", .001)
    piloto((-.985, 0, .555), (-1.15, .17), (-1.395, .535), (-1.285, .800), (-.62, .42), (-.14, .26), cor="suit", apoio=(-1.452, .71)); pedais(-.10, 0, .16)


def carroceria():
    def peca(n, sec, fs, mat="livery"): V, F = malha(sec, fs); return obj(n, V, F, mat)
    # ponta do bico fechada em arco
    f0 = CASCO[0][0]; A = casco(f0); c = np.array([0, CASCO[0][6]+.012]); h = .012 if N33 else .040; Tt = [(f0+h*math.sin(t), c+(A-c)*np.array([.80+.20*math.cos(t) if not N33 else .45+.55*math.cos(t), math.cos(t)])) for t in np.linspace(0, math.pi/2*.97, 12)]; k = len(A); V, F = [], []
    for s in (1, -1): o = len(V); V += [(f, s*p[0], p[1]) for f, q in Tt for p in q]; F += [tuple(o+x for x in ((i*k+j, (i+1)*k+j, (i+1)*k+j+1, i*k+j+1)[::s])) for i in range(len(Tt)-1) for j in range(k-1)]
    n = len(Tt)-1; F.append(tuple([n*k+j for j in range(k)]+[len(V)-1-j for j in range(k)])); obj("ponta", V, F, "bico_cor"); fc = .30 if N33 else .80
    peca("bico_f", casco, passo(f0, fc, .02), "bico_cor"); bico = peca("bico", casco, passo(fc, F_FIM, .020, BOCA_FS))
    peca("tampa", tampa, passo(F_FIM-.003, -2.74, .022)); q = tampa(-2.74); obj("tampa_fim", [(-2.74, x, z) for x, z in q]+[(-2.74, -x, z) for x, z in q[::-1]], [tuple(range(2*len(q)))], "escuro")
    fr = [F_POD-.10*(1-math.cos(t)) for t in np.linspace(0, math.pi/2, 12)]; peca("laterais", lateral, np.array(sorted(set(np.round(fr+list(np.linspace(F_POD-.10, -2.26, 60)), 5)), reverse=True)), "lado_cor" if COR[3] else "livery"); peca("ombro", ombro, passo(-.13, -.56, .012), "lado_cor" if COR[3] else "livery")
    for nome, cc, fa, fb in (("cone", cone_c, .60, .045), ("calombo", calombo_c, .20, -.13)):
        peca(nome, lambda f: anel(cc, f), passo(fa, fb, .016)); peca(nome+"_dentro", lambda f: anel(cc, f, .90), [fb+.0001, fb+.05], "escuro")
        q = anel(cc, fb, 1.); d = anel(cc, fb, .90); peca(nome+"_beira", lambda f: q if f > fb+.00005 else d, [fb+.0001, fb]); d2 = anel(cc, fb+.05, .90)
        for s in (1, -1): obj(nome+"_fundo%d" % s, [(fb+.05, s*x, z) for x, z in d2[:-1]], [tuple(range(len(d2)-1))], "escuro")
    # forro preto por baixo do bico aberto, e o bloco que segura a asa
    def forro(f): t, ql, wl, wz, bl, bz = casco_c(f); return secao([(0, t-.030), (max(ql-.012, .004), t-.034), (max(wl-.011, .005), wz), (max(bl-.011, .005), bz+.0015)], [.09, .12])
    peca("forro", forro, passo(F_CEU+.01, CASCO[0][0]-.02, .02)[::-1] if 0 else passo(CASCO[0][0]-.02, F_CEU+.01, .02), "escuro"); S = casco(F_CEU+.02); obj("forro_fundo", [(F_CEU+.02, x, z) for x, z in S]+[(F_CEU+.02, -x, z) for x, z in S[::-1]], [tuple(range(2*len(S)))], "escuro")
    for s in (1, -1): plate("pescoco%d" % s, [(.80 if not N33 else .70, .092), (.77 if not N33 else .66, .110), (.60, .250), (.42, .250), (.42, .130), (.62 if not N33 else .55, .100)], "l", *sorted((s*.040, s*.046)), "escuro", .001)
    for ff, nome in ((-2.26, "fim"), (F_POD-.035, "entrada")):
        q = lateral(ff)
        for s in (1, -1): obj("lateral_%s%d" % (nome, s), [(ff, s*(x-.004), z) for x, z in q]+[(ff, s*.18, .30)], [tuple(range(len(q)+1))], "escuro")
    def dentro(f): t, ql, wl, *_ = casco_c(f); o = float(boca(f)); w = wl-.022; h = float(aba(f)); return secao([(o+.012*min(1, o/.05) if f < F_BOCA else 0, t-.046+(.835-t)*h), (min(w, .238), .50), (min(w, .225), .18), (0, .130)], [.05, .06])
    peca("banheira", dentro, passo(.05, -1.44, .03, BOCA_FS), "dark"); plate("fundo", [(-1.43, .13), (-1.44, .13), (-1.462, .86), (-1.452, .86)], "l", -.200, .200, "dark", .002)
    # santantonio: arco redondo preto encostado na carenagem
    H = [(-1.452-.02*math.sin(a), .178*math.copysign(abs(math.cos(a))**.8, math.cos(a)), .70+.272*math.sin(a)**.9) for a in np.linspace(0, math.pi, 40)]; tube("santantonio", H, .021, "escuro", 18)
    A_ = [(-.52, .46), (-.60, .535), (-1.0, .56), (-1.7, .515), (-2.05, .455), (-2.36, .36), (-2.36, 0)]; plate("assoalho", A_+[(f, -l) for f, l in A_[::-1][1:]], "z", .036, .050, "escuro", .002)
    # espelhos
    for s, t in ((1, "L"), (-1, "R")):
        c = np.array([-.62, s*.355, .660]); lamina("esp_h"+t, (-.66, s*.215, .600), tuple(c-[.0, s*.03, .02]), .008, "escuro"); loft_("esp"+t, c, s); espelho(t, tuple(c+np.array([-.038, 0, 0])), (-1, -s*.12, .03), .125, .058)
    # frisos: emenda do bico, da tampa e rasgos no alto das laterais
    for ff, sc in ((.02, casco), (-1.463, casco)):
        S = sc(max(ff, F_FIM)); e = [(ff, x, z) for x, z in S if z > .42 and x > .001]
        if ff > 0:
            for s in (1, -1): I.seam(bico, [(f, s*x, z) for f, x, z in e[::3]+[e[-1]]])
    e = [(-1.4615, x*1.001, z) for x, z in tampa(-1.463) if z > .43]
    for s in (1, -1): tube('friso_t', [(f, s*x, z) for f, x, z in e[::3]+[e[-1]]], .0032, 'gap', 6)
    for s in (1, -1):
        for j in range(4):
            f1 = -.80-.075*j; V = []
            for ff in (f1, f1-.040):
                S = lateral(ff); q = S[:np.argmax(S[:, 0])+1]
                for l in np.linspace(.335, .470, 6): V.append((ff-.03*(l-.335)/.135, s*l, float(np.interp(l, q[:, 0], q[:, 1]))+.0012))
            obj("rasgo%d%d" % (s, j), V, [(i, i+1, i+7, i+6)[::-s] for i in range(5)], "escuro")


def numeros():
    """Numero no bico (17 e iguais) ou nos lados da tampa (agulha), e nas placas da asa traseira."""
    ob = bpy.data.objects
    if not N33: decalque("num", ob["bico"], numero(NUM, .165, .125), (.36, 0, .52), (0, 1, 0), (-1, 0, 0), (0, 0, -1), "num_cor")
    for s in (1, -1):
        if N33: decalque("num_l%d" % s, ob["tampa"], numero(NUM, .20, .155), (-1.78, s*.265, .625), (-s, 0, 0), (0, 0, 1), (0, -s, 0), "num_cor")
        decalque("num_t%d" % s, ob["placa_t%d" % s], numero(NUM, .19, .165), (-WB-.42-.155, s*.436, .755 if N33 else .68), (-s, 0, 0), (0, 0, 1), (0, -s, 0), "num_placa" if COR[0] == PR or COR[0] != COR[4] else "num_cor")


def loft_(nome, c, s):
    V = []; k = 28; R_ = ((-.036, 1.), (-.010, 1.), (.015, .85), (.032, .55), (.040, .15))
    for d, e in R_: V += [(c[0]+d-.12*s*y+.03*z, c[1]+y, c[2]+z) for y, z in ((.074*e*math.copysign(abs(math.cos(a))**.6, math.cos(a)), .039*e*math.copysign(abs(math.sin(a))**.6, math.sin(a))) for a in np.linspace(0, 2*math.pi, k, endpoint=False))]      # a capa gira junto com o vidro
    obj(nome, V, [(i*k+j, i*k+(j+1) % k, (i+1)*k+(j+1) % k, (i+1)*k+j) for i in range(len(R_)-1) for j in range(k)]+[tuple(range(k)), tuple(range(len(V)-k, len(V)))], "livery")


def previa(pasta):
    """Seis vistas em cinza numa folha."""
    from mathutils import Vector
    sc = bpy.context.scene; w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.80, .85, .92, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .75
    s = bpy.data.lights.new("s", "SUN"); s.energy = 3; s.angle = .15; so = bpy.data.objects.new("s", s); so.rotation_euler = (.55, .45, 0); sc.collection.objects.link(so); bpy.ops.mesh.primitive_plane_add(size=30); p = bpy.context.object; I.mat("chao", (.30, .30, .31), .8); p.data.materials.append(I.MAT["chao"])
    c = bpy.data.cameras.new("c"); co = bpy.data.objects.new("c", c); sc.collection.objects.link(co); sc.camera = co; g = lambda q: Vector((-q[1], q[0]+I.A, q[2])); r = sc.render; r.engine = "CYCLES"; sc.cycles.samples = 24; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 3; r.resolution_x, r.resolution_y = 960, 540
    try: q = bpy.context.preferences.addons["cycles"].preferences; q.compute_device_type = "OPTIX"; q.get_devices(); [setattr(d, "use", True) for d in q.devices]; sc.cycles.device = "GPU"
    except Exception as x: print("sem placa", x)
    for n, (o, a, lente) in enumerate((((4.6, 3.0, 1.5), (-.95, 0, .36), 58), ((-1.0, 7.5, .75), (-1.0, 0, .45), 62), ((-6.0, 3.6, 1.7), (-1.3, 0, .40), 58), ((-.95, .01, 8.5), (-1.0, 0, 0), 64), ((3.4, 1.35, .95), (.30, 0, .32), 62), ((2.4, 0, .55), (.2, 0, .33), 42))):
        a, o = g(a), g(o); co.location = o; co.rotation_euler = (a-o).to_track_quat("-Z", "Y").to_euler(); c.lens = lente; r.filepath = os.path.join(pasta, "v%d.png" % n); bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    saida = os.path.abspath(sys.argv[1]); pecas(); carroceria(); CINZA or numeros()
    if "previa" in sys.argv: previa(os.path.dirname(saida))
    else: grava(saida)
