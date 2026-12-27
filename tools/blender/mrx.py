"""Metalmoro MRX 2009 (aberto, carro 28) -> game/models/mrx.glb. Medidas, origem e erro de cada uma: docs/mrx_medidas.md.
As linhas que mandam na forma (OMBRO, INTERNO, NARIZ, FAIXA...) sao curvas 3D calculadas por mrx_curvas.py sobre seis fotos; as superficies passam por elas.
Eixos: f a frente do eixo dianteiro, l para a esquerda, z do chao para cima. Tabelas em mm. Pecas e cortes: mc40.py."""
import math, os, sys
import bpy, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ir18 as I, surf, mc40 as M
from ir18 import loft, foil, tube, plate, obj, mat
from mc40 import Pele, prisma, par, quad, linha
WB, FRONT = 2.76, .42; I.A = WB*(1-FRONT); RF, RR, WF, WR, ARO = .250, .253, .230, .250, .182; TF, TR = 1.53, 1.47; SEAT = .210
R_ = M.R_

# curvas medidas (mm): saida de mrx_curvas.py
OMBRO = [(597, 752, 32), (489, 813, 340), (248, 853, 516), (-80, 861, 567), (-460, 857, 512), (-717, 897, 503), (-1334, 945, 511), (-1884, 925, 500)]
OMBROT = [(-2129, 868, 508), (-2256, 862, 518), (-2410, 859, 547), (-2594, 856, 589), (-2782, 857, 609), (-2953, 864, 585), (-3100, 866, 516), (-3221, 850, 411)]
INTERNO = [(591, 705, 44), (560, 677, 154), (522, 647, 264), (465, 617, 369), (372, 591, 460), (239, 577, 528), (95, 575, 568), (-29, 587, 579), (-137, 608, 570)]
ARCOF = [(226, 17), (261, 183), (234, 346), (128, 472), (-34, 520), (-201, 473), (-298, 335), (-307, 164), (-263, 6)]
ARCOT = [(-2510, 1), (-2457, 161), (-2462, 344), (-2561, 497), (-2733, 556), (-2893, 521), (-3019, 421), (-3074, 266), (-3061, 70)]
LAMINA = [(829, 0), (826, 250), (806, 480), (765, 680), (718, 800), (656, 874), (560, 900), (300, 902), (200, 900)]


def fino(C, n=400):
    P = np.asarray(C, float); t = surf.chord(P[:, None], .6); return surf.spl(t, P, np.linspace(0, t[-1], n))


def em(C, eixo, v):
    """Ponto da curva C onde a coordenada do eixo (0 = f, 2 = z) vale v; no para-lama, so o trecho que sobe."""
    P = fino(C); P = P[:P[:, 2].argmax()+1] if eixo == 2 else P; o = np.argsort(P[:, eixo]); return np.array([np.interp(v, P[o, eixo], P[o, k]) for k in range(3)])


def flanco():
    """Secoes do lado esquerdo: soleira, meio, ombro, crista, linha interna, parede, base da parede. De frente para tras."""
    R = []
    for z, b, w in ((34, (606, 748, 24), (572, 640, 26)), (100, (585, 772, 24), (548, 590, 34)), (190, (548, 800, 24), (508, 552, 60)), (290, (500, 830, 24), (455, 520, 110)), (390, (440, 852, 24), (390, 500, 180)), (470, (372, 870, 25), (312, 490, 250))):
        o, i = em(OMBRO, 2, z), em(INTERNO, 2, z); k = min(1, (z-20)/200); c = (o+i)/2+np.array([26*k, 0, 12*k]); m = (np.array(b)*.45+o*.55)+np.array([4, 8, 0]); w = np.array(w, float); p = i*.42+w*.58+np.array([0, 16, -8*k]); R.append([b, m, o, c, i, p, w])
    for f, b, zc, w in ((240, (890, 26), 562, (482, 330)), (110, (890, 28), 592, (480, 400)), (-40, (890, 30), 603, (482, 452)), (-170, (888, 30), 592, (486, 482))):
        o, i = em(OMBRO, 0, f), em(INTERNO, 0, max(f, -137)); i[0] = f; o[0] = f; m = (f, 893, b[1]+(o[2]-b[1])*.55); c = (f, (o[1]+i[1])/2, zc); p = (f, i[1]*.5+w[0]*.5+14, i[2]*.5+w[1]*.5-4); R.append([(f, *b), m, o, c, i, p, (f, *w)])
    # do fim do para-lama ao eixo traseiro: convés quase plano
    for f, b, m, o, c, i, p, w in ((-320, (885, 30), (888, 330), (857, 535), (735, 563), (628, 546), (560, 520), (492, 474)), (-470, (880, 30), (884, 320), (859, 511), (745, 526), (640, 520), (560, 509), (480, 466)),
                                   (-720, (875, 30), (892, 330), (897, 503), (770, 510), (650, 509), (560, 505), (470, 500)), (-1050, (875, 30), (906, 335), (928, 508), (790, 516), (670, 514), (580, 508), (480, 500)),
                                   (-1400, (875, 30), (912, 335), (944, 511), (800, 520), (690, 518), (600, 510), (500, 500)), (-1800, (876, 30), (902, 330), (932, 502), (800, 517), (700, 517), (610, 508), (520, 496)),
                                   (-2060, (877, 30), (884, 325), (884, 505), (770, 520), (680, 518), (600, 505), (530, 492)), (-2260, (878, 35), (880, 330), (862, 518), (760, 548), (660, 540), (605, 505), (550, 480)),
                                   (-2430, (878, 40), (881, 340), (859, 552), (750, 596), (630, 578), (590, 510), (550, 470)), (-2610, (878, 45), (881, 350), (856, 592), (745, 632), (600, 610), (570, 520), (545, 455)),
                                   (-2790, (872, 55), (876, 350), (857, 609), (745, 642), (585, 612), (560, 520), (540, 440)), (-2950, (862, 65), (872, 345), (864, 586), (745, 612), (570, 585), (552, 505), (538, 425)),
                                   (-3100, (850, 85), (868, 320), (866, 517), (745, 560), (560, 545), (546, 478), (535, 410)), (-3205, (840, 105), (856, 300), (852, 428), (745, 545), (552, 540), (543, 468), (533, 396))):
        R.append([(f, *q) for q in (b, m, o, c, i, p, w)])
    return R


