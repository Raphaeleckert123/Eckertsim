"""Sigma P1 G5 em especificacao P2 (Tarumã, 2023, no 12 de Jindra Kraucher, quatro cilindros turbo) -> game/carros/sigma/sigma.glb. Medidas, origem e erro de cada uma: docs/sigma_medidas.md.
Quatro superficies por secoes medidas em ate sete fotos do mesmo carro: para-lama dianteiro, bico com cabine e dorso, pontao e traseira. Pecas e cortes: mc40.py e mrx.py.
Eixos: f a frente do eixo dianteiro, l para a esquerda, z do chao para cima. Tabelas em mm."""
import math, os, sys
import bpy, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ir18 as I, surf, mc40 as M, mrx as X, sigma_mapa as SM
from ir18 import loft, foil, tube, plate, obj, mat
from mc40 import prisma, quad
from mrx import Chapa, fino
WB, FRONT = 2.88, .44; I.A = WB*(1-FRONT); RF, RR, WF, WR, ARO = .302, .303, .27, .29, .232; TF, TR = 1.67, 1.686; SEAT = 0.
R_ = M.R_
M.pinta_uv = lambda v, n: SM.uv((v[1]-I.A)*1000, -v[0]*1000, v[2]*1000, abs(n[2])*(1.05 if FAIXA_[0] else .62) > abs(n[0]) or abs(n[1]) > .8, FAIXA_[0])
FAIXA_ = [False]                                          # True enquanto se pinta a cabine, que tem faixa propria no mapa
X.SOL = SM.SOL
esp_l = lambda R: [[(a, -b, c) for a, b, c in r] for r in R]

# arcos das rodas (f, z): media de quatro fotos
ARCOF = [(332, 60), (334, 170), (332, 245), (312, 385), (250, 500), (150, 592), (50, 630), (-60, 626), (-172, 585), (-272, 495), (-340, 390), (-370, 280), (-352, 160), (-330, 55)]
ARCOT = [(-2540, 40), (-2524, 180), (-2522, 300), (-2548, 430), (-2605, 520), (-2690, 588), (-2790, 624), (-2880, 632), (-2985, 605), (-3085, 540), (-3160, 450), (-3208, 350), (-3235, 240), (-3240, 130)]
# para-lama dianteiro: altura -> frente da face (em l 640), e crista ao longo do carro
FACE = [(70, 762), (150, 757), (230, 744), (330, 712), (420, 662), (500, 592), (560, 520), (605, 425)]
CRISTA = [(330, 634), (230, 647), (70, 660), (-71, 661), (-284, 649), (-426, 627), (-560, 600)]


def paralama():
    """Secoes de fora para dentro: lateral, canto, face, quina de dentro e parede. As primeiras sao de altura constante (a face), as outras de f constante."""
    R = []
    for z, b in FACE:
        u = min(1, max(0, (z-150)/330)); t = (z-70)/535; e = max(0, (z-430)/175); w = lambda l, k: l-k*e*e
        R.append([(345, w(972, 6), 70+264*t), (470-120*t**1.5, w(964, 4), 70+390*t), (max(342, b-215-60*u), w(922, -14), 70+495*t), (max(340, b-105-70*u), w(856, -30), 70+540*t), (b-34, w(745, -40), z), (b, 650, z), (b-20, 600, z-2)])
    for f, z in CRISTA:
        k = max(0, (-185-f)/683); i = 612 if f > -60 else 612+(-60-f)*.27; h = min(1, max(0, (70-f)/300)); R.append([(f, 966, (z-300)*(1-h)+60*h), (f, 960, z-170), (f, 938, z-72), (f, 893, z-18), (f, 790, z), (f, max(665, i+45), z+1), (f, i+4, z-16)])
    R += [[(-700, 962, 60), (-700, 960, 390), (-700, 948, 482), (-700, 915, 530), (-700, 868, 553), (-700, 822, 566), (-700, 790, 552)],
          [(-868, 960, 60), (-868, 961, 310), (-868, 957, 405), (-868, 942, 465), (-868, 922, 492), (-868, 900, 506), (-868, 882, 496)]]
    return R


# bico, para-brisa, teto e dorso: meia secao da beirada de baixo ate o centro
MIOLO = [[(985, 150, 246), (992, 146, 262), (996, 132, 280), (998, 108, 291), (1000, 62, 299), (1002, 30, 302), (1003, 0, 303)],
         [(925, 166, 242), (925, 166, 282), (926, 152, 315), (928, 124, 335), (930, 72, 346), (931, 36, 349), (932, 0, 350)],
         [(836, 180, 240), (836, 181, 300), (836, 168, 344), (836, 140, 370), (836, 86, 384), (836, 40, 389), (836, 0, 391)],
         [(600, 226, 345), (600, 227, 392), (600, 212, 432), (600, 184, 458), (600, 128, 476), (600, 62, 485), (600, 0, 488)],
         [(366, 278, 455), (366, 277, 485), (366, 258, 516), (366, 226, 538), (366, 164, 553), (366, 80, 565), (366, 0, 569)],
         [(100, 356, 562), (100, 351, 584), (100, 328, 604), (100, 288, 613), (100, 212, 617), (100, 104, 630), (100, 0, 637)],
         [(-90, 408, 590), (-90, 404, 616), (-88, 384, 634), (-80, 342, 640), (-64, 250, 633), (-30, 120, 640), (-10, 0, 656)],
         [(-300, 446, 588), (-300, 438, 616), (-296, 416, 636), (-284, 372, 640), (-215, 252, 632), (-122, 130, 637), (-85, 0, 670)],
         [(-560, 470, 585), (-556, 446, 625), (-548, 408, 648), (-440, 380, 656), (-300, 262, 668), (-196, 140, 688), (-172, 0, 716)],
         [(-610, 474, 585), (-600, 448, 660), (-584, 384, 740), (-490, 348, 756), (-385, 262, 768), (-300, 140, 780), (-280, 0, 788)],
         [(-650, 478, 583), (-636, 452, 680), (-606, 356, 836), (-566, 310, 854), (-505, 224, 868), (-466, 118, 872), (-456, 0, 873)],
         [(-720, 482, 582), (-712, 460, 690), (-690, 384, 850), (-664, 312, 925), (-618, 218, 957), (-590, 114, 953), (-582, 0, 951)],
         [(-890, 484, 580), (-890, 463, 670), (-890, 404, 822), (-885, 330, 938), (-872, 230, 992), (-864, 118, 1010), (-860, 0, 1014)],
         [(-1150, 484, 578), (-1150, 464, 675), (-1150, 408, 822), (-1150, 332, 940), (-1150, 232, 990), (-1150, 118, 1008), (-1150, 0, 1013)],
         [(-1400, 470, 576), (-1400, 452, 670), (-1400, 400, 802), (-1400, 326, 912), (-1400, 230, 966), (-1400, 118, 986), (-1400, 0, 992)],
         [(-1600, 436, 575), (-1600, 420, 655), (-1600, 375, 765), (-1600, 306, 862), (-1600, 216, 916), (-1600, 112, 938), (-1600, 0, 944)],
         [(-1850, 384, 572), (-1850, 368, 638), (-1850, 328, 716), (-1850, 270, 786), (-1850, 192, 838), (-1850, 100, 860), (-1850, 0, 866)],
         [(-2100, 330, 566), (-2100, 316, 612), (-2100, 282, 664), (-2100, 232, 716), (-2100, 166, 752), (-2100, 86, 768), (-2100, 0, 772)],
         [(-2300, 288, 556), (-2300, 276, 590), (-2300, 248, 624), (-2300, 206, 660), (-2300, 150, 683), (-2300, 78, 694), (-2300, 0, 697)],
         [(-2500, 252, 540), (-2500, 243, 562), (-2500, 222, 585), (-2500, 190, 608), (-2500, 142, 622), (-2500, 74, 630), (-2500, 0, 632)],
         [(-2750, 222, 512), (-2750, 216, 530), (-2750, 202, 546), (-2750, 180, 560), (-2750, 140, 571), (-2750, 74, 577), (-2750, 0, 579)],
         [(-3010, 200, 492), (-3010, 196, 504), (-3010, 186, 514), (-3010, 170, 522), (-3010, 136, 529), (-3010, 72, 533), (-3010, 0, 535)],
         [(-3300, 176, 478), (-3300, 173, 488), (-3300, 164, 495), (-3300, 150, 500), (-3300, 120, 504), (-3300, 64, 506), (-3300, 0, 507)]]
