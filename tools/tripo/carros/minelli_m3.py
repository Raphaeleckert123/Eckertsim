"""Minelli M3: pecas feitas por medida (rodas, suspensao, cambio, asa traseira, piloto). O corpo do Tripo entra por cima quando chegar.
Medidas e o que e estimado: docs/minelli_m3.md. f = 0 no eixo dianteiro, metros.
Uso: minelli_m3.py <pasta com g.npz de minelli_m3_limpa.py> <saida.glb> [foto.jpg minelli_cam.npy previa.png]   (com a foto: renderiza pela camera dela)"""
import math, os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(AQUI)]
import comum as Q; from comum import *; import bmesh
WB, T, RF, RR = 2.49, 1.47, .2475, .2665


def perfil(a, b, esp, arco, n=26):
    """Secao de asa invertida (barriga para baixo) do bordo de ataque a ao de fuga b, em (f, z)."""
    a, b = np.array(a, float), np.array(b, float); d = b-a; c = np.linalg.norm(d); d /= c; u = np.array([-d[1], d[0]]); u *= np.sign(u[1]); x = (1-np.cos(np.linspace(0, math.pi, n)))/2
    y = 5*esp*(.2969*np.sqrt(x)-.126*x-.3516*x**2+.2843*x**3-.1015*x**4)+.0015/c*x; m = -4*arco*x*(1-x); P = lambda k: a+np.outer(x*c, d)+np.outer((m+k*y)*c, u); return np.r_[P(1)[::-1], P(-1)[1:]]


def asa(nome, S, w, mat="livery"):
    k = len(S); return obj(nome, [(p[0], l, p[1]) for l in (-w, w) for p in S], [(i, (i+1) % k, k+(i+1) % k, k+i) for i in range(k)]+[tuple(range(k)), tuple(range(k, 2*k))], mat)


def lamina(nome, a, b, r=.013, m="braco"): return tube(nome, [a, b], r, m, 14, .55)      # braco em perfil achatado


AZUL = "azul" in sys.argv; ASA = "preto_b" if AZUL else "livery"      # pintura do carro azul no 2: asas e rodas pretas


def decalque(nome, alvo, faces, c, r, u, e, mat="branco", passo=.012, alt=.0015):
    """Desenho chapado colado na carroceria. faces: poligonos 2D (x, y) em m; c centro, r direita e u para cima do desenho, e sentido da projecao, em (f, l, z)."""
    from mathutils import Vector; from mathutils.bvhtree import BVHTree
    c, r, u, e = [np.array(v, float) for v in (c, r, u, e)]; e /= np.linalg.norm(e); u -= e*(u@e); u /= np.linalg.norm(u); B = BVHTree.FromObject(alvo, bpy.context.evaluated_depsgraph_get()); g = lambda p: Vector((-p[1], p[0], p[2])); bm = bmesh.new()
    for F in faces: bm.faces.new([bm.verts.new((x, y, 0)) for x, y in F])
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); a = [v.co[k] for v in bm.verts for k in (0, 1)]
    for k in (0, 1):
        for x in np.arange(math.ceil(min(a[k::2])/passo), max(a[k::2])/passo): n = [0, 0, 0]; n[k] = 1; bmesh.ops.bisect_plane(bm, geom=bm.verts[:]+bm.edges[:]+bm.faces[:], plane_co=[x*passo*q for q in n], plane_no=n)
    for v in bm.verts:
        q = c+r*v.co.x+u*v.co.y-e*.15; h, n, _, _ = B.ray_cast(g(q)+Vector((0, I.A, 0)), g(e), .4)
        if h is None: raise RuntimeError("decalque fora da carroceria: "+nome)
        v.co = h+(n if n.dot(g(e)) < 0 else -n)*alt
    me = bpy.data.meshes.new(nome); bm.to_mesh(me); bm.free(); me.materials.append(I.MAT[mat]); me.shade_smooth()
    if me.polygons[0].normal.dot(g(e)) > 0: me.flip_normals()
    o = bpy.data.objects.new(nome, me); bpy.context.collection.objects.link(o); return o


