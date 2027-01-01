"""Palio Fire 1.0, 2 portas, 2001 a 2004: carroceria por superfícies, das medidas do carro real. Uso: python3 palio.py saida.glb

Os pontos saíram das 16 fotos do dono: as câmeras foram resolvidas juntas (com a lente), e cada ponto é o cruzamento
das vistas. Escala pelo entre-eixos de fábrica, 2.361 mm. Comprimento 3.763, largura 1.614, altura 1.445 conferem.
Sem placa e sem logotipo. Referencial em malha.py.
"""
import sys
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box
from shapely.affinity import scale as escala, translate as anda
from shapely.ops import unary_union
from malha import RBF, Sup, Carro, curva, reamostra
A = np.array
esp = lambda P: A([(x, y * q, z) for x, y, z in P for q in ((1, -1) if y else (1,))], float)

# ---------------------------------------------------------------- curvas medidas (lado esquerdo; x, y, z)
COSTURA = A([(.535, .645, .737), (.44, .649, .774), (.326, .657, .814), (.206, .668, .846), (.069, .679, .884), (-.086, .689, .915), (-.208, .694, .941), (-.349, .690, .971)])
PILAR = A([(-.457, .684, 1.017), (-.487, .675, 1.037), (-.595, .648, 1.105), (-.71, .613, 1.176), (-.835, .574, 1.251), (-.931, .543, 1.313), (-.979, .527, 1.343)])
CALHA = A([(-.979, .527, 1.343), (-1.10, .526, 1.383), (-1.25, .532, 1.403), (-1.36, .537, 1.411), (-1.5, .537, 1.417), (-1.69, .530, 1.416), (-1.86, .525, 1.411), (-2.06, .512, 1.402), (-2.33, .480, 1.386)])
COLC = A([(-2.356, .530, 1.360), (-2.372, .544, 1.347), (-2.429, .580, 1.294), (-2.487, .603, 1.24), (-2.549, .628, 1.18), (-2.614, .652, 1.118), (-2.657, .668, 1.066)])
LANTF = A([(-2.657, .668, 1.066), (-2.69, .707, 1.002), (-2.713, .724, .935), (-2.733, .737, .881), (-2.756, .741, .828), (-2.785, .722, .778)])
LANTI = A([(-2.709, .637, 1.047), (-2.778, .583, 1.023), (-2.813, .548, .98), (-2.828, .519, .925), (-2.834, .516, .887), (-2.839, .528, .845), (-2.845, .556, .804), (-2.847, .588, .768), (-2.846, .603, .752), (-2.826, .652, .742), (-2.80, .698, .75)])
PE = A([(-2.785, .722, .778), (-2.778, .7285, .745), (-2.769, .738, .70), (-2.762, .745, .64)])     # junção da lateral com o pé da traseira, abaixo da lanterna
FAROL = A([(.53, .645, .738), (.475, .686, .7435), (.425, .716, .735), (.388, .733, .717), (.366, .742, .692), (.358, .745, .655), (.372, .741, .622), (.43, .719, .606), (.51, .672, .600), (.58, .62, .603), (.635, .54, .606), (.67, .46, .613), (.697, .371, .620), (.709, .322, .627), (.685, .338, .675), (.657, .357, .712), (.645, .377, .723), (.625, .431, .7255), (.597, .513, .727), (.575, .577, .730)])
GRADE = A([(.690, .283, .713), (.694, .255, .722), (.707, .15, .7315), (.7155, 0, .7325), (.746, 0, .651), (.739, .15, .651), (.722, .262, .6495), (.718, .276, .656)])
PORTAR = A([(-1.60, 1.408), (-1.625, 1.398), (-1.636, 1.375), (-1.634, 1.34), (-1.629, 1.257), (-1.624, 1.116), (-1.62, .98), (-1.620, .937), (-1.629, .848), (-1.635, .764), (-1.635, .677), (-1.627, .585), (-1.606, .459), (-1.58, .345)])
PORTAF = A([(-.457, 1.017), (-.455, .965), (-.449, .914), (-.447, .808), (-.448, .722), (-.453, .606), (-.463, .506), (-.472, .40), (-.476, .338)])
ARCOF = A([(-.348, .335), (-.332, .388), (-.275, .495), (-.207, .567), (-.146, .604), (-.087, .628), (-.02, .641), (.025, .640), (.094, .621), (.165, .590)])
ARCOT = A([(-2.040, .338), (-2.046, .431), (-2.066, .504), (-2.121, .585), (-2.179, .630), (-2.29, .664), (-2.40, .661), (-2.49, .636)])
JANELAT = A([(-1.668, 1.335), (-1.677, 1.353), (-1.697, 1.364), (-1.73, 1.3685), (-1.795, 1.3705), (-1.867, 1.3705), (-1.942, 1.3685), (-2.019, 1.363), (-2.1, 1.350), (-2.185, 1.326), (-2.245, 1.288), (-2.3, 1.229), (-2.35, 1.167), (-2.386, 1.113), (-2.408, 1.069), (-2.411, 1.037), (-2.391, 1.014), (-2.32, 1.002), (-2.214, .994), (-2.116, .985), (-2.021, .976), (-1.931, .968), (-1.846, .961), (-1.764, .955), (-1.69, .949), (-1.660, .948), (-1.652, .962), (-1.655, 1.041), (-1.658, 1.11), (-1.662, 1.187), (-1.665, 1.265)])
VIDROP = A([(-.531, .935), (-.561, .974), (-.637, 1.049), (-.725, 1.111), (-.871, 1.202), (-.994, 1.272), (-1.112, 1.318), (-1.223, 1.338), (-1.34, 1.351), (-1.469, 1.361), (-1.545, 1.364), (-1.562, 1.35), (-1.563, 1.315), (-1.556, 1.19), (-1.546, 1.074), (-1.528, .946), (-1.336, .927), (-1.201, .917), (-1.077, .908), (-.961, .899), (-.80, .890), (-.629, .881), (-.578, .880), (-.542, .889), (-.522, .912)])

# ---------------------------------------------------------------- superfícies
_L = [(-.46, .765, .35), (-.52, .789, .56), (-2.05, .788, .607), (-1.385, .790, .835), (-1.555, .788, .846), (-1.55, .796, .76), (-1.6, .739, .958), (-1.52, .742, .946), (-1.606, .528, 1.408), (-1.54, .567, 1.377), (-1.578, .760, .37),
      (.165, .800, .60), (.365, .745, .622), (-2.486, .798, .64), (-.52, .785, .83), (-1.0, .790, .835), (-1.0, .741, .95), (-2.1, .789, .83), (-2.1, .738, .96), (-1, .786, .46), (-2.1, .786, .46), (-1, .762, .34), (-1, .742, .25), (-2.1, .742, .25),
      (0, .801, .68), (0, .775, .82), (.33, .742, .735), (.19, .765, .77), (-2.45, .778, .83), (-2.4, .715, 1.0), (-2.4, .622, 1.2), (-2.1, .560, 1.377), (-.25, .745, .25), (-.25, .797, .68), (-1, .799, .65), (-2.1, .799, .70), (-2.64, .775, .70), (-2.62, .762, .83), (-1.25, .581, 1.345), (-1.0, .588, 1.262), (-.9, .68, 1.07)]
_n = len(_L); _L = np.vstack([_L, *[curva(q, 2) for q in (COSTURA, PILAR, CALHA, COLC, LANTF, PE)]]); _S = RBF(_L[:, [0, 2]], _L[:, 1], np.r_[np.full(_n, 1.5e-2), np.full(len(_L) - _n, 1.5e-4)])     # bordas quase exatas; miolo alisado
LADO = Sup(lambda x, z: np.stack([x, _S(x, z), z], -1), lambda p: np.c_[0 * p[:, 0], 0 * p[:, 0] + 1, 0 * p[:, 0]])
CAPOT = A([(-.147, 0, .986), (-.156, .15, .986), (-.178, .30, .983), (-.215, .41, .979), (-.262, .53, .974), (-.315, .645, .969), (-.349, .690, .971)])
_VIN = A([(-.28, .655), (-.111, .591), (.035, .535), (.188, .488), (.311, .443), (.418, .397), (.515, .35), (.60, .314), (.70, .29)])
_K = esp([*COSTURA, *CAPOT, (.004, .30, .957), (.69, .281, .7185), (.7165, 0, .7365), (.708, .15, .7355), (.657, .357, .715), (.645, .377, .726), (.625, .431, .7285), (.597, .513, .730), (.575, .577, .733), (.35, 0, .893), (.2, .0, .931), (.35, .35, .876)])
_H = RBF(_K[:, :2], _K[:, 2], 6e-5)
def _capo(x, y):   # o miolo do capô é uns milímetros mais alto que as abas, com vinco do para-brisa à grade
    d = np.interp(np.clip(x, -.28, .70), _VIN[:, 0], _VIN[:, 1]) - np.abs(y); return _H(x, y) + (.004 + .004 * np.clip((x + .1) / .5, 0, 1)) * np.clip(d / .034 + .5, 0, 1) ** 2 * (3 - 2 * np.clip(d / .034 + .5, 0, 1)) * np.clip((.715 - x) / .09, 0, 1) * np.clip((x + .30) / .1, 0, 1)
CIMA = lambda p: np.c_[0 * p[:, 0], 0 * p[:, 0], 0 * p[:, 0] + 1]
CAPO = Sup(lambda x, y: np.stack([x, y, _capo(x, y)], -1), CIMA)
TESTA = A([(-.815, 0, 1.367), (-.832, .15, 1.364), (-.868, .30, 1.358), (-.918, .43, 1.351), (-.979, .527, 1.343)])
_T = esp([*TESTA, *CALHA, (-1.6, 0, 1.445), (-1.2, 0, 1.427), (-2.0, 0, 1.438), (-2.38, 0, 1.413), (-2.462, 0, 1.392), (-2.425, .338, 1.381), (-2.356, .530, 1.3605), (-1.6, .33, 1.436), (-2.0, .33, 1.428)]); _Z = RBF(_T[:, :2], _T[:, 2], 1e-4)
TETO = Sup(lambda x, y: np.stack([x, y, _Z(x, y)], -1), CIMA)
BASEP = A([(-.215, 0, .992), (-.222, .15, .991), (-.252, .33, .987), (-.30, .5, .981), (-.352, .62, .978), (-.40, .672, .985)])
_W0 = esp([*BASEP, *PILAR, *TESTA, (-.52, 0, 1.196), (-.545, .33, 1.186)]); _W = RBF(_W0[:, 1:], _W0[:, 0], 1e-4)
PARAB = Sup(lambda y, z: np.stack([_W(y, z), y, z], -1), lambda p: np.c_[0 * p[:, 0] + 1, 0 * p[:, 0], 0 * p[:, 0] + .7])
class Cil(Sup):
    """Superfície em volta de um eixo vertical: u = ângulo x R, v = altura."""
    R = 1.1
    def __init__(s, xc, sg, pts, kz=1.5, lis=1e-5):
        s.xc, s.sg = xc, sg; P = esp(pts); s.r = RBF(np.c_[s.uv(P)[:, 0] / s.R, P[:, 2] * kz], np.hypot(P[:, 0] - xc, P[:, 1]), lis)
        def f(u, z): t = u / s.R; r = s.r(t, z * kz); return np.stack([xc + sg * r * np.cos(t), r * np.sin(t), z], -1)
        super().__init__(f, lambda p: np.c_[p[:, 0] - xc, p[:, 1], 0 * p[:, 0]])
    def uv(s, P): P = np.atleast_2d(P); return np.c_[np.arctan2(P[:, 1], (P[:, 0] - s.xc) * s.sg) * s.R, P[:, 2]]
FRENTE = Cil(-.6, 1, [*FAROL, *GRADE, (.28, .767, .70), (.655, .48, .67), (.765, 0, .60)])
PCF = Cil(-.6, 1, [(.771, 0, .640), (.750, .27, .635), (.726, .337, .620), (.648, .547, .600), (.52, .68, .596), (.375, .752, .613), (.165, .806, .600),
    (.803, 0, .54), (.797, .204, .525), (.77, .36, .525), (.70, .53, .525), (.58, .675, .52), (.43, .757, .525), (.17, .815, .53), (.806, 0, .50), (.798, .205, .46), (.800, 0, .42), (.768, .36, .44), (.69, .53, .44), (.57, .665, .44), (.42, .748, .44), (.17, .812, .44),
    (.785, 0, .33), (.755, .36, .33), (.675, .53, .33), (.55, .66, .33), (.41, .735, .33), (.17, .802, .33), (.74, 0, .22), (.63, .53, .22), (.39, .70, .22), (.17, .775, .22)])