esp_l = lambda R: [[(a, -b, c) for a, b, c in r] for r in R]
# miolo: beirada de baixo, lado, faixa, meio e centro (espelhado); a corcova do motor e separada e fica atras do piloto, 210 mm a esquerda
MIOLO = [[(766, 92, 147), (774, 84, 151), (778, 72, 153), (783, 38, 154), (784, 0, 154)],
         [(772, 96, 152), (786, 92, 176), (791, 80, 197), (797, 42, 205), (799, 0, 207)],
         [(690, 110, 166), (692, 110, 205), (694, 97, 240), (696, 54, 253), (696, 0, 256)],
         [(560, 134, 204), (560, 137, 258), (560, 116, 304), (560, 60, 321), (560, 0, 325)],
         [(467, 154, 234), (467, 158, 300), (467, 130, 346), (467, 66, 370), (467, 0, 376)],
         [(300, 195, 296), (300, 202, 366), (300, 178, 409), (300, 94, 432), (300, 0, 438)],
         [(139, 238, 350), (139, 246, 418), (139, 225, 457), (139, 118, 482), (139, 0, 490)],
         [(-50, 290, 428), (-50, 292, 472), (-50, 258, 500), (-50, 135, 524), (-50, 0, 532)],
         [(-300, 420, 478), (-300, 362, 508), (-300, 300, 529), (-300, 155, 558), (-300, 0, 566)],
         [(-600, 545, 492), (-600, 520, 520), (-600, 470, 540), (-600, 250, 583), (-600, 0, 596)],
         [(-954, 660, 500), (-954, 648, 522), (-954, 560, 541), (-954, 300, 580), (-954, 0, 598)],
         [(-1250, 690, 502), (-1250, 676, 521), (-1250, 480, 566), (-1250, 260, 588), (-1250, 0, 600)],
         [(-1530, 700, 503), (-1530, 684, 522), (-1530, 446, 662), (-1530, 260, 676), (-1530, 0, 680)],
         [(-1824, 705, 503), (-1824, 692, 522), (-1824, 470, 682), (-1824, 240, 698), (-1824, 0, 702)],
         [(-2190, 735, 498), (-2190, 712, 516), (-2190, 480, 668), (-2190, 240, 688), (-2190, 0, 692)],
         [(-2550, 640, 480), (-2550, 600, 520), (-2550, 480, 634), (-2550, 240, 652), (-2550, 0, 656)],
         [(-2800, 575, 440), (-2800, 552, 480), (-2800, 450, 580), (-2800, 230, 596), (-2800, 0, 600)],
         [(-3050, 552, 405), (-3050, 535, 430), (-3050, 430, 500), (-3050, 220, 514), (-3050, 0, 516)],
         [(-3335, 545, 372), (-3338, 520, 392), (-3340, 400, 414), (-3342, 200, 420), (-3342, 0, 420)]]
# aba prateada entre bico e para-lama: a primeira linha e a borda medida
ABA = [[(340, 172, 322), (328, 235, 356), (300, 310, 378), (262, 365, 386), (228, 420, 386), (215, 470, 384), (235, 512, 380), (290, 545, 372)],
       [(140, 225, 398), (135, 270, 430), (130, 325, 446), (125, 372, 450), (120, 420, 448), (118, 465, 446), (118, 510, 448), (120, 550, 458)],
       [(-50, 275, 446), (-50, 310, 478), (-50, 350, 490), (-50, 390, 492), (-50, 430, 490), (-50, 470, 490), (-50, 520, 500), (-50, 560, 520)],
       [(-200, 330, 440), (-200, 358, 468), (-200, 388, 492), (-200, 420, 504), (-200, 455, 503), (-200, 490, 503), (-200, 530, 508), (-200, 570, 522)],
       [(-420, 440, 460), (-420, 455, 474), (-420, 468, 482), (-420, 480, 486), (-420, 495, 490), (-420, 510, 496), (-420, 540, 498), (-420, 580, 504)]]