def numero(txt, w, h):
    """Contorno do numero em triangulos 2D, centrado, na caixa w x h."""
    t = bpy.data.curves.new("n", "FONT"); t.body = txt; t.font = bpy.data.fonts.load("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"); t.resolution_u = 6; o = bpy.data.objects.new("n", t); bpy.context.collection.objects.link(o); bpy.context.view_layer.update()
    me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); V = np.array([v.co[:2] for v in me.vertices]); a, b = V.min(0), V.max(0); V = (V-(a+b)/2)/(b-a)*[w, h]; F = [[tuple(V[k]) for k in q.vertices] for q in me.polygons]; bpy.data.objects.remove(o); return F


def pintura_azul():
    """Faixas e numero 2 medidos na foto de frente; marcas de patrocinio ficam de fora."""
    bico = bpy.data.objects["bico"]; y = -.13; F = []
    for k in range(8): e = .058-.0055*k; F.append([(-.078, -y-0), (.078, -y-0), (.078, -y+e), (-.078, -y+e)]); y -= e+.012+.001*k
    decalque("faixas", bico, F, (0, 0, .6), (0, 1, 0), (-1, 0, 0), (0, 0, -1)); decalque("num", bico, numero("2", .150, .245), (.142, 0, .45), (0, 1, 0), (-1, 0, 0), (0, 0, -1))
    for s in (1, -1): decalque("num_t%d" % s, bpy.data.objects["placa_t%d" % s], numero("2", .13, .19), (-3.02, s*.456, .69), (-s, 0, 0), (0, 0, 1), (0, -s, 0))


def pecas():
    comeca(WB, .40); m = I.mat; m("livery", (.006, .045, .52) if AZUL else (.42, .006, .010), .28, 0, 1.); m("rim", *(((.02, .02, .022), .35) if AZUL else ((.78, .78, .79), .38))); m("branco", (.86, .87, .88), .32, 0, 1.); m("braco", (.055, .055, .06), .42, .5); m("caixa", (.16, .16, .165), .55, .6); m("suit", (.02, .02, .025) if AZUL else (.30, .02, .02), .85); m("escuro", (.014, .014, .015), .62); m("preto_b", (.012, .012, .013), .18, 0, 1.); m("casulo", (.020, .020, .022), .42)
    rodas(RF, RR, T, T, .200, .228, .1745, "furos", li=.60)
    for t in ("FL", "FR", "RL", "RR"):                      # porca central vermelha, como na foto
        o = bpy.data.objects["wheel_"+t]; me = o.data; me.materials.append(I.MAT["accent"]); k = len(me.materials)-1
        for p in me.polygons:
            if math.hypot(p.center.y, p.center.z) < .0265 and p.material_index == 1: p.material_index = k
    for s in (1, -1):
        e = "d" if s > 0 else "e"; L = lambda n, a, b, *k: lamina(n+e, (a[0], s*a[1], a[2]), (b[0], s*b[1], b[2]), *k)
        # frente: triangulos sobrepostos e push rod (E, so a ponta de dentro aparece na foto)
        L("f_sup_f", (.16, .125, .285), (0, .625, .345)); L("f_sup_t", (-.36, .185, .320), (-.01, .625, .345)); L("f_inf_f", (.20, .100, .135), (.01, .635, .135)); L("f_inf_t", (-.38, .165, .095), (0, .635, .135))
        L("f_push", (-.09, .140, .425), (0, .60, .165), .012); L("f_dir", (.095, .115, .215), (.085, .63, .200), .009); tube("f_push_b"+e, [(-.095, s*.135, .428), (-.082, s*.172, .404)], .016, "metal", 14)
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
    for s in (1, -1): plate("placa_t%d" % s, [tuple(p) for p in P], "l", s*.456-.002, s*.456+.002, ASA, .001)
    asa("asa_t1", perfil((-2.900, .430), (-3.150, .630), .15, .20), .455, ASA); asa("asa_t2", perfil((-2.985, .675), (-3.143, .790), .13, .13), .455, ASA)
    o = (-1.000, 0, .565); piloto(o, (-1.17, .19), (-1.420, .545), (-1.365, .790), (-.66, .43), (-.20, .27), cor="suit", apoio=(-1.510, .72)); pedais(-.16, 0, .17)