TAMPA = Cil(-1.9, -1, [*LANTF, *LANTI, *PE, (-2.657, .668, 1.066), (-2.842, .606, .667), (-2.87, 0, 1.06), (-2.86, .25, 1.057), (-2.81, .48, 1.042), (-2.921, 0, .757), (-2.926, 0, .69), (-2.90, .34, .72), (-2.893, 0, .93), (-2.86, .33, .93)])
VIGIA = Cil(-1.2, -1, [*COLC, (-2.778, .583, 1.023), (-2.436, .455, 1.325), (-2.856, 0, 1.06), (-2.845, .28, 1.057), (-2.818, .444, 1.045), (-2.455, 0, 1.383), (-2.42, .338, 1.372), (-2.672, 0, 1.24), (-2.645, .35, 1.225)], kz=1.)
PCT = Cil(-1.9, -1, [(-2.935, 0, .69), (-2.918, .30, .688), (-2.86, .575, .684), (-2.80, .69, .684), (-2.69, .778, .692), (-2.50, .800, .636), (-2.954, 0, .628), (-2.944, .354, .628), (-2.915, .52, .622), (-2.87, .645, .615), (-2.80, .727, .610), (-2.69, .792, .605), (-2.50, .812, .600),
    (-2.958, 0, .55), (-2.945, .36, .55), (-2.86, .655, .54), (-2.70, .788, .53), (-2.50, .808, .52), (-2.945, 0, .44), (-2.93, .36, .44), (-2.84, .645, .44), (-2.69, .765, .44), (-2.50, .795, .44), (-2.90, 0, .33), (-2.88, .36, .33), (-2.79, .62, .33), (-2.66, .73, .33), (-2.50, .765, .33)])

# ---------------------------------------------------------------- peças
def polar(c, r, n=40): w = np.linspace(0, 2 * np.pi, n, endpoint=False); return Polygon(np.c_[c[0] + r * np.cos(w), c[1] + r * np.sin(w)])
def dos2(P): """Fecha o meio polígono (y >= 0) com o espelho."""; P = A(P); return np.vstack([P, (P * [1, -1])[::-1]])
def dos1(P): """O mesmo, quando o lado é o primeiro parâmetro."""; P = A(P); return np.vstack([P, (P * [-1, 1])[::-1]])
def corpo(c):
    xz = lambda P: A(P)[:, [0, 2]]; arcoF, arcoT = curva(ARCOF, 6), curva(ARCOT, 6)
    frenteParal = A([(.168, .575), (.235, .585), (.30, .605), (.362, .64)]); farolS = A([(.365, .68), (.387, .715), (.42, .738), (.47, .745), (.535, .737)])
    paral = np.vstack([arcoF, curva(np.vstack([frenteParal, farolS]), 4), curva(xz(COSTURA), 5)[1:], PORTAF[0] + [.004, .010], curva(PORTAF, 5), [(-.348, .338)]])
    janP, janT = Polygon(curva(VIDROP, 5, True, (10, 15))), Polygon(curva(JANELAT, 4, True))
    porta = Polygon(np.vstack([curva(PORTAF, 5)[::-1], curva(xz(PILAR), 4)[1:], curva(xz(CALHA[:5]), 4)[1:], [(-1.56, 1.417)], curva(PORTAR, 5)]))
    traseira = Polygon(np.vstack([curva(PORTAR, 5)[::-1][:-1], [(-1.56, 1.417)], curva(xz(CALHA[5:]), 5), curva(xz(COLC), 5), curva(xz(LANTF), 5)[1:], curva(xz(PE), 4)[1:], [(-2.69, .655), (-2.60, .645), (-2.495, .610)], arcoT[::-1][1:], [(-1.58, .338)]]))
    def um():
        c.painel('livery', LADO, Polygon(paral).buffer(0).union(LineString(curva(xz(COSTURA), 5)).buffer(.0022)), folga=.002, aba=.02); c.painel('livery', LADO, porta, folga=.0022, aba=.014, furos=[janP]); c.painel('livery', LADO, traseira, folga=.0018, aba=.02, furos=[janT])
        c.painel('dark', LADO.desloca(-.013), Polygon(np.vstack([paral, [(-.5, .338)]])).buffer(.0).union(porta).union(traseira).difference(janP.buffer(.02)).difference(janT.buffer(.02)).buffer(-.012), passo=.05, aba=0)
        # pé da lateral, entre a lanterna e o para-choque
        c.painel('livery', TAMPA, TAMPA.uv(np.vstack([curva(PE, 4)[::-1] + [.012, .003, 0], A([(-2.80, .698, .7475), (-2.826, .652, .7395), (-2.8455, .604, .749), (-2.8425, .607, .662)])])), folga=.0003, aba=.015, normal=lambda P, N: N + np.clip((P[:, :1] + 2.815) / .045, 0, 1) * (LADO.n(P[:, [0, 2]]) - N))
        for sup, p in ((TAMPA, TAMPA.uv(np.vstack([LANTF, LANTI[::-1]]))), (FRENTE, FRENTE.uv(FAROL))): p = Polygon(curva(p, 5, True, (0,))).buffer(0); c.painel('borracha', sup.desloca(-.004), p.buffer(.003).difference(p.buffer(-.003)), aba=0)
        # vidros: borracha em volta e vidro um pouco para dentro
        for jan in (janP, janT):
            c.painel('borracha', LADO.desloca(-.002), jan.buffer(.004).difference(jan.buffer(-.021)), aba=.006, raio=.002); c.painel('vidro_lado', LADO.desloca(-.0055), jan.buffer(-.019), aba=0, passo=.04)
        vela = Polygon(curva(np.vstack([VIDROP[0:4], [(-.735, 1.085), (-.70, .985), (-.668, .885)], VIDROP[21:]]), 5, True, (3, 6))); c.painel('plastico', LADO.desloca(.001), vela, aba=.008)
        c.painel('borracha', LADO.desloca(.004), LineString(curva([(-.67, .884), (-.961, .8985), (-1.2, .9165), (-1.336, .9265), (-1.527, .9455)], 4)).buffer(.008, cap_style='flat'), aba=.006, raio=.003)
        # friso lateral, partido na porta
        fr = Polygon(curva([(-.505, .548), (-.515, .565), (-.56, .572), (-1.3, .5775), (-1.9, .580), (-2.03, .583), (-2.062, .575), (-2.066, .558), (-2.045, .543), (-1.9, .533), (-1.3, .529), (-.56, .525), (-.515, .533)], 5, True))
        for corte in (box(-1.6235, 0, 0, 2), box(-3, 0, -1.6285, 2)): c.painel('plastico', LADO.desloca(.009), fr.intersection(corte), aba=.010, raio=.006)
        # maçaneta: cuia e puxador
        mac = Polygon(curva([(-1.393, .822), (-1.407, .842), (-1.446, .856), (-1.517, .864), (-1.552, .858), (-1.563, .838), (-1.549, .814), (-1.497, .803), (-1.428, .799), (-1.400, .806)], 6, True)); c.painel('plastico', LADO.desloca(.0035), mac.difference(mac.buffer(-.010)), aba=.01, raio=.003); c.painel('escuro', LADO.desloca(-.004), mac.buffer(-.006), aba=0)
        c.painel('plastico', LADO.desloca(.003), mac.buffer(-.011).intersection(Polygon([(-1.38, .823), (-1.58, .838), (-1.58, .88), (-1.38, .86)])), aba=.008, raio=.004)
        p, n = LADO.p([(-1.552, .762)])[0], LADO.n([(-1.552, .762)])[0]; c.gira('metal', [(0, .0125), (.003, .012), (.0045, .009), (.0045, 0)], p, n, 20, False); c.caixa('escuro', p + n * .0045, (.006, .002, .0015), .0004)
        # calha do teto
        cal = curva(CALHA, 6); N = LADO.n(cal[:, [0, 2]]) + TETO.n(cal[:, :2]); N /= np.linalg.norm(N, axis=1)[:, None]; c.tubo('borracha', cal + N * .0005, .0055, 8, chato=.6)
        # soleira preta
        sol = Polygon([(-.338, .343), (-2.036, .345), (-2.030, .285), (-2.005, .240), (-.385, .240), (-.345, .285)]); c.painel('plastico', LADO.desloca(-.004), sol, aba=.02, raio=.008)
    c.espelha(um)
    p = Polygon(curva([(-2.577, .868), (-2.56, .881), (-2.423, .885), (-2.401, .869), (-2.396, .82), (-2.404, .782), (-2.425, .768), (-2.561, .764), (-2.580, .776), (-2.583, .822)], 6, True)); d = Sup(lambda u, v: LADO.p(np.c_[u, v]) * [1, -1, 1], lambda q: np.c_[0 * q[:, 0], 0 * q[:, 0] - 1, 0 * q[:, 0]])
    c.painel('escuro', d.desloca(.0006), p.difference(p.buffer(-.0028)), aba=0); c.painel('livery', d.desloca(.0012), p.buffer(-.0028), aba=.002, raio=.001)
    # capô, com a moldura da grade
    frente = A([(.575, .577), (.597, .513), (.625, .431), (.645, .377), (.66, .345), (.692, .284), (.7075, .15), (.7155, 0)])
    meio = np.vstack([curva(CAPOT[:, :2], 5), curva(COSTURA[:, :2], 5)[::-1][1:], frente]); c.painel('livery_topo', CAPO, dos2(meio), passo=.010, folga=.0025, aba=.02, raio=.006)
    calha = Polygon(dos2(meio)).buffer(.012).intersection(box(-.24, -1, .55, 1)); c.painel('escuro', CAPO.desloca(-.026), calha, passo=.03, aba=0)      # calha por baixo da fresta do capô: fecha a vista para o chão
    g1 = Polygon(np.vstack([curva(FRENTE.uv(GRADE[4:]), 6), curva(FRENTE.uv(GRADE[:4]), 6)])).buffer(1e-4); gradeP = unary_union([g1, escala(g1, -1, 1, origin=(0, 0))]).buffer(-.004).buffer(.004)
    nar = FRENTE.uv(A([(.716, 0, .7355), (.708, .15, .7345), (.692, .284, .7185), (.657, .354, .712), (.685, .3355, .675), (.710, .318, .622), (.735, .28, .622), (.755, .15, .624), (.765, 0, .624)])); c.painel('livery', FRENTE, Polygon(dos1(nar)), aba=.03, raio=.004, furos=[gradeP])
    c.painel('grade', FRENTE.desloca(-.035), gradeP.buffer(.012), aba=0)
    for z in (.668, .684, .700, .716): u = FRENTE.uv([(.70, .268, z)])[0, 0]; c.painel('grade', FRENTE.desloca(-.016), box(-u, z - .0028, u, z + .0028).intersection(gradeP), aba=.018, raio=.002)
    p, n = FRENTE.p([(0, .689)])[0], A([.93, 0, .36]); p = p - n * .017; c.gira('cromado', [(-.02, .036), (.004, .036), (.008, .033), (.006, .030)], p, n, 40); c.gira('emblema', [(.006, .030), (.008, .015), (.0085, 0)], p, n, 40)
    for s in (1, -1): q = CAPO.p([(.004, .30 * s)])[0]; c.caixa('plastico', q + [0, 0, .006], (.028, .022, .014), .005)
    # churrasqueira e para-brisa
    k = curva(CAPOT, 6); b = reamostra(curva(BASEP[:-1], 6), n=len(k)); k = np.vstack([(k * [1, -1, 1])[::-1], k[1:]]); b = np.vstack([(b * [1, -1, 1])[::-1], b[1:]]); c.grade('plastico', [k + [.01, 0, -.012], k * .6 + b * .4 - [0, 0, .010], b * .85 + k * .15 - [0, 0, .006], b + [-.012, 0, .004]], A([-.3, 0, .5]))
    for sg in (1, -1):      # canto da churrasqueira, entre o capô, o para-lama e a coluna: fechado com a borracha de vedação e fundo escuro
        q = A([(-.298, .636, .958), (-.350, .612, .970), (-.402, .664, .978), (-.455, .681, 1.008), (-.380, .676, .972), (-.318, .655, .962)]) * [1, sg, 1]; c.poe('borracha', q, np.repeat([[.25, .1 * sg, .95]], 6, 0), [(0, 1, 2), (0, 2, 5), (2, 4, 5), (2, 3, 4)]); c.caixa('escuro', (-.36, .615 * sg, .940), (.20, .12, .010), 0)
    meioP = np.vstack([curva(BASEP[:, 1:], 5), curva(PILAR[:, 1:], 5), curva(TESTA[:, 1:], 5)[::-1][1:]]); pb = Polygon(dos1(meioP)).buffer(0)
    c.painel('borracha', PARAB, pb.difference(pb.buffer(-.016)), aba=.008, raio=.002, folga=.001); den = pb.buffer(-.014); claro = den.intersection(Polygon(dos1([(0, 1.035), (.45, 1.028), (.60, 1.032), (.625, 1.05), (.50, 1.325), (.45, 1.345), (0, 1.35)])).buffer(-.02).buffer(.02)); c.painel('borda_vidro', PARAB.desloca(-.002), den.difference(claro), aba=0); c.painel('vidro_frente', PARAB.desloca(-.002), claro, aba=0, passo=.04)
    for k, (z0, z1) in enumerate(((1.285, 1.36), (1.265, 1.285), (1.245, 1.265), (1.225, 1.245))): c.painel(f'faixa{k}', PARAB.desloca(-.004), claro.intersection(box(-1, z0, 1, z1)), aba=0, passo=.04)
    # teto e aerofólio
    cx = curva(CALHA[:, :2], 6); cost = A([(-2.345, .40), (-2.362, .2), (-2.37, 0)]); c.painel('livery_topo', TETO, dos2(np.vstack([curva(TESTA[:, :2], 5)[:-1] - [.004, 0], cx - [0, .002], cost])), folga=.0015, aba=.012)
    lip = A([(-2.357, .529), (-2.39, .472), (-2.43, .338), (-2.463, .16), (-2.47, 0)]); c.painel('livery_topo', TETO, dos2(np.vstack([cost[::-1], [(-2.334, .476)], curva(lip, 5)])), folga=.0012, aba=.022, raio=.006)
    lp = TETO.p(np.vstack([(curva(lip, 5) * [1, -1]), curva(lip, 5)[::-1][1:]])); c.grade('livery', [lp + [0, 0, -.001], lp + [.002, 0, -.014], lp + [.012, 0, -.027], lp + [.045, 0, -.030]], A([-2.1, 0, 1.3]))
    for sg in (1, -1): q = A([(-2.332, .478, 1.386), (-2.345, .505, 1.374), (-2.357, .531, 1.3605), (-2.352, .531, 1.333), (-2.334, .532, 1.35)]) * [1, sg, 1]; c.poe('livery', q, np.repeat([[-.25, .9 * sg, .35]], 5, 0), [(0, 1, 4), (1, 2, 4), (2, 3, 4)])
    c.caixa('plastico', TETO.p([(-2.405, 0)])[0] + [0, 0, .010], (.045, .030, .026), .008)
    c.caixa('plastico', TETO.p([(-.935, 0)])[0] + [0, 0, .004], (.03, .022, .012), .005)

