"""Minelli M3 (Formula 1.6) feito por medida, sem Tripo: python3 minelli_m3.py <saida.glb> [azul] [simples]. Corpo em minelli_m3_corpo.py; medidas em docs/minelli_m3.md."""
import math, os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI, os.path.join(os.path.dirname(AQUI), "tripo")]
import comum as Q; from comum import *; import bmesh
from minelli_m3_corpo import *; from ir18 import loft
WB, T, RF, RR = 2.49, 1.47, .2475, .2665


def perfil(a, b, esp, arco, n=26):
    """Secao de asa invertida (barriga para baixo) do bordo de ataque a ao de fuga b, em (f, z)."""
    a, b = np.array(a, float), np.array(b, float); d = b-a; c = np.linalg.norm(d); d /= c; u = np.array([-d[1], d[0]]); u *= np.sign(u[1]); x = (1-np.cos(np.linspace(0, math.pi, n)))/2
    y = 5*esp*(.2969*np.sqrt(x)-.126*x-.3516*x**2+.2843*x**3-.1015*x**4)+.0015/c*x; m = -4*arco*x*(1-x); P = lambda k: a+np.outer(x*c, d)+np.outer((m+k*y)*c, u); return np.r_[P(1)[::-1], P(-1)[1:]]


def asa(nome, S, w, mat="livery"):
    k = len(S); return obj(nome, [(p[0], l, p[1]) for l in (-w, w) for p in S], [(i, (i+1) % k, k+(i+1) % k, k+i) for i in range(k)]+[tuple(range(k)), tuple(range(k, 2*k))], mat)


def cantos(P, R, n=8):
    """Contorno fechado com cada canto arredondado; R: recuo de cada canto, em m."""
    P = [np.array(p, float) for p in P]; S = []
    for i, c in enumerate(P):
        a, d = P[i-1]-c, P[(i+1) % len(P)]-c; la, ld = np.linalg.norm(a), np.linalg.norm(d); r = min(R[i], .45*la, .45*ld); a, d = c+a/la*r, c+d/ld*r; S += [tuple((1-t)**2*a+2*t*(1-t)*c+t*t*d) for t in np.linspace(0, 1, n)]
    return S


def lamina(nome, a, b, r=.013, m="braco"): return tube(nome, [a, b], r, m, 14, .55)      # braco em perfil achatado


SIMPLES = "simples" in sys.argv; AZUL = "azul" in sys.argv; ASA = "preto_b" if AZUL else "livery"      # pintura do carro azul no 2: asas e rodas pretas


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
    t = bpy.data.curves.new("n", "FONT"); t.body = txt; fd = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"; leve = not os.path.exists(fd); t.font = bpy.data.fonts.load(os.path.join(bpy.utils.system_resource("DATAFILES"), "fonts", "Inter.woff2") if leve else fd); t.offset = .035 if leve else 0; t.resolution_u = 6; o = bpy.data.objects.new("n", t); bpy.context.collection.objects.link(o); bpy.context.view_layer.update()
    me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); V = np.array([v.co[:2] for v in me.vertices]); a, b = V.min(0), V.max(0); V = (V-(a+b)/2)/(b-a)*[w, h]; F = [[tuple(V[k]) for k in q.vertices] for q in me.polygons]; bpy.data.objects.remove(o); return F


def pintura_azul():
    """Faixas e numero 2 medidos na foto de frente; marcas de patrocinio ficam de fora."""
    ob = bpy.data.objects; f = .10; n = 0
    for k in range(9):      # faixas: a da frente vai de f 0,10 a 0,04; afinam ate o cockpit
        e = .060-.0052*k; F = [[(-.070, -f), (.070, -f), (.070, -f+e), (-.070, -f+e)]]
        for alvo in ("bico", "casco"):
            if alvo in ob:
                try: decalque("faixa%d" % k, ob[alvo], F, (0, 0, .6), (0, 1, 0), (-1, 0, 0), (0, 0, -1)); n += 1; break
                except RuntimeError: pass
        f -= e+.013
    print("FAIXAS", n); decalque("num", ob["bico"], numero("2", .128, .185), (.285, 0, .45), (0, 1, 0), (-1, 0, 0), (0, 0, -1))
    if not SIMPLES:
        for s in (1, -1): decalque("num_t%d" % s, ob["placa_t%d" % s], numero("2", .13, .19), (-3.02, s*.430, .69), (-s, 0, 0), (0, 0, 1), (0, -s, 0))