# pontao: da soleira ao encontro com a cabine
PONTAO = [[(-640, 904, 60), (-640, 904, 200), (-640, 898, 340), (-640, 872, 440), (-640, 780, 510), (-640, 620, 560), (-640, 460, 578)],
          [(-900, 906, 60), (-900, 908, 200), (-900, 906, 360), (-900, 884, 474), (-900, 770, 534), (-900, 610, 566), (-900, 468, 582)],
          [(-1235, 894, 60), (-1235, 899, 180), (-1235, 922, 350), (-1235, 932, 470), (-1235, 868, 530), (-1235, 700, 562), (-1235, 470, 586)],
          [(-1500, 885, 60), (-1500, 889, 170), (-1500, 938, 340), (-1500, 966, 468), (-1500, 912, 532), (-1500, 720, 564), (-1500, 440, 586)],
          [(-1744, 878, 60), (-1744, 880, 160), (-1744, 944, 335), (-1744, 983, 470), (-1744, 946, 534), (-1744, 740, 566), (-1744, 395, 585)],
          [(-1900, 872, 60), (-1900, 874, 160), (-1900, 946, 335), (-1900, 984, 468), (-1900, 950, 534), (-1900, 740, 566), (-1900, 362, 582)],
          [(-2130, 864, 60), (-2130, 866, 160), (-2130, 944, 330), (-2130, 978, 450), (-2130, 948, 505), (-2130, 740, 520), (-2130, 330, 520)]]
# traseira: soleira, lateral, ombro, crista do para-lama, vale, conves da tampa do motor
TRAS = [[(-1888, 958, 60), (-1888, 970, 220), (-1888, 985, 420), (-1888, 982, 550), (-1888, 934, 602), (-1888, 800, 606), (-1888, 690, 596), (-1888, 540, 588), (-1888, 360, 588)],
        [(-2060, 974, 60), (-2060, 980, 220), (-2060, 988, 420), (-2060, 982, 575), (-2060, 868, 632), (-2060, 752, 606), (-2060, 672, 572), (-2060, 520, 566), (-2060, 325, 564)],
        [(-2290, 984, 60), (-2290, 987, 220), (-2290, 990, 430), (-2290, 980, 605), (-2290, 790, 662), (-2290, 672, 614), (-2290, 620, 552), (-2290, 480, 550), (-2290, 280, 548)],
        [(-2570, 985, 60), (-2570, 988, 220), (-2570, 990, 450), (-2570, 982, 634), (-2570, 766, 697), (-2570, 640, 622), (-2570, 590, 534), (-2570, 440, 532), (-2570, 232, 531)],
        [(-2755, 985, 60), (-2755, 988, 220), (-2755, 990, 465), (-2755, 982, 645), (-2755, 758, 710), (-2755, 630, 622), (-2755, 574, 518), (-2755, 425, 515), (-2755, 214, 514)],
        [(-2880, 985, 60), (-2880, 988, 220), (-2880, 990, 470), (-2880, 982, 648), (-2880, 754, 714), (-2880, 626, 618), (-2880, 568, 510), (-2880, 416, 506), (-2880, 205, 505)],
        [(-2985, 985, 60), (-2985, 988, 220), (-2985, 989, 465), (-2985, 981, 640), (-2985, 756, 709), (-2985, 626, 610), (-2985, 568, 502), (-2985, 412, 498), (-2985, 198, 497)],
        [(-3100, 985, 60), (-3100, 987, 220), (-3100, 988, 440), (-3100, 979, 615), (-3100, 764, 690), (-3100, 632, 590), (-3100, 572, 494), (-3100, 410, 490), (-3100, 190, 488)],
        [(-3240, 984, 85), (-3240, 985, 230), (-3240, 986, 420), (-3240, 974, 582), (-3240, 786, 654), (-3240, 654, 564), (-3240, 592, 486), (-3240, 410, 482), (-3240, 182, 481)],
        [(-3370, 983, 108), (-3370, 983, 245), (-3370, 983, 415), (-3370, 964, 568), (-3370, 812, 636), (-3370, 676, 542), (-3370, 612, 480), (-3370, 410, 477), (-3370, 180, 476)],
        [(-3505, 982, 131), (-3505, 979, 279), (-3505, 972, 440), (-3505, 940, 580), (-3505, 850, 618), (-3505, 700, 548), (-3505, 645, 476), (-3505, 420, 473), (-3505, 180, 473)]]
# janelas (f, z)
JANELA = [(-706, 652), (-1194, 654), (-1202, 760), (-1180, 852), (-850, 862), (-770, 760)]
# rasgos da tampa do motor (f0, f1, l de dentro, l de fora): foto de cima
RASGO = [(-1905, -1945, 385, 850), (-1968, -2030, 375, 740), (-2052, -2205, 365, 640)]+[(-2232-i*88, -2290-i*88, 352-i*14, 566-i*10) for i in range(7)]
LENTE = [(861, 515), (800, 492), (716, 440), (668, 350), (662, 270), (687, 229), (770, 262), (878, 336), (828, 366), (812, 400), (828, 445)]


def casca(nome, G, esp=4., eixo=2, s=1):
    """Chapa feita de uma grade pronta. eixo e s dizem para onde fica o lado de fora."""
    p = object.__new__(Chapa); p.G = G; N = surf.normals(G); p.N = N*(1 if N[..., eixo].sum()*s > 0 else -1); p.n, p.m = G.shape[:2]; p.cor = None; p.casca(nome, esp); return p


def lisa_l(G, k):
    """Alisa a grade ao longo das linhas, k vezes; as pontas ficam."""
    for _ in range(k): H = G.copy(); H[1:-1] = (G[:-2]+2*G[1:-1]+G[2:])/4; G = H
    return G


def parede(pl, nome):
    """Parede de dentro do para-lama: chapa plana da quina de dentro ate o vao por onde passam os bracos da suspensao."""
    A = pl.G[:, -1]; B = []; s = np.sign(A[0, 1])
    for f, l, z in A:
        x = 330 if f > 330 else max(f, -330); h = 470+105*min(1, max(0, (330-abs(x))/150)); z_ = min(h, z-(14 if f > -330 else 60+(-330-f)*.25)); B.append((x, l+s*6, z_))
    B = np.array(B); return casca(nome, np.stack([A*(1-u)+B*u+[0, -s*3*math.sin(math.pi*u), 0] for u in np.linspace(0, 1, 5)], 1), 3., 1, -s)


def espelha(R): return [[(f, -l, z) for f, l, z in r[:-1]]+r[::-1] for r in R]


# para-brisa no plano inclinado do vidro (l, subida pelo vidro), meio carro: base curva, coluna e teto (medido nas fotos)
VIDRO = [(0, 442), (110, 452), (215, 482), (305, 528), (362, 592), (386, 672), (396, 768), (386, 846), (362, 904), (318, 921), (262, 896), (190, 868), (100, 849), (0, 842)]
VE, VN = np.array([-.855, 0, .518]), np.array([.518, 0, .855])


