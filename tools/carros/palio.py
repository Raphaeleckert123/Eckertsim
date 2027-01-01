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
FAROL = A([(.53, .645, .738), (.47, .685, .746), (.42, .717, .740), (.385, .735, .716), (.362, .743, .68), (.357, .745, .645), (.375, .740, .620), (.43, .719, .606), (.51, .672, .600), (.58, .62, .603), (.635, .54, .606), (.67, .46, .613), (.697, .371, .620), (.709, .322, .627), (.685, .338, .675), (.657, .357, .712), (.645, .377, .723), (.625, .431, .7255), (.597, .513, .727), (.575, .577, .730)])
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
    d = np.interp(np.clip(x, -.28, .70), _VIN[:, 0], _VIN[:, 1]) - np.abs(y); return _H(x, y) + .0045 * np.clip(d / .03 + .5, 0, 1) ** 2 * (3 - 2 * np.clip(d / .03 + .5, 0, 1)) * np.clip((.62 - x) / .2, 0, 1) * np.clip((x + .30) / .1, 0, 1)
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
        c.painel('livery', TAMPA, TAMPA.uv(np.vstack([curva(PE, 4)[::-1] + [.012, .003, 0], A([(-2.80, .698, .7475), (-2.826, .652, .7395), (-2.8455, .604, .749), (-2.8425, .607, .64)])])), folga=.0003, aba=.015, normal=lambda P, N: N + np.clip((P[:, :1] + 2.815) / .045, 0, 1) * (LADO.n(P[:, [0, 2]]) - N))
        for sup, p in ((TAMPA, TAMPA.uv(np.vstack([LANTF, LANTI[::-1]]))), (FRENTE, FRENTE.uv(FAROL))): p = Polygon(curva(p, 5, True, (0,))).buffer(0); c.painel('borracha', sup.desloca(-.004), p.buffer(.005).difference(p.buffer(-.004)), aba=0)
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
        sol = Polygon([(-.345, .343), (-2.04, .345), (-2.03, .235), (-.36, .235)]); c.painel('plastico', LADO.desloca(-.004), sol, aba=.05, raio=.01)
    c.espelha(um)
    p = Polygon(curva([(-2.577, .868), (-2.56, .881), (-2.423, .885), (-2.401, .869), (-2.396, .82), (-2.404, .782), (-2.425, .768), (-2.561, .764), (-2.580, .776), (-2.583, .822)], 6, True)); d = Sup(lambda u, v: LADO.p(np.c_[u, v]) * [1, -1, 1], lambda q: np.c_[0 * q[:, 0], 0 * q[:, 0] - 1, 0 * q[:, 0]])
    c.painel('escuro', d.desloca(.0006), p.difference(p.buffer(-.0028)), aba=0); c.painel('livery', d.desloca(.0012), p.buffer(-.0028), aba=.002, raio=.001)
    # capô, com a moldura da grade
    frente = A([(.575, .577), (.597, .513), (.625, .431), (.645, .377), (.66, .345), (.692, .284), (.7075, .15), (.7155, 0)])
    meio = np.vstack([curva(CAPOT[:, :2], 5), curva(COSTURA[:, :2], 5)[::-1][1:], frente]); c.painel('livery', CAPO, dos2(meio), folga=.0025, aba=.02, raio=.006)
    g1 = Polygon(np.vstack([curva(FRENTE.uv(GRADE[4:]), 6), curva(FRENTE.uv(GRADE[:4]), 6)])).buffer(1e-4); gradeP = unary_union([g1, escala(g1, -1, 1, origin=(0, 0))]).buffer(-.004).buffer(.004)
    nar = FRENTE.uv(A([(.716, 0, .7355), (.708, .15, .7345), (.692, .284, .7185), (.657, .354, .712), (.685, .3355, .675), (.710, .318, .622), (.735, .28, .622), (.755, .15, .624), (.765, 0, .624)])); c.painel('livery', FRENTE, Polygon(dos1(nar)), aba=.03, raio=.004, furos=[gradeP])
    c.painel('grade', FRENTE.desloca(-.035), gradeP.buffer(.012), aba=0)
    for z in (.668, .684, .700, .716): u = FRENTE.uv([(.70, .268, z)])[0, 0]; c.painel('grade', FRENTE.desloca(-.016), box(-u, z - .0028, u, z + .0028).intersection(gradeP), aba=.018, raio=.002)
    p, n = FRENTE.p([(0, .689)])[0], A([.93, 0, .36]); p = p - n * .017; c.gira('cromado', [(-.02, .036), (.004, .036), (.008, .033), (.006, .030)], p, n, 40); c.gira('emblema', [(.006, .030), (.008, .015), (.0085, 0)], p, n, 40)
    for s in (1, -1): q = CAPO.p([(.004, .30 * s)])[0]; c.caixa('plastico', q + [0, 0, .006], (.028, .022, .014), .005)
    # churrasqueira e para-brisa
    k = curva(CAPOT, 6); b = reamostra(curva(BASEP[:-1], 6), n=len(k)); k = np.vstack([(k * [1, -1, 1])[::-1], k[1:]]); b = np.vstack([(b * [1, -1, 1])[::-1], b[1:]]); c.grade('plastico', [k + [.01, 0, -.012], k * .6 + b * .4 - [0, 0, .010], b * .85 + k * .15 - [0, 0, .006], b + [-.012, 0, .004]], A([-.3, 0, .5]))
    meioP = np.vstack([curva(BASEP[:, 1:], 5), curva(PILAR[:, 1:], 5), curva(TESTA[:, 1:], 5)[::-1][1:]]); pb = Polygon(dos1(meioP)).buffer(0)
    c.painel('borracha', PARAB, pb.difference(pb.buffer(-.016)), aba=.008, raio=.002, folga=.001); den = pb.buffer(-.014); claro = den.intersection(Polygon(dos1([(0, 1.035), (.45, 1.028), (.60, 1.032), (.625, 1.05), (.50, 1.325), (.45, 1.345), (0, 1.35)])).buffer(-.02).buffer(.02)); c.painel('borda_vidro', PARAB.desloca(-.002), den.difference(claro), aba=0); c.painel('vidro_frente', PARAB.desloca(-.002), claro, aba=0, passo=.04)
    # teto e aerofólio
    cx = curva(CALHA[:, :2], 6); cost = A([(-2.345, .40), (-2.362, .2), (-2.37, 0)]); c.painel('livery', TETO, dos2(np.vstack([curva(TESTA[:, :2], 5)[:-1] - [.004, 0], cx - [0, .002], cost])), folga=.0015, aba=.012)
    lip = A([(-2.357, .529), (-2.39, .472), (-2.43, .338), (-2.463, .16), (-2.47, 0)]); c.painel('livery', TETO, dos2(np.vstack([cost[::-1], [(-2.334, .476)], curva(lip, 5)])), folga=.0012, aba=.022, raio=.006)
    c.caixa('plastico', TETO.p([(-2.405, 0)])[0] + [0, 0, .010], (.045, .030, .026), .008)
    c.caixa('plastico', TETO.p([(-.935, 0)])[0] + [0, 0, .004], (.03, .022, .012), .005)