def frente_atras(c):
    # para-choque dianteiro
    topo = A([(.765, 0, .6345), (.755, .15, .6345), (.728, .285, .6275), (.713, .320, .624), (.697, .371, .617), (.67, .46, .610), (.635, .54, .603), (.58, .62, .600), (.51, .672, .597), (.43, .719, .603), (.375, .742, .617), (.35, .748, .636), (.30, .765, .630), (.235, .785, .610), (.165, .800, .588)])
    lado = [(.17, .81, .55), (.20, .805, .48), (.235, .80, .40), (.26, .78, .30), (.262, .765, .235)]; base = [(.40, .70, .215), (.63, .53, .205), (.72, .25, .20), (.74, 0, .20)]
    pc = Polygon(dos1(PCF.uv(np.vstack([curva(topo, 4), curva(lado, 4), base])))).buffer(0); u = lambda x, y, z: PCF.uv([(x, y, z)])[0]
    pr = curva(topo, 4); pr = np.vstack([(pr * [1, -1, 1])[::-1], pr[1:]]) if pr[0, 1] == 0 else pr; pe = PCF.desloca(-.004).p(PCF.uv(pr)); c.faixa('escuro', [pe - [0, 0, .007], pr * [1, .93, 1] + [-.05, 0, .002], pr * [1, .86, 1] + [-.10, 0, .004]], [pr * 0 + [0, 0, 1.]] * 3); uf = FRENTE.uv([(.43, .719, .6)])[0, 0]; ff = box(-uf, .52, uf, .70); c.painel('escuro', FRENTE.desloca(-.080), ff, aba=0, passo=.05)     # forro escuro atrás das frestas
    boca = Polygon(dos1(A([(0, .385), (u(.77, .36, .38)[0], .380), (u(.70, .47, .38)[0], .365), (u(.70, .47, .3)[0], .300), (0, .270)]))).buffer(-.015).buffer(.015)
    c.painel('plastico', PCF, pc, aba=.03, raio=.008, furos=[boca]); c.painel('grade', PCF.desloca(-.05), boca.buffer(.02), aba=0)
    for z in (.30, .325, .35): c.painel('grade', PCF.desloca(-.022), box(-2, z - .004, 2, z + .004).intersection(boca), aba=.02, raio=.002)
    v = PCF.uv(curva([(.806, 0, .530), (.797, .204, .528), (.77, .36, .527), (.70, .53, .527), (.58, .675, .525), (.43, .757, .530), (.33, .785, .536)], 4)); v = LineString(np.vstack([(v * [-1, 1])[::-1], v[1:]])); c.painel('friso_pc', PCF.desloca(.0012), v.buffer(.0022), aba=.003, raio=.001)
    c.painel('plastico', PCF.desloca(.006), box(-.155, .405, .155, .505).buffer(-.01).buffer(.01), aba=.012, raio=.004)     # apoio da placa, vazio
    # faróis
    far = Polygon(curva(FRENTE.uv(FAROL), 5, True, (0, 13))).buffer(0)
    def um():
        c.painel('lente', FRENTE.desloca(-.001), far, folga=.002, aba=.006, raio=.003); fundo = FRENTE.desloca(-.072); c.painel('farol_fundo', fundo, far.buffer(.004), aba=0)
        an = far.exterior; q = A(an.segmentize(.01).coords)[:-1]; c.faixa('farol_fundo', [FRENTE.desloca(-.006).p(q), fundo.p(q)], [-FRENTE.n(q)] * 2, True)
        # duas parábolas fundas que se encontram numa quina; por fora da divisa, o pisca com duas conchas deitadas e a lente riscada
        ua, ub = FRENTE.uv([(.690, .395, .668)])[0, 0], FRENTE.uv([(.620, .545, .664)])[0, 0]; ud, ue = FRENTE.uv([(.505, .665, .67)])[0, 0], FRENTE.uv([(.36, .744, .68)])[0, 0]; um_ = ud * .62 + ue * .38
        def concha(sup, centros, prof, raso):   # fundo = maior das parábolas, com a quina levemente arredondada
            def f(u, z):
                p = np.c_[u, z]; h = [prof * (1 - ((u - a) / ra) ** 2 - ((z - b - k * (u - a)) / rb) ** 2) for a, b, ra, rb, k in centros] + [0 * u + raso]; t = .0035; h = t * np.log(sum(np.exp(np.clip(q, -.1, 1) / t) for q in h)); return sup.p(p) - sup.n(p) * h[:, None]
            return Sup(f, sup.fora)
        C1 = concha(FRENTE, [(ua, .668, .108, .092, 0), (ub, .664, .112, .092, 0)], .066, .010); C2 = concha(FRENTE, [(um_, .694, .070, .030, -.10), (um_, .643, .075, .034, -.10)], .040, .008)
        c.painel('refletor', C1, far.intersection(box(0, 0, ud - .003, 2)).buffer(-.004), passo=.004, aba=0); c.painel('refletor', C2, far.intersection(box(ud + .003, 0, 9, 2)).buffer(-.005), passo=.004, aba=0)
        def bulbo(m, C, u, z, sup, r, l, ponta=None): q, n = C.p([(u, z)])[0], sup.n([(u, z)])[0]; c.gira('metal', [(-.002, r * 1.5), (.004, r * 1.45), (.004, 0)], q, n, 16, False); c.gira(m, [(.002, r), (l * .7, r), (l * .92, r * .7), (l, 0)], q, n, 16); ponta and c.gira(ponta, [(l * .66, r * 1.06), (l * .94, r * .78), (l * 1.02, 0)], q, n, 16)
        for u_ in (ua, ub): bulbo('lampada', C1, u_, .667, FRENTE, .0085, .040, 'escuro')
        for z_ in (.694, .643): bulbo('lampada', C2, um_, z_, FRENTE, .0075, .022)
        c.painel('farol_fundo', FRENTE.desloca(-.008), box(ud - .003, 0, ud + .003, 2).intersection(far), aba=.03, raio=.001)
        for z_ in np.arange(.606, .75, .0078): c.painel('lente_risco', FRENTE.desloca(-.004), anda(box(ue - .052, z_, ue + .05, z_ + .0024), 0, 0).intersection(far.buffer(-.007)), aba=.003, raio=.0006)
        # lanterna
        lan = Polygon(curva(TAMPA.uv(np.vstack([LANTF, LANTI[::-1]])), 5, True, (0,))).buffer(0); amb = Polygon(curva(TAMPA.uv([(-2.772, .588, 1.018), (-2.742, .637, .992), (-2.728, .677, .962), (-2.722, .690, .935), (-2.729, .692, .916), (-2.751, .664, .904), (-2.79, .598, .903), (-2.832, .512, .913), (-2.828, .505, .94), (-2.812, .535, .99)]), 5, True)).intersection(lan)
        bra = Polygon(curva(TAMPA.uv([(-2.728, .698, .9075), (-2.740, .702, .879), (-2.754, .698, .857), (-2.768, .688, .845), (-2.804, .618, .844), (-2.84, .525, .838), (-2.836, .505, .87), (-2.830, .505, .903), (-2.79, .598, .8995), (-2.751, .666, .9005)]), 5, True)).intersection(lan).difference(amb)
        ver = lan.difference(amb.buffer(.0025)).difference(bra.buffer(.0025)); zc = bra.centroid.y; cen = lambda q: (q.centroid.x, q.centroid.y)
        # cada gomo é uma caixa: paredes, refletor fundo com lâmpada e a lente colorida por cima
        alto = ver.intersection(box(-9, .905, 9, 2)); baixo = ver.intersection(box(-9, 0, 9, .903)); ca = (TAMPA.uv([(-2.72, .70, .985)])[0, 0], .985); cb = (TAMPA.uv([(-2.80, .645, .80)])[0, 0], .803)
        for p, (a, b), ra, rb, m, mb in ((alto, ca, .10, .075, 'lanterna_fundo', 'lampada'), (baixo, cb, .115, .060, 'lanterna_fundo', 'lampada'), (amb, cen(amb), .105, .062, 'refletor', 'ambar_lamp'), (bra, cen(bra), .110, .040, 'refletor', 'lampada')):
            p = p.buffer(-.0012); C = concha(TAMPA, [(a, b, ra, rb, 0)], .046, .016); c.painel(m, C, p, passo=.0045, aba=0); bulbo(mb, C, a, b, TAMPA, .0085, .024)
            for g in getattr(p, 'geoms', [p]): q = A(g.exterior.segmentize(.008).coords)[:-1]; c.faixa(m, [TAMPA.desloca(.001).p(q), C.p(q)], [-TAMPA.n(q)] * 2, True)
        pris = lambda d, t: Sup(lambda u, v: TAMPA.p(np.c_[u, v]) + TAMPA.n(np.c_[u, v]) * (d - .0022 * (np.abs((u / t) % 1 - .5) + np.abs((v / t) % 1 - .5)))[:, None], TAMPA.fora)     # escamas por dentro da lente
        c.painel('lanterna', pris(-.001, .007), alto.buffer(-.006).intersection(box(-9, .965, 9, 2)), passo=.0035, aba=0); c.painel('lanterna', pris(-.001, .007), baixo.buffer(-.006).intersection(Polygon([(cb[0] + .01, .838), (cb[0] + .065, .838), (cb[0] + .03, .775)])), passo=.0035, aba=0); c.painel('ambar', pris(-.001, .007), amb.buffer(-.006).intersection(box(-9, .975, 9, 2)), passo=.0035, aba=0)
        for m, p, d in (('lanterna', lan.difference(amb).difference(bra), .004), ('ambar', amb, .0052), ('lente_re', bra, .0052)): c.painel(m, TAMPA.desloca(d), p, folga=.0006 if m != 'lanterna' else 0, aba=.004 if m != 'lanterna' else .010, raio=.0018)
        c.painel('escuro', TAMPA.desloca(-.064), lan, aba=0)
    c.espelha(um)
    # tampa traseira
    sob = curva([(-2.868, 0, 1.055), (-2.857, .25, 1.052), (-2.816, .46, 1.0395), (-2.780, .578, 1.0195)], 5); tp = Polygon(dos1(TAMPA.uv(np.vstack([sob, curva(LANTI[1:9], 5)[1:], [(-2.842, .606, .676)], [(-2.90, .34, .684), (-2.926, 0, .684)]])))).buffer(0); c.painel('livery', TAMPA, tp, folga=.002, aba=.02, raio=.005)
    c.painel('escuro', TAMPA.desloca(-.018), tp.buffer(.03).union(box(tp.bounds[0] + .02, .60, tp.bounds[2] - .02, .72)), aba=0, passo=.05)
    vg = Polygon(dos1(VIGIA.uv(np.vstack([curva([(-2.856, 0, 1.0605), (-2.845, .28, 1.0575), (-2.818, .444, 1.045), (-2.778, .583, 1.025)], 5), curva(COLC, 5)[::-1][:-2], curva([(-2.40, .47, 1.352), (-2.43, .338, 1.366), (-2.46, 0, 1.376)], 4)])))).buffer(0)
    des = Polygon(curva(dos1(VIGIA.uv([(-2.812, 0, 1.092), (-2.795, .25, 1.090), (-2.757, .42, 1.092), (-2.70, .505, 1.110), (-2.645, .545, 1.145), (-2.575, .548, 1.205), (-2.50, .505, 1.272), (-2.444, .455, 1.322), (-2.436, .42, 1.334), (-2.463, .33, 1.343), (-2.498, .15, 1.351), (-2.503, 0, 1.352)])), 4, True))
    c.painel('borda_vidro', VIGIA, vg.difference(des), folga=.003, aba=.006, raio=.002); c.painel('vidro_tras', VIGIA.desloca(-.002), des.buffer(.004), aba=0, passo=.04)
    c.painel('borracha', VIGIA.desloca(-.004), vg.buffer(.004).difference(vg.buffer(-.01)), aba=0)
    u = TAMPA.uv([(-2.9, .0, .8)])[0, 0]; n = TAMPA.n([(0, .755)])[0]; c.gira('plastico', [(-.004, .0215), (.005, .021), (.007, .016), (.003, .0125)], TAMPA.p([(0, .755)])[0], n, 28); c.gira('metal', [(.003, .0125), (.004, 0)], TAMPA.p([(0, .755)])[0], n, 24)
    lst = TAMPA.uv([(-2.885, .47, .925)])[0, 0]
    for k in range(4): a = lst - .030 - k * .0262; c.painel('emblema', TAMPA.desloca(.0035), Polygon([(a, .910), (a + .0245, .910), (a + .0265, .938), (a + .002, .938)]), aba=.0035, raio=.001)
    # limpador traseiro
    P = lambda y, z, h: VIGIA.p(VIGIA.uv([(-2.8, y, z)]))[0] + VIGIA.n(VIGIA.uv([(-2.8, y, z)]))[0] * h
    eixo = TAMPA.p([(0.03, 1.035)])[0]; c.tubo('plastico', [eixo - [-.01, 0, 0], eixo + [-.02, 0, .01], eixo + [-.035, 0, .018]], [.024, .023, .017], 16); br = curva([eixo + [-.034, -.005, .016], P(-.06, 1.105, .030), P(-.20, 1.125, .024), P(-.34, 1.112, .02)], 5); c.tubo('plastico', br, np.linspace(.011, .005, len(br)), 8, chato=.6)
    ba = curva([P(-.13, 1.118, .010), P(-.30, 1.108, .010), P(-.47, 1.090, .010)], 8); c.tubo('borracha', ba, .0055, 6, chato=1.3)
    # para-choque traseiro
    topo = curva([(-2.935, 0, .684), (-2.918, .30, .682), (-2.862, .572, .674), (-2.80, .69, .670), (-2.74, .752, .673), (-2.68, .78, .684), (-2.60, .79, .674), (-2.492, .80, .628)], 5); lado = curva([(-2.53, .805, .585), (-2.59, .80, .50), (-2.64, .775, .40), (-2.66, .745, .33)], 4); base = [(-2.79, .62, .315), (-2.88, .36, .335), (-2.90, 0, .34)]
    c.painel('plastico', PCT, dos1(PCT.uv(np.vstack([topo, lado, base]))), aba=.03, raio=.008); pr = np.vstack([(topo * [1, -1, 1])[::-1], topo[1:]]); pe = PCT.desloca(-.004).p(PCT.uv(pr)); c.faixa('escuro', [pe - [0, 0, .007], pr * [1, .94, 1] + [.05, 0, .002], pr * [1, .87, 1] + [.10, 0, .004]], [pr * 0 + [0, 0, 1.]] * 3); v = PCT.uv(curva([(-2.954, 0, .612), (-2.944, .354, .612), (-2.87, .645, .602), (-2.80, .727, .597), (-2.69, .792, .592)], 5)); c.painel('friso_pc', PCT.desloca(.0012), LineString(np.vstack([(v * [-1, 1])[::-1], v[1:]])).buffer(.0022), aba=.003, raio=.001)
    w = .30 / 1.0; c.painel('escuro', PCT.desloca(.001), box(-w * 1.02, .395, w * 1.02, .515).buffer(-.02).buffer(.02), aba=.004); c.painel('plastico', PCT.desloca(.006), box(-.20, .405, .20, .500).buffer(-.01).buffer(.01), aba=.006, raio=.003)

