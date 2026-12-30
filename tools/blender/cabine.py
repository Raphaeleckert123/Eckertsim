"""Interior da cabine do IR-18: forro, espumas, coluna, comandos, pernas, cintos, bracos e luvas. mm, eixos (f, l, z) de painel.py.
A borda vem da abertura modelada; o que fica dentro (espumas, comandos, corpo) e estimado pelas onboards, sem folha de medidas.
O jogo move os bracos: manga_* gira no ombro, ante_* no cotovelo, luva_* e filha do volante e punho_* marca o pulso."""
import math
import bpy, numpy as np
from mathutils import Matrix, Vector
import painel as K
from painel import *

F0, Z0 = -860., 640.                                              # eixo do volante (volante.py)
OMB, COT = np.array([-1345., 196., 575.]), np.array([-1130., 226., 432.])
PUL = (158., -40., -66.)                                          # pulso no referencial do volante: x para fora, y para cima, d para a frente
passo = lambda t: t*t*(3-2*t)
no = lambda p: Vector((-p[1]/1000, p[0]/1000+K.Y0[0], p[2]/1000))


def forro(P):
    """Casca que nasce por baixo da borda da abertura, desce ate o assoalho e avanca para os pes."""
    d = np.linalg.norm(np.diff(np.concatenate([P, P[:1]]), axis=0), axis=1); s = np.r_[0, np.cumsum(d)]; k = 220; q = np.linspace(0, s[-1], k, endpoint=False); C = np.concatenate([P, P[:1]]); P = np.stack([np.interp(q, s, C[:, i]) for i in range(3)], 1)
    c = np.array([-1150., 0]); fora = P[:, :2]-c; fora /= np.linalg.norm(fora, axis=1)[:, None]; R = []
    for t in np.r_[0, .015, .04, np.linspace(.08, 1, 26)]:
        a = passo(min(t/.45, 1)); m = P.copy(); m[:, :2] += fora*3.*min(t/.015, 1); fr = np.clip((P[:, 0]+960)/218, 0, 1); m[:, 0] += a*400*passo(fr); alvo = 150+80*(1-passo(fr)); m[:, 1] = P[:, 1]*(1-a*(1-np.minimum(1, alvo/np.maximum(abs(P[:, 1]), 1)))); m[:, 2] = (P[:, 2]-3)*(1-t)+228*t; R.append(m)
    base = R[-1]; R += [np.c_[base[:, :2]*u+np.array([-900., 0])*(1-u), np.full(k, 228-10*(1-u))] for u in (.93, .6, .3, .02)]
    G = np.array(R); n = len(G); F = grid_faces(n, k, True); V = G.reshape(-1, 3); g = np.cross(V[F[:, 2]]-V[F[:, 0]], V[F[:, 3]]-V[F[:, 1]]); g *= np.sign(((np.array([-1000., 0, 480])-V[F].mean(1))*g).sum(1))[:, None]; N = np.zeros_like(V)
    for i in range(4): np.add.at(N, F[:, i], g)
    v = np.r_[0, np.cumsum(np.linalg.norm(np.diff(G, axis=0), axis=2).mean(1))]; return malha("cabine_forro", V, [F], "carbon", [0], unit(N), np.stack([np.tile(q, n), np.repeat(v, k)], 1)/15.)


