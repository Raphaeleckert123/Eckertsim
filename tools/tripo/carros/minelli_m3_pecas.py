"""Minelli M3: pecas feitas por medida (rodas, suspensao, cambio, asa traseira, piloto). O corpo do Tripo entra por cima quando chegar.
Medidas e o que e estimado: docs/minelli_m3.md. f = 0 no eixo dianteiro, metros.
Uso: minelli_m3_pecas.py <saida.glb> [foto.jpg minelli_cam.npy previa.png]   (com a foto: renderiza pela camera dela)"""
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
    comeca(WB, .40); m = I.mat; m("livery", (.42, .006, .010), .28, 0, 1.); m("rim", (.78, .78, .79), .38); m("braco", (.055, .055, .06), .42, .5); m("caixa", (.16, .16, .165), .55, .6); m("suit", (.30, .02, .02), .85); m("escuro", (.014, .014, .015), .62)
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
    tube("santantonio", [(-1.535, l, h) for l, h in K.suave([(x*1000, y*1000) for x, y in ((.150, .52), (.140, .68), (.122, .80), (.085, .895), (.030, .935), (-.030, .935), (-.085, .895), (-.122, .80), (-.140, .68), (-.150, .52))], 18, False)/1000], .024, "escuro", 18)
    o = (-.900, 0, .520); piloto(o, (-1.14, .19), (-1.385, .530), (-1.330, .765), (-.66, .43), (-.20, .27), cor="suit", apoio=(-1.500, .69)); pedais(-.16, 0, .17)


def previa(foto, cam, saida, n=24):
    """Lado a lado: foto, pecas pela mesma camera e as duas misturadas."""
    from mathutils import Matrix, Vector; from PIL import Image; import minelli_cam as C
    p = np.load(cam); M = C.BASE@C.rot(p[1:4]); ax = lambda v: Vector((-v[1], v[0], v[2])); im = Image.open(foto).convert("RGB"); W, H = im.size
    sc = bpy.context.scene; w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.85, .9, .95, 1); s = bpy.data.lights.new("s", "SUN"); s.energy = 2.; s.angle = .3; so = bpy.data.objects.new("s", s); so.rotation_euler = (.5, .4, 0); sc.collection.objects.link(so)
    c = bpy.data.cameras.new("c"); co = bpy.data.objects.new("c", c); sc.collection.objects.link(co); sc.camera = co; q = ax((p[4]-WB, p[5], p[6]+RR)); q.y += I.A
    co.matrix_world = Matrix.Translation(q)@Matrix((ax(M[0]), -ax(M[1]), -ax(M[2]))).transposed().to_4x4(); c.sensor_fit = "HORIZONTAL"; c.sensor_width = 36; c.lens = p[0]*1000*36/W; c.shift_x = (W/2-646)/W; c.shift_y = (484-H/2)/W
    r = sc.render; r.engine = "CYCLES"; sc.cycles.samples = n; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 3; r.film_transparent = True; r.resolution_x, r.resolution_y = W, H; r.filepath = saida; bpy.ops.render.render(write_still=True)
    a = Image.open(saida).convert("RGBA"); lim = Image.new("RGBA", (W, H), (205, 208, 212, 255)); lim.alpha_composite(a); b = im.convert("RGBA"); a.putalpha(a.getchannel("A").point(lambda v: int(v*.6))); b.alpha_composite(a); f = Image.new("RGB", (W*2, H)); f.paste(lim.convert("RGB"), (0, 0)); f.paste(b.convert("RGB"), (W, 0)); f.save(saida)


if __name__ == "__main__":
    pecas(); saida = os.path.abspath(sys.argv[1])
    if len(sys.argv) > 4: previa(*map(os.path.abspath, sys.argv[2:5]))
    grava(saida)