def miudos(c):
    # retrovisores pretos, sem pintura
    def um():
        a = curva([(-.60, .742, .915), (-.645, .800, .925), (-.67, .825, .935)], 4); c.tubo('plastico', a, np.linspace(.035, .028, len(a)), 14)
        # corpo: seções do lado de dentro para fora, vistas de cima viradas um pouco para a frente
        S = [(.775, .955, .022, .018, -.668), (.79, .958, .052, .045, -.672), (.825, .963, .062, .060, -.680), (.87, .966, .066, .064, -.692), (.915, .966, .063, .060, -.704), (.94, .964, .050, .045, -.711), (.9475, .963, .025, .022, -.714)]
        w = np.linspace(0, 2 * np.pi, 28, endpoint=False); sup = lambda t, n: np.sign(t) * np.abs(t) ** n; L = []
        for y, z, hz, hx, x in S: L.append(np.stack([x + hx * np.where(np.cos(w) > 0, .95 * sup(np.cos(w), .75), .28 * sup(np.cos(w), .6)), 0 * w + y, z + hz * sup(np.sin(w), .62)], 1))
        c.grade('plastico', L, A([-.69, .86, .962]), False, True)
    c.espelha(um)
    for s, lado in ((1, 'L'), (-1, 'R')):
        c.no = 'mirror_glass_' + lado; w = np.linspace(0, 2 * np.pi, 36, endpoint=False); q = lambda t, n: np.sign(t) * np.abs(t) ** n; P = np.stack([-.7145 - .26 * (.865 + .066 * q(np.cos(w), .6) - .865) * 1. , s * (.865 + .066 * q(np.cos(w), .6)), .9645 + .049 * q(np.sin(w), .6)], 1); m = P.mean(0); c.poe('metal', np.vstack([P, m]), np.repeat([[-.97, -.1 * s, 0]], 37, 0), [(i, (i + 1) % 36, 36) for i in range(36)]); c.no = 'carroceria'
    # limpadores dianteiros
    for y0, y1, y2 in ((.50, .18, .62), (-.05, -.38, .10)):
        N = lambda y, z, h: PARAB.p([(y, z)])[0] + PARAB.n([(y, z)])[0] * h; b = curva([N(y0, 1.0, .018), N(y0 - .06, 1.022, .024), N((y0 * .35 + (y1 + .08) * .65), 1.036, .020)], 5); c.tubo('plastico', b, np.linspace(.009, .005, len(b)), 8, chato=.6); c.gira('plastico', [(-.02, .014), (.02, .013), (.024, 0)], N(y0, .998, .0), PARAB.n([(y0, 1.0)])[0], 14); c.tubo('borracha', curva([N(y1 - .02, 1.040, .008), N((y1 + y2) / 2 - .05, 1.038, .008), N(y2 - .09, 1.030, .008)], 6), .005, 6, chato=1.3)
    # fundo, caixas de roda e escapamento
    f = A([(.50, .0), (.48, .40), (.32, .46), (-.36, .46), (-.38, .735), (-2.00, .735), (-2.02, .46), (-2.66, .46), (-2.70, 0)]); c.painel('escuro', Sup(lambda x, y: np.stack([x, y, 0 * x + .235], -1), lambda p: -CIMA(p)), Polygon(dos2(f)), passo=.2, aba=0)
    def caixas():
        for x0, r in ((0, .366), (-2.345, .374)):
            w = np.linspace(.45 if x0 == 0 else .03, np.pi - (.03 if x0 == 0 else .45), 30); arc = np.stack([x0 + r * np.cos(w), 0 * w, .283 + r * np.sin(w)], 1); arc[:, 2] = np.maximum(arc[:, 2], .335); fora = .778 - .06 * np.clip((.55 - arc[:, 2]) / .2, 0, 1)
            arc = np.vstack([[arc[0, 0], 0, .232], arc, [arc[-1, 0], 0, .232 if x0 == 0 else .36]]); fora = np.r_[.66, fora, .66 if x0 == 0 else .62]; m = len(arc); nn = arc - [x0, 0, .283]; nn /= -np.linalg.norm(nn, axis=1)[:, None]; yi = .46 if x0 == 0 else .478      # atrás, por fora da caixa de chapa da cabine; as pontas descem até o assoalho: sem isso o chão claro aparecia por trás do pneu
            c.faixa('escuro', [arc + np.c_[0 * fora, fora, 0 * fora], arc + [0, yi, 0]], [nn] * 2); c.poe('escuro', np.vstack([arc + [0, yi, 0], [[x0, yi, .30]]]), np.repeat([[0, 1, 0]], m + 1, 0), [(i, (i + 1) % m, m) for i in range(m)])
    c.espelha(caixas); c.tubo('metal', curva([(-2.35, -.38, .24), (-2.62, -.38, .245), (-2.74, -.40, .235)], 5), .019, 14)