def contorno(S, Q, recuo=0., n=260):
    """Contorno fechado e liso deitado na superficie: devolve pontos e normais. recuo: mm para dentro, medido na propria chapa."""
    from mathutils import Vector as Vt; from mathutils.bvhtree import BVHTree
    G = np.asarray(S.G, float); a, b = G.shape[:2]; F = [t for i in range(a-1) for j in range(b-1) for t in ((i*b+j, i*b+j+1, i*b+b+j+1), (i*b+j, i*b+b+j+1, i*b+b+j))]; T = BVHTree.FromPolygons([Vt(p) for p in G.reshape(-1, 3)], F)
    liso = lambda X, k: X if k == 0 else liso((np.roll(X, 1, 0)+2*X+np.roll(X, -1, 0))/4, k-1)
    def anda(X): Z = np.r_[X, X[:1]]; t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Z, axis=0), axis=1))]; u = np.linspace(0, t[-1], n, endpoint=False); return np.stack([np.interp(u, t, Z[:, k]) for k in range(3)], 1)
    def deita(X): r = [T.find_nearest(Vt(p)) for p in X]; N = np.array([q[1] for q in r]); N[(N@VN) < 0] *= -1; return np.array([q[0] for q in r]), surf.unit(liso(N, 12))
    m = np.array(fino([(l, w, 0) for l, w in Q], 90))[:, :2]; m = np.r_[m, m[-2:0:-1]*[-1, 1]]; X = np.array([w*VE+[0, l, 0] for l, w in m]); Y = []
    for p in X: h = T.ray_cast(Vt(p+VN*900), Vt(-VN)); Y.append(h[0] if h[0] is not None else T.find_nearest(Vt(p+VN*640))[0])
    X = anda(np.array(Y)); P, N = deita(liso(X, 10)); P, N = deita(liso(anda(P), 6))
    if recuo:
        c = P.mean(0)
        for _ in range(4): d = np.cross(N, surf.unit(np.roll(P, -1, 0)-np.roll(P, 1, 0))); d *= np.sign(((c-P)*d).sum(1).mean()); P, N = deita(liso(P+d*recuo/4, 2))
    return P, N


def molde(nome, S, Q, recuo=0., h=30., aneis=9):
    """Solido cortante que acompanha a chapa: a parede do corte sai a 90 graus dela, e a beirada fica lisa mesmo onde o vidro deita."""
    from mathutils import Vector as Vt; from mathutils.bvhtree import BVHTree
    P, N = contorno(S, Q, recuo); n = len(P); G = np.asarray(S.G, float); a, b = G.shape[:2]; T = BVHTree.FromPolygons([Vt(p) for p in G.reshape(-1, 3)], [(i*b+j, i*b+j+1, i*b+b+j+1, i*b+b+j) for i in range(a-1) for j in range(b-1)]); c = P.mean(0); A = [(P, N)]
    for k in range(1, aneis):
        u = 1-k/aneis; r = [T.find_nearest(Vt(c+(p-c)*u)) for p in P]; M_ = np.array([q[1] for q in r]); M_[(M_@VN) < 0] *= -1; A.append((np.array([q[0] for q in r]), M_))
    V = np.concatenate([p+s*h*q for s in (1, -1) for p, q in A]); z = aneis*n; F = [(k*n+j, k*n+(j+1) % n, (k+1)*n+(j+1) % n, (k+1)*n+j) for k in range(aneis-1) for j in range(n)]; F += [tuple((aneis-1)*n+j for j in range(n))]; F += [tuple(q+z for q in f[::-1]) for f in F]+[(j, z+j, z+(j+1) % n, (j+1) % n) for j in range(n)]
    import bmesh; me = bpy.data.meshes.new(nome); me.from_pydata(M.B(V).tolist(), [], F); me.materials.append(I.MAT["dark"]); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(nome, me); bpy.context.collection.objects.link(o); M.CORT.append(o); return o


def materiais():
    M.materiais(2026, "sigma"); mat("paint", (.0092, .0395, .300), .22, 0, 1.); mat("branco", (.72, .73, .74), .28, 0, 1.); mat("lente", (.10, .115, .13), .04, 0, 0, .34); mat("prata", (.62, .63, .64), .26, .92); mat("led", (.9, .95, 1), .3, 0, 0, 1, 2.2); mat("laranja", (.72, .13, .03), .6); mat("titanio", (.23, .15, .10), .42, .85); mat("vidro", (.42, .46, .50), .03, 0, 0, .20); mat("placa_v", (.50, .012, .016), .35, 0, .8)


def carenagem():
    S = {}; lisa = lambda c, f, p: "azul"
    for s, t in ((1, "E"), (-1, "D")):
        m = (lambda R: R) if s > 0 else esp_l; lim = lambda a, b: (a, b) if s > 0 else (-b, -a); z_ = lambda Q: Q if s > 0 else [(a, -b) for a, b in Q[::-1]]
        pl = S["pl"+t] = casca("paralama_"+t, lisa_l(surf.patch(m(paralama()), 150, 16, cr={7: 40}), 4)); pa = S["pa"+t] = parede(pl, "parede_"+t)
        arf = [(f, z) for f, _, z in fino([(f, 0, z) for f, z in ARCOF], 60)]+[(-330, -80), (332, -80)]; art = [(f, z) for f, _, z in fino([(f, 0, z) for f, z in ARCOT], 60)]+[(-3240, -80), (-2540, -80)]
        lente = prisma("c_len"+t, LENTE if s > 0 else [(-a, b) for a, b in LENTE[::-1]], "f", 250, 1100, 12); ln = pl.copia("lente_"+t); ln.__class__ = Chapa; ln.cor = None; ln.corta(lente, "INTERSECT")
        pl.corta([prisma("c_af"+t, arf, "l", *lim(760, 1200)), lente, prisma("c_ven"+t, z_([(142, 676), (146, 868), (-172, 886), (-182, 694)]), "z", 560, 900, 12)])
        ln.fecha("lente", forro=True)
        pt = S["pt"+t] = Chapa("pontao_"+t, m(PONTAO), 90, 14, cc={4: 60}); tr = S["tr"+t] = Chapa("traseira_"+t, m(TRAS), 130, 16, cc={6: 40})
        vao = [(-2070, 40), (-2075, 260), (-2085, 312), (-2120, 330), (-2150, 300), (-2192, 170), (-2210, 40)]; pt.corta(prisma("c_vp"+t, vao, "l", *lim(700, 1100), 8)); tr.corta([prisma("c_vt"+t, [(-1870, 40), (-1870, 330)]+vao[2:], "l", *lim(700, 1100)), prisma("c_at"+t, art, "l", *lim(620, 1200))])
        for i, (f0, f1, a, b) in enumerate(RASGO): r = min(14, (f0-f1)*.3); tr.corta(prisma(f"c_ras{t}{i}", z_([(f0, a), (f0, b), (f1, b-(12 if i > 2 else 40)), (f1, a)]), "z", 440, 700, r))
    mi = S["mi"] = Chapa("miolo", espelha(MIOLO), 240, 33, esp=6.)
    pb = molde("c_pb", mi, VIDRO); jan = [prisma("c_jan"+t, JANELA, "l", *q, [26, 26, 60, 60, 60, 40]) for t, q in (("E", (300, 700)), ("D", (-700, -300)))]
    vid = []
    for n, c in (("frente", pb), ("E", jan[0]), ("D", jan[1])):
        g = mi.copia("vidro_"+n); g.__class__ = Chapa; g.cor = None; g.corta(molde("c_pb2", mi, VIDRO, 1.5) if n == "frente" else c, "INTERSECT"); d = molde("c_mol"+n, mi, VIDRO, 17.) if n == "frente" else prisma("c_mol"+n, M.encolhe(JANELA, 17), "l", *((300, 700) if n == "E" else (-700, -300)), [20, 20, 48, 48, 48, 30])
        h = g.copia("moldura_"+n); h.__class__ = Chapa; h.cor = None; h.corta(d); h.fecha("dark", forro=True); g.corta(d, "INTERSECT"); g.fecha("vidro", forro=False)
    mi.corta([pb]+jan)
    P_, N_ = contorno(mi, VIDRO); P_ = (P_-N_*9.)/1000; tube("borracha_vidro", [tuple(p) for p in P_]+[tuple(P_[0])], .0085, "dark", 8)      # por dentro, tampa o encontro da chapa com a moldura
    # dutos NACA ao lado do dorso e a boca de abastecimento
    for s, t in ((1, "E"), (-1, "D")): mi.corta(prisma("c_naca"+t, [(-2268, s*92), (-2300, s*196), (-2338, s*206), (-2318, s*120)][::s], "z", 560, 900, 8))
    for k, p in S.items(): FAIXA_[0] = k == "mi"; p.fecha(forro=True)
    for o in M.CORT: bpy.data.objects.remove(o)
    M.CORT.clear()
    risca("capo_m", mi, [(20, 370, 590), (20, 330, 622), (20, 220, 632), (20, 0, 652), (20, -220, 632), (20, -330, 622), (20, -370, 590)], False)
    risca("tampa_m", mi, [(-1700, 410, 590), (-1700, 385, 690), (-1700, 300, 830), (-1700, 180, 900), (-1700, 100, 915)])
    risca("porta_t", mi, [(-650, 473, 604), (-1262, 476, 604), (-1262, 452, 700), (-1262, 408, 822), (-1262, 330, 935), (-1230, 250, 984), (-1100, 226, 991), (-960, 224, 991), (-800, 236, 975)])
    for k, p in (("E", S["trE"]), ("D", S["trD"])): risca("tampa_l"+k, p, [(-1900, (1 if k == "E" else -1)*988, 372), (-2500, (1 if k == "E" else -1)*990, 372)], False)
    return S