_bracos = Q.C.bracos
def bracos_justos(rim): Q.C.COT[1] = 186.; return _bracos(rim)      # cotovelo por dentro da parede: o cockpit tem 50 cm
Q.C.bracos = bracos_justos


def pecas():
    comeca(WB, .40); m = I.mat; m("livery", (.004, .030, .42) if AZUL else (.42, .006, .010), .28, 0, 1.); m("rim", *(((.02, .02, .022), .35) if AZUL else ((.78, .78, .79), .38))); m("branco", (.86, .87, .88), .32, 0, 1.); m("braco", (.055, .055, .06), .42, .5); m("caixa", (.16, .16, .165), .55, .6); m("suit", (.02, .02, .025) if AZUL else (.30, .02, .02), .85); m("gap", (.01, .01, .012), .6); m("escuro", (.014, .014, .015), .62); m("preto_b", (.012, .012, .013), .18, 0, 1.); m("casulo", (.020, .020, .022), .42)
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
        L("t_inf_f", (z+.380, .235, .125), (z+.030, .615, .140)); L("t_inf_t", (z-.150, .100, .165), (z-.030, .615, .140)); tube("semieixo"+e, [(z, s*.13, RR+.005), (z, s*.62, RR)], .014, "metal", 14); tube("coifa"+e, [(z, s*.125, RR+.005), (z, s*.165, RR+.005), (z, s*.205, RR+.004)], [.050, .042, .026], "rubber", 18)
        plate("t_manga"+e, [(z-.05, .125), (z+.05, .125), (z+.06, .27), (z+.045, .40), (z-.02, .40), (z-.06, .27)], "l", *sorted((s*.600, s*.632)), "caixa", .006)
    # caixa seca de aluminio, cambio e suporte da asa (forma E)
    z = -WB; tube("caixa_seca", [(z+.33, 0, .245), (z+.12, 0, .250), (z+.06, 0, .255)], [.185, .165, .135], "caixa", 28); plate("cambio", [(z+.08, .13), (z-.33, .15), (z-.36, .20), (z-.36, .32), (z-.10, .385), (z+.08, .39)], "l", -.115, .115, "caixa", .018)
    plate("macaco", [(z-.36, .19), (z-.42, .19), (z-.42, .23), (z-.36, .23)], "l", -.05, .05, "metal", .004)
    if SIMPLES:      # leitura nao confirmada: um plano so, dois apoios finos no centro, placas pequenas, sem o plano de baixo nem as placas grandes. Medidas estimadas
        asa("asa_t2", perfil((-2.910, .762), (-3.135, .800), .10, .07), .429, ASA)
        for s in (1, -1):
            plate("placa_t%d" % s, [tuple(p) for p in cantos([(-2.895, .735), (-2.895, .800), (-3.150, .835), (-3.150, .745)], [.025]*4)], "l", s*.430-.002, s*.430+.002, ASA, .001)
            plate("apoio%d" % s, [(z-.27, .36), (z-.36, .34), (z-.600, .775), (z-.490, .765)], "l", s*.070-.003, s*.070+.003, "escuro", .001)
    else:            # placas pelo contorno da foto; planos finos e quase deitados, com vao grande: o de cima em f -2,91 e z 0,77 (foto azul), o de baixo e angulos estimados
        for s in (1, -1): plate("pilar%d" % s, [(z-.24, .33), (z-.35, .30), (z-.565, .440), (z-.470, .440)], "l", s*.060-.004, s*.060+.004, "escuro", .001)
        P = cantos([(-2.900, .800), (-3.137, .821), (-3.157, .673), (-3.176, .398), (-3.008, .380), (-2.862, .364), (-2.843, .392), (-2.850, .457), (-2.890, .587), (-2.915, .722)], [.010, .010, .06, .015, .02, .015, .02, .04, .06, .04])
        for s in (1, -1): plate("placa_t%d" % s, [tuple(p) for p in P], "l", s*.430-.002, s*.430+.002, ASA, .001)
        asa("asa_t1", perfil((-2.885, .440), (-3.130, .474), .10, .07), .429, ASA); asa("asa_t2", perfil((-2.912, .752), (-3.075, .806), .11, .07), .429, ASA)
    o = (-1.000, 0, .565); piloto(o, (-1.17, .19), (-1.420, .545), (-1.318, .785), (-.66, .43), (-.20, .27), cor="suit", apoio=(-1.478, .70)); pedais(-.16, 0, .17)