PONTEIROS, EIXOS = (('ponteiro_comb', .465, .834, .024), ('ponteiro_vel', .352, .843, .034)), {}
def cabine(c):
    """Interior pelas 13 fotos do dono, sem o banco de trás e com gaiola. Tudo no nó `cabine`. Estimado: gaiola e fundo do porta-malas."""
    c.no = 'cabine'; rot = lambda a: A([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]]); xz = lambda P: A(P)[:, [0, 2]]
    plano = lambda f, fora=(-1, 0, .3): Sup(lambda y, z: np.stack([f(y, z), y, z], -1), lambda p: np.tile(A(fora, float), (len(p), 1)))
    suave = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
    # painel de cima: do para-brisa até a aba; a aba faz o arco por cima dos instrumentos e desce até o rádio
    ARCO = curva([(.662, .815), (.645, .842), (.60, .868), (.52, .902), (.43, .926), (.34, .935), (.24, .928), (.12, .914), (0, .899), (-.10, .884), (-.150, .872), (-.168, .845), (-.172, .80)], 8)
    yb = np.r_[np.linspace(.662, -.150, 90), np.linspace(-.158, -.662, 56)]; zb = np.where(yb > -.155, np.interp(-yb, -ARCO[:, 0], ARCO[:, 1]), .838 - .012 * suave((-yb - .155) / .3)); zb[yb <= -.155] = (.872 + (zb[yb <= -.155] - .872) * suave((-yb[yb <= -.155] - .15) / .05)); xb = np.where(yb > -.155, -.700 + .05 * (np.abs(yb) / .66) ** 4, -.700 + .04 * (np.abs(yb) / .66) ** 4)
    x0 = -(.262 + .165 * (np.abs(yb) / .67) ** 2.2); z0 = .962 - .006 * (yb / .66) ** 2; L = []; con = suave((-yb - .15) / .06) * suave((yb + .70) / .05)     # con = 1 na concha rasa do passageiro
    for t in np.linspace(0, 1, 22): x = x0 + (xb + .012 - x0) * t; arq = np.sin(np.pi * t) * .018; pv = suave((t - .30) / .34); L.append(np.stack([x, yb, (z0 + (zb - z0) * t ** 1.7 + arq) * (1 - con) + con * (z0 + .010 * np.sin(np.pi * t) - (z0 - zb - .004) * pv)], 1))
    for a in np.linspace(0, np.pi * .55, 6): L.append(np.stack([xb + .012 - .014 * np.sin(a), yb, zb - .014 * (1 - np.cos(a))], 1))
    mot = yb > -.155; E = L[-1]; c.grade('painel', L, A([-.45, 0, .7]))
    m = [e[mot] for e in (E, E + [.10, 0, -.003])]; c.faixa('painel_esc', m, [np.tile([0, 0, -1.], (mot.sum(), 1))] * 2)
    # fundo escuro dos instrumentos e do rádio
    FUN = plano(lambda y, z: -.632 + .22 * (z - .79)); bz = Polygon(np.vstack([E[mot][:, 1:] + [0, .004], [(-.175, .775), (.655, .775)]])).buffer(0); c.painel('painel_esc', FUN, bz, passo=.03, aba=0)
    pl = Polygon(curva([(.545, .792), (.540, .835), (.50, .868), (.42, .893), (.33, .900), (.24, .893), (.185, .872), (.172, .84), (.172, .792)], 6, True, (0, 8))); c.painel('instrumentos', FUN.desloca(.006), pl, passo=.03, aba=.006, raio=.003)
    for y_, z_, r_ in ((.465, .834, .037), (.352, .843, .046), (.240, .834, .037)): q = FUN.desloca(.006).p([(y_, z_)])[0]; n = FUN.n([(y_, z_)])[0]; c.gira('aro', [(0, r_ + .0025), (.003, r_ + .002), (.003, r_ + .0005), (.0006, r_)], q, n, 40)
    for nome, y_, z_, r_ in PONTEIROS:      # cada ponteiro é um nó com o eixo no centro do mostrador: o jogo gira (ver Jogo::poe_carro)
        q, n = FUN.desloca(.0085).p([(y_, z_)])[0], FUN.n([(y_, z_)])[0]; EIXOS[nome] = (q, n); c.no = nome; c.tubo('ponteiro', A([(0, -.006, 0), (0, r_, 0)]), [.0016, .0007], 6, chato=.5); c.no = 'cabine'; c.gira('painel_esc', [(0, .006), (.004, .005), (.005, 0)], q - n * .001, n, 16)
    # rádio
    q = FUN.p([(-.055, .822)])[0]; n = FUN.n([(-.055, .822)])[0]; R = rot(.215); q = q + n * .030; c.caixa('painel_esc', q - n * .012, (.045, .205, .068), .008, R); c.caixa('mostrador', q + n * .006, (.016, .180, .052), .004, R); c.caixa('tela', q + n * .0125 + [0, -.018, 0], (.002, .085, .034), .0008, R); c.gira('aro', [(0, .0165), (.008, .0155), (.009, .012), (.008, .011)], q + n * .012 + [0, .046, 0], n, 28); c.gira('painel_esc', [(.008, .011), (.009, 0)], q + n * .012 + [0, .046, 0], n, 24)
    # parte de baixo: motorista e passageiro
    yc = np.linspace(.662, -.662, 130); pas = suave((-yc - .15) / .06); bo = .03 * (np.abs(yc) / .66) ** 6; F = []
    PM = [(-.632, .781), (-.690, .783), (-.702, .776), (-.706, .74), (-.703, .69), (-.690, .648), (-.655, .610), (-.59, .585), (-.48, .575)]; PP = [(-.680, .832), (-.700, .826), (-.712, .806), (-.716, .765), (-.708, .715), (-.690, .668), (-.655, .625), (-.59, .595), (-.48, .575)]
    for (xa, za), (xp, zp) in zip(PM, PP): F.append(np.stack([xa + (xp - xa) * pas + bo, yc, za + (zp - za) * pas], 1))
    c.grade('painel_b', np.stack([curva(np.stack(F)[:, k], 5) for k in range(len(yc))], 1), A([-.5, 0, .68]))
    frente = plano(lambda y, z: -.707 + .03 * (np.abs(y) / .66) ** 6 + 1.7 * np.clip(.70 - z, 0, 1) ** 2)
    def saida_ar(y0, z0_, w, h, n_=7, sup=frente, disco=True):
        p = box(y0 - w / 2, z0_ - h / 2, y0 + w / 2, z0_ + h / 2).buffer(-.008).buffer(.008); g = box(y0 - w / 2 + .010, z0_ - h / 2 + .008, y0 + w / 2 - (.028 if disco else .010), z0_ + h / 2 - .008); c.painel('painel_esc', sup.desloca(.006), p.difference(g), aba=.010, raio=.003); c.painel('escuro', sup.desloca(-.012), g.buffer(.004), aba=0)
        for z in np.linspace(z0_ - h / 2 + .013, z0_ + h / 2 - .013, n_): q = sup.p([(y0 - w / 2 + .010, z), (y0 + w / 2 - (.028 if disco else .010), z)]); c.tubo('painel_esc', q + [-.002, 0, 0], .0030, 6, chato=.45)
        if disco: q = sup.p([(y0 + w / 2 - .016, z0_)])[0]; c.caixa('borracha', q + [-.007, 0, 0], (.008, .006, .030), .0025)
    saida_ar(.560, .722, .135, .062); saida_ar(-.600, .775, .100, .060, 6, plano(lambda y, z: -.712 + .03 * (np.abs(y) / .66) ** 6 + 1.0 * np.clip(.775 - z, 0, 1) ** 2), False)
    # console do meio: botões, duas saídas de ar e comandos do ar
    con_ = Polygon(curva([(.098, .776), (-.150, .776), (-.158, .74), (-.158, .66), (-.150, .600), (-.120, .575), (.060, .575), (.088, .600), (.100, .66), (.102, .74)], 5, True, (0, 1))); c.painel('painel_esc', frente.desloca(.010), con_, passo=.03, aba=.020, raio=.005); alto = frente.desloca(.012)
    for y0 in (.033, -.090): saida_ar(y0, .697, .105, .066, 6, frente.desloca(.007), False)
    for y0, m_, w in ((.075, 'painel_esc', .022), (.042, 'painel_esc', .022), (-.022, 'vermelho', .044), (-.082, 'painel_esc', .022), (-.114, 'painel_esc', .022)): c.caixa(m_, alto.p([(y0, .754)])[0] + [-.002, 0, 0], (.010, w, .016), .0045)
    for y0 in (.050, -.108): q, n = alto.p([(y0, .622)])[0], alto.n([(y0, .622)])[0]; c.gira('aro', [(0, .0265), (.0015, .026), (.0015, .024)], q, n, 32); c.gira('painel_esc', [(0, .022), (.008, .021), (.010, .018), (.010, 0)], q, n, 28); c.caixa('plastico', q + n * .013, (.010, .010, .036), .003, rot(.1))
    for z_ in (.636,): c.caixa('escuro', alto.p([(-.028, z_)])[0], (.006, .075, .007), .002); c.caixa('plastico', alto.p([(-.022, z_)])[0] + [-.004, 0, 0], (.012, .010, .016), .003)
    for y0 in (-.010, -.046): c.gira('plastico', [(0, .0085), (.010, .008), (.012, 0)], alto.p([(y0, .606)])[0], alto.n([(y0, .606)])[0], 18)
    c.caixa('escuro', (-.712, -.40, .700), (.012, .075, .024), .005)      # puxador do porta-luvas
    # saídas do para-brisa em cima: duas ovais nas pontas, uma no meio e as frestas compridas
    G = np.stack(L[:22]); cima = lambda y, t: A([np.interp(-y, -yb, np.array([np.interp(t, np.linspace(0, 1, 22), G[:, k, q]) for k in range(len(yb))])) for q in (0, 1, 2)])
    for y0, t, a, b_ in ((.585, .50, .050, .030), (-.585, .25, .050, .030), (-.005, .30, .036, .014)):
        q = cima(y0, t); e1 = cima(y0 - .02, t) - cima(y0 + .02, t); e1 /= np.linalg.norm(e1); e2 = cima(y0, t + .04) - cima(y0, t - .04); e2 /= np.linalg.norm(e2); n = np.cross(e1, e2); n *= np.sign(n[2]); w = np.linspace(0, 2 * np.pi, 33)[:-1]; el = lambda k, h: q + np.cos(w)[:, None] * e1 * a * k + np.sin(w)[:, None] * e2 * b_ * k + n * h; c.faixa('painel_b', [el(1, 0), el(1, .003), el(.93, .0045), el(.02, .0045)], [np.tile(n, (32, 1))] * 4, True)
        for k in np.linspace(-.62, .62, 4 if b_ > .02 else 2): p = q + e1 * a * k + n * .0045; h = b_ * np.sqrt(1 - k * k) * .72; c.tubo('escuro', [p - e2 * h, p + e2 * h], a * (.10 if b_ > .02 else .22), 8, chato=.12)
    for ya, yf in ((.48, .07), (-.07, -.46)): c.tubo('escuro', [cima(y, .10) + [0, 0, .001] for y in np.linspace(ya, yf, 12)], .0055, 8, chato=.35)
    # coluna de direção e alavancas
    e = A([np.cos(INCL), 0, -np.sin(INCL)]); v = A([-.82, .36, .800]); Rv = rot(INCL); c.caixa('painel_b', v + e * .135, (.13, .105, .090), .028, Rv)
    for s_ in (1, -1): p = v + e * .085 + [0, .045 * s_, .012]; c.tubo('plastico', [p, p + [-.008, .07 * s_, .010], p + [-.014, .125 * s_, .016]], [.0075, .009, .0115], 12, chato=.75)
    c.tubo('escuro', [v + e * .02, v + e * .30], .020, 12)
    # bancos da frente: capa escura com o miolo estampado
    def almofada(no_, x, y, z, comp, larg, alt, a, mat, aba_):
        u = np.linspace(-1, 1, 25); U, V = np.meshgrid(u, u, indexing='ij'); sq = lambda q: np.sign(q) * np.abs(q) ** .55; r = np.maximum(np.abs(U), np.abs(V)); X = U * np.sqrt(1 - .36 * V * V) / .9; Y = V * np.sqrt(1 - .36 * U * U) / .9; h = (1 - np.clip(r, 0, 1) ** 5) * .5 + .10 * aba_ * np.exp(-((np.abs(V) - .74) / .16) ** 2) * (1 - r ** 8); Ro = rot(a)
        for s_ in (1, -1): P = np.stack([X * comp / 2, Y * larg / 2, s_ * np.where(s_ > 0, h, .42 * (1 - r ** 6)) * alt], -1) @ Ro.T + [x, y, z]; c.grade(mat, P, A([x, y, z]))
        if aba_: k = slice(5, 20); P = np.stack([X * comp / 2, Y * larg / 2, h * alt + .0025], -1) @ Ro.T + [x, y, z]; c.grade('capa', P[3:22, 7:18], A([x, y, z]))
    for y0 in (.36, -.36):
        almofada('', -1.13, y0, .475, .54, .50, .17, .14, 'tecido', 1.); almofada('', -1.465, y0, .80, .66, .48, .15, 1.34, 'tecido', 1.); almofada('', -1.590, y0, 1.150, .17, .27, .10, 1.42, 'painel_b', 0); [c.tubo('metal', [(-1.560, y0 + d, 1.04), (-1.585, y0 + d, 1.11)], .006, 8) for d in (-.055, .055)]
        for d in (-.19, .19): c.tubo('metal', [(-.90, y0 + d, .315), (-1.42, y0 + d, .315)], .012, 8, chato=.6)
        c.caixa('escuro', (-1.15, y0, .37), (.40, .36, .09), .01); c.caixa('vermelho', (-1.40, y0 - np.sign(y0) * .275, .50), (.030, .022, .045), .005)
    # extintor embaixo da ponta do banco do motorista
    c.tubo('extintor', [(-.845, .47, .335), (-.845, .445, .335), (-.845, .24, .335), (-.845, .225, .335)], [.018, .036, .036, .020], 20); c.tubo('metal', [(-.845, .225, .335), (-.845, .19, .345)], .010, 10); c.tubo('borracha', [(-.845, .40, .335), (-.845, .385, .335)], .038, 20)
    # assoalho, tapetes, túnel, câmbio e freio de mão
    c.painel('carpete', Sup(lambda x, y: np.stack([x, y, 0 * x + .275], -1), CIMA), box(-1.70, -.70, -.35, .70), passo=.2, aba=0); c.caixa('carpete', (-.37, 0, .55), (.02, 1.40, .62), .005)
    for y0 in (.37, -.37):
        c.painel('borracha', Sup(lambda x, y: np.stack([x, y, .2835 + .004 * (np.abs((x / .016) % 1 - .5) > .25)], -1), CIMA), box(-.86, y0 - .21, -.44, y0 + .21).buffer(-.05).buffer(.05), passo=.008, aba=.004, raio=.002)
    w = np.linspace(0, np.pi, 13); tun = lambda x, l, h: np.stack([0 * w + x, l * np.sign(np.cos(w)) * np.abs(np.cos(w)) ** .5, .275 + h * np.sin(w) ** .5], 1); c.grade('carpete', [tun(x, .115, .10) for x in (-.38, -1.0, -1.70)], A([-1, 0, .28]), False, False)
    c.grade('painel_b', [tun(x, l, h) for x, l, h in ((-.62, .080, .19), (-.70, .082, .175), (-.80, .085, .155), (-.92, .086, .145), (-1.06, .084, .140), (-1.16, .078, .135), (-1.175, .070, .10))], A([-.9, 0, .30]), False, False)
    c.gira('borracha', [(0, .052), (.012, .046), (.03, .030), (.055, .020), (.075, .014)], (-.925, 0, .415), (-.10, 0, 1), 24); c.tubo('plastico', [(-.932, 0, .48), (-.945, 0, .60)], .0095, 12); [c.gira('cromado', [(-.004, .010), (-.003, .0135), (.003, .0135), (.004, .010)], (-.935 - .012 * (z - .50) / .10, 0, z), (-.10, 0, 1), 18) for z in (.515, .545)]
    c.gira('mostrador', [(0, .010), (.006, .019), (.022, .0265), (.042, .0255), (.056, .016), (.059, 0)], (-.944, 0, .590), (-.10, 0, 1), 24); c.gira('aro', [(.0585, .012), (.0595, .0115), (.0595, .010)], (-.944, 0, .590), (-.10, 0, 1), 24)
    c.tubo('painel_esc', [(-1.50, -.005, .375), (-1.40, -.005, .400), (-1.22, -.005, .455)], [.014, .017, .017], 12); c.gira('painel_esc', [(0, .017), (.010, .012), (.014, 0)], (-1.22, -.005, .455), (.95, 0, .28), 12)
    for y0 in (.455, .375, .275): c.caixa('borracha', (-.475, y0, .40), (.014, .050, .062), .006, rot(.5)); c.tubo('metal', [(-.455, y0, .43), (-.40, y0, .62)], .007, 8)
    # traseira sem banco: assoalho de chapa pintada até a tampa, com nervuras, e caixas de roda
    AS = Sup(lambda x, y: np.stack([x, y, .355 + .125 * suave((-x - 1.72) / .16) + .006 * (np.abs((y / .115) % 1 - .5) < .22) * (np.abs(y) < .46)], -1), CIMA); c.painel('chapa', AS, box(-2.62, -.66, -1.68, .66).difference(box(-2.75, .458, -1.965, .7)).difference(box(-2.75, -.7, -1.965, -.458)), passo=.02, aba=0); c.painel('chapa', plano(lambda y, z: 0 * y - 1.69, (1, 0, 0)), box(-.68, .27, .68, .36), aba=0, passo=.1); c.painel('chapa', plano(lambda y, z: 0 * y - 2.63, (1, 0, 0)), box(-.60, .46, .60, .75).difference(unary_union([box(-.7, .4, -.452, .66), box(.452, .4, .7, .66)])), aba=0, passo=.1)
    def um():     # portas por dentro: chapa pintada em cima, tecido azul em gomos, bolsa com alto-falante e puxador
        janP, janT = Polygon(curva(VIDROP, 5, True, (10, 15))), Polygon(curva(JANELAT, 4, True)); DEN = LADO.desloca(-.050); dy = lambda x, z, h=0.: LADO.desloca(-.050 - h).p([(x, z)])[0]
        lat = Polygon([(-.47, .255), (-2.06, .255), (-2.10, .64), (-2.45, .68), (-2.60, .80), (-2.62, .98), (-2.38, .99), (-1.65, .925), (-.55, .865), (-.47, .87)]); c.painel('livery', DEN, lat, passo=.05, aba=0)
        por = Polygon(curva([(-.56, .800), (-.66, .822), (-.85, .828), (-1.20, .836), (-1.575, .850), (-1.585, .60), (-1.575, .505), (-1.20, .490), (-.85, .480), (-.56, .480)], 6, True, (4, 5, 6))); gom = Sup(lambda x, z: DEN.p(np.c_[x, z]) - DEN.n(np.c_[x, z]) * (.013 - .0045 * np.exp(-((((x * .80 + z * .60) / .100) % 1 - .5) / .055) ** 2))[:, None], LADO.fora); c.painel('porta_azul', gom, por, passo=.0065, aba=0); c.caixa('painel_b', (-.425, .688, .48), (.14, .016, .50), .004)
        bol = Polygon(curva([(-.545, .640), (-.62, .672), (-.72, .668), (-.80, .600), (-.90, .535), (-1.20, .500), (-1.575, .492), (-1.580, .36), (-.55, .345)], 6, True, (6, 7, 8))); BOL = LADO.desloca(-.082); c.painel('painel_b', BOL, bol, passo=.04, aba=0); an = A(bol.exterior.segmentize(.02).coords)[:-1]; c.faixa('painel_b', [BOL.p(an), DEN.p(an)], [A([[0, 0, 1.]] * len(an))] * 2, True)
        for z in np.arange(.50, .645, .0095): x1 = .088 * np.sqrt(max(0, 1 - ((z - .572) / .078) ** 2)); x1 > .01 and c.tubo('painel_esc', LADO.desloca(-.0835).p([(-.655 - x1, z), (-.655, z), (-.655 + x1, z)]), .0026, 6, chato=.6)
        b = [dy(-.80, .735, .040), dy(-.90, .715, .062), dy(-1.02, .690, .066), dy(-1.16, .672, .064), dy(-1.30, .672, .060), dy(-1.385, .684, .030)]; b = curva(b, 5); c.tubo('painel_esc', b, np.interp(np.linspace(0, 1, len(b)), [0, .2, .45, .8, 1], [.014, .032, .024, .022, .012]), 14, chato=.75); [c.caixa('plastico', dy(x, .742 + (-.86 - x) * .1, .078), (.020, .010, .014), .003) for x in (-.865, -.90)]
        q = dy(-.86, .785, .012); n = -DEN.n([(-.86, .785)])[0]; c.gira('mostrador', [(0, .030), (.006, .028), (.003, .022), (-.004, 0)], q, n, 28); c.caixa('plastico', q + n * .006, (.040, .010, .014), .004); c.caixa('painel_esc', dy(-.60, .905, .004), (.085, .022, .075), .010); c.gira('borracha', [(0, .014), (.012, .010), (.020, .006), (.034, .005), (.036, 0)], dy(-.605, .915, .014), -DEN.n([(-.60, .90)])[0], 16)
        alto_ = Polygon(np.vstack([xz(COSTURA[-1:]), xz(PILAR), xz(CALHA), xz(COLC), [(-2.66, .96), (-1.65, .90), (-.50, .84)]])).buffer(-.008).difference(janP.buffer(-.006)).difference(janT.buffer(-.006)); c.painel('forro', LADO.desloca(-.030), alto_.intersection(box(-3, 0, -1.60, 2)), passo=.05, aba=0); c.painel('livery', LADO.desloca(-.030), alto_.intersection(box(-1.60, 0, 0, 2)).intersection(janP.buffer(.05)), passo=.05, aba=0); c.painel('painel_b', LADO.desloca(-.032), alto_.intersection(box(-1.60, 0, 0, 2)).difference(janP.buffer(.045)), passo=.05, aba=0)
        w = np.linspace(.05, np.pi - .55, 24); arc = np.stack([-2.345 + .404 * np.cos(w), 0 * w, .283 + .404 * np.sin(w)], 1); c.faixa('chapa', [arc + [0, y, 0] for y in (.735, .455)], [(arc - [-2.345, 0, .283]) / .404] * 2); c.poe('chapa', np.vstack([arc + [0, .455, 0], [[-2.345, .455, .30]]]), np.repeat([[0, -1, 0]], 25, 0), [(i, i + 1, 24) for i in range(23)])
        c.caixa('escuro', (-1.86, .655, .375), (.34, .012, .29), .004)      # parede entre a soleira e a caixa de roda
        c.caixa('forro', (-1.045, .33, 1.338), (.17, .46, .014), .006, rot(.26))       # para-sol
        # cinto
        c.tubo('borracha', [LADO.desloca(-.045).p([(-1.63, 1.12)])[0], LADO.desloca(-.050).p([(-1.63, .60)])[0], LADO.desloca(-.060).p([(-1.62, .36)])[0]], .022, 6, chato=.10, cima=(0, 1, 0))
        # gaiola, metade: coluna do para-brisa, longarina do teto, laterais em X e escora de trás
        g = lambda P, r=.019, n_=6: c.tubo('gaiola', curva(P, n_), r, 14); d = lambda x, z, k: LADO.desloca(-k).p([(x, z)])[0]
        g([(-.50, .625, .29), (-.52, .636, .60), (-.56, .630, .92), (-.66, .592, 1.085), (-.80, .542, 1.190), (-.95, .500, 1.288), (-1.04, .480, 1.330), (-1.16, .468, 1.350), (-1.40, .462, 1.358), (-1.635, .462, 1.360)]); g([(-1.64, .600, .29), (-1.64, .605, .60), (-1.64, .600, .90), (-1.64, .545, 1.18), (-1.64, .500, 1.300), (-1.64, .440, 1.358), (-1.64, .30, 1.375), (-1.64, 0, 1.380)])
        g([(-1.66, .492, 1.305), (-2.18, .470, .80)], .019, 2); g([(-.53, .640, .37), (-1.62, .612, .66)], .017, 2); g([(-.53, .640, .58), (-1.62, .612, .40)], .017, 2)
        for p in ((-.50, .625, .287), (-1.64, .600, .287), (-2.185, .468, .675)): c.caixa('gaiola', p, (.10, .10, .006), .002)
    c.espelha(um); tb = lambda P, r=.019: c.tubo('gaiola', P, r, 14)
    tb(curva([(-.965, -.492, 1.296), (-.935, -.40, 1.326), (-.915, -.20, 1.340), (-.910, 0, 1.344), (-.915, .20, 1.340), (-.935, .40, 1.326), (-.965, .492, 1.296)], 5), .014); tb([(-1.64, -.602, .62), (-1.64, .602, .62)], .017); tb([(-1.64, .585, .98), (-1.64, -.585, .98)], .017); tb([(-1.642, .490, 1.315), (-1.642, -.600, .33)], .017); tb([(-1.05, .455, 1.328), (-1.62, -.455, 1.362)], .016); tb([(-1.70, .488, 1.27), (-2.16, -.468, .82)], .016)
    c.painel('forro', TETO.desloca(-.022), Polygon(dos2(np.vstack([curva(TESTA[:, :2], 4)[:-1] - [.03, 0], CALHA[:, :2] - [0, .010], [(-2.40, 0)]]))), passo=.08, aba=0)
    c.tubo('painel_esc', [(-.935, 0, 1.345), (-.945, 0, 1.312)], .009, 8); c.caixa('painel_esc', (-.955, 0, 1.290), (.026, .215, .054), .012, rot(.15)); c.caixa('painel_esc', (-1.02, 0, 1.352), (.11, .16, .018), .008, rot(.2)); c.no = 'carroceria'