def risca(nome, S, Q, par_=True, larg=5.):
    """Emenda de chapa: fita escura que acompanha a superficie. Cada amostra cai no plano tangente do ponto mais perto da grade."""
    C = np.concatenate([np.linspace(Q[i], Q[i+1], max(2, int(np.linalg.norm(np.subtract(Q[i+1], Q[i]))/12)), endpoint=False) for i in range(len(Q)-1)]+[np.array(Q[-1:], float)]); G, N = S.G.reshape(-1, 3), S.N.reshape(-1, 3); W, U = [], []
    for p in C: k = ((G-p)**2).sum(1).argmin(); W.append(p-N[k]*((p-G[k])@N[k])); U.append(N[k])
    W, U = np.array(W), np.array(U); t = surf.unit(np.gradient(W, axis=0)); q = surf.unit(np.cross(t, U))*larg/2; n = len(W)
    for s in (1, -1) if par_ else (1,): V = np.concatenate([W+q+U*1.4, W-q+U*1.4])*[1, s, 1]/1000; F = [(i, i+1, n+i+1, n+i) for i in range(n-1)]; o = obj(nome+("" if s > 0 else "D"), [tuple(v) for v in V], F, "linha"); a = o.data.polygons[0]; k = np.array(M.B(U[:1]*[1, s, 1]*1000)[0])-[0, I.A, 0]; (a.normal@__import__("mathutils").Vector(k) < 0) and o.data.flip_normals()


def tomada():
    """Entrada de ar do teto: caixa com a boca para a frente que some no dorso."""
    st = [(-889, 97, 985, 1102, 6), (-1000, 98, 985, 1099, 6), (-1180, 99, 975, 1073, 5), (-1330, 99, 950, 1038, 4.5), (-1480, 98, 900, 1000, 4), (-1620, 95, 850, 948, 3.5), (-1760, 88, 800, 895, 3)]
    loft("tomada", [(f/1000, -l/1000, l/1000, a/1000, b/1000, e, .10) for f, l, a, b, e in st], 40, 48, "paint", cap=False)
    loft("tomada_in", [(-.905, -.088, .088, .990, 1.091, 6, .10), (-.900, -.088, .088, .990, 1.091, 6, .10)], 2, 48, "dark"); q = [(-.889, -.097, .097, .985, 1.102, 6, .10), (-.900, -.088, .088, .990, 1.091, 6, .10)]
    anel = [[(f, *p) for p in sec(a, b, zb, zt, e, tp)] for f, a, b, zb, zt, e, tp in q]; n = len(anel[0]); obj("tomada_b", anel[0]+anel[1], [(j, (j+1) % n, n+(j+1) % n, n+j) for j in range(n)], "paint"); tube("antena", [(-.80, .0, 1.005), (-.815, 0, 1.13)], [.004, .0012], "dark", 8)


def sec(a, b, zb, zt, e, tp, k=48):
    t = np.linspace(0, 2*np.pi, k, endpoint=False); c, s = np.cos(t), np.sin(t); y = np.sign(c)*abs(c)**(2/e); z = np.sign(s)*abs(s)**(2/e); u = (z+1)/2; return list(zip((a+b)/2+(b-a)/2*y*(1-tp*u**1.5), zb+(zt-zb)*u))


# lamina: beirada da frente, do centro a ponta e dali para tras pelo pe do para-lama; e a linha onde ela encosta na carroceria
BORDA = [(1022, 0, 150), (1026, 130, 152), (1032, 270, 156), (1034, 430, 142), (1012, 580, 114), (972, 740, 95), (948, 860, 78), (934, 948, 68), (840, 976, 60), (680, 986, 57), (500, 984, 56), (336, 978, 55)]
DENTRO = [(560, 0, 176), (560, 130, 178), (570, 270, 182), (610, 430, 178), (690, 580, 160), (742, 680, 150), (716, 770, 150), (650, 850, 152), (560, 905, 154), (470, 935, 156), (400, 950, 158), (336, 958, 160)]


def lamina():
    b, d = np.array(BORDA, float), np.array(DENTRO, float); R = []
    for i, (p, q) in enumerate(zip(b, d)):
        L = np.linalg.norm((q-p)[:2]); u = (q-p)/max(L, 1); flare = max(0, (i-5)/6) if i > 5 else 0; r = [p+u*2+[0, 0, -13], p+[0, 0, -6], p+u*7+[0, 0, 5]]
        for x, k in ((.16, .30-.12*flare), (.45, .72-.30*flare), (.75, .93-.18*flare), (1, 1)): m = p+(q-p)*x; m[2] = p[2]+9+(q[2]-p[2]-9)*k; r.append(m)
        R.append([tuple(x) for x in r])
    R = [[(f, -l, z) for f, l, z in r] for r in R[:0:-1]]+R; c = Chapa("lamina", [list(x) for x in zip(*R)][::-1], 16, 90, esp=8., cor=lambda c, f, p: "azul"); c.fecha(forro=True)
    # filete branco e o tunel escuro de cada lado do bico
    for s, t in ((1, "E"), (-1, "D")):
        for n, m_, A, B in (("tunel_", "dark", [(844, 214), (848, 470)], [(600, 214), (640, 470)]), ("fil_a", "branco", [(872, 186), (886, 500)], [(844, 214), (848, 470)]), ("fil_b", "branco", [(886, 500), (640, 520)], [(848, 470), (640, 470)])): faixa(n+t, c, [(f, s*l) for f, l in A], [(f, s*l) for f, l in B], m_)


def faixa(nome, S, A, B, m, nu=20, nv=12):
    """Adesivo ou peca rente a superficie S: a area entre duas linhas (f, l), baixada na superficie."""
    G, N = S.G.reshape(-1, 3), S.N.reshape(-1, 3); V = []
    for u in np.linspace(0, 1, nu):
        for v in np.linspace(0, 1, nv):
            p = (np.array(A[0])*(1-u)+np.array(A[1])*u)*(1-v)+(np.array(B[0])*(1-u)+np.array(B[1])*u)*v; k = np.argsort(((G[:, :2]-p)**2).sum(1)+np.where(N[:, 2] > .3, 0, 1e9))[:3]; w = 1/(((G[k, :2]-p)**2).sum(1)+1); z = [(G[i, 2]-((p-G[i, :2])@N[i, :2])/N[i, 2]) for i in k]; V.append((p[0]/1000, p[1]/1000, (np.dot(z, w)/w.sum()+2)/1000))
    o = obj(nome, V, [tuple(q) for q in surf.grid_faces(nu, nv)], m)
    if o.data.polygons[0].normal.z < 0: o.data.flip_normals()