def frente():
    """Asa dianteira, bloco que a prende ao bico, casulo e assoalho. Placas medidas no feixe das tres fotos do carro azul."""
    asa("asa_d1", perfil((.770, .112), (.525, .160), .10, .09), .556, "preto_b")
    for s in (1, -1): plate("placa_d%d" % s, [(.786, .062), (.786, .124), (.660, .138), (.545, .165), (.490, .240), (.430, .252), (.400, .085), (.430, .062)], "l", *sorted((s*.556, s*.562)), "preto_b", .001)
    plate("quilha", [(.700, .125), (.700, .225), (.560, .262), (.360, .320), (.400, .130), (.520, .120)], "l", -.090, .090, "casulo", .010)
    N = np.array([(.42, .080, .170, .300), (.12, .112, .085, .385), (-.05, .134, .058, .395), (-.30, .160, .050, .370), (-.60, .195, .046, .320), (-.97, .225, .045, .300), (-1.60, .230, .045, .300)]); x = np.linspace(.42, -1.60, 50); N = I.pchip(-N[:, 0], N, -x); V = []; k = 64
    for a, w, b, h in N:
        for y in np.linspace(0, 2*math.pi, k, endpoint=False): cy, sy = math.cos(y), math.sin(y); V.append((a, w*math.copysign(abs(cy)**.30, cy), (b+h)/2+(h-b)/2*math.copysign(abs(sy)**.42, sy)))
    obj("casulo", V, [(i*k+j, i*k+(j+1) % k, (i+1)*k+(j+1) % k, (i+1)*k+j) for i in range(len(N)-1) for j in range(k)]+[tuple(range(k)), tuple(range(len(V)-k, len(V)))], "casulo")