def interior(P):
    forro(P); E = P[P[:, 1] > 60]; E = E[np.argsort(E[:, 0])]; bl = lambda f: float(np.interp(f, E[:, 0], E[:, 1])); bz = lambda f: float(np.interp(f, E[:, 0], E[:, 2]))
    peca = lambda n, S, m: painel(n, S, None, (), 0, (m,))
    for s in (1, -1):                                             # espuma ao lado dos ombros e apoio de joelho
        ff = (-1150, -1230, -1330, -1440, -1550); peca("espuma_l", varre([(f, s*(bl(f)-19), bz(f)-44) for f in ff], [9, 17, 19, 19, 17], [16, 32, 37, 38, 36], (0, 1, 0), 60, 44, 3.4, 12.), "espuma")
        peca("espuma_j", varre([(f, s*w, z) for f, w, z in ((-690, 178, 520), (-780, 200, 520), (-880, 214, 512))], 13, [34, 44, 34], (0, 1, 0), 40, 40, 3.2, 10.), "espuma")
    a = math.radians(18); L = lambda q, x=0., y=0.: (F0+q*math.cos(a)+y*math.sin(a), -x, Z0-q*math.sin(a)+y*math.cos(a))     # direcao da coluna
    tubo("coluna_tubo", [L(78), L(330)], 24, "carbon", 28); torno("coluna_anel", [(30, 0), (34, 3), (34, 20), (30, 23), (24, 23)], L(96), np.subtract(L(1), L(0)), "metal", 40); peca("travessa", varre([(-655, 182, 588), (-655, 90, 566), (-655, 0, 556), (-655, -90, 566), (-655, -182, 588)], 26, 17, (1, 0, 0), 60, 32, 3.), "carbon")
    tubo("chicote", suave([L(92, 14, 22), L(150, 30, 34), (-690, -95, 610), (-672, -172, 600)], 10, False), 5.5, "preto", 12); tubo("chicote2", suave([L(92, -14, 22), L(150, -34, 30), (-700, 90, 606), (-676, 172, 598)], 10, False), 4, "b_grey", 10)
    # lado esquerdo: alavancas das barras dianteira e traseira; lado direito: chave geral, extintor e radio
    y = lambda f: bl(f)-10; z0 = bz(-960)-66; peca("caixa_b", varre([(-905, y(-905), z0), (-1040, y(-1040), z0)], 10, 24, (0, 1, 0), 24, 32, 5., 4.), "preto")
    for f, c in ((-945, "b_red"), (-995, "b_blue")): p = np.array([f, y(f)-9, z0]); tubo("alav", [p, p+(6, -16, 20), p+(14, -22, 44)], 3.4, "metal", 14); torno("alav_p", [(0, 15), (5, 14), (7.5, 10), (7.5, 2), (5, 0), (0, 0)], p+(13, -21.5, 40), (.3, -.15, 1), c, 24)
    peca("caixa_e", varre([(-900, -y(-900), z0), (-1040, -y(-1040), z0)], 10, 26, (0, 1, 0), 24, 32, 5., 4.), "preto"); w = (0, 1., 0)
    p = np.array([-930., -y(-930)+10, z0]); torno("extintor", [(0, 9), (9, 8.5), (11, 6), (11, 0)], p, w, "b_red", 32); torno("extintor_a", [(12.5, 0), (13, 2.5), (15.5, 2.5), (16, 0)], p, w, "b_yellow", 36)
    for f, c in ((-972, "metal"), (-998, "metal"), (-1022, "b_green")): p = np.array([f, -y(f)+10, z0]); torno("porca", [(0, 3), (5, 3), (5.6, 0)], p, w, "metal", 6); tubo("chave", [p, p+(3, 14, 5)], 2.4, c, 12)


def corpo_piloto(T):
    """Pernas, cinto de seis pontas e fivela sobre o tronco T. Devolve pecas para juntar em 'piloto'."""
    ob = []; na = lambda Q: T.inv([(f, l, 1000) for f, l in Q], (1, 1, 0), T.N[..., 2] > .2)
    for s in (1, -1):
        q = suave([(-1075, s*92, 330), (-940, s*106, 392), (-780, s*118, 452), (-660, s*116, 462), (-540, s*104, 424), (-420, s*88, 362), (-350, s*82, 330)], 12, False); u = np.linspace(0, 1, len(q)); ob.append(tubo("perna", q, np.interp(u, (0, .3, .52, .6, .8, 1), (84, 78, 68, 64, 56, 44)), "suit", 30))
        ob.append(tubo("bota", [(-372, s*82, 326), (-330, s*80, 330), (-300, s*78, 372), (-290, s*78, 410)], [46, 44, 38, 30], "preto", 22))
        ob += [fita("cinto_o", T, na([(-1425, s*96), (-1330, s*90), (-1230, s*74), (-1120, s*48), (-1052, s*24)]), 50, mat="cinta"), fita("cinto_q", T, na([(-1052, s*26), (-1046, s*90), (-1070, s*150)]), 46, mat="cinta")]
        P, N = T.at(na([(-1205, s*69)])); ob.append(painel("regulador", varre([P[0]+4*N[0]+(-14, 0, -5), P[0]+4*N[0]+(14, 0, 5)], 30, 3.5, (0, 1, 0), 16, 28, 5., 2.), None, (), 0, ("metal",)))
    P, N = T.at(na([(-1046, 0)])); ob.append(torno("fivela", [(0, 15), (13, 14.5), (17, 12), (20, 11), (30, 10), (33, 7), (33, -4)], P[0], N[0], "metal", 40)); ob.append(torno("fivela_t", [(0, 17), (11, 16.5), (13, 14.5)], P[0], N[0], "b_red", 32)); return ob