def frente(D):
    """Bico, asa dianteira e casulo. Medidas do carro azul no 2 (fotos do Raphael), pela camera da foto de frente resolvida pelos quatro pneus (minelli_azul_cam.py); meia largura do bico 12 a 13 cm. As alturas de baixo sao (E)."""
    f0 = np.load(D+"g.npz")["V"][:, 0].max()/1000; topo, base = .658, .310; c = np.array([0, (topo+base)/2]); n = 160; t = np.linspace(-math.pi, math.pi, n, endpoint=False); cs, sn = np.cos(t), np.sin(t)
    p = [(.208+.026*math.cos(a), .625+.030*math.sin(a)) for a in np.linspace(0, math.pi/2, 9)]+[(x, .655+.003*(1-(x/.208)**2)) for x in np.linspace(.19, 0, 9)]; p = [(.10, base), (.18, base), (.216, .318), (.234, .345)]+[(.234, z) for z in np.linspace(.37, .62, 9)]+p; p = np.array([(-x, z) for x, z in p[::-1]]+[(0, base)]+p)-c      # secao do casco no corte, a mesma da parede do cockpit
    an = np.arctan2(p[:, 1], p[:, 0]); o = np.argsort(an); S0 = c+np.stack([cs, sn], 1)*np.interp(t, an[o], np.hypot(*p.T)[o], period=2*math.pi)[:, None]
    #      f, meia largura em cima, embaixo, topo, base
    M = np.array([(f0, .190, .212, topo, base), (-.50, .172, .196, .590, .345), (-.25, .155, .172, .540, .315), (0, .142, .153, .474, .275), (.35, .126, .133, .376, .195), (.60, .118, .123, .272, .140), (.725, .112, .117, .215, .118)]); x = -np.linspace(-M[0, 0], -M[-1, 0], 70); T = I.pchip(M[:, 0], M, x); U = []
    def secao(wt, wb, zt, zb, e=6.5): q = (abs(cs)**e+abs(sn)**e)**(-1/e); u = q*sn; return np.stack([q*cs*(wb+(wt-wb)*(u+1)/2), (zt+zb)/2+u*(zt-zb)/2+.010*(1-(q*cs)**2)*(u > 0)*u], 1)      # caixa de cantos redondos com o topo levemente abaulado
    for k, (a, wt, wb, zt, zb) in enumerate(T): w = np.clip((a-f0)/.26, 0, 1); w = w*w*(3-2*w); U.append(np.c_[np.full(n, a), S0*(1-w)+secao(wt, wb, zt, zb)*w])
    _, wt, wb, zt, zb = T[-1]
    for u in np.linspace(.12, 1, 9): h = 1-(1-math.sqrt(1-u*u*.98)); s = secao(wt*(.80+.20*h), wb*(.80+.20*h), zb+(zt-zb)*(.30+.70*h), zb+(zt-zb)*.10*(1-h), 6.5-2*u); U.append(np.c_[np.full(n, T[-1, 0]+.030*u), s])
    m = len(U); obj("bico", [tuple(v) for s in U for v in s], [(i*n+j, i*n+(j+1) % n, (i+1)*n+(j+1) % n, (i+1)*n+j) for i in range(m-1) for j in range(n)]+[tuple(range((m-1)*n, m*n))], "livery")
    c = lambda x, *y: I.pchip(-np.array(x), np.array(y).T, -a); a = np.linspace(f0, -1.63, 60); k = 14      # parede lisa do cockpit por fora do corpo do Tripo, com a borda da boca arredondada
    pa = c([-.70, -.85, -1.0, -1.2, -1.40, -1.46, -1.52, -1.58, -1.63], [.234, .258, .277, .288, .298, .306, .318, .329, .333])[:, 0]; zb = c([-.70, -.90, -1.0, -1.15, -1.3, -1.45, -1.66], [.45, .45, .44, .41, .375, .34, .31])[:, 0]; rim = c([-.70, -.80, -.90, -1.0, -1.15, -1.3, -1.45, -1.66], [.655, .650, .642, .636, .628, .626, .615, .590])[:, 0]
    for s in (1, -1):
        V = [(f, s*y, z) for f, w, b, r in zip(a, pa, zb, rim) for y, z in [(w, b+(r-.030-b)*u) for u in np.linspace(0, 1, 6)]+[(w-.026+.026*math.cos(t), r-.030+.030*math.sin(t)) for t in np.linspace(.25, math.pi/2, 6)]+[(w-.046, r-.003), (w-.056, r-.014)]]
        obj("parede_%d" % s, V, [(i*k+j, i*k+j+1, (i+1)*k+j+1, (i+1)*k+j)[::s] for i in range(59) for j in range(k-1)], "livery")
        F = [(-.70, .234), (-.76, .243), (-.81, .270), (-.86, .330)]; obj("painel_%d" % s, [(f, s*y, z) for f, y in F for z in (.32, .38, .44, .497)], [(i*4+j, i*4+j+1, i*4+j+5, i*4+j+4)[::s] for i in range(3) for j in range(3)], "livery")      # fecha o vao entre o casco e a frente da lateral, onde sairam as chapas do Tripo
    asa("asa_d1", perfil((.750, .098), (.505, .138), .10, .09), .562, "preto_b")
    for s in (1, -1): plate("placa_d%d" % s, [(.765, .046), (.765, .108), (.640, .120), (.470, .140), (.410, .195), (.330, .205), (.305, .060), (.335, .046)], "l", *sorted((s*.562, s*.568)), "preto_b", .001)
    plate("quilha", [(.700, .100), (.700, .135), (.560, .185), (.380, .215), (.420, .115)], "l", -.108, .108, "casulo", .010)      # bloco preto que apoia a asa no bico
    N = [(.30, .080, .115, .235), (.12, .112, .065, .285), (-.05, .134, .052, .330), (-.30, .160, .048, .370), (-.60, .186, .046, .400), (-.97, .225, .045, .400)]; N = np.array(N); x = np.linspace(.30, -.97, 40); N = np.c_[x, [np.interp(-x, -N[:, 0], N[:, k]) for k in (1, 2, 3)][0], np.interp(-x, -N[:, 0], N[:, 2]), np.interp(-x, -N[:, 0], N[:, 3])]; N[:, 1:] = np.apply_along_axis(lambda c: np.convolve(np.pad(c, 3, "edge"), np.ones(7)/7, "valid"), 0, N[:, 1:]); V = []; k = 64      # casulo: tubo de cantos redondos entre o corpo e o chao
    for a, w, b, h in N:
        for y in np.linspace(0, 2*math.pi, k, endpoint=False): cy, sy = math.cos(y), math.sin(y); V.append((a, w*math.copysign(abs(cy)**.30, cy), (b+h)/2+(h-b)/2*math.copysign(abs(sy)**.42, sy)))
    obj("casulo", V, [(i*k+j, i*k+(j+1) % k, (i+1)*k+(j+1) % k, (i+1)*k+j) for i in range(len(N)-1) for j in range(k)]+[tuple(range(k)), tuple(range(len(V)-k, len(V)))], "casulo")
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
    D = sys.argv[1].rstrip("/")+"/"; pecas(); frente(D); AZUL and pintura_azul(); tripo(D); saida = os.path.abspath(sys.argv[2])
    if len(sys.argv) > 5 and not AZUL: previa(*map(os.path.abspath, sys.argv[3:6]))
    grava(saida)