def carroceria():
    P = passo
    def peca(n, sec, fs, mat="livery", esp=True):
        V, F = malha(sec, fs, esp); return obj(n, V, F, mat)
    A = casco(CASCO[0][0]); T = bico_ponta(); V, F = [], []; k = len(A)      # ponta
    for s in (1, -1):
        o = len(V); V += [(f, s*p[0], p[1]) for f, q in T for p in q]; F += [tuple(o+x for x in ((i*k+j, (i+1)*k+j, (i+1)*k+j+1, i*k+j+1)[::s])) for i in range(len(T)-1) for j in range(k-1)]
    n = len(T)-1; F.append(tuple([n*k+j for j in range(k)]+[len(V)-1-j for j in range(k)]))
    fs = P(CASCO[0][0], F_FIM, .020, BOCA_FS); V2, F2 = malha(casco, fs); o = len(V); bico = obj("bico", V+V2, F+[tuple(o+x for x in f) for f in F2], "livery")
    peca("tampa", tampa, P(F_FIM-.003, -2.79, .022)); f = -2.79; q = tampa(f); obj("tampa_fim", [(f, x, z) for x, z in q]+[(f, -x, z) for x, z in q[::-1]], [tuple(range(2*len(q)))], "escuro")
    fr = [F_POD-R_POD*(1-math.cos(t)) for t in np.linspace(0, math.pi/2, 16)]; peca("laterais", lateral, np.array(sorted(set(np.round(fr+list(np.linspace(F_POD-R_POD, -2.08, 56)), 5)), reverse=True)))
    q = lateral(-2.08); [obj("lateral_fim%d" % s, [(-2.08, s*x, z) for x, z in q], [tuple(range(len(q)))], "escuro") for s in (1, -1)]
    # por dentro: banheira do cockpit, encosto e fundo atras do piloto
    def dentro(f): c = casco_c(f); o = float(boca(f)); w = c[2]-.022; h = float(aba(f)); return secao([(o+.012*min(1, o/.05) if f < F_BOCA else 0, c[1]-.046+(.76-c[1])*h), (min(w, .235), .52), (min(w, .225), .20), (0, .150)], [.05, .06])
    peca("banheira", dentro, P(.05, -1.47, .03, BOCA_FS), "dark"); plate("fundo", [(-1.46, .15), (-1.47, .15), (-1.50, .79), (-1.49, .79)], "l", -.215, .215, "dark", .002)
    # santantonio de chapa larga, como nas duas cores
    t = np.linspace(0, 1, 40); H = []
    for u in t: a = math.pi*u; x = .142*math.copysign(abs(math.cos(a))**1.05, math.cos(a)); z = .715+.235*math.sin(a)**.80; H.append((-1.475+.0*z, x, z))
    H = np.array(H); d = np.gradient(H, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; m = np.stack([0*d[:, 0], -d[:, 2], d[:, 1]], 1); V = []
    for p, q in zip(H, m):
        w = .024+.032*np.clip((.95-p[2])/.20, 0, 1)
        for a, b in ((1, .4), (1, -.4), (.8, -1), (-.8, -1), (-1, -.4), (-1, .4), (-.8, 1), (.8, 1)): V.append(tuple(p+np.array([a*w, 0, 0])+q*b*.013))
    obj("santantonio", V, [(i*8+j, i*8+(j+1) % 8, (i+1)*8+(j+1) % 8, (i+1)*8+j) for i in range(39) for j in range(8)], "preto_b")
    # tomada de ar oval do ombro direito (l < 0), bolha das laterais, assoalho
    loft("tomada", [(-1.615, .165, .300, .655, .790, 2.4, 0), (-1.68, .160, .312, .640, .796, 2.4, 0), (-1.80, .140, .300, .590, .775, 2.4, 0), (-2.00, .110, .250, .550, .690, 2.3, 0), (-2.16, .08, .185, .530, .610, 2.2, 0)], 30, 40, "livery", side=-1, cap=False); loft("tomada_boca", [(-1.617, .180, .285, .670, .775, 2.3, 0), (-1.655, .185, .280, .675, .775, 2.3, 0)], 6, 36, "escuro", side=-1)
    for s in (1, -1): loft("bolha%d" % s, [(-.915, .515, .525, .325, .335, 2.2, 0), (-.96, .480, .558, .29, .362, 2.2, 0), (-1.08, .465, .572, .27, .380, 2.2, 0), (-1.24, .478, .560, .27, .356, 2.2, 0), (-1.42, .505, .530, .27, .312, 2.2, 0)], 28, 36, "livery", side=s)
    A_ = [(-.54, .690), (-.62, .690), (-.90, .640), (-1.50, .632), (-2.00, .625), (-2.10, .560), (-2.42, .420), (-2.42, 0)]; plate("assoalho", A_+[(f, -l) for f, l in A_[::-1][1:]], "z", .038, .048, "escuro", .002)
    baixo = curva([(-.70, .44, .30, .25), (-1.0, .515, .20, .22), (-1.6, .50, .19, .21), (-2.15, .40, .22, .23)]); peca("baixo_lateral", lambda f: secao([(.20, baixo(f)[1]), (baixo(f)[0]-.03, baixo(f)[1]), (baixo(f)[0], .10), (baixo(f)[0]+.045, .047)], [.02, .08]), P(-.70, -2.15, .05), "escuro")
    # emendas, parafusos e a fenda preta entre a tampa e a lateral
    tp = bpy.data.objects["tampa"]; S = casco(-.615); e = [(-.615, x, z) for x, z in S if z > .30 and x >= boca(-.615)+.002]
    for s in (1, -1): I.seam(bico, [(f+.10*(1-(x/.236)**2)*0, s*x, z) for f, x, z in e[::3]+[e[-1]]])
    S = casco(-.40); e = [(-.40, x, z) for x, z in S]; I.seam(bico, [(f, x, z) for f, x, z in e[::-3]]+[(f, -x, z) for f, x, z in e[::3]]) if 0 else None
    for s in (1, -1):
        for f, z, sc in ((-1.475, .735, casco), (-1.470, .640, casco), (-1.525, .560, tampa), (-1.525, .470, tampa), (-1.475, .400, casco)): l = na_altura(sc(f), z, -1); tube("parafuso", [(f, s*(l-.004), z), (f, s*(l+.0025), z)], .0085, "metal", 14)
        V = []; n = 14
        for i in range(n+1):
            f = -1.80-.255*i/n; T = lateral(f); w = np.interp(i/n, (0, .06, .94, 1), (.030, .052, .052, .046)); a = tampa_c(f)[7]+.006
            for l in (a, a+w): q = T[(T[:, 0] > a-.02)]; q = q[:np.argmax(q[:, 0])+1]; V.append((f, s*l, np.interp(l, q[:, 0], q[:, 1])+.0015))
        obj("fenda%d" % s, V, [(2*i, 2*i+1, 2*i+3, 2*i+2)[::s] for i in range(n)], "escuro")
    return bico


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
    saida = os.path.abspath(sys.argv[1]); pecas(); frente(); carroceria(); AZUL and pintura_azul()
    if len(sys.argv) > 4 and not AZUL: previa(*map(os.path.abspath, sys.argv[2:5]))
    grava(saida)