def frente_atras(c):
    # para-choque dianteiro
    topo = A([(.765, 0, .6345), (.755, .15, .6345), (.728, .285, .6275), (.713, .320, .624), (.697, .371, .617), (.67, .46, .610), (.635, .54, .603), (.58, .62, .600), (.51, .672, .597), (.43, .719, .603), (.375, .742, .617), (.35, .748, .636), (.30, .765, .630), (.235, .785, .610), (.165, .800, .588)])
    lado = [(.17, .81, .55), (.20, .805, .48), (.235, .80, .40), (.26, .78, .30), (.262, .765, .235)]; base = [(.40, .70, .215), (.63, .53, .205), (.72, .25, .20), (.74, 0, .20)]
    pc = Polygon(dos1(PCF.uv(np.vstack([curva(topo, 4), curva(lado, 4), base])))).buffer(0); u = lambda x, y, z: PCF.uv([(x, y, z)])[0]
    boca = Polygon(dos1(A([(0, .385), (u(.77, .36, .38)[0], .380), (u(.70, .47, .38)[0], .365), (u(.70, .47, .3)[0], .300), (0, .270)]))).buffer(-.015).buffer(.015)
    c.painel('plastico', PCF, pc, aba=.03, raio=.008, furos=[boca]); c.painel('grade', PCF.desloca(-.05), boca.buffer(.02), aba=0)
    for z in (.30, .325, .35): c.painel('grade', PCF.desloca(-.022), box(-2, z - .004, 2, z + .004).intersection(boca), aba=.02, raio=.002)
    v = PCF.uv(curva([(.806, 0, .530), (.797, .204, .528), (.77, .36, .527), (.70, .53, .527), (.58, .675, .525), (.43, .757, .530), (.33, .785, .536)], 4)); v = LineString(np.vstack([(v * [-1, 1])[::-1], v[1:]])); c.painel('friso_pc', PCF.desloca(.0012), v.buffer(.0022), aba=.003, raio=.001)
    c.painel('plastico', PCF.desloca(.006), box(-.155, .405, .155, .505).buffer(-.01).buffer(.01), aba=.012, raio=.004)     # apoio da placa, vazio
    # faróis
    far = Polygon(curva(FRENTE.uv(FAROL), 5, True, (0, 13))).buffer(0)
    def um():
        c.painel('lente', FRENTE.desloca(-.001), far, folga=.002, aba=.006, raio=.003); fundo = FRENTE.desloca(-.055); c.painel('farol_fundo', fundo, far.buffer(.004), aba=0)
        an = far.exterior; q = A(an.segmentize(.01).coords)[:-1]; c.faixa('farol_fundo', [FRENTE.desloca(-.006).p(q), fundo.p(q)], [-FRENTE.n(q)] * 2, True)
        for (y, z, r), nome in (((.440, .668, .052), 'refletor'), ((.565, .664, .050), 'refletor')):
            x = np.interp(y, [.322, .46, .54, .645], [.69, .645, .61, .53]) - .034; e = A([.97, .2, .05]); e /= np.linalg.norm(e); c.gira(nome, [(-.02 + .045 * (a / r) ** 2, a) for a in np.linspace(0, r, 9)], (x, y, z), e, 32); c.gira('lampada', [(-.016, 0), (.0, .007), (.010, .006), (.014, 0)][::-1], (x, y, z), e, 14)
        u0, u1 = FRENTE.uv([(.47, .69, .68)])[0, 0], FRENTE.uv([(.36, .744, .68)])[0, 0]; c.painel('refletor', FRENTE.desloca(-.028), far.intersection(box(u0 + .012, 0, u1 - .004, 2)).buffer(-.006), aba=0)      # pisca, com riscos em pé
        for k in np.arange(u0 + .016, u1 - .004, .0095): c.painel('lente_risco', FRENTE.desloca(-.006), box(k, 0, k + .0022, 2).intersection(far.buffer(-.008)), aba=.004, raio=.0005)
        # lanterna
        lan = Polygon(curva(TAMPA.uv(np.vstack([LANTF, LANTI[::-1]])), 5, True, (0,))).buffer(0); amb = Polygon(curva(TAMPA.uv([(-2.772, .588, 1.018), (-2.742, .637, .992), (-2.718, .685, .962), (-2.708, .703, .935), (-2.716, .705, .916), (-2.751, .664, .904), (-2.79, .598, .903), (-2.832, .512, .913), (-2.828, .505, .94), (-2.812, .535, .99)]), 5, True)).intersection(lan)
        bra = Polygon(curva(TAMPA.uv([(-2.715, .712, .907), (-2.729, .716, .879), (-2.745, .712, .857), (-2.768, .688, .845), (-2.804, .618, .844), (-2.84, .525, .838), (-2.836, .505, .87), (-2.830, .505, .903), (-2.79, .598, .8995), (-2.751, .666, .9005)]), 5, True)).intersection(lan).difference(amb)
        for m, p in (('lanterna', lan.difference(amb).difference(bra)), ('ambar', amb), ('lente_re', bra)): c.painel(m, TAMPA.desloca(.004), p, folga=.0006, aba=.010, raio=.002)
        c.painel('lanterna_fundo', TAMPA.desloca(-.02), lan, aba=0)
    c.espelha(um)
    # tampa traseira
    sob = curva([(-2.868, 0, 1.055), (-2.857, .25, 1.052), (-2.816, .46, 1.0395), (-2.780, .578, 1.0195)], 5); tp = Polygon(dos1(TAMPA.uv(np.vstack([sob, curva(LANTI[1:9], 5)[1:], [(-2.842, .606, .676)], [(-2.90, .34, .684), (-2.926, 0, .684)]])))).buffer(0); c.painel('livery', TAMPA, tp, folga=.002, aba=.02, raio=.005)
    c.painel('escuro', TAMPA.desloca(-.018), tp.buffer(.03), aba=0, passo=.05)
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
    c.painel('plastico', PCT, dos1(PCT.uv(np.vstack([topo, lado, base]))), aba=.03, raio=.008); v = PCT.uv(curva([(-2.954, 0, .612), (-2.944, .354, .612), (-2.87, .645, .602), (-2.80, .727, .597), (-2.69, .792, .592)], 5)); c.painel('friso_pc', PCT.desloca(.0012), LineString(np.vstack([(v * [-1, 1])[::-1], v[1:]])).buffer(.0022), aba=.003, raio=.001)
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
    f = A([(.50, .0), (.48, .40), (.32, .46), (-.36, .46), (-.36, .70), (-2.02, .70), (-2.02, .46), (-2.66, .46), (-2.70, 0)]); c.painel('escuro', Sup(lambda x, y: np.stack([x, y, 0 * x + .235], -1), lambda p: -CIMA(p)), Polygon(dos2(f)), passo=.2, aba=0)
    def caixas():
        for x0, r in ((0, .366), (-2.345, .372)):
            w = np.linspace(-.02, np.pi + .02, 30); arc = np.stack([x0 + r * np.cos(w), 0 * w, .283 + r * np.sin(w)], 1); c.faixa('escuro', [arc + [0, y, 0] for y in (.745, .46)], [-(arc - [x0, 0, .283]) / r] * 2); c.poe('escuro', np.vstack([arc + [0, .46, 0], [[x0, .46, .30]]]), np.repeat([[0, 1, 0]], 31, 0), [(i, i + 1, 30) for i in range(29)])
    c.espelha(caixas); c.tubo('metal', curva([(-2.35, -.38, .24), (-2.70, -.38, .235), (-2.84, -.40, .225)], 5), .019, 14)

