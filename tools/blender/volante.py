"""Volante da IndyCar (Cosworth CCW Mk3, 300 mm, aro de carbono nu) sobre as medidas de ccw3_data.py.
x = direita do piloto, y = para cima, d = profundidade a partir do plano mais perto do piloto (mm). Montado reto; o jogo inclina e gira.
Tudo que acende e uma celula da tela virtual do jogo (game/wheel_display.gd): mesma textura, sem malha por estado."""
import math
import bpy, numpy as np
from mathutils import Matrix, Vector
import painel as K
import ccw3_data as D
from painel import *

F0, Z0 = -860., 640.                                                 # eixo de giro no carro
TW, TH, TELA_H, CEL, BOT = 1066, 752, 623, 40, 88                    # textura: tela (TW x TELA_H), fila de leds (CEL), fila de botoes (BOT)
led = lambda i: (CEL*(i+.5), TELA_H+4+18); botao = lambda i: (BOT*(i+.5), TELA_H+41+BOT/2)
P3 = lambda x, y, d: np.array([F0+d, -x, Z0+y])
esp2 = lambda H: [tuple(p) for p in H]+[(-p[0], p[1]) for p in H[::-1] if abs(p[0]) > 1e-6]   # contorno inteiro a partir da metade esquerda
OB = []


def chapa(name, Q, d, th, mat, r=0., hb=4., holes=()):
    q = lambda P: [(-x, Z0+y) for x, y in P]; o = placa(name, q(Q), F0+d, "f", th, (mat, mat), 1, [q(h) for h in holes], r, -1, hb, 20); OB.append(o); return o


def barra(name, P, a, b, mat, n=60, k=36, e=3., ponta=2.):
    """Barra por P = [(x, y, d)]: a = meia profundidade, b = meia largura no plano do volante."""
    o = painel(name, varre([P3(*p) for p in P], a, b, (1, 0, 0), n, k, e, ponta), None, (), 0, (mat,)); OB.append(o); return o


def giro(name, prof, x, y, d, mat, k=40): o = torno(name, prof, P3(x, y, d), (-1, 0, 0), mat, k); OB.append(o); return o


def luz(x, y, d, r, uv, r0=0., dom=0., arco=(0., 2*math.pi), k=28, espalha=0.):
    """Disco (ou anel, ou arco) aceso, virado para o piloto. uv = centro da celula em pixels; espalha = raio em pixels que o disco cobre nela."""
    w = np.linspace(*arco, k+1); R = np.array([r0, (r0+r)/2, r]) if r0 else np.linspace(.02*r, r, 5); V = []; UV = []
    for q in R:
        h = dom*math.sqrt(max(0, 1-(q/r)**2)) if dom else 0; V += [P3(x+q*math.cos(t), y+q*math.sin(t), d-h) for t in w]; UV += [((uv[0]+espalha*q/r*math.cos(t))/TW, 1-(uv[1]-espalha*q/r*math.sin(t))/TH) for t in w]
    F = grid_faces(len(R), k+1); V = np.array(V); c = V[F[k]]; F = F if np.cross(c[1]-c[0], c[2]-c[0])[0] < 0 else F[:, ::-1]; return malha("luz", V, [F], "display", [0], np.repeat([[-1., 0, 0]], len(V), 0), np.array(UV))


def dentado(name, x, y, d, r, larg, n, mat):
    """Roda de polegar: disco dentado com eixo na horizontal."""
    w = np.linspace(0, 2*math.pi, n*12, endpoint=False); q = r-.9*(1+np.sign(np.cos(n*w))*abs(np.cos(n*w))**.5); o = placa(name, np.stack([F0+d+q*np.cos(w), Z0+y+q*np.sin(w)], 1), -x-larg/2, "l", larg, (mat, mat), 1, (), 0., -1, 2., 30); OB.append(o)


def nome(txt, x, y, larg, d, mat):
    V, T = texto_malha(txt); a, b = V.min(0), V.max(0); k = larg/(b[0]-a[0]); q = (V-(a+b)/2)*k; P = np.array([P3(x+u, y+v, d) for u, v in q]); T = T if np.cross(P[T[0][1]]-P[T[0][0]], P[T[0][2]]-P[T[0][0]])[0] < 0 else T[:, ::-1]; OB.append(malha(name="nome", V=P, FF=[T], mats=mat, MI=[0], N=np.repeat([[-1., 0, 0]], len(P), 0), UV=q/32))


