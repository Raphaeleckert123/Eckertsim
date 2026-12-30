"""Minelli M3: pecas feitas por medida (rodas, suspensao, cambio, asa traseira, piloto). O corpo do Tripo entra por cima quando chegar.
Medidas e o que e estimado: docs/minelli_m3.md. f = 0 no eixo dianteiro, metros.
Uso: minelli_m3.py <pasta com g.npz de minelli_m3_limpa.py> <saida.glb> [foto.jpg minelli_cam.npy previa.png]   (com a foto: renderiza pela camera dela)"""
import math, os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(AQUI)]
import comum as Q; from comum import *
WB, T, RF, RR = 2.49, 1.47, .2475, .2665


def perfil(a, b, esp, arco, n=26):
    """Secao de asa invertida (barriga para baixo) do bordo de ataque a ao de fuga b, em (f, z)."""
    a, b = np.array(a, float), np.array(b, float); d = b-a; c = np.linalg.norm(d); d /= c; u = np.array([-d[1], d[0]]); u *= np.sign(u[1]); x = (1-np.cos(np.linspace(0, math.pi, n)))/2
    y = 5*esp*(.2969*np.sqrt(x)-.126*x-.3516*x**2+.2843*x**3-.1015*x**4)+.0015/c*x; m = -4*arco*x*(1-x); P = lambda k: a+np.outer(x*c, d)+np.outer((m+k*y)*c, u); return np.r_[P(1)[::-1], P(-1)[1:]]


def asa(nome, S, w, mat="livery"):
    k = len(S); return obj(nome, [(p[0], l, p[1]) for l in (-w, w) for p in S], [(i, (i+1) % k, k+(i+1) % k, k+i) for i in range(k)]+[tuple(range(k)), tuple(range(k, 2*k))], mat)


def lamina(nome, a, b, r=.013, m="braco"): return tube(nome, [a, b], r, m, 14, .55)      # braco em perfil achatado


def pecas():
    comeca(WB, .40); m = I.mat; m("livery", (.42, .006, .010), .28, 0, 1.); m("rim", (.78, .78, .79), .38); m("braco", (.055, .055, .06), .42, .5); m("caixa", (.16, .16, .165), .55, .6); m("suit", (.30, .02, .02), .85); m("escuro", (.014, .014, .015), .62); m("casulo", (.020, .020, .022), .42)
    rodas(RF, RR, T, T, .200, .228, .1745, "furos", li=.60)
    for t in ("FL", "FR", "RL", "RR"):                      # porca central vermelha, como na foto
        o = bpy.data.objects["wheel_"+t]; me = o.data; me.materials.append(I.MAT["accent"]); k = len(me.materials)-1
        for p in me.polygons:
            if math.hypot(p.center.y, p.center.z) < .0265 and p.material_index == 1: p.material_index = k
    for s in (1, -1):
        e = "d" if s > 0 else "e"; L = lambda n, a, b, *k: lamina(n+e, (a[0], s*a[1], a[2]), (b[0], s*b[1], b[2]), *k)
        # frente: triangulos sobrepostos e push rod (E, so a ponta de dentro aparece na foto)
        L("f_sup_f", (.11, .17, .325), (0, .625, .345)); L("f_sup_t", (-.24, .20, .325), (-.01, .625, .345)); L("f_inf_f", (.13, .14, .150), (.01, .635, .135)); L("f_inf_t", (-.30, .17, .145), (0, .635, .135)); L("f_push", (-.02, .15, .430), (0, .60, .165), .011); L("f_dir", (.085, .20, .205), (.085, .63, .200), .009)
        plate("f_manga"+e, [(-.035, .115), (.035, .115), (.045, .24), (.03, .365), (-.03, .365), (-.045, .24)], "l", *sorted((s*.615, s*.650)), "caixa", .006); L("f_manga_b"+e, (0, .64, .200), (.085, .64, .200), .012, "caixa")
        # traseira: pontas de fora e de dentro medidas na foto (roda direita, planos l = 0,58 e 0,25)
        z = -WB; L("t_sup", (z+.124, .215, .432), (z+.045, .600, .385), .015); L("t_esc", (z-.075, .205, .400), (z+.012, .600, .368), .017); L("t_push", (z-.185, .205, .372), (z-.090, .595, .200), .012)
        L("t_inf_f", (z+.380, .235, .125), (z+.030, .615, .140)); L("t_inf_t", (z-.150, .150, .120), (z-.030, .615, .140)); tube("semieixo"+e, [(z, s*.13, RR+.005), (z, s*.62, RR)], .014, "metal", 14); tube("coifa"+e, [(z, s*.125, RR+.005), (z, s*.165, RR+.005), (z, s*.205, RR+.004)], [.050, .042, .026], "rubber", 18)
        plate("t_manga"+e, [(z-.05, .125), (z+.05, .125), (z+.06, .27), (z+.045, .40), (z-.02, .40), (z-.06, .27)], "l", *sorted((s*.600, s*.632)), "caixa", .006)
    # caixa seca de aluminio, cambio e suporte da asa (forma E)
    z = -WB; tube("caixa_seca", [(z+.33, 0, .245), (z+.12, 0, .250), (z+.06, 0, .255)], [.185, .165, .135], "caixa", 28); plate("cambio", [(z+.08, .13), (z-.33, .15), (z-.36, .20), (z-.36, .32), (z-.10, .385), (z+.08, .39)], "l", -.115, .115, "caixa", .018)
    for s in (1, -1): plate("pilar%d" % s, [(z-.24, .33), (z-.35, .30), (z-.565, .485), (z-.500, .530)], "l", s*.060-.004, s*.060+.004, "escuro", .001)
    plate("macaco", [(z-.36, .19), (z-.42, .19), (z-.42, .23), (z-.36, .23)], "l", -.05, .05, "metal", .004)
    # asa traseira: placas pelo contorno da foto; perfil (E) dentro da altura e do comprimento medidos
    P = K.rnd([(-2.900, .800), (-3.137, .821), (-3.157, .673), (-3.176, .398), (-3.008, .380), (-2.862, .364), (-2.843, .392), (-2.850, .457), (-2.890, .587), (-2.915, .722)], .016, 5)
    for s in (1, -1): plate("placa_t%d" % s, [tuple(p) for p in P], "l", s*.456-.002, s*.456+.002, "livery", .001)
    asa("asa_t1", perfil((-2.900, .430), (-3.150, .630), .15, .20), .455); asa("asa_t2", perfil((-2.985, .675), (-3.143, .790), .13, .13), .455)
    o = (-1.000, 0, .565); piloto(o, (-1.17, .19), (-1.420, .545), (-1.365, .790), (-.66, .43), (-.20, .27), cor="suit", apoio=(-1.510, .72)); pedais(-.16, 0, .17)