# piso do duto: rampa branca que sobe da lamina para dentro, colada na parede do para-lama
PISO = [[(800, 90, 26), (795, 200, 26), (780, 320, 26), (745, 450, 26), (700, 560, 26), (640, 650, 26)],
        [(700, 105, 56), (695, 215, 58), (680, 330, 62), (650, 460, 66), (610, 555, 70), (570, 640, 76)],
        [(520, 142, 138), (515, 240, 142), (505, 350, 146), (485, 450, 152), (465, 530, 164), (440, 605, 190)],
        [(250, 208, 274), (250, 290, 279), (250, 387, 283), (250, 440, 288), (250, 510, 300), (250, 575, 330)],
        [(60, 240, 330), (60, 300, 334), (60, 360, 337), (60, 420, 340), (60, 480, 350), (60, 540, 372)],
        [(-90, 260, 352), (-90, 310, 355), (-90, 365, 358), (-90, 420, 360), (-90, 480, 366), (-90, 540, 384)]]


class Chapa(Pele):
    """Pele aberta com o lado de fora para cima. cor(coluna, f): 'v' vermelho, 'p' prata ou None (desenho visto de cima); assim a divisa de cor cai na propria linha medida."""
    def __init__(s, nome, linhas, nu, nv, esp=4., cc={}, cor=None):
        s.G = G = surf.patch(linhas, nu, nv, cc=cc); N = surf.normals(G); g = N[..., 2].sum(); s.N = N*(1 if g > 0 else -1); s.n, s.m = G.shape[:2]; s.cor = cor; s.casca(nome, esp)

    def fecha(s, mat=None, forro=True):
        o = Pele.fecha(s, mat, forro)
        nl = o.data.attributes["custom_normal"].data
        for p in o.data.polygons:                        # lasca de corte virada ao contrario da superficie: vale a normal dela
            if p.normal @ nl[p.loop_start].vector < 0:
                for li in p.loop_indices: nl[li].vector = p.normal
        if not s.cor: return o
        me = o.data; uv = me.uv_layers[0].data; V = SOL
        for p in me.polygons:
            i = np.array([s.kd.find(me.vertices[k].co)[1] for k in p.vertices]); f = s.G.reshape(-1, 3)[i[0], 0]; c = s.cor((i % s.m).mean()/(s.m-1), f, (i//s.m).mean()/(s.n-1))
            for li in p.loop_indices:
                if c in V: uv[li].uv = V[c]
                elif c == "lado": v = me.vertices[me.loops[li].vertex_index].co; uv[li].uv = M.pinta_uv(v, (1, 0, 0))
                elif c == "cima": v = me.vertices[me.loops[li].vertex_index].co; uv[li].uv = M.pinta_uv(v, (0, 0, 1))
        return o


SOL = {"v": (.985, .015), "p": (.955, .015), "b": (.925, .015)}      # amostras de cor lisa no canto da textura
VERM, PRATA = (.52, .008, .012), (.56, .58, .60)


DIREITA = {-1530: [(700, 503), (684, 522), (380, 566), (330, 586), (0, 628)], -1660: [(702, 503), (688, 522), (374, 596), (340, 664), (0, 690)], -1824: [(705, 503), (692, 522), (374, 600), (338, 672), (0, 700)],
           -2190: [(735, 498), (712, 516), (402, 588), (352, 658), (0, 692)], -2550: [(640, 480), (600, 520), (425, 580), (365, 630), (0, 656)]}


def miolo():
    """As duas metades. Atras da cabine o lado do passageiro (direito) e outro: a tampa e mais estreita e so sobe depois do vao (fotos de frente e de tres quartos)."""
    R = [[(f, -l, z) for f, l, z in r[:-1]]+r[::-1] for r in MIOLO]; k = [i for i, r in enumerate(MIOLO) if r[0][0] == -1530][0]
    R.insert(k+1, [(0, 0, 0)]*5+[(-1660, 250, 692), (-1660, 448, 674), (-1660, 688, 522), (-1660, 702, 503)])
    for i, r in enumerate(R):
        if r[-1][0] in DIREITA: f = r[-1][0]; R[i] = [(f, -l, z) for l, z in DIREITA[f]]+r[5:]
    return R


def materiais():
    M.materiais(2026, "mrx"); mat("paint", VERM, .22, 0, 1.); mat("prata", PRATA, .24, .25, 1.); mat("branco", (.70, .71, .71), .28, 0, 1.); mat("placa_v", VERM, .3, 0, 1.); mat("fume2", (.55, .60, .64), .05, 0, 0, .28)


def carenagem():
    F = flanco(); fl = {}; CO, CN, CF = 13.2/28, 23.2/28, 10.2/36      # colunas do vinco do ombro, da linha interna e da beirada do miolo
    cor_f = lambda c, f, p: "lado" if c < CO else ("v" if c > CN else "p") if f > -300 or f < -2130 else "cima"
    for s, t in ((1, "E"), (-1, "D")):
        p = fl[t] = Chapa("flanco_"+t, F if s > 0 else esp_l(F), 190, 12, cc={2: 26}, cor=cor_f)
        arco = [(f, z) for f, _, z in fino([(f, 0, z) for f, z in ARCOF], 60)]+[(-262, -60), (225, -60)]; arct = [(f, z) for f, _, z in fino([(f, 0, z) for f, z in ARCOT], 60)]+[(-3060, -60), (-2512, -60)]
        ab = [(-407, 52), (-386, 330), (-398, 405), (-440, 420), (-1086, 442), (-1800, 432), (-1813, 50)]; tri = [(-2108, 227), (-2200, 270), (-2345, 336), (-2358, 125), (-2210, 180)]
        lim = (700, 1100) if s > 0 else (-1100, -700)
        p.corta([prisma("c_af"+t, arco, "l", *((560, 1100) if s > 0 else (-1100, -560))), prisma("c_at"+t, arct, "l", *((560, 1100) if s > 0 else (-1100, -560))), prisma("c_ab"+t, ab, "l", *lim, [6, 30, 60, 60, 20, 10, 6]), prisma("c_tri"+t, tri, "l", *lim, [12, 40, 6, 6, 40])])
        for i in range(7):                               # venezianas do para-lama, sete por canto
            for f0, dz in ((95-i*40, 0), (-2665-i*40, 0)): q = [(f0, 672), (f0-17, 672), (f0-17, 792), (f0, 792)]; p.corta(prisma(f"c_v{t}{i}{f0}", q if s > 0 else [(a, -b) for a, b in q[::-1]], "z", 480, 800, 7))
    mi = Chapa("miolo", miolo(), 170, 9, cc={2: 22, 6: 22}, cor=lambda c, f, p: "v" if (c < CF or c > 1-CF) and f > -40 else "cima")
    # cabine: vao do piloto a esquerda e vao do passageiro a direita, com a longarina vermelha no meio
    mi.corta([prisma("c_pil", [(-705, 210), (-725, 300), (-800, 372), (-930, 405), (-1250, 418), (-1590, 418), (-1640, 380), (-1640, 60), (-1560, 30), (-930, 22), (-790, 60), (-725, 120)], "z", 300, 900, [60, 60, 60, 60, 60, 20, 20, 20, 30, 60, 60, 60]),
              prisma("c_pas", [(-770, -60), (-800, -250), (-880, -370), (-1000, -410), (-1480, -410), (-1510, -380), (-1510, -30), (-1480, -16), (-850, -16)], "z", 300, 900, [40, 60, 70, 60, 24, 24, 24, 24, 50])])
    for p in (*fl.values(), mi): p.fecha(forro=True)
    for s, t in ((1, "E"), (-1, "D")):
        a = Chapa("aba_"+t, ABA if s > 0 else esp_l(ABA), 34, 12, cor=lambda c, f, r: "p" if r < .60 else "v"); a.fecha()
        b = Chapa("piso_"+t, PISO if s > 0 else esp_l(PISO), 40, 7, cor=lambda c, f, r: "b" if c < .40 else "v"); b.fecha()
    for o in M.CORT: bpy.data.objects.remove(o)
    M.CORT.clear()
    emenda("capo_m", mi, -385); emenda("tampa_m", mi, -1870)
    linha_l(fl, "capo_l", [(-380, 500, 508), (-383, 700, 550), (-385, 858, 522), (-385, 888, 420)]); linha_l(fl, "tampa_l", [(-1870, 540, 500), (-1868, 800, 517), (-1866, 926, 501), (-1850, 905, 432)])
    return fl, mi


def emenda(nome, S, f, larg=4.):
    """Emenda transversal do miolo: corre pela propria grade, na secao f, de beirada a beirada (os dois lados nao sao iguais)."""
    G, N = S.G, S.N; P = lambda x: np.array([[np.interp(x, G[np.argsort(G[:, j, 0]), j, 0], np.sort(G[:, j, 0]) if e == 0 else G[np.argsort(G[:, j, 0]), j, e]) for e in range(3)] for j in range(1, G.shape[1]-1)])
    n = np.array([N[np.abs(G[:, j, 0]-f).argmin(), j] for j in range(1, G.shape[1]-1)]); a, b = P(f+larg/2)+n*.7, P(f-larg/2)+n*.7; m = len(a); obj(nome, [tuple(q/1000) for q in (*a, *b)], [(i, i+1, m+i+1, m+i) for i in range(m-1)], "linha")


def linha_l(fl, nome, Q):
    """Emenda no flanco: M.linha ja espelha a fita, e as duas metades sao iguais."""
    linha(nome, fl["E"], Q)


def aero():
    # lamina de fora a fora, com o rebordo vermelho medido na foto lateral
    C = [(p[0], p[1]) for p in fino([(a, b, 0) for a, b in LAMINA], 40)]; m = [(a/1000, b/1000) for a, b in C]+[(a/1000, -b/1000) for a, b in C[::-1] if b > 1]
    plate("lamina", m, "z", .014, .026, "paint", .004); plate("assoalho", [(.60, .60), (.20, .86), (-.42, .868), (-2.44, .868), (-2.46, .60), (-3.05, .58), (-3.05, -.58), (-2.46, -.60), (-2.44, -.868), (-.42, -.868), (.20, -.86), (.60, -.60)], "z", .030, .040, "carbon", 0)
    quad("boca_fundo", [(560, -92, 30), (560, 92, 30), (600, 100, 200), (600, -100, 200)], "mesh"); quad("boca_t", [(790, -95, 158), (790, 95, 158), (560, 128, 206), (560, -128, 206)][::-1], "dark")
    for s, t in ((1, "L"), (-1, "R")):
        # laterais da boca: do piso ate a beirada do bico
        for k_, (a, b) in enumerate((((772, 96, 152), (690, 110, 166)), ((690, 110, 166), (560, 134, 204)), ((560, 134, 204), (467, 154, 234)), ((467, 154, 234), (300, 195, 296)), ((300, 195, 296), (139, 238, 350)), ((139, 238, 350), (-50, 290, 428)))):
            z = lambda f: float(np.interp(f, [-90, 60, 250, 520, 700, 800], [352, 330, 274, 138, 56, 26])); q = [(a[0], s*a[1], z(a[0])), (b[0], s*b[1], z(b[0])), (b[0], s*b[1], b[2]+6), (a[0], s*a[1], a[2]+6)]; quad(f"boca_l{t}{k_}", q, "branco"); quad(f"boca_m{t}{k_}", q[::-1], "branco")
        quad("duto_f"+t, [(-92, s*255, 330), (-92, s*565, 330), (-92, s*565, 492), (-92, s*300, 440)][::s], "dark")
        # soleira de chapa com rebites
        plate("soleira_"+t, [(-.310, .030), (-.310, .074), (-2.455, .074), (-2.455, .030)], "l", s*.872, s*.882, "carbon", .002)
        for i in range(12): f = -.40-i*.18; tube(f"rebite_{t}{i}", [(f, s*.882, .054), (f, s*.887, .054)], .007, "metal", 8)
        # painel lateral recuado, com a boca do radiador atras
        q = surf.curve(np.array([(-405, 725, 0), (-520, 775, 0), (-700, 822, 0), (-1000, 850, 0), (-1430, 858, 0)], float), 16)[:, :2]/1000; n = len(q); obj("painel_"+t, [(f, s*l, z) for z in (.07, .452) for f, l in q], [(i, i+1, n+i+1, n+i) if s > 0 else (n+i, n+i+1, i+1, i) for i in range(n-1)], "carbon", smooth=False)
        for e in (1, -1): quad(f"lado_frente{t}{e}", [(-412, s*540, 50), (-412, s*735, 50), (-412, s*735, 420), (-412, s*540, 470)][::e], "dark")
        quad("lado_fundo"+t, [(-1420, s*640, 60), (-1840, s*640, 60), (-1840, s*640, 470), (-1420, s*640, 470)][::s], "dark"); quad("radiador_"+t, [(-1445, s*800, 80), (-1800, s*700, 80), (-1800, s*700, 440), (-1445, s*800, 440)][::s], "mesh"); quad("duto_tri"+t, [(-2090, s*790, 90), (-2370, s*790, 90), (-2370, s*790, 370), (-2090, s*790, 370)][::s], "dark")
        # tomada de ar do conves traseiro
        S = []
        for f, w, h in ((-2133, 1., 1.), (-2180, 1.02, 1.0), (-2260, .92, .86), (-2360, .62, .50), (-2440, .18, .10)): S.append([(f, 713+x*52*w, 534+(-2133-f)*.10+z*127*h) for x, z in ((1, 0), (.93, .22), (.62, .62), (.24, .93), (0, 1), (-.24, .93), (-.62, .62), (-.93, .22), (-1, 0))])
        G = surf.patch(S, 22, 4); G = G*np.array([1, s, 1]); V, Fc = surf.shell(G, 4); obj("tomada_"+t, V/1000, [tuple(f) for f in Fc], "prata"); quad("tomada_f"+t, [(-2145, s*762, 536), (-2145, s*745, 612), (-2145, s*713, 657), (-2145, s*681, 612), (-2145, s*664, 536)][::-s], "dark")
        # cauda: chapa do flanco atras da roda, casulo e as duas lanternas de cada lado
        plate("cauda_"+t, [(-3.060, .082), (-3.075, .30), (-3.10, .42), (-3.205, .428), (-3.215, .440), (-3.393, .440), (-3.389, .160)], "l", s*.846, s*.853, "paint", .003); quad("casulo_"+t, [(-3203, s*535, 396), (-3203, s*852, 400), (-3203, s*852, 432), (-3203, s*790, 535), (-3203, s*560, 540)][::-s], "prata")
        for k_, l in enumerate((.620, .755)):
            for rr, m_, f in ((.058, "dark", -3.204), (.052, "red_light", -3.216)): tube(f"lanterna_{t}{k_}{m_}", [(-3.195, s*l, .488), (f, s*l, .488)], rr, m_, 28)
        # placa da asa presa na cauda (contorno medido), suportes centrais
        plate("rw_end_"+t, [(-3.215, .440), (-3.214, .592), (-3.420, .895), (-3.440, .915), (-3.690, .938), (-3.704, .935), (-3.763, .890), (-3.393, .440)], "l", s*.845, s*.851, "placa_v" if s > 0 else "prata", .002)
        for f, z in ((-3.460, .865), (-3.620, .885)): tube(f"rw_par_{t}{f}", [(f, s*.851, z), (f, s*.856, z)], .010, "metal", 10)
        plate("rw_post_"+t, [(-3.02, .42), (-3.10, .42), (-3.52, .835), (-3.52, .872), (-3.42, .872), (-3.40, .82)], "l", s*.106, s*.114, "carbon", .001)
        # retrovisor de haste
        tube("mirror_arm_"+t, [(-.665, s*.50, .505), (-.672, s*.482, .578)], .007, "paint", 10); loft("mirror_"+t, [(-.735, .412, .540, .568, .628, 4, 0), (-.690, .410, .542, .566, .630, 3.6, 0), (-.640, .425, .528, .574, .622, 2.6, 0), (-.610, .450, .505, .585, .612, 2.2, 0)], 14, 26, "paint", side=s); plate("mirror_glass_"+t, [(-.7365, .573), (-.7365, .623), (-.7355, .623), (-.7355, .573)], "l", s*.42, s*.533, "metal", 0)
        for f, l, z in ((-.383, .62, .550), (-1.87, .60, .508), (-2.62, .50, .610)): tube(f"trinco_{t}{f}", [(f-.028, s*l, z+.004), (f+.028, s*l, z+.004)], .007, "metal", 8)
    [tube(f"rw_x{i}", [(-3.02, l*.45, .50), (-3.42, l, .81)], .009, "dark", 8) for i, l in enumerate((-.106, .106))]
    foil("rw_main", [(0, -3.425, .850, .300, 13), (.845, -3.425, .850, .300, 13)], "prata", .10)
    # traseira aberta: anteparo, cambio, escape, difusor baixo
    quad("tail_in", [(-3040, -840, 60), (-3040, 840, 60), (-3040, 800, 500), (-3040, -800, 500)], "dark"); quad("tail_teto", [(-3040, -540, 480), (-3335, -530, 392), (-3335, 530, 392), (-3040, 540, 480)], "dark"); quad("tail_teto2", [(-3040, 540, 480), (-3335, 530, 392), (-3335, -530, 392), (-3040, -540, 480)], "dark")
    plate("cambio", [(-3.03, .16), (-3.03, .37), (-3.16, .35), (-3.24, .30), (-3.24, .20), (-3.16, .16)], "l", -.10, .10, "rim", .012); tube("escape", [(-3.02, .27, .20), (-3.18, .28, .18), (-3.30, .28, .175)], .040, "metal", 24); tube("escape_in", [(-3.298, .28, .175), (-3.303, .28, .175)], .035, "dark", 24)
    plate("difusor", [(-3.02, .060), (-3.36, .125), (-3.36, .131), (-3.02, .066)], "l", -.56, .56, "metal", 0)
    for l in (-.56, -.12, .12, .56): plate(f"dif_{l}", [(-3.02, .064), (-3.38, .130), (-3.38, .040), (-3.02, .036)], "l", l-.003, l+.003, "carbon", 0)


def santo(mi):
    """Santo-antonio com carenagem preta em U, corcova do motor, bocais, tela do piloto."""
    c = SEAT*1000; V = [(150, 600), (133, 690), (118, 780), (107, 870), (95, 940), (66, 990), (0, 1011)]; V = [(-l, z) for l, z in V[:-1]]+V[::-1]; P = surf.curve(np.array([(0, l, z) for l, z in V], float), 72)[:, 1:]; t = np.gradient(P, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True); N = np.c_[-t[:, 1], t[:, 0]]; N *= np.sign((N*(P-[0, 780])).sum(1).mean()); n = len(P); G = []
    for (l, z), nn in zip(P, N):
        f0 = np.interp(z, [610, 860, 1010], [-1642, -1626, -1628]); f1 = np.interp(z, [610, 700, 900, 1010], [-1850, -1838, -1790, -1748]); r = 36; Q = [(f0, r), (f0+12, r*.5), (f0, 0), (f0-20, -2), (f1+10, -2), (f1, r*.4), (f1+16, r)]
        G.append([(f, c+l+nn[0]*(h-r), z+nn[1]*(h-r)) for f, h in [(q[0], r-q[1]) for q in Q]])
    G = np.array(G)/1000; k = G.shape[1]; obj("santo_arco", G.reshape(-1, 3), [(i*k+j, i*k+(j+1) % k, (i+1)*k+(j+1) % k, (i+1)*k+j) for i in range(n-1) for j in range(k)], "tampao")
    s = lambda l: (c+l)/1000
    m = [((c+l*.90)/1000, min(z, 872)) for l, z in P]; m = [(l, z/1000) for l, z in m]; n_ = len(m); obj("santo_encosto", [(-1.672-(1.0-z)*.03, l, z) for l, z in m], [tuple(range(n_))], "tampao", smooth=False); plate("santo_travessa", [(-1.640, .848), (-1.640, .874), (-1.664, .874), (-1.664, .848)], "l", s(-76), s(76), "metal", .001)
    loft("corcova", [(-2.60, s(-40), s(20), .640, .652, 2.2, 0), (-2.55, s(-80), s(40), .600, .668, 2.3, .1), (-2.45, s(-120), s(70), .560, .698, 2.3, .15), (-2.32, s(-140), s(98), .56, .756, 2.4, .2), (-2.19, s(-146), s(118), .56, .788, 2.5, .22), (-1.99, s(-142), s(130), .56, .822, 2.6, .24), (-1.80, s(-134), s(132), .56, .826, 2.6, .24)], 40, 48, "prata")
    # bocais de abastecimento no flanco da tampa do piloto (foto lateral)
    for f, l, z, r in ((-1.672, .496, .634, .056), (-1.768, .490, .646, .034)):
        k = np.abs(mi.G[..., :2]/1000-[f, l]).sum(-1).argmin(); P0, Nn = mi.G.reshape(-1, 3)[k]/1000, mi.N.reshape(-1, 3)[k]; p = lambda d: tuple(P0+Nn*d); tube(f"bocal_{f}", [p(-.05), p(.007)], r, "metal", 32); tube(f"bocal_in{f}", [p(.0072), p(.0085)], r*.74, "carbon", 28); tube(f"bocal_t{f}", [p(.0085), p(.014)], r*.30, "metal", 20)
    # capuz prateado na frente do volante e a tela transparente
    loft("capuz", [(-.425, s(-3), s(3), .570, .574, 2.2, 0), (-.436, s(-34), s(34), .560, .584, 2.2, 0), (-.480, s(-85), s(85), .550, .593, 2.2, .1), (-.560, s(-142), s(142), .545, .610, 2.3, .15), (-.660, s(-184), s(184), .540, .626, 2.4, .18), (-.745, s(-200), s(200), .540, .634, 2.5, .2)], 26, 56, "prata")
    a = np.linspace(.12, math.pi-.12, 25); V = [(-.690-.16*(1-math.sin(t)), s(188*math.cos(t)), .586+.040*math.sin(t)) for t in a]+[(-.770-.20*(1-math.sin(t)), s(196*math.cos(t)), .606+.056*math.sin(t)) for t in a]; obj("vidro_frente", V, [(i, i+1, 25+i+1, 25+i) for i in range(24)], "glass")


def rodas():
    for t, o, r, w, s in (("FL", (0, TF/2, RF), RF, WF, 1), ("FR", (0, -TF/2, RF), RF, WF, -1), ("RL", (-WB, TR/2, RR), RR, WR, 1), ("RR", (-WB, -TR/2, RR), RR, WR, -1)):
        h = w/2; k = 96; b = .022; a = ARO; lado = [(a+(r-b-a)*u, h*(.955+.075*math.sin(math.pi*min(1, u*1.1)))) for u in np.linspace(0, 1, 7)]; sh = [(r-b+b*math.sin(x), h-b*.9+b*math.cos(x)) for x in np.linspace(.35, 1.45, 6)]; half = lado+sh; V, F = I.lathe(half+[(r, 0)]+[(q, -y) for q, y in half[::-1]], k, o, s); Mt = [0]*len(F)
        def add(v, f, m): n = len(V); V.extend(v); F.extend(tuple(x+n for x in q) for q in f); Mt.extend([m]*len(f))
        add(*I.lathe([(a, h*.93), (a+.002, h*.99), (a-.018, h*.99), (a-.022, h*.90), (a-.030, h*.45), (a-.034, -h*.8), (a, -h*.9)], k, o, s), 1); add(*I.lathe([(0, h*.40), (.016, h*.40), (.018, h*.66), (.030, h*.66), (.034, h*.40), (.040, h*.20), (0, h*.20)], 28, o, s), 2); add(*I.lathe([(.034, h*.40), (.046, h*.40), (.050, h*.22)], 28, o, s), 4)
        add(*I.lathe([(.05, h*.02), (.140, h*.02), (.140, -h*.12), (.05, -h*.12)], 48, o, s), 3)
        for j in range(5):                               # cinco raios, pretos
            x = 2*math.pi*j/5+.3; P = []
            for rr, y0, y1, hw in ((.040, .34, .10, .024), (.10, .32, .12, .018), (a-.030, .46, .26, .026)):
                ca, sa = math.cos(x), math.sin(x)
                for y in (y0, y1):
                    for q in (-hw, hw): P.append((o[0]+rr*ca-q*sa, o[1]+s*h*y, o[2]+rr*sa+q*ca))
            add(P, [f for e in (0, 4) for f in ((e, e+1, e+5, e+4), (e+2, e+3, e+7, e+6), (e, e+2, e+6, e+4), (e+1, e+3, e+7, e+5))], 1)
        obj("wheel_"+t, V, F, ["rubber", "rim", "metal", "disc", "laranja"], Mt, origin=o)
    for s, t in ((1, "L"), (-1, "R")):
        for ax, cz, r, tr, w, y0 in ((0, RF, .288, TF, WF, .615), (-WB, RR+.012, .312, TR, WR, .56)):
            q = np.linspace(-.42, math.pi+.42, 40); V = [(ax+r*math.cos(x), s*y, cz+r*math.sin(x)) for y in (y0, .850) for x in q]; n = len(q); obj(f"well_{t}_{ax}", V+[(ax, s*y0, cz)], [(i, i+1, n+i+1, n+i) for i in range(n-1)]+[(i, i+1, 2*n) for i in range(n-1)], "dark"); tube(f"hub_{t}_{ax}", [(ax, s*.50, cz), (ax, s*(tr/2-w*.1), cz)], .05, "carbon", 14)
            plate(f"pinca_{t}_{ax}", [(ax-.150, cz-.05), (ax-.150, cz+.06), (ax-.095, cz+.05), (ax-.095, cz-.04)], "l", s*(tr/2-.045), s*(tr/2+.030), "caliper", .006)


def cabine():
    s = lambda l: SEAT+l
    plate("cab_floor", [(-.45, -.55), (-.45, .55), (-1.72, .55), (-1.72, -.55)], "z", .046, .055, "dark", 0); plate("firewall", [(-1.66, .05), (-1.66, .60), (-1.675, .60), (-1.675, .05)], "l", -.33, .46, "carbon", 0); plate("bulkhead", [(-.50, .05), (-.50, .47), (-.51, .47), (-.51, .05)], "l", -.46, .46, "dark", 0)
    for k, l in enumerate((-.455, .455)): plate(f"cab_l{k}", [(-.45, .05), (-.45, .45), (-.80, .49), (-1.72, .53), (-1.72, .05)], "l", l-.004, l+.004, "dark", 0)
    plate("tunel", [(-.80, .05), (-.80, .22), (-1.66, .30), (-1.66, .05)], "l", -.02, .02, "dark", 0)
    loft("seat", [(-1.05, s(-.18), s(.18), .06, .20, 4, 0), (-1.30, s(-.19), s(.19), .06, .28, 4, .1), (-1.52, s(-.19), s(.19), .09, .60, 4, .15), (-1.63, s(-.17), s(.17), .12, .70, 4, .2)], 20, 32, "carbon"); loft("headpad", [(-1.655, s(-.10), s(.10), .66, .84, 4, 0), (-1.625, s(-.09), s(.09), .67, .83, 4, 0)], 4, 28, "dark")
    loft("driver", [(-1.02, s(-.15), s(.15), .15, .36, 3, .2), (-1.25, s(-.19), s(.19), .17, .52, 3, .3), (-1.48, s(-.19), s(.19), .19, .60, 3, .3)], 16, 32, "suit")
    for q in (1, -1): tube(f"arm_{q}", [(-1.40, s(q*.185), .53), (-1.16, s(q*.20), .47), (-.96, s(q*.142), .53)], [.052, .043, .034], "suit", 14); tube(f"luva_{q}", [(-.965, s(q*.142), .533), (-.93, s(q*.135), .545), (-.905, s(q*.126), .55)], [.035, .038, .032], "dark", 18)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=40, ring_count=24, radius=1); h = bpy.context.object; h.name = "helmet"; h.scale = (.127, .152, .130); h.location = I.B3((-1.408, SEAT, .738)); h.data.materials.append(I.MAT["white"]); h.data.materials.append(I.MAT["visor"]); h.data.shade_smooth()
    for p in h.data.polygons: p.material_index = int(p.center.y > .35 and -.35 < p.center.z < .30)
    import volante_lotse as VL; VL.volante((-.930, SEAT, .535)); VL.painel_ft((-.830, SEAT, .555))
    tube("extintor", [(-1.05, -.12, .11), (-1.05, -.36, .11)], .055, "accent", 20); plate("bateria", [(-1.42, .06), (-1.42, .20), (-1.60, .20), (-1.60, .06)], "l", -.36, -.14, "ouro", .004)
    for i in range(5): l = SEAT-.20-.045*i; tube(f"chave_{i}", [(-.81, l, .515), (-.83, l, .515)], .009, ("accent", "white", "b_yellow", "b_blue", "b_green")[i], 14)
    plate("console", [(-.800, .48), (-.800, .55), (-.808, .55), (-.808, .48)], "l", SEAT-.42, SEAT-.17, "carbon", .002)


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True); materiais(); mat("rim", (.055, .055, .06), .32, .6); mat("laranja", (.80, .20, .02), .35); mat("display", (.02, .02, .025), .25)
    r = carenagem(); aero(); santo(r[1]); rodas(); cabine(); return r


if __name__ == "__main__":
    build(); I.export("mrx")