INCL = .36
def volante(c):
    """Volante de série, três raios e miolo em gota, com a capa de couro costurada; centro na origem, plano xy do jogo, de frente para o motorista (+z do jogo)."""
    c.no = 'steering_rim'; w = np.linspace(0, 2 * np.pi, 73)[:-1]; R, r = .183, .0165; u = np.linspace(0, 2 * np.pi, 17)[:-1]; P = np.stack([np.stack([(R + r * np.cos(u)) * np.cos(a), (R + r * np.cos(u)) * np.sin(a), r * np.sin(u)], 1) for a in w]); N = np.stack([np.stack([np.cos(u) * np.cos(a), np.cos(u) * np.sin(a), np.sin(u)], 1) for a in w]); c.faixa('volante', np.concatenate([P, P[:1]]), np.concatenate([N, N[:1]]), True)
    for k in np.linspace(0, 2 * np.pi, 110, endpoint=False):
        for dv in (.55,): q = lambda a, v: A([(R - r * 1.0 * np.cos(v)) * np.cos(a), (R - r * np.cos(v)) * np.sin(a), r * 1.03 * np.sin(v)]); c.tubo('linha', [q(k, dv), q(k + .030, dv + .10)], .0008, 4, False)
    Z = Sup(lambda x, y: np.stack([x, y, .012 + 0 * x - 3.2 * (x * x + (y + .005) ** 2)], -1), CIMA); gota = Polygon(curva([(0, .062), (.045, .058), (.066, .035), (.064, .002), (.045, -.040), (.018, -.070), (0, -.076), (-.018, -.070), (-.045, -.040), (-.064, .002), (-.066, .035), (-.045, .058)], 6, True)); base = gota.buffer(.013)
    BR = Sup(lambda x, y: np.stack([x, y, -.006 - .25 * np.hypot(x, y) * (np.hypot(x, y) < .11) * 0 + .004 - 2.0 * np.minimum(x * x + y * y, .012)], -1), CIMA)
    raios = [Polygon([(.03, .052), (.10, .040), (.185, .050), (.185, -.006), (.11, .000), (.05, -.045)])]; raios += [escala(raios[0], -1, 1, origin=(0, 0)), Polygon([(-.040, -.04), (.040, -.04), (.026, -.12), (.034, -.185), (-.034, -.185), (-.026, -.12)])]; cru = unary_union([base, *raios]).buffer(.008).buffer(-.016).buffer(.008).intersection(polar((0, 0), .178, 72)); c.painel('volante', BR, cru, passo=.012, aba=.020, raio=.006); c.painel('painel_esc', Z, gota, passo=.012, aba=.012, raio=.005)
    c.gira('cromado', [(.010, .0165), (.0145, .016), (.0145, .0135), (.0135, .013)], (0, .004, 0), (0, 0, 1), 32); c.gira('emblema', [(.0135, .013), (.0145, 0)], (0, .004, 0), (0, 0, 1), 32); c.no = 'carroceria'