def aero(S):
    lamina()
    plate("assoalho", [(.60, .60), (.30, .93), (-.36, .93), (-.40, .90), (-2.50, .90), (-2.54, .66), (-3.22, .66), (-3.24, .72), (-3.24, -.72), (-3.22, -.66), (-2.54, -.66), (-2.50, -.90), (-.40, -.90), (-.36, -.93), (.30, -.93), (.60, -.60)], "z", .040, .052, "carbon", 0)
    plate("chassi_fundo", [(.96, .13), (-.60, .33), (-.60, -.33), (.96, -.13)], "z", .150, .165, "dark", 0)
    for s, t in ((1, "L"), (-1, "R")):
        # lado do monocoque sob o bico: vai da casca ate o assoalho
        P = [(985, 140, 246), (836, 172, 240), (600, 218, 345), (366, 268, 455), (100, 345, 562), (-90, 398, 590), (-300, 432, 588), (-660, 455, 582)]; B = [(975, 130, 172), (836, 160, 165), (600, 200, 160), (366, 235, 150), (100, 285, 140), (-90, 320, 120), (-300, 360, 70), (-660, 440, 60)]
        n = len(P); V = [(f/1000, s*l/1000, (z+4)/1000) for f, l, z in P]+[(f/1000, s*l/1000, z/1000) for f, l, z in B]; F = [(i, i+1, n+i+1, n+i) for i in range(n-1)]; obj("mono_"+t, V, [q if s < 0 else q[::-1] for q in F], "carbon", smooth=False)
        # radiador na boca do pontao, com o batente do vao
        quad("radiador_"+t, [(-655, s*430, 70), (-690, s*890, 70), (-690, s*890, 470), (-655, s*470, 572)][::s], "mesh"); quad("vao_fundo_"+t, [(-2040, s*780, 50), (-2240, s*780, 50), (-2240, s*780, 340), (-2040, s*780, 340)][::s], "dark"); quad("vao_t"+t, [(-2215, s*780, 50), (-2215, s*985, 50), (-2130, s*985, 335), (-2130, s*780, 335)][::s], "dark"); quad("beiral_"+t, [(-1886, s*984, 440), (-1886, s*930, 604), (-1886, s*700, 598), (-1886, s*700, 440)][::-s], "paint")
        # asinha de carbono entre bico e para-lama, com a lingueta
        P = surf.curve(np.array([(748, 262, 226), (752, 340, 262), (752, 430, 280), (750, 520, 268), (748, 592, 232)], float), 18)/1000; sec_ = [(l, f, z, .165, 7.) for f, l, z in P]; foil("asinha_"+t, [(s*a, b, c, d, e) for a, b, c, d, e in sec_], "carbon", .06, 14, both=False); plate("asinha_p"+t, [(.780, .205), (.780, .262), (.560, .300), (.560, .232)], "l", s*.255, s*.260, "carbon", 0)
        # suporte da lamina
        tube("tirante_"+t, [(.806, s*.164, .165), (.806, s*.164, .262)], .013, "metal", 14)
        # duto de freio
        loft("duto_"+t, [(.325, .430, .592, .300, .432, 5, .05), (.300, .430, .592, .300, .432, 5, .05), (.12, .47, .60, .28, .42, 4, 0)], 10, 36, "dark", side=s); loft("duto_in"+t, [(.327, .446, .578, .314, .418, 5, .05), (.326, .446, .578, .314, .418, 5, .05)], 2, 36, "mesh", side=s)
        # suspensao dianteira: dois triangulos, barra de direcao, tirante e amortecedor na torre
        W = .640
        for k, (a, b, r, m) in enumerate((((.02, W, .440), (.215, .318, .492), .013, "carbon"), ((.02, W, .440), (-.235, .372, .500), .013, "carbon"), ((.02, W, .175), (.255, .250, .215), .014, "carbon"), ((.02, W, .175), (-.255, .330, .190), .014, "carbon"), ((.135, W, .405), (.150, .318, .452), .011, "metal"), ((.03, W-.03, .200), (-.03, .372, .585), .015, "carbon"))): tube(f"braco_d{t}{k}", [(a[0], s*a[1], a[2]), (b[0], s*b[1], b[2])], r, m, 12)
        for k, (a, b, r, m) in enumerate((((-WB, .66, .44), (-WB+.26, .24, .43), .014, "carbon"), ((-WB, .66, .44), (-WB-.24, .24, .43), .014, "carbon"), ((-WB, .66, .17), (-WB+.26, .22, .18), .015, "carbon"), ((-WB, .66, .17), (-WB-.24, .22, .18), .015, "carbon"), ((-WB, .12, .30), (-WB, .66, .303), .024, "metal"))): tube(f"braco_t{t}{k}", [(a[0], s*a[1], a[2]), (b[0], s*b[1], b[2])], r, m, 14)
        # farol: caixa escura, projetor e filete de leds por tras da lente
        quad("farol_f"+t, [(330, s*640, 180), (330, s*900, 180), (330, s*900, 560), (330, s*640, 560)][::s], "dark"); M.farol("farol_"+t, (.560, s*.742, .325), .052, s*.10); L_ = surf.curve(np.array([(690, 688, 262), (680, 680, 318), (652, 690, 380), (602, 722, 436), (545, 762, 470), (470, 802, 486)], float), 26)/1000; tube("led_"+t, [(f-.030, s*l, z) for f, l, z in L_], .0065, "led", 8)
        # retrovisor: concha, vidro e as duas hastes
        loft("mirror_"+t, [(-.455, .768, .908, .672, .772, 4.5, 0), (-.420, .764, .912, .668, .776, 4, 0), (-.365, .778, .900, .680, .768, 3, 0), (-.335, .805, .875, .700, .750, 2.4, 0)], 16, 32, "tampao", side=s); plate("mirror_glass_"+t, [(-.4575, .682), (-.4575, .762), (-.4562, .762), (-.4562, .682)], "l", *sorted((s*.778, s*.898)), "metal", 0)
        tube("mirror_a"+t, [(-.400, s*.905, .735), (-.400, s*.930, .700), (-.395, s*.934, .610)], [.012, .013, .010], "tampao", 12); tube("mirror_b"+t, [(-.390, s*.775, .720), (-.330, s*.730, .705), (-.290, s*.690, .640)], [.012, .013, .011], "tampao", 12)
        # asa: placa pequena com a faixa vermelha
        plate("rw_end_"+t, [(-3.339, .808), (-3.420, .822), (-3.784, .874), (-3.768, .715), (-3.700, .712), (-3.346, .752)], "l", *sorted((s*.977, s*.984)), "carbon", .002); plate("rw_faixa_"+t, [(-3.350, .756), (-3.350, .800), (-3.440, .812), (-3.764, .824), (-3.757, .722), (-3.700, .719)], "l", *sorted((s*.984, s*.9855)), "placa_v", 0)
        plate("rw_pilar_"+t, [(-3.24, .40), (-3.30, .400), (-3.440, .636), (-3.620, .660), (-3.640, .690), (-3.420, .652), (-3.360, .610)], "l", *sorted((s*.084, s*.096)), "carbon", .002); plate("rw_presilha_"+t, [(-3.400, .652), (-3.440, .672), (-3.690, .712), (-3.735, .748), (-3.985, .857), (-3.975, .826), (-3.760, .722), (-3.700, .690), (-3.450, .640)], "l", *sorted((s*.090, s*.097)), "tampao", .001)
        for f, z in ((-1.905, .612),): tube(f"trinco_{t}", [(f+.03, s*.60, z), (f-.03, s*.60, z)], .008, "metal", 10)
        plate("trava_"+t, [(-2.255, .395), (-2.255, .470), (-2.272, .470), (-2.272, .395)], "l", *sorted((s*.985, s*.990)), "metal", 0)
    # asa de dois elementos, baixa no centro e alta nas pontas (medida em cinco fotos)
    l_ = np.linspace(0, .977, 26); c = lambda *q: I.pchip(np.array([0, .10, .23, .334, .41, .52, .705, .835, .977]), np.array(q, float)[:, None], l_)[:, 0]
    z1 = c(.648, .648, .656, .690, .714, .752, .790, .808, .818); fa = c(-3.392, -3.392, -3.390, -3.384, -3.378, -3.370, -3.358, -3.350, -3.342); c1 = c(.325, .325, .322, .310, .300, .280, .250, .232, .220); a1 = c(10, 10, 10, 10, 10, 10, 10, 9, 9)
    foil("rw_main", list(zip(l_, fa, z1, c1, a1)), "carbon", .10, 22); f2 = c(-3.712, -3.712, -3.705, -3.690, -3.676, -3.650, -3.606, -3.580, -3.560); z2 = c(.722, .722, .732, .762, .784, .818, .850, .864, .872); xb = c(-3.965, -3.965, -3.960, -3.945, -3.930, -3.900, -3.850, -3.815, -3.785); zb = c(.832, .832, .834, .838, .842, .851, .864, .871, .876)
    foil("rw_flap", list(zip(l_, f2, z2, np.hypot(xb-f2, zb-z2), np.degrees(np.arctan2(zb-z2, f2-xb)))), "carbon", .09, 22)