def cabine(c):
    """Interior simples, provisório: a fotogrametria do dono entra no lugar. Tudo no nó `cabine`, separado da lataria."""
    c.no = 'cabine'; rot = lambda a: A([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]])
    # painel: perfil em x, z corrido na largura, com a casinha dos instrumentos na frente do motorista
    y = np.linspace(-.66, .66, 67); g = np.exp(-((y - .36) / .17) ** 4); b = 1 - .0 * y; perfil = [(-.27, .955, 0), (-.42, .945, .0), (-.56, .935, .030), (-.66, .925, .050), (-.705, .905, .045), (-.700, .885, .030), (-.665, .850, 0), (-.690, .800, 0), (-.700, .730, 0), (-.670, .660, 0), (-.60, .560, 0), (-.50, .500, 0), (-.36, .40, 0)]
    c.grade('painel', [np.stack([x - .05 * (np.abs(y) / .66) ** 3 * 0 + 0 * y, y, z + k * g], 1) for x, z, k in perfil], A([-.45, 0, .7]))
    for y0, r_ in ((.285, .048), (.435, .048), (.36, .030)): c.gira('mostrador', [(0, r_), (.002, r_ * .97), (.001, 0)], (-.692, y0, .872 + (.012 if r_ < .04 else 0)), (-.95, 0, .30), 28)
    for y0 in (.60, -.60, .07, -.07): c.caixa('escuro', (-.692, y0, .815), (.02, .10, .055), .01, rot(.0))
    c.caixa('escuro', (-.705, 0, .735), (.02, .19, .055), .006); [c.gira('plastico', [(0, .016), (.016, .014), (.018, 0)], (-.70, y0, .665), (-1, 0, .25), 20) for y0 in (-.06, 0, .06)]
    # bancos: assento e encosto
    for y0 in (.36, -.36):
        c.caixa('tecido', (-1.13, y0, .50), (.50, .47, .15), .06, rot(-.12)); c.caixa('tecido', (-1.44, y0, .80), (.13, .45, .62), .055, rot(-.24)); c.caixa('tecido', (-1.545, y0, 1.155), (.08, .25, .13), .038, rot(-.20)); [c.tubo('metal', [(-1.535, y0 + d, 1.05), (-1.545, y0 + d, 1.12)], .006, 8) for d in (-.06, .06)]
    c.caixa('tecido', (-1.93, 0, .52), (.46, 1.16, .16), .06, rot(-.12)); c.caixa('tecido', (-2.20, 0, .80), (.13, 1.14, .58), .055, rot(-.30)); c.caixa('carpete', (-2.54, 0, .90), (.50, 1.06, .02), .008)
    # assoalho, túnel, câmbio e freio de mão
    c.painel('carpete', Sup(lambda x, y: np.stack([x, y, 0 * x + .275], -1), CIMA), box(-2.3, -.70, -.35, .70), passo=.2, aba=0); c.caixa('carpete', (-1.25, 0, .31), (1.9, .20, .11), .04); c.tubo('plastico', [(-.95, 0, .36), (-.94, 0, .50), (-.95, 0, .60)], [.034, .016, .009], 14); c.caixa('plastico', (-.95, 0, .625), (.045, .045, .055), .020); c.tubo('plastico', [(-1.45, 0, .37), (-1.22, 0, .44)], .014, 10)
    c.caixa('carpete', (-.37, 0, .55), (.02, 1.40, .62), .005)
    for y0 in (.45, .36, .25): c.caixa('borracha', (-.47, y0, .38), (.02, .055, .07), .008, rot(.5))
    def um():     # portas por dentro, colunas e forro das laterais
        xz = lambda P: A(P)[:, [0, 2]]; janP, janT = Polygon(curva(VIDROP, 5, True, (10, 15))), Polygon(curva(JANELAT, 4, True)); baixo = Polygon([(-.47, .30), (-2.06, .30), (-2.10, .64), (-2.45, .68), (-2.60, .80), (-2.62, .98), (-2.38, .99), (-1.65, .925), (-.55, .865), (-.47, .87)])
        c.painel('painel', LADO.desloca(-.055), baixo, passo=.06, aba=0); alto = Polygon(np.vstack([xz(COSTURA[-1:]), xz(PILAR), xz(CALHA), xz(COLC), [(-2.66, .96), (-1.65, .90), (-.50, .84)]])).buffer(-.008); c.painel('forro', LADO.desloca(-.030), alto.difference(janP.buffer(-.006)).difference(janT.buffer(-.006)), passo=.05, aba=0)
        c.caixa('tecido', (-1.05, LADO.p([(-1.05, .66)])[0, 1] - .068, .66), (.62, .03, .20), .012); c.caixa('plastico', (-1.15, LADO.p([(-1.15, .60)])[0, 1] - .085, .745), (.34, .06, .045), .018); c.gira('plastico', [(0, .03), (.02, .026), (.024, 0)], (-.85, LADO.p([(-.85, .6)])[0, 1] - .057, .58), (0, -1, 0), 18); c.caixa('plastico', (-1.06, .34, 1.352), (.14, .30, .012), .005, rot(.26))
    c.espelha(um); c.painel('forro', TETO.desloca(-.022), Polygon(dos2(np.vstack([curva(TESTA[:, :2], 4)[:-1] - [.03, 0], CALHA[:, :2] - [0, .010], [(-2.40, 0)]]))), passo=.08, aba=0)
    c.tubo('plastico', [(-.90, 0, 1.345), (-.93, 0, 1.30)], .008, 8); c.caixa('plastico', (-.945, 0, 1.285), (.025, .23, .062), .012, rot(.15)); c.no = 'carroceria'