def bracos(rim):
    o = Vector((0, F0/1000+K.Y0[0], Z0/1000))
    for s, t in ((1, "L"), (-1, "R")):
        X = lambda Q: [np.array([F0+d, s*x, Z0+y]) for x, y, d in Q]; om, co, pu = OMB*(1, s, 1), COT*(1, s, 1), X([PUL])[0]
        for nome, a, b, r, dobra in (("manga_"+t, om, co, (64, 61, 55, 51, 49), 3.), ("ante_"+t, co, pu, (49, 50, 45, 37, 32), 1.4)):   # tecido com dobras leves; ponta arredondada na junta
            n = 46; u = np.linspace(-.12 if nome[0] == "a" else -.06, 1.05, n); r_ = np.interp(u, np.linspace(0, 1, 5), r)+dobra*(.45*np.sin(u*23+s)+.35*np.sin(u*41+2*s)+.25*np.sin(u*67))*np.sin(np.pi*np.clip(u, 0, 1)); r_ *= np.sqrt(np.clip((u-u[0])/.12+.02, 0, 1)); m = tubo(nome, a+(b-a)*u[:, None], r_, "suit", 30); m.data.transform(Matrix.Translation(-no(a))); m.location = no(a)
        L = []; pec = lambda S, m: L.append(painel("l", S, None, (), 0, (m,)))
        L.append(tubo("punho", X([(159, -47, -78), (158, -36, -58), (156, -24, -38)]), [35, 37, 33], "luva2", 28)); pec(varre(X([(157, -32, -52), (157, -14, -24), (157, 3, 2), (153, 11, 24)]), [17, 31, 41, 38], [12, 16, 15, 12], (0, 0, 1), 40, 40, 2.5, 10.), "luva")
        for i, (y, e) in enumerate(((39, 9.6), (19, 10.2), (-1, 10), (-20, 8.8))):                                        # quatro dedos por tras do aro
            cx = np.interp(y, (-36, -12, 14, 40), (128.6, 134.6, 135.4, 131)); L.append(tubo("dedo", suave(X([(cx+19, y-2, 16), (cx+17, y, 34), (cx+2, y+1, 45), (cx-17, y+1, 40), (cx-24, y+1, 24), (cx-20, y, 11)]), 3, False), np.interp(np.linspace(0, 1, len(suave(X([(cx+19, y-2, 16), (cx+17, y, 34), (cx+2, y+1, 45), (cx-17, y+1, 40), (cx-24, y+1, 24), (cx-20, y, 11)]), 3, False))), (0, .5, .9, 1), (e+1, e, e-1, e*.45)), "luva", 18))
        q = suave(X([(152, -14, -14), (149, 12, -12), (139, 34, -8), (127, 50, -5), (119, 57, -2)]), 3, False); L.append(tubo("polegar", q, np.interp(np.linspace(0, 1, len(q)), (0, .3, .85, 1), (15, 13, 10.5, 5)), "luva", 20))
        g = junta_obj("luva_"+t, L); g.data.transform(Matrix.Translation(-o)); g.parent = rim; e = bpy.data.objects.new("punho_"+t, None); bpy.context.collection.objects.link(e); e.location = no(pu)-o; e.parent = rim