def giro(nome, prof, l, z, m, k=40, f=0.):
    """Peca redonda virada para tras: perfil (raio, f)."""
    V = [(f+q, l+r*math.cos(a), z+r*math.sin(a)) for r, q in prof for a in np.linspace(0, 2*math.pi, k, endpoint=False)]; n = len(prof)
    F = [(i*k+j, i*k+(j+1) % k, (i+1)*k+(j+1) % k, (i+1)*k+j) for i in range(n-1) for j in range(k)]; return obj(nome, V, F+[tuple(range((n-1)*k, n*k))], m)


def lampada(nome, l, z, r, f):
    """Lanterna redonda: aro, copo, guia de luz em volta e leds soltos atras."""
    giro(nome+"_aro", [(r+.013, 0), (r+.013, -.010), (r+.009, -.016), (r+.003, -.016), (r, -.008), (r, .001)], l, z, "aluminio", 48, f); giro(nome+"_copo", [(r, -.001), (r*.9, .004), (0.001, .006)], l, z, "lanterna_v", 40, f)
    V = []; k = 48
    for a, q in ((r*.98, -.002), (r*.96, -.010), (r*.82, -.010), (r*.80, .002)): V += [(f+q, l+a*math.cos(x), z+a*math.sin(x)) for x in np.linspace(0, 2*math.pi, k, endpoint=False)]
    obj(nome+"_guia", V, [(i*k+j, i*k+(j+1) % k, (i+1)*k+(j+1) % k, (i+1)*k+j) for i in range(3) for j in range(k)], "red_light")
    P = [(0, 0)]+[(r*.30*math.cos(x), r*.30*math.sin(x)) for x in np.arange(6)*math.pi/3]+[(r*.59*math.cos(x), r*.59*math.sin(x)) for x in np.arange(12)*math.pi/6]
    for i, (a, b) in enumerate(P): giro(f"{nome}_led{i}", [(r*.105, .004), (r*.095, -.003), (r*.05, -.007), (.0005, -.008)], l+a, z+b, "red_light", 10, f)