def roda(c, no, s=1):
    """Roda de aço preta 5 x 13 sem calota, pneu 165/70 R13; centro na origem, +y para fora."""
    c.no = no; R, L, ra = .2806, .0825, .1651; e = (0, 1, 0)
    c.gira('rubber', [(-.062, ra + .006), (-.075, ra + .022), (-L, ra + .060), (-.079, R - .022), (-.068, R - .006), (-.058, R - .0015), (0, R), (.058, R - .0015), (.068, R - .006), (.079, R - .022), (L, ra + .060), (.075, ra + .022), (.062, ra + .006)], (0, 0, 0), e, 72)
    for y in (-.040, -.0135, .0135, .040): c.gira('escuro', [(y - .0028, R - .0005), (y, R + .0003), (y + .0028, R - .0005)], (0, 0, 0), e, 72)
    c.gira('rim', [(.060, ra + .016), (.066, ra + .014), (.067, ra + .004), (.060, ra - .003), (.050, ra - .006), (.040, ra - .012), (.018, ra - .026), (-.03, ra - .024), (-.062, ra - .002), (-.066, ra + .014)][::-1], (0, 0, 0), e, 64)
    perf = curva([(0, .030), (.045, .034), (.062, .036), (.080, .030), (.098, .027), (.118, .024), (.134, .016), (.146, .004)], 10); h = lambda r: np.interp(r, perf[:, 0], perf[:, 1])
    disco = Sup(lambda u, v: np.stack([u, h(np.hypot(u, v)), v], -1), lambda p: np.c_[0 * p[:, 0], 0 * p[:, 0] + 1, 0 * p[:, 0]]); furos = [polar((0, 0), .027)]
    for k in range(12): a = k * np.pi / 6; q = escala(polar((.114, 0), .0115, 20), 1.15, .95); ca, sa = np.cos(a), np.sin(a); furos.append(Polygon([(x * ca - y * sa, x * sa + y * ca) for x, y in q.exterior.coords]))
    c.painel('rim', disco, polar((0, 0), .1445, 72), passo=.012, aba=.004, raio=.0015, furos=furos); c.gira('metal_gasto', [(.0, .027), (.040, .0265), (.047, .022), (.050, .012), (.050, 0)], (0, 0, 0), e, 28, False)
    for k in range(4): a = np.pi / 4 + k * np.pi / 2; p = (.049 * np.cos(a), .033, .049 * np.sin(a)); c.gira('ferrugem', [(0, .0125), (.004, .012), (.005, .0095), (.016, .0092), (.0185, .006), (.0185, 0)], p, e, 6, False)
    c.gira('escuro', [(-.030, .158), (-.030, 0)], (0, 0, 0), e, 40, False); c.gira('disc', [(-.012, .0), (-.012, .118), (-.024, .118), (-.024, 0)], (0, 0, 0), e, 48, False); c.no = 'carroceria'

MAT = {  # cor linear, metal, aspereza, alfa, verniz
    'faixa0': ((.01, .30, .38), 0, .05, .38, 0), 'faixa1': ((.01, .30, .38), 0, .05, .28, 0), 'faixa2': ((.01, .30, .38), 0, .05, .18, 0), 'faixa3': ((.01, .30, .38), 0, .05, .10, 0), 'instrumentos': ((.015, .015, .017), 0, .4, 1, 0),
    'livery_topo': ((.27, .264, .248), .55, .36, 1, .55),
    'livery': ((.27, .264, .248), .55, .36, 1, .55), 'dark': ((.012, .012, .013), 0, .7, 1, 0), 'escuro': ((.010, .010, .011), 0, .75, 1, 0), 'plastico': ((.040, .043, .048), 0, .62, 1, 0), 'friso_pc': ((.016, .017, .019), 0, .6, 1, 0), 'borracha': ((.016, .016, .017), 0, .75, 1, 0), 'grade': ((.020, .024, .034), 0, .5, 1, 0),
    'vidro_lado': ((.040, .014, .008), 0, .04, .56, 0), 'vidro_tras': ((.040, .018, .012), 0, .05, .56, 0), 'vidro_frente': ((.16, .24, .22), 0, .03, .22, 0), 'borda_vidro': ((.008, .009, .010), 0, .08, 1, 0), 'lente': ((.78, .76, .60), 0, .06, .16, 0), 'lente_risco': ((.80, .78, .60), 0, .15, .35, 0), 'farol_fundo': ((.42, .42, .38), .4, .35, 1, 0), 'refletor': ((.80, .80, .74), 1, .22, 1, 0), 'lampada': ((.95, .95, .93), 0, .2, 1, 0),
    'lanterna': ((.60, .006, .010), 0, .06, .70, 0), 'ambar': ((.90, .38, .04), 0, .06, .66, 0), 'lente_re': ((.66, .70, .76), 0, .06, .42, 0), 'lanterna_fundo': ((.55, .10, .10), .6, .3, 1, 0), 'ambar_lamp': ((.9, .35, .03), 0, .2, 1, 0), 'metal': ((.45, .46, .48), .9, .32, 1, 0), 'metal_gasto': ((.07, .065, .06), .5, .6, 1, 0), 'cromado': ((.75, .76, .78), 1, .15, 1, 0), 'emblema': ((.015, .07, .30), .1, .3, 1, .8), 'rubber': ((.018, .018, .019), 0, .85, 1, 0), 'rim': ((.022, .022, .024), .2, .5, 1, 0), 'ferrugem': ((.12, .062, .035), .2, .8, 1, 0), 'painel': ((.110, .135, .160), 0, .72, 1, 0), 'painel_b': ((.075, .090, .108), 0, .72, 1, 0), 'painel_esc': ((.018, .019, .022), 0, .62, 1, 0), 'mostrador': ((.012, .012, .014), 0, .35, 1, 0), 'tela': ((.02, .025, .03), 0, .15, 1, 0), 'aro': ((.42, .42, .42), .3, .4, 1, 0), 'ponteiro': ((.85, .38, .06), 0, .5, 1, 0), 'vermelho': ((.60, .035, .03), 0, .4, 1, 0), 'extintor': ((.55, .012, .012), 0, .28, 1, 1), 'porta_azul': ((.060, .088, .165), 0, .95, 1, 0), 'tecido': ((.026, .025, .031), 0, .95, 1, 0), 'capa': ((.034, .030, .035), 0, .95, 1, 0), 'carpete': ((.036, .032, .030), 0, .95, 1, 0), 'forro': ((.200, .190, .180), 0, .95, 1, 0), 'chapa': ((.26, .26, .255), .2, .5, 1, 0), 'gaiola': ((.62, .63, .65), 0, .38, 1, 0), 'linha': ((.50, .46, .36), 0, .9, 1, 0), 'volante': ((.020, .021, .024), 0, .55, 1, 0), 'disc': ((.16, .14, .13), .7, .5, 1, 0)}
EIXO_T = -2.361; BITOLA_F, BITOLA_T = 1.430, 1.404; RAIO = .2800     # bitolas medidas nas fotos, pela calota do cubo
def monta():
    c = Carro(); corpo(c); frente_atras(c); miudos(c); cabine(c); return c
def rodas(c):
    """Coloca as quatro rodas já no lugar, para as imagens de conferência."""
    t = Carro(); roda(t, 'wheel'); 
    for (x, b) in ((0, BITOLA_F), (EIXO_T, BITOLA_T)):
        for s in (1, -1):
            for (_, m), L in t.g.items():
                for P, N, T in L: c.g.setdefault(('wheel', m), []).append((P * [1, s, 1] + [x, s * b / 2, RAIO], N * [1, s, 1], T[:, ::s]))