def frente(D):
    """Bico novo a partir do corte do corpo, asa dianteira e casulo. Referencia: carro da mesma categoria no grid (nobresdogrid.com.br), que nao esta identificado como M3. Tudo (E)."""
    g = np.load(D+"g.npz"); V, F = g["V"]/1000, g["F"]; f0 = V[:, 0].max(); p = V[abs(V[:, 0]-f0) < 1e-5][:, 1:]; c = np.array([0, (p[:, 1].min()+p[:, 1].max())/2]); d = p-c; an = np.arctan2(d[:, 1], d[:, 0]); r = np.hypot(*d.T); n = 128; t = np.linspace(-math.pi, math.pi, n, endpoint=False); o = np.argsort(an); R = np.interp(t, an[o], r[o], period=2*math.pi); R = (R+R[(n//2-np.arange(n)) % n])/2
    S0 = c+np.stack([np.cos(t), np.sin(t)], 1)*R[:, None]; topo, base = S0[:, 1].max(), S0[:, 1].min(); cs, sn = np.cos(t), np.sin(t); e = 2.5; q = (abs(cs)**e+abs(sn)**e)**(-1/e); U = []
    f1 = .845; X = np.r_[0, np.linspace(.03, .80, 14), .88, .94, .975, 1.]
    for x in X:                                          # x: do corte a ponta; o topo segue a queda do corpo e a ponta fecha redonda
        w = x*x*(3-2*x); fecha = math.sqrt(max(0, 1-max(0, (x-.72)/.28)**2.2)); hz = .055*fecha+.002; hl = .150*fecha+.004; zc = .185-.010*x; alvo = np.stack([q*cs*hl, zc+q*sn*hz], 1)
        alvo_l = np.stack([q*cs*.165, zc+q*sn*.060], 1) if x < .72 else alvo; S = S0*(1-w)+alvo_l*w; S = S if x < .72 else S0*(1-w)*fecha+np.array([0, zc])*(1-w)*(1-fecha)+alvo*w; U.append(np.c_[np.full(n, f0+(f1-f0)*x), S])
    m = len(U); obj("bico", [tuple(v) for s in U for v in s], [(i*n+j, i*n+(j+1) % n, (i+1)*n+(j+1) % n, (i+1)*n+j) for i in range(m-1) for j in range(n)]+[tuple(range((m-1)*n, m*n))], "livery"); print("bico: corte", f0, "topo", topo.round(3), "base", base.round(3))
    asa("asa_d1", perfil((.800, .088), (.590, .128), .11, .08), .640, "white")
    for s in (1, -1):
        S = perfil((.585, .142), (.505, .185), .10, .10); k = len(S); obj("flap_d%d" % s, [(p[0], l, p[1]) for l in (s*.21, s*.640) for p in S], [(i, (i+1) % k, k+(i+1) % k, k+i) for i in range(k)]+[tuple(range(k)), tuple(range(k, 2*k))], "white")
        plate("placa_d%d" % s, [(.815, .050), (.815, .085), (.500, .205), (.475, .205), (.475, .060), (.510, .050)], "l", s*.642-.002, s*.642+.002, "escuro", .001)
    N = [(.30, .085, .115, .300), (.12, .165, .062, .350), (-.05, .200, .050, .430), (-.30, .218, .048, .460), (-.60, .235, .046, .450), (-.97, .245, .045, .420)]; N = np.array(N); x = np.linspace(.30, -.97, 40); N = np.c_[x, [np.interp(-x, -N[:, 0], N[:, k]) for k in (1, 2, 3)][0], np.interp(-x, -N[:, 0], N[:, 2]), np.interp(-x, -N[:, 0], N[:, 3])]; N[:, 1:] = np.apply_along_axis(lambda c: np.convolve(np.pad(c, 3, "edge"), np.ones(7)/7, "valid"), 0, N[:, 1:]); V = []; k = 64      # casulo: tubo de cantos redondos entre o corpo e o chao
    for a, w, b, h in N:
        for y in np.linspace(0, 2*math.pi, k, endpoint=False): cy, sy = math.cos(y), math.sin(y); V.append((a, w*math.copysign(abs(cy)**.30, cy), (b+h)/2+(h-b)/2*math.copysign(abs(sy)**.42, sy)))
    obj("casulo", V, [(i*k+j, i*k+(j+1) % k, (i+1)*k+(j+1) % k, (i+1)*k+j) for i in range(len(N)-1) for j in range(k)]+[tuple(range(k)), tuple(range(len(V)-k, len(V)))], "casulo")
    for s in (1, -1): plate("suporte_d%d" % s, [(.775, .100), (.600, .135), (.560, .240), (.700, .215)], "l", s*.085-.005, s*.085+.005, "escuro", .002)      # prendem a asa ao bico
    plate("assoalho", [(-.60, .30), (-.52, .655), (-1.50, .640), (-2.08, .625), (-2.08, -.625), (-1.50, -.640), (-.52, -.655), (-.60, -.30)], "z", .036, .046, "escuro", .001)


def tripo(D, alvo=140000):
    import tintas as TT; g = np.load(D+"g.npz"); V, F, cor = TT.corta(g["V"].astype(float), g["F"], g["cls"], 2); return corpo(V, F, cor, ["escuro", "livery"], alvo)


def previa(foto, cam, saida, n=16):
    """Lado a lado: foto, pecas pela mesma camera e as duas misturadas."""
    from mathutils import Matrix, Vector; from PIL import Image; import minelli_cam as C
    p = np.load(cam); M = C.BASE@C.rot(p[1:4]); ax = lambda v: Vector((-v[1], v[0], v[2])); im = Image.open(foto).convert("RGB"); W, H = im.size
    sc = bpy.context.scene; w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.85, .9, .95, 1); s = bpy.data.lights.new("s", "SUN"); s.energy = 2.; s.angle = .3; so = bpy.data.objects.new("s", s); so.rotation_euler = (.5, .4, 0); sc.collection.objects.link(so)
    c = bpy.data.cameras.new("c"); co = bpy.data.objects.new("c", c); sc.collection.objects.link(co); sc.camera = co; q = ax((p[4]-WB, p[5], p[6]+RR)); q.y += I.A
    co.matrix_world = Matrix.Translation(q)@Matrix((ax(M[0]), -ax(M[1]), -ax(M[2]))).transposed().to_4x4(); c.sensor_fit = "HORIZONTAL"; c.sensor_width = 36; c.lens = p[0]*1000*36/W; c.shift_x = (W/2-646)/W; c.shift_y = (484-H/2)/W
    r = sc.render; r.engine = "CYCLES"; sc.cycles.samples = n; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 3; r.film_transparent = True; r.resolution_x, r.resolution_y = W, H; r.filepath = saida; bpy.ops.render.render(write_still=True)
    a = Image.open(saida).convert("RGBA"); lim = Image.new("RGBA", (W, H), (205, 208, 212, 255)); lim.alpha_composite(a); b = im.convert("RGBA"); a.putalpha(a.getchannel("A").point(lambda v: int(v*.6))); b.alpha_composite(a); f = Image.new("RGB", (W*2, H)); f.paste(lim.convert("RGB"), (0, 0)); f.paste(b.convert("RGB"), (W, 0)); f.save(saida)


if __name__ == "__main__":
    D = sys.argv[1].rstrip("/")+"/"; pecas(); frente(D); tripo(D); saida = os.path.abspath(sys.argv[2])
    if len(sys.argv) > 5: previa(*map(os.path.abspath, sys.argv[3:6]))
    grava(saida)