def traseira(S):
    """O que fecha o carro por tras: painel do para-lama, lanternas, grade, travessa, extrator, cambio e estrutura de impacto. Lanterna, travessa e contorno medidos; o resto estimado, porque so ha uma foto de tras."""
    mat("aluminio", (.20, .20, .21), .34, .8); mat("moldura", (.013, .013, .014), .42); mat("lanterna_v", (.10, .004, .005), .12, 0, 1.)
    ramp = surf.curve(np.array([(-2700, 0, 52), (-2900, 0, 62), (-3150, 0, 98), (-3350, 0, 158), (-3520, 0, 232)], float), 26)/1000; R = [(f, z) for f, _, z in ramp]
    for s, t in ((1, "L"), (-1, "R")):
        lad = lambda a, b: sorted((s*a, s*b)); C = [(abs(l)-3, z-3) for f, l, z in S["tr"+("E" if s > 0 else "D")].G[-1] if abs(l) > 640]; C = C if C[0][0] > C[-1][0] else C[::-1]; C = [(978, 62)]+C+[(645, 62)]; C = [(s*l/1000, z/1000) for l, z in C]; n = len(C)
        # painel de carbono com a beirada da carenagem dobrada para dentro
        o = obj("cauda_f"+t, [(f, l, z) for f in (-3.478, -3.470) for l, z in C], [tuple(range(n)), tuple(range(n, 2*n))]+[(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)], "carbon", smooth=False)
        tube("cauda_b"+t, [(-3.503, l, z) for l, z in C[1:-1]], .0065, "paint", 10); plate("cauda_q"+t, [(-3.24, .10), (-3.24, .365), (-3.500, .365), (-3.500, .131)], "l", *lad(.966, .972), "dark", 0)
        plate("cauda_i"+t, [(-3.24, .06), (-3.24, .46), (-3.500, .46), (-3.500, .06)], "l", *lad(.640, .646), "carbon", .001)
        lampada("lanterna_"+t, s*.841, .432, .055, -3.484); lampada("neblina_"+t, s*.728, .432, .026, -3.480)
        # saida de ar do para-lama: colmeia, moldura e tres aletas
        quad("saida_"+t, [(-3479, s*690, 130), (-3479, s*935, 130), (-3479, s*935, 335), (-3479, s*690, 335)][::-s], "mesh")
        for a, b in (((.690, .130), (.935, .130)), ((.935, .130), (.935, .335)), ((.935, .335), (.690, .335)), ((.690, .335), (.690, .130))): tube(f"saida_m{t}{a}", [(-3.482, s*a[0], a[1]), (-3.482, s*b[0], b[1])], .008, "moldura", 8)
        for i, z in enumerate((.180, .232, .284)): plate(f"saida_a{t}{i}", [(-3.480, z+.012), (-3.504, z-.010), (-3.504, z-.014), (-3.480, z+.006)], "l", *lad(.694, .931), "carbon", 0)
        for i, (l, z) in enumerate(((.955, .105), (.955, .365), (.665, .105), (.665, .365))): giro(f"paraf_{t}{i}", [(.0075, .001), (.0075, -.003), (.004, -.005), (.0005, -.005)], s*l, z, "metal", 12, -3.478)
        # labio sob a tampa, grade do vao e as travessas
        P = [(-3.505, .4715), (-3.508, .452), (-3.500, .428), (-3.494, .428), (-3.500, .452), (-3.494, .468)]; plate("labio_"+t, P, "l", *lad(.150, .640), "carbon", .001)
        quad("grade_"+t, [(-3400, s*150, 215), (-3400, s*638, 215), (-3440, s*638, 440), (-3440, s*150, 440)][::-s], "mesh")
        for i, l in enumerate((.150, .312, .475, .636)): tube(f"grade_n{t}{i}", [(-3.404, s*l, .215), (-3.444, s*l, .440)], .007, "aluminio", 8)
        for i, (f, z) in enumerate(((-3.404, .218), (-3.424, .328), (-3.444, .436))): tube(f"grade_h{t}{i}", [(f, s*.150, z), (f, s*.640, z)], .007, "aluminio", 8)
        tube("travessa_"+t, [(-3.476, s*.060, .330), (-3.482, s*.200, .356), (-3.482, s*.640, .372)], .017, "aluminio", 16); giro("travessa_p"+t, [(.030, .02), (.030, -.004), (.024, -.008), (.0005, -.008)], s*.600, .371, "metal", 20, -3.496)
        # extrator: paredes que acompanham a rampa, com o canto de baixo arredondado
        for i, (l, f0) in enumerate(((.700, -2.70), (.545, -2.92), (.390, -2.92), (.235, -2.92))):
            Q = [(f, z-.002) for f, z in R if f <= f0]; B = [(-3.548, .150), (-3.545, .075), (-3.525, .046), (-3.48, .038), (f0-.03, .038)]; plate(f"dif{i}_{t}", Q+[(-3.545, .240)]+B, "l", *lad(l, l+.006), "carbon", .001)
        plate("rw_pe_"+t, [(-3.225, .474), (-3.225, .486), (-3.335, .486), (-3.335, .474)], "l", *lad(.060, .122), "aluminio", .003)
        for i, f in enumerate((-3.245, -3.315)): tube(f"rw_paraf{t}{i}", [(f, s*.110, .484), (f, s*.110, .493)], .007, "metal", 12)
        for i, (f, z) in enumerate(((-3.445, .668), (-3.60, .682), (-3.715, .715))): tube(f"rw_pino{t}{i}", [(f, s*.084, z), (f, s*.101, z)], .006, "metal", 10)
        for i, l in enumerate((.20, .335, .47, .605)): tube(f"trava_t{t}{i}", [(-3.462, s*l, .470), (-3.462, s*l, .4775)], .011, "metal", 16)
    # rampa do extrator com o bordo de tras virado para cima
    m = len(R); V = [(f, l, z+d) for d in (0, .006) for l in np.linspace(-.70, .70, 15) for f, z in R]; q = 15*m; F = [(a*m+b, a*m+b+1, (a+1)*m+b+1, (a+1)*m+b) for a in range(14) for b in range(m-1)]; F += [tuple(q+x for x in g[::-1]) for g in F]+[(a*m+m-1, q+a*m+m-1, q+(a+1)*m+m-1, (a+1)*m+m-1) for a in range(14)]; obj("extrator", V, F, "carbon")
    plate("extrator_g", [(-3.517, .228), (-3.530, .254), (-3.535, .254), (-3.524, .228)], "l", -.705, .705, "carbon", .001); quad("cauda_c", [(-3300, -640, 60), (-3300, 640, 60), (-3300, 640, 468), (-3300, -640, 468)][::-1], "dark")
    # cambio nervurado, tampa parafusada, estrutura de impacto com a luz de chuva, engate e tomada do macaco
    loft("cambio", [(-3.02, -.12, .12, .19, .43, 4, 0), (-3.30, -.105, .105, .20, .42, 4, 0), (-3.44, -.085, .085, .235, .405, 4, 0)], 10, 32, "rim")
    for i, f in enumerate((-3.33, -3.365, -3.40, -3.435)): u = (-f-3.30)/.14; loft(f"cambio_n{i}", [(f-.004, -.112+.02*u, .112-.02*u, .195+.03*u, .426-.013*u, 4, 0), (f+.004, -.112+.02*u, .112-.02*u, .195+.03*u, .426-.013*u, 4, 0)], 2, 32, "prata")
    giro("cambio_t", [(.070, .02), (.070, -.006), (.062, -.010), (.0005, -.010)], 0, .320, "prata", 36, -3.440)
    for i in range(8): a = i*math.pi/4+.39; giro(f"cambio_p{i}", [(.006, 0), (.006, -.006), (.0005, -.006)], .058*math.cos(a), .320+.058*math.sin(a), "metal", 8, -3.450)
    loft("impacto", [(-3.43, -.075, .075, .255, .385, 5, 0), (-3.545, -.058, .058, .270, .370, 5, 0)], 6, 32, "carbon"); plate("chuva_c", [(-3.545, .282), (-3.545, .358), (-3.553, .358), (-3.553, .282)], "l", -.050, .050, "moldura", .002)
    for i in range(3):
        for j in range(5): giro(f"chuva_{i}{j}", [(.0078, 0), (.0070, -.004), (.0005, -.006)], (j-2)*.0185, .301+i*.019, "red_light", 10, -3.553)
    tube("engate", [(-3.46, -.030, .262), (-3.555, -.030, .232), (-3.578, -.018, .230), (-3.583, 0, .230), (-3.578, .018, .230), (-3.555, .030, .232), (-3.46, .030, .262)], .007, "accent", 12); tube("macaco", [(-3.42, 0, .185), (-3.53, 0, .185)], .024, "aluminio", 24); tube("macaco_f", [(-3.525, 0, .185), (-3.532, 0, .185)], .017, "dark", 20)


def mecanica():
    """O que se ve pelos rasgos da tampa: motor, escape de pe do lado direito, mangueiras e o tanque de oleo."""
    plate("cofre_fundo", [(-1.80, .86), (-3.30, .60), (-3.30, -.60), (-1.80, -.86)], "z", .20, .21, "dark", 0)
    loft("motor", [(-1.80, -.14, .12, .22, .52, 5, 0), (-2.30, -.14, .12, .22, .52, 5, 0)], 8, 32, "rim"); loft("tampa_val", [(-1.82, -.09, .07, .50, .555, 5, 0), (-2.28, -.09, .07, .50, .555, 5, 0)], 6, 28, "metal")
    tube("escape", [(-2.46, -.440, .400), (-2.430, -.436, .470), (-2.375, -.424, .600), (-2.355, -.420, .652)], [.040, .040, .040, .040], "titanio", 32); tube("escape_in", [(-2.360, -.421, .640), (-2.3585, -.4205, .6525)], .036, "dark", 28); tube("turbo", [(-2.42, -.40, .42), (-2.42, -.55, .42)], .085, "titanio", 32); tube("turbo_c", [(-2.42, -.55, .42), (-2.42, -.63, .42)], .078, "metal", 32)
    for s, t in ((1, "E"), (-1, "D")): P = surf.curve(np.array([(-2380, s*475, 420), (-2520, s*478, 455), (-2700, s*455, 440), (-2900, s*430, 390)], float), 40)/1000; tube("mangueira_"+t, [tuple(p) for p in P], [.036+.0025*(i % 2) for i in range(len(P))], "laranja", 16)
    tube("oleo", [(-2.13, .52, .30), (-2.13, .52, .535)], .085, "tampao", 36); tube("oleo_t", [(-2.13, .52, .535), (-2.13, .52, .570)], .030, "metal", 24)
    for s, t in ((1, "E"), (-1, "D")): quad("rad_ag"+t, [(-1910, s*420, 520), (-1910, s*860, 520), (-2040, s*860, 400), (-2040, s*420, 400)][::s], "mesh")


def estrela(a):
    """Vista de frente do miolo da roda: cinco hastes curtas que abrem em par ate o aro, com os cantos arredondados de roda fundida (fotos de lado). Devolve pontos, triangulos e beiradas."""
    from shapely.geometry import LineString, Point
    from shapely.ops import unary_union, triangulate
    pc = [Point(0, 0).buffer(.060, 24)]; pol = lambda r, x: (r*math.cos(x), r*math.sin(x)); fora = Point(0, 0).buffer(a-.012, 48)
    for j in range(5):
        x = 2*math.pi*j/5+math.pi/2; pc.append(LineString([pol(.05, x), pol(.114, x)]).buffer(.0165))
        for g in (1, -1): pc.append(LineString([pol(.112, x), pol(a, x+g*.31)]).buffer(.0115))
    f = unary_union(pc+[fora.difference(Point(0, 0).buffer(a-.026, 48))]); f = f.buffer(.011).buffer(-.011).intersection(fora).simplify(.0004).segmentize(.02)
    P = {}; idx = lambda c: P.setdefault((round(c[0], 6), round(c[1], 6)), len(P)); T = []
    import bpy as _b; from mathutils import Vector as Vt; from mathutils.geometry import delaunay_2d_cdt
    an = [list(r.coords)[:-1] for r in (f.exterior, *f.interiors)]; E = []
    for r in an: q = [idx(c) for c in r]; E += list(zip(q, q[1:]+q[:1]))
    V = [Vt(c) for c in P]; v, e, t, *_ = delaunay_2d_cdt(V, E, [], 0, 1e-7); T = [tuple(q) for q in t if f.contains(Point(*(sum((v[i] for i in q), Vt((0, 0)))/3)))]; assert len(v) == len(V); return [tuple(c) for c in v], T, E