def monta():
    OB.clear(); L = []
    # carcaca de carbono e painel preto embutido
    chapa("carcaca", esp2(D.ARCO_FORA[::-1]+[(-97, 90), (-95, 72), (-84, 64), (-78.3, 57), (-77.6, 35), (-80, 27), (-83, 21), (-83, 3), (-78, -11), (-64, -28), (-58, -36), (-57.3, -43.5), (-42.5, -59.5)]+D.BASE_FORA[4:]), D.D_PAINEL-.6, 23., "carbon2", hb=5)
    chapa("painel", esp2(D.ARCO_DENTRO[::-1]+[(-80, 82), (-70, 66), (-66, 45), (-66, -8)]+D.PAINEL_BAIXO), D.D_PAINEL-1.2, 1.2, "preto", hb=5)
    x0, y0, x1, y1 = D.ILHA_BARRA; chapa("ilha", esp2([(0, y1), (x0+3, y1), (x0, y1-2.4), (x0, y0+2.4), (x0+3, y0)]+D.ILHA_LINGUA), D.D_PAINEL-1.9, 1.6, "carbon2", hb=4); nome("INDYSIM", 0, 88., 66., D.D_PAINEL-1.35, "metal")
    for s, t in ((-1, 0), (1, 1)):                                    # s = -1 esquerda do piloto
        X = lambda P: [(-s*x, y, *r) for x, y, *r in P]
        # aro: empunhadura em D, quina de baixo e braco; raio do meio fino
        barra("aro", X([(-99, 82, 20), (-111, 74.5, 19), (-122.5, 60, 18.5), (-131, 40, 18.5), (-135.4, 14, 18.5), (-134.6, -12, 18.5), (-128.6, -36, 18.5), (-120.5, -52, 18.8), (-111.5, -62, 19)]), [11, 13.4, 14.2, 14.5, 14.5, 14.5, 14.3, 13.6, 12.8], [9, 11, 13, 14.2, 14.6, 14.6, 14, 12.4, 9.6], "carbon2", 90, 44, 2.7, 6.)
        barra("braco", X([(-110, -63.4, 19), (-98, -62.8, 19.5), (-82, -58, 20), (-62, -50.5, 21), (-46, -46, 22)]), [13, 12, 10.8, 10.8, 11], [10.4, 9.4, 8.2, 8.6, 10], "carbon2", 60, 40, 2.6, 9.)
        barra("raio", X([(-76, 13.5, 21), (-88, 12.6, 20), (-102, 11.4, 19.5), (-116, 10, 19), (-128, 9, 18.5)]), [10, 8.2, 7.2, 8.4, 11], [11, 8.4, 6.8, 8.4, 13], "carbon2", 40, 36, 2.2, 2.)
        for x, y, n in ((-129.8, 44, 4.6), (-128.4, -37, 4.6)): giro("furo", [(0, .5), (n-.8, .5), (n, -.3), (n, -4)], -s*x, y, 4.3, "preto", 30)
        # casulo dos botoes: acompanha a linha dos seis, com pontas em meia-lua
        B = np.array(D.BOTOES, float); B = np.concatenate([[B[0]+(B[0]-B[1])/np.linalg.norm(B[0]-B[1])*11.1], B, [B[-1]+(B[-1]-B[-2])/np.linalg.norm(B[-1]-B[-2])*11.1]]); c = suave(B, 1.2, False); q = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]; e = np.minimum(q, q[-1]-q); lar = 11.1*np.sqrt(np.clip(1-np.clip(1-e/11.1, 0, 1)**2, .02, 1)); barra("casulo", X([(x, y, 18.4) for x, y in c]), 8.5, lar, "preto", 110, 44, 5., .6)
        for i, (x, y) in enumerate(D.BOTOES):
            giro("anel", [(5.1, .6), (5.5, 1.9), (6.5, 2.3), (7.1, 1.9), (7.3, .8), (7.3, -1)], -s*x, y, D.D_CASULO, "cinza", 36); L.append(luz(-s*x, y, D.D_CASULO-.7, 5.2, botao(i+6*t), dom=1.1, espalha=BOT*.40))
            if i: a = np.array(D.BOTOES[i-1]); m = (a+(x, y))/2; u = unit(np.array([-(y-a[1]), x-a[0]])); barra("nervura", X([(m[0]-u[0]*5.6, m[1]-u[1]*5.6, 9.2), (*m, 9.7), (m[0]+u[0]*5.6, m[1]+u[1]*5.6, 9.2)]), 2.2, 1.9, "preto", 12, 20, 3.2, .8)
        dentado("polegar", -s*-83.2, D.RODA_POLEGAR["y"], 16., D.RODA_POLEGAR["raio"], 6., D.RODA_POLEGAR["dentes"], ("b_yellow", "b_blue")[t])
        for i, (x, y) in enumerate(D.ROTATIVOS):
            x = -s*x; j = i if t == 0 else 3-i; giro("base", [(0, .8), (13.4, .8), (14, .2), (14, -1)], x, y, D.D_PAINEL-1.2, "preto", 44); L.append(luz(x, y, D.D_PAINEL-2.1, 12.9, led(16+j), r0=11., arco=(-1.9, 3.6), k=44))
            giro("botao", [(0, 8.6), (6.8, 8.6), (8.8, 7.8), (9.4, 6.6), (9.9, 0), (9.9, -1)], x, y, D.D_PAINEL-1.6, "preto", 24); giro("aba", [(4.4, 8.9), (6.4, 9.1), (6.9, 8.5)], x, y, D.D_PAINEL-1.6, "metal", 30); L.append(luz(x, y, D.D_PAINEL-10.4, 4.3, led(16+j), dom=.6)); barra("fenda", [(x, y+4.6, D.D_PAINEL-10.3), (x, y+9.3, D.D_PAINEL-9.4)], .7, 1.1, "white", 6, 12, 3., .3)
        for i, (x, y) in enumerate(D.LEDS): L.append(luz(-s*x, y, D.D_PAINEL-1.5, 2.3, led(i if t == 0 else 9-i)))
        for i, (x, y) in enumerate(D.LEDS_ESTADO): L.append(luz(-s*x, y, D.D_PAINEL-1.5, 2.1, led(10+i+3*t)))
        # costas: palhetas de troca e de embreagem
        chapa("palheta", X(D.PALHETA_TROCA), 62., 3., "carbon2", 5., 6); chapa("embreagem", X([(-101, -9), (-77, -13), (-71, -38), (-95, -36)]), 60., 3., "carbon2", 5., 6)
        for y0_, y1_, x_ in ((30, 10, -84), (-18, -34, -80)): barra("suporte", X([(x_+4, (y0_+y1_)/2, 59), (-52, (y0_+y1_)/2, 47)]), 3., 8., "preto", 10, 20, 5., 1.)
    torno("cubo", [(0, 0), (D.CUBO_R-1.5, 0), (D.CUBO_R, 1.5), (D.CUBO_R, 9), (30, 11), (22, 12), (22, 46), (18, 48), (0, 48)], P3(0, 0, 36), (1, 0, 0), "metal", 48); OB.append(bpy.data.objects["cubo"])
    tela = D.TELA; q = [P3(x, y, D.D_PAINEL-1.5) for x, y in ((tela[0], tela[1]), (tela[2], tela[1]), (tela[2], tela[3]), (tela[0], tela[3]))]; v0 = 1-TELA_H/TH; t = malha("wheel_display", q, [np.array([[0, 1, 2, 3]])], "display", [0], np.repeat([[-1., 0, 0]], 4, 0), np.array([(0, v0), (1, v0), (1, 1), (0, 1)]))
    rim = junta_obj("steering_rim", OB); leds = junta_obj("wheel_leds", L); o = Vector((0, F0/1000+K.Y0[0], Z0/1000))
    for a in (rim, t, leds): a.data.transform(Matrix.Translation(-o))
    u = rim.data.uv_layers[0].data; c = np.empty(len(u)*2, "f4"); u.foreach_get("uv", c); u.foreach_set("uv", c*1.35)       # fio da trama ~3 mm, como nas fotos
    rim.location = o
    for a in (t, leds): a.parent = rim
    # coluna e as duas barras de carga do hibrido na borda do cockpit
    a = math.radians(18); tubo("coluna", [(F0+q*math.cos(a), 0, Z0-q*math.sin(a)) for q in (80, 170, 300)], 20, "metal", 24); C = []
    for s in (1, -1):
        tubo("barra_carga", [(-800, s*197, 664), (-690, s*180, 668)], 7, "preto", 16)
        for i in range(8): f = -795+i*14.; b = luz(0, 0, 0, 2.4, led(20+i)); b.data.transform(Matrix.Translation(-Vector((0, F0/1000+K.Y0[0], Z0/1000)))); b.location = (-s*(197-17*(f+800)/110-0)/1000, (f-0)/1000+K.Y0[0], .6735); b.rotation_euler = (-.9, 0, 0); C.append(b)
    junta_obj("cockpit_leds", C); return rim