def extras(itens, alvo=None):
    """Pecas soltas da cabine de corrida, presas na face do painel: radio, caixa de fusiveis, regulagem de freio, luzes de aviso e extintor. Formas genericas, sem marca. itens = [(peca, f, l, z)], f = face do painel (m); chao do extintor: f, l, z da barriga do cilindro."""
    import math, ir18 as I; from ir18 import tube, plate
    for n_, a in (("aluminio", ((.42, .43, .45), .38, .85)), ("b_red", ((.75, .02, .02), .38)), ("b_green", ((.02, .50, .08), .38)), ("b_blue", ((.02, .16, .75), .38)), ("b_yellow", ((.85, .62, .02), .38)), ("caixa_p", ((.020, .020, .022), .48)), ("metal", ((.55, .56, .58), .28, 1.)), ("extintor", ((.55, .012, .012), .28, 0, 1.)), ("led_v", ((.05, .80, .12), .4, 0, 0, 1, .55)), ("led_a", ((.95, .42, .02), .4, 0, 0, 1, .55))):
        if n_ not in I.MAT: I.mat(n_, *a)
    bot = lambda f, l, z, r, a, m, k=20: tube("ext", [(f+.004, l, z), (f-a, l, z)], r, m, k)
    def chapa(f, l, z, w, h, d, m="caixa_p"): plate("ext", [(f+.03, z-h/2), (f-d, z-h/2), (f-d, z+h/2), (f+.03, z+h/2)], "l", l-w/2, l+w/2, m, .003); [bot(f-d, l+a*(w/2-.007), z+b*(h/2-.007), .0028, .0016, "metal", 8) for a in (1, -1) for b in (1, -1)]
    for p, f, l, z in itens:
        if p == "radio":                                 # caixa com dois botoes, visor aceso e fio enrolado do microfone
            chapa(f, l, z, .125, .058, .026); g = f-.026; bot(g, l+.040, z+.004, .0105, .013, "aluminio", 24); bot(g, l+.040, z+.004, .0065, .016, "caixa_p", 16); bot(g, l-.046, z+.012, .007, .009, "aluminio", 20); plate("ext", [(g+.002, z-.001), (g-.0012, z-.001), (g-.0012, z+.019), (g+.002, z+.019)], "l", l-.032, l+.020, "led_a", 0)
            for i in range(4): bot(g, l-.027+i*.014, z-.015, .0042, .003, "aluminio", 10)
            c = [(g-.010-.012*math.sin(a := i*.9)-.0*i, l-.046+.010*math.cos(a)-.0004*i, z-.022-.0016*i) for i in range(70)]; tube("ext", [(g, l-.046, z-.018)]+c, .0024, "caixa_p", 6)
        elif p == "fusiveis":                            # tres fileiras de fusiveis coloridos e quatro reles
            chapa(f, l, z, .115, .080, .016, "aluminio"); g = f-.016; cor = ("b_red", "b_yellow", "b_blue", "b_green", "b_red", "b_blue", "b_yellow")
            for j in range(2):
                for i in range(7): a, b = l-.042+i*.014, z+.024-j*.022; plate("ext", [(g+.002, b-.007), (g-.007, b-.007), (g-.007, b+.007), (g+.002, b+.007)], "l", a-.0045, a+.0045, cor[(i+3*j) % 7], .0008)
            for i in range(4): a = l-.036+i*.024; plate("ext", [(g+.002, z-.033), (g-.014, z-.033), (g-.014, z-.013), (g+.002, z-.013)], "l", a-.010, a+.010, "caixa_p", .0015)
        elif p == "freio":                               # botao que muda o freio entre a frente e a traseira, com o cabo
            chapa(f, l, z, .050, .050, .006, "aluminio"); bot(f-.006, l, z, .0165, .022, "b_red", 10); bot(f-.028, l, z, .0060, .003, "metal", 14); tube("ext", [(f+.004, l, z-.016), (f-.014, l, z-.030), (f-.012, l+.004, z-.070), (f+.02, l+.012, z-.13)], .0042, "caixa_p", 10)
        elif p == "luzes":                               # avisos de oleo, agua, carga, bomba e combustivel
            chapa(f, l, z, .150, .030, .008)
            for i, m in enumerate(("led_v", "led_v", "led_a", "led_v", "led_a")): a = l-.056+i*.028; bot(f-.008, a, z, .0085, .004, "aluminio", 20); bot(f-.008, a, z, .0060, .006, m, 16)
        elif p == "extintor":                            # deitado de lado a lado, com duas cintas e o gatilho
            r = .055; q = l; w = .15; z += r+.006; tube("extintor", [(f, q-w-.014, z), (f, q-w-.006, z), (f, q-w+.012, z), (f, q+w-.03, z), (f, q+w-.008, z), (f, q+w+.006, z)], [.030, .046, r, r, .040, .020], "extintor", 32); tube("ext", [(f, q+w, z), (f, q+w+.030, z)], .014, "metal", 18); plate("ext", [(f-.012, z+.008), (f+.055, z+.030), (f+.055, z+.038), (f-.012, z+.020)], "l", q+w+.010, q+w+.024, "caixa_p", .002); bot(f-.010, q+w+.017, z-.006, .010, .010, "aluminio", 18)
            for a in (-.075, .06): tube("ext", [(f, q+a-.011, z), (f, q+a+.011, z)], r+.0025, "aluminio", 32); plate("ext", [(f-.045, z-r-.008), (f+.045, z-r-.008), (f+.040, z-r+.016), (f-.040, z-r+.016)], "l", q+a-.011, q+a+.011, "aluminio", .001)