def rodas():
    """Aro 18 de aluminio com cinco pares de raios e labio largo polido (fotos de lado), pneu liso."""
    for t, o, r, w, s in (("FL", (0, TF/2, RF), RF, WF, 1), ("FR", (0, -TF/2, RF), RF, WF, -1), ("RL", (-WB, TR/2, RR), RR, WR, 1), ("RR", (-WB, -TR/2, RR), RR, WR, -1)):
        h = w/2; k = 96; b = .020; a = ARO; e = a+.013; lado = [(e+(r-b-e)*u, h*(.955+.055*math.sin(math.pi*min(1, u*1.1)))) for u in np.linspace(0, 1, 6)]; sh = [(r-b+b*math.sin(x), h-b*.9+b*math.cos(x)) for x in np.linspace(.35, 1.45, 6)]; half = lado+sh; V, F = I.lathe(half+[(r, 0)]+[(q, -y) for q, y in half[::-1]], k, o, s); Mt = [0]*len(F)
        def add(v, f, m): n = len(V); V.extend(v); F.extend(tuple(x+n for x in q) for q in f); Mt.extend([m]*len(f))
        add(*I.lathe([(e+.001, h*.93), (e+.003, h*.985), (e-.002, h*1.0), (a-.004, h*1.0), (a-.009, h*.985), (a-.011, h*.95), (a-.012, h*.55), (a-.020, h*.42), (a-.024, -h*.8), (a, -h*.9)], k, o, s), 1); add(*I.lathe([(0, h*.44), (.020, h*.44), (.024, h*.56), (.034, h*.56), (.040, h*.47), (.046, h*.455), (.050, h*.40)], 36, o, s), 2); add(*I.lathe([(.020, h*.57), (.031, h*.58), (.034, h*.44)], 6, o, s), 2)
        add(*I.lathe([(.06, -h*.05), (.178, -h*.05), (.178, -h*.26), (.06, -h*.26)], 60, o, s), 3)
        M_ = estrela(a); n = len(M_[0]); add([(o[0]+x, o[1]+s*h*(.44+.13*min(1, math.hypot(x, z)/.2)**2-(0 if j else .20)), o[2]+z) for j in (1, 0) for x, z in M_[0]], M_[1]+[tuple(q+n for q in f) for f in M_[1]]+[(i, k_, n+k_, n+i) for i, k_ in M_[2]], 1)
        obj("wheel_"+t, V, F, ["rubber", "prata", "metal", "disc"], Mt, origin=o)
    for s, t in ((1, "L"), (-1, "R")):
        for ax, cz, r, tr, w in ((0, RF+.006, .345, TF, WF), (-WB, RR+.008, .322, TR, WR)):
            q = np.linspace(-.42, math.pi+.42, 44); y0 = .615 if ax == 0 else .692; V = [(ax+r*math.cos(x), s*y, cz+r*math.sin(x)) for y in (y0, .94) for x in q]; n = len(q); F = [(i, i+1, n+i+1, n+i) for i in range(n-1)]+([] if ax == 0 else [(i, i+1, 2*n) for i in range(n-1)]); obj(f"well_{t}_{ax}", V+[(ax, s*y0, cz)], F, "dark"); tube(f"hub_{t}_{ax}", [(ax, s*.62, cz), (ax, s*(tr/2-w*.1), cz)], .055, "carbon", 16)
            plate(f"pinca_{t}_{ax}", [(ax-.190, cz-.06), (ax-.190, cz+.08), (ax-.120, cz+.07), (ax-.120, cz-.05)], "l", *sorted((s*(tr/2-.055), s*(tr/2+.015))), "accent", .006)


def cabine():
    plate("cab_floor", [(-.30, -.46), (-.30, .46), (-1.62, .46), (-1.62, -.46)], "z", .060, .068, "dark", 0); P = [(-.40, .06), (.40, .06), (.40, .57), (.385, .66), (.335, .78), (.265, .86), (.18, .905), (.10, .922), (-.10, .922), (-.18, .905), (-.265, .86), (-.335, .78), (-.385, .66), (-.40, .57)]; n = len(P); obj("firewall", [(f, l, z) for f in (-1.62, -1.632) for l, z in P], [tuple(range(n)), tuple(range(2*n-1, n-1, -1))]+[(i, n+i, n+(i+1) % n, (i+1) % n) for i in range(n)], "carbon", smooth=False); plate("bulkhead", [(-.32, .06), (-.32, .60), (-.33, .60), (-.33, .06)], "l", -.40, .40, "dark", 0)
    for k, l in enumerate((-.452, .452)): plate(f"cab_l{k}", [(-.32, .06), (-.32, .57), (-.55, .585), (-.62, .605), (-1.45, .605), (-1.62, .585), (-1.62, .06)], "l", l-.004, l+.004, "dark", 0)
    # gaiola que se ve pelos vidros
    for s, t in ((1, "L"), (-1, "R")): tube("cage_a"+t, [(-.40, s*.36, .60), (-.635, s*.322, .845), (-.80, s*.285, .930), (-1.32, s*.285, .945), (-1.55, s*.36, .60)], .018, "cage", 12); tube("cage_b"+t, [(-1.36, s*.44, .10), (-1.36, s*.415, .62), (-1.36, s*.30, .92)], .018, "cage", 12)
    tube("cage_f", [(-.70, -.30, .880), (-.675, 0, .902), (-.70, .30, .880)], .015, "cage", 12); tube("cage_t", [(-1.36, -.30, .92), (-1.36, 0, .950), (-1.36, .30, .92)], .018, "cage", 12)
    loft("seat", [(-1.02, -.21, .21, .09, .22, 4, 0), (-1.28, -.22, .22, .09, .30, 4, .1), (-1.48, -.22, .22, .11, .64, 4, .15), (-1.59, -.19, .19, .13, .86, 4, .2)], 20, 32, "dark"); loft("headpad", [(-1.60, -.15, .15, .68, .88, 4, 0), (-1.55, -.14, .14, .69, .87, 4, 0)], 4, 32, "dark")
    loft("driver", [(-1.02, -.15, .15, .17, .36, 3, .2), (-1.25, -.19, .19, .19, .54, 3, .3), (-1.46, -.20, .20, .21, .62, 3, .3)], 16, 32, "suit")
    bpy.ops.mesh.primitive_uv_sphere_add(segments=40, ring_count=24, radius=1); h = bpy.context.object; h.name = "helmet"; h.scale = (.125, .148, .132); h.location = I.B3((-1.385, SEAT, .765)); h.data.materials.append(I.MAT["white"]); h.data.materials.append(I.MAT["visor"]); h.data.shade_smooth()
    for p in h.data.polygons: p.material_index = int(p.center.y > .35 and -.35 < p.center.z < .30)
    import volante_sigma as VS; VS.monta(SEAT)
    import cabine as CB; CB.extras([("freio", -.655, -.390, .560), ("luzes", -.650, .285, .634), ("luzes", -.650, -.285, .634), ("radio", -.655, .285, .458), ("fusiveis", -.655, -.285, .450)])


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True); materiais(); mat("display", (.02, .02, .025), .25); import volante_sigma as VS; VS.materiais()
    S = carenagem(); tomada(); aero(S); traseira(S); mecanica(); rodas(); cabine(); return S


if __name__ == "__main__":
    build(); I.export("sigma")