# ---------------------------------------------------------------- exportação para o jogo
FRENTE_PESO = .62; ZF = -(1 - FRENTE_PESO) * -EIXO_T     # eixo dianteiro no referencial do jogo (origem no centro de massa, -z para a frente)
VOL = A([-.36, .800, -(-.82) + ZF]); VOL_CELTA = A([-.345, .715, .0229])
def pintura(n=1024):
    """Prata de rua com o verniz gasto no capô e no teto: manchas claras e foscas, vistas nas fotos. u = y, v = x."""
    from PIL import Image
    g = np.random.default_rng(7); base = A([.27, .264, .248]); f = np.zeros((n, n)); im = lambda a, k: np.asarray(Image.fromarray(a.astype(np.float32)).resize((k, k), 3))
    for o, a in ((6, 1.), (13, .6), (29, .38), (61, .22), (140, .12)): f += a * im(g.normal(size=(o, o)), n)
    f /= f.std(); m = np.clip((f - .95) / .30, 0, 1); borda = np.clip((f - .80) / .15, 0, 1) - np.clip((f - .95) / .15, 0, 1); fina = im(g.normal(size=(n // 2, n // 2)), n); cor = base * (1 + .012 * fina)[..., None]; cor = cor * (1 - .30 * m[..., None]) + A([.42, .42, .41]) * .30 * m[..., None]; cor *= (1 - .05 * borda)[..., None]
    for _ in range(70): y, x = g.integers(4, n - 4, 2); k = g.integers(1, 3); cor[y:y + k, x:x + k] = A([.10, .085, .075])      # lascas de pedra
    return Image.fromarray((np.clip(np.where(cor < .0031308, cor * 12.92, 1.055 * np.maximum(cor, 1e-6) ** (1 / 2.4) - .055), 0, 1) * 255).astype(np.uint8))
def instrumentos():
    """Três mostradores: combustível e temperatura, velocímetro e avisos. Sem marca. u = y, v = z."""
    from PIL import Image, ImageDraw, ImageFont
    k = 2600; W, H = int(.40 * k), int(.13 * k); im = Image.new('RGB', (W, H), (30, 31, 34)); d = ImageDraw.Draw(im); px = lambda y, z: ((.56 - y) * k, (.910 - z) * k); f = lambda t: ImageFont.load_default(size=t)
    for y, z, r_ in ((.465, .834, .037), (.352, .843, .046), (.240, .834, .037)): X, Y = px(y, z); R = r_ * k; d.ellipse((X - R, Y - R, X + R, Y + R), fill=(13, 13, 15))
    X, Y = px(.352, .843)
    for v in range(0, 201, 10):
        a = np.radians(215 - 250 * v / 200); ca, sa = np.cos(a), -np.sin(a); R0, R1 = (.0375 if v % 20 == 0 else .040) * k, .0435 * k; d.line((X + ca * R0, Y + sa * R0, X + ca * R1, Y + sa * R1), fill=(225, 225, 220), width=4 if v % 20 == 0 else 2)
        if v % 20 == 0: d.text((X + ca * .0295 * k, Y + sa * .0295 * k), str(v), fill=(225, 225, 220), font=f(19), anchor='mm')
    d.text((X, Y - .012 * k), 'km/h', fill=(200, 200, 195), font=f(15), anchor='mm'); X, Y = px(.465, .834)
    for a0 in np.linspace(-60, 60, 9): a = np.radians(a0); d.line((X + np.cos(a) * .024 * k, Y - np.sin(a) * .024 * k, X + np.cos(a) * .029 * k, Y - np.sin(a) * .029 * k), fill=(225, 225, 220), width=3)
    d.arc((X - .030 * k, Y - .030 * k, X + .030 * k, Y + .030 * k), -62, 62, fill=(225, 225, 220), width=3); d.text((X - .012 * k, Y - .020 * k), '1/1', fill=(225, 225, 220), font=f(18), anchor='mm'); X, Y = px(.240, .834)
    for i, cc in enumerate(((90, 22, 16), (95, 70, 15), (20, 70, 30), (20, 40, 95))): d.ellipse((X - 52 + i * 30, Y - 9, X - 34 + i * 30, Y + 9), fill=cc)
    return im
def estampa(n=512):
    """Miolo da capa do banco: riscos azuis soltos em tecido escuro, no espírito da capa real."""
    from PIL import Image, ImageDraw
    g = np.random.default_rng(3); im = Image.new('RGB', (n * 2, n * 2), (47, 44, 50)); d = ImageDraw.Draw(im)
    for i in range(7):
        for j in range(7):
            x, y, a = (i + .5 + g.uniform(-.2, .2)) * n * 2 / 7, (j + .5 + g.uniform(-.2, .2)) * n * 2 / 7, g.uniform(0, 6.3); t = g.integers(0, 4); C = (62, 104, 134) if g.random() < .85 else (96, 72, 118); Ro = lambda P: [(x + (p * np.cos(a) - q * np.sin(a)) * 46, y + (p * np.sin(a) + q * np.cos(a)) * 46) for p, q in P]
            if t == 0: d.line(Ro([(-1, -.5), (-.5, .5), (0, -.5), (.5, .5), (1, -.5)]), fill=C, width=7)
            elif t == 1: d.line(Ro([(-1, 0), (.9, .1)]), fill=C, width=7); d.line(Ro([(-.7, .35), (.6, .42)]), fill=C, width=7)
            elif t == 2: d.line(Ro([(np.cos(q), np.sin(q)) for q in np.linspace(0, 3.2, 14)] + [(1, 0)]), fill=C, width=7)
            else: d.line(Ro([(-.8, -.8), (-.8, .5), (.3, .5), (.3, -.2), (1, -.2)]), fill=C, width=7)
    return im.resize((n, n), 1)
TEX = {'livery_topo': (pintura, lambda P: np.c_[P[:, 0] / 1.5 + .5, (P[:, 2] + .85) / 3.5]), 'instrumentos': (instrumentos, lambda P: np.c_[(P[:, 0] + .56) / .40, (.910 - P[:, 1]) / .13]), 'capa': (estampa, lambda P: np.c_[P[:, 0] / .36, (P[:, 1] - P[:, 2]) / .36])}
def salva(saida, celta):
    """Monta o GLB do jogo; piloto e mãos vêm do Celta da Turismo 1.4 (modelo do próprio jogo)."""
    import io, json, struct
    c = monta(); volante(c); w = Carro(); roda(w, 'wheel_E'); jg = lambda P: np.stack([-P[:, 1], P[:, 2], -P[:, 0]], 1); nos, malhas, mats, vistas, aces, B, img = [], [], [], [], [], bytearray(), []
    def ace(a, tipo, comp, alvo=None):
        a = np.ascontiguousarray(a); B.extend(b'\0' * (-len(B) % 4)); v = {'buffer': 0, 'byteOffset': len(B), 'byteLength': a.nbytes}; alvo and v.update(target=alvo); B.extend(a.tobytes()); vistas.append(v); d = {'bufferView': len(vistas) - 1, 'componentType': comp, 'count': len(a), 'type': tipo}
        if tipo == 'VEC3' and alvo == 34962: d['min'], d['max'] = a.min(0).tolist(), a.max(0).tolist()
        aces.append(d); return len(aces) - 1
    nm = {}
    for f, _ in TEX.values(): im = io.BytesIO(); f().save(im, 'PNG'); B.extend(b'\0' * (-len(B) % 4)); vistas.append({'buffer': 0, 'byteOffset': len(B), 'byteLength': len(im.getvalue())}); B.extend(im.getvalue()); img.append({'bufferView': len(vistas) - 1, 'mimeType': 'image/png', 'name': f.__name__})
    def material(m):
        if m not in nm:
            cor_, me, ru, al, ve = MAT[m]; p = {'metallicFactor': me, 'roughnessFactor': ru}; p.update({'baseColorTexture': {'index': list(TEX).index(m)}} if m in TEX else {'baseColorFactor': [*cor_, al]}); d = {'name': {'livery_topo': 'livery', 'vidro_lado': 'glass', 'vidro_tras': 'glass', 'vidro_frente': 'glass', 'faixa0': 'glass', 'faixa1': 'glass', 'faixa2': 'glass', 'faixa3': 'glass'}.get(m, m), 'doubleSided': True, 'pbrMetallicRoughness': p}
            if al < .99: d['alphaMode'] = 'BLEND'
            if ve: d['extensions'] = {'KHR_materials_clearcoat': {'clearcoatFactor': ve}}
            nm[m] = len(mats); mats.append(d)
        return nm[m]
    def malha(nome, g, f):
        pr = []
        for m in sorted({m for _, m in g}):
            Ps, Ns, Ts, o = [], [], [], 0
            for P, N, T in [x for (_, k), L in g.items() if k == m for x in L]: Ps.append(f(P)); Ns.append(f(N)); Ts.append(T + o); o += len(P)
            P, N, T = np.vstack(Ps), np.vstack(Ns), np.vstack(Ts); N = N / (np.linalg.norm(N, axis=1)[:, None] + 1e-12); a = {'POSITION': ace(P.astype('<f4'), 'VEC3', 5126, 34962), 'NORMAL': ace(N.astype('<f4'), 'VEC3', 5126)}
            if m in TEX: a['TEXCOORD_0'] = ace(TEX[m][1](P).astype('<f4'), 'VEC2', 5126)
            pr.append({'attributes': a, 'indices': ace(T.reshape(-1).astype('<u4'), 'SCALAR', 5125, 34963), 'material': material(m)})
        malhas.append({'name': nome, 'primitives': pr}); return len(malhas) - 1
    for no in ('carroceria', 'cabine', 'mirror_glass_L', 'mirror_glass_R'): nos.append({'name': no, 'mesh': malha(no, {k: v for k, v in c.g.items() if k[0] == no}, lambda P: jg(P))})
    for k in range(4): nos[k]['translation'] = [0, 0, ZF]
    me = [malha('roda_E', w.g, jg), malha('roda_D', {k: [(P * [1, -1, 1], N * [1, -1, 1], T[:, [0, 2, 1]]) for P, N, T in v] for k, v in w.g.items()}, jg)]
    for nome, x, b, s in (('FL', 0, BITOLA_F, -1), ('FR', 0, BITOLA_F, 1), ('RL', EIXO_T, BITOLA_T, -1), ('RR', EIXO_T, BITOLA_T, 1)): nos.append({'name': 'wheel_' + nome, 'mesh': me[s > 0], 'translation': [s * b / 2, RAIO, -x + ZF]})
    vol = {'name': 'steering_rim', 'mesh': malha('volante', {k: v for k, v in c.g.items() if k[0] == 'steering_rim'}, lambda P: P), 'translation': VOL.tolist(), 'rotation': [float(np.sin(-INCL / 2)), 0, 0, float(np.cos(INCL / 2))], 'children': []}; nos.append(vol)
    for nome, *_ in PONTEIROS: q, n = EIXOS[nome]; g = jg(A([q]))[0] + [0, 0, ZF]; t = -np.arctan2(*jg(A([n]))[0][1:]); nos.append({'name': nome, 'mesh': malha(nome, {k: v for k, v in c.g.items() if k[0] == nome}, lambda P: P), 'translation': g.tolist(), 'rotation': [float(np.sin(t / 2)), 0, 0, float(np.cos(t / 2))]})
    # piloto do Celta
    b = open(celta, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; J = json.loads(b[20:20 + n]); D = b[28 + n:]; mc = {}
    def copia(k):
        a = dict(J['accessors'][k]); v = J['bufferViews'][a['bufferView']]; B.extend(b'\0' * (-len(B) % 4)); q = {x: y for x, y in v.items() if x != 'byteOffset'}; q['byteOffset'] = len(B); B.extend(D[v.get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']]); vistas.append(q); a['bufferView'] = len(vistas) - 1; aces.append(a); return len(aces) - 1
    for o in J['nodes']:
        nome = o.get('name', '')
        if nome not in ('helmet', 'ante_L', 'ante_R', 'manga_L', 'manga_R', 'luva_L', 'luva_R', 'punho_L', 'punho_R'): continue
        o = {k: v for k, v in o.items() if k != 'children'}; filho = nome[:4] in ('luva', 'punh')
        if 'mesh' in o:
            pr = []
            for p in J['meshes'][o['mesh']]['primitives']:
                if p['material'] not in mc: mc[p['material']] = len(mats); mats.append(J['materials'][p['material']])
                pr.append({'attributes': {k: copia(v) for k, v in p['attributes'].items()}, 'indices': copia(p['indices']), 'material': mc[p['material']]})
            malhas.append({'name': nome, 'primitives': pr}); o['mesh'] = len(malhas) - 1
        if not filho: o['translation'] = (A(o.get('translation', [0, 0, 0])) + VOL - VOL_CELTA).tolist()
        nos.append(o); filho and vol['children'].append(len(nos) - 1)
    B.extend(b'\0' * (-len(B) % 4)); js = {'asset': {'version': '2.0', 'generator': 'tools/carros/palio.py'}, 'extensionsUsed': ['KHR_materials_clearcoat'], 'scene': 0, 'scenes': [{'nodes': [i for i in range(len(nos)) if i not in vol['children']]}], 'nodes': nos, 'meshes': malhas, 'materials': mats, 'accessors': aces, 'bufferViews': vistas, 'samplers': [{'magFilter': 9729, 'minFilter': 9987}], 'images': img, 'textures': [{'sampler': 0, 'source': i} for i in range(len(img))], 'buffers': [{'byteLength': len(B)}]}
    t = json.dumps(js, separators=(',', ':')).encode(); t += b' ' * (-len(t) % 4); open(saida, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(t) + len(B)) + struct.pack('<II', len(t), 0x4E4F534A) + t + struct.pack('<II', len(B), 0x004E4942) + bytes(B)); print(saida, c.conta() + 4 * w.conta(), 'triângulos', round((28 + len(t) + len(B)) / 1e6, 1), 'MB')
if __name__ == '__main__':
    import os
    R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'game', 'carros'); os.makedirs(os.path.join(R, 'turismo_palio'), exist_ok=True); salva(sys.argv[1] if len(sys.argv) > 1 else os.path.join(R, 'turismo_palio', 'turismo_palio.glb'), os.path.join(R, 'turismo_celta', 'turismo_celta.glb'))