def volante(c):
    """Volante de série, quatro raios; centro na origem, plano xy do jogo, de frente para o motorista (+z do jogo)."""
    c.no = 'steering_rim'; w = np.linspace(0, 2 * np.pi, 65)[:-1]; R, r = .183, .0135; u = np.linspace(0, 2 * np.pi, 15)[:-1]; P = np.stack([np.stack([(R + r * np.cos(u)) * np.cos(a), (R + r * np.cos(u)) * np.sin(a), r * np.sin(u)], 1) for a in w]); N = np.stack([np.stack([np.cos(u) * np.cos(a), np.cos(u) * np.sin(a), np.sin(u)], 1) for a in w]); c.faixa('volante', np.concatenate([P, P[:1]]), np.concatenate([N, N[:1]]), True)
    c.caixa('volante', (0, -.012, -.016), (.17, .125, .045), .022)
    for a in (.10, np.pi - .10, -.85, np.pi + .85): d = A([np.cos(a), np.sin(a), 0]); c.tubo('volante', [d * .055 + [0, -.01, -.02], d * .11 + [0, 0, -.012], d * .176], [.020, .015, .012], 10, chato=.55)
    c.tubo('escuro', [(0, 0, -.03), (0, 0, -.28)], .022, 12, cima=(0, 1, 0)); c.no = 'carroceria'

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
    'livery': ((.40, .395, .375), .55, .36, 1, .55), 'dark': ((.012, .012, .013), 0, .7, 1, 0), 'escuro': ((.010, .010, .011), 0, .75, 1, 0), 'plastico': ((.040, .043, .048), 0, .62, 1, 0), 'friso_pc': ((.016, .017, .019), 0, .6, 1, 0), 'borracha': ((.016, .016, .017), 0, .75, 1, 0), 'grade': ((.020, .024, .034), 0, .5, 1, 0),
    'vidro_lado': ((.010, .011, .012), 0, .04, .88, 0), 'vidro_tras': ((.018, .016, .017), 0, .05, .84, 0), 'vidro_frente': ((.16, .24, .22), 0, .03, .22, 0), 'borda_vidro': ((.008, .009, .010), 0, .08, 1, 0), 'lente': ((.78, .74, .52), 0, .10, .32, 0), 'lente_risco': ((.80, .78, .60), 0, .15, .35, 0), 'farol_fundo': ((.42, .42, .38), .4, .35, 1, 0), 'refletor': ((.80, .80, .74), 1, .22, 1, 0), 'lampada': ((.95, .95, .93), 0, .2, 1, 0),
    'lanterna': ((.58, .012, .014), 0, .12, 1, .8), 'ambar': ((.85, .36, .05), 0, .12, 1, .8), 'lente_re': ((.62, .64, .68), 0, .12, 1, .8), 'lanterna_fundo': ((.3, .012, .014), .2, .35, 1, 0), 'metal': ((.45, .46, .48), .9, .32, 1, 0), 'metal_gasto': ((.07, .065, .06), .5, .6, 1, 0), 'cromado': ((.75, .76, .78), 1, .15, 1, 0), 'emblema': ((.015, .07, .30), .1, .3, 1, .8), 'rubber': ((.018, .018, .019), 0, .85, 1, 0), 'rim': ((.022, .022, .024), .2, .5, 1, 0), 'ferrugem': ((.12, .062, .035), .2, .8, 1, 0), 'painel': ((.055, .056, .060), 0, .75, 1, 0), 'mostrador': ((.02, .02, .022), 0, .3, 1, 0), 'tecido': ((.060, .062, .070), 0, .95, 1, 0), 'carpete': ((.022, .022, .024), 0, .95, 1, 0), 'forro': ((.36, .35, .32), 0, .9, 1, 0), 'volante': ((.024, .024, .026), 0, .6, 1, 0), 'disc': ((.16, .14, .13), .7, .5, 1, 0)}
EIXO_T = -2.361; BITOLA_F, BITOLA_T = 1.418, 1.378; RAIO = .2755
def monta():
    c = Carro(); corpo(c); frente_atras(c); miudos(c); cabine(c); return c
def rodas(c):
    """Coloca as quatro rodas já no lugar, para as imagens de conferência."""
    t = Carro(); roda(t, 'wheel'); 
    for (x, b) in ((0, BITOLA_F), (EIXO_T, BITOLA_T)):
        for s in (1, -1):
            for (_, m), L in t.g.items():
                for P, N, T in L: c.g.setdefault(('wheel', m), []).append((P * [1, s, 1] + [x, s * b / 2, RAIO], N * [1, s, 1], T[:, ::s]))
