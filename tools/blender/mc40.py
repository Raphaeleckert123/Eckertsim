"""MC Tubarao MC40 #5 -> game/models/mc40.glb (2026, branco) e mc40_2022.glb (preto). Medidas e origem de cada uma: docs/mc40_medidas.md.
Tres superficies por secoes medidas (frente e flancos, cabine, traseira) recortadas com solidos: vidros, boca, dutos, caixas de roda, venezianas.
Eixos: f a frente do eixo dianteiro, l para a esquerda, z para cima. Tabelas em mm."""
import math, os, sys
import bpy, numpy as np
from mathutils.kdtree import KDTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ir18 as I, surf
from ir18 import loft, foil, tube, plate, text, obj, mat, wheel
WB, FRONT = 2.50, .44; I.A = WB*(1-FRONT); RF, RR, TF, TR, WF, WR = .315, .330, 1.62, 1.62, .27, .30; SEAT = 0.; JUNTA = -1560
R_ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# secao: 10 colunas = soleira, baixo, meio (mais largo), ombro, crista/cinta, e dali ao centro
T = lambda f, *p: [(f if len(q) == 2 else q[0], *q[-2:]) for q in p]
COMUM = [T(-1455, (935, 55), (945, 250), (950, 450), (925, 610), (803, 700), (680, 835), (515, 982), (280, 1034), (130, 1043), (0, 1045)),
         T(-1700, (935, 55), (945, 250), (955, 460), (930, 630), (800, 722), (688, 828), (535, 945), (300, 1012), (140, 1027), (0, 1030))]
TRAS = COMUM+[T(-1950, (940, 55), (950, 260), (965, 480), (940, 670), (815, 768), (690, 826), (540, 905), (310, 985), (150, 1006), (0, 1010)),
              T(-2200, (945, 60), (960, 270), (978, 500), (960, 700), (845, 790), (700, 822), (540, 868), (320, 938), (150, 960), (0, 966)),
              T(-2503, (950, 100), (965, 290), (985, 510), (965, 715), (855, 806), (700, 826), (540, 846), (330, 882), (160, 899), (0, 903)),
              T(-2800, (925, 170), (955, 330), (973, 520), (950, 695), (842, 791), (700, 810), (540, 820), (330, 835), (160, 842), (0, 845)),
              T(0, (-2960, 870, 240), (-3010, 915, 370), (-3040, 935, 530), (-3060, 915, 680), (-3075, 812, 768), (-3080, 680, 785), (-3085, 530, 791), (-3088, 320, 796), (-3090, 160, 798), (-3090, 0, 799)),
              T(0, (-3015, 840, 285), (-3095, 875, 400), (-3165, 885, 540), (-3215, 865, 660), (-3250, 775, 738), (-3275, 650, 752), (-3290, 500, 757), (-3300, 310, 760), (-3305, 150, 761), (-3307, 0, 761))]
FRENTE = [T(0, (930, 800, 170), (960, 800, 250), (985, 785, 330), (1015, 750, 385), (1060, 680, 410), (1100, 560, 412), (1130, 430, 408), (1155, 270, 402), (1170, 130, 397), (1177, 0, 395)),
          T(0, (830, 875, 170), (850, 875, 270), (865, 862, 370), (885, 820, 445), (910, 730, 477), (940, 580, 466), (960, 440, 448), (975, 280, 433), (985, 140, 426), (988, 0, 424)),
          T(0, (700, 930, 170), (705, 930, 300), (712, 920, 420), (720, 882, 512), (728, 785, 558), (735, 610, 538), (740, 440, 508), (741, 280, 486), (741, 140, 475), (741, 0, 471)),
          T(450, (955, 170), (960, 320), (955, 470), (922, 592), (812, 654), (620, 630), (450, 598), (280, 580), (140, 574), (0, 572)),
          T(200, (965, 170), (970, 330), (968, 500), (937, 647), (814, 714), (620, 694), (450, 668), (280, 654), (140, 649), (0, 648)),
          T(-50, (968, 170), (975, 330), (972, 520), (942, 662), (817, 724), (620, 713), (450, 702), (280, 697), (140, 695), (0, 694)),
          T(-335, (958, 100), (965, 300), (965, 500), (935, 645), (812, 713), (620, 717), (450, 723), (280, 727), (140, 729), (0, 730)),
          T(-640, (940, 55), (950, 260), (955, 460), (926, 625), (804, 703), (620, 703), (450, 703), (280, 703), (140, 703), (0, 703)),
          T(-1050, (935, 55), (945, 250), (950, 450), (921, 611), (803, 700), (620, 700), (450, 700), (280, 700), (140, 700), (0, 700))]+[r[:5]+T(r[0][0], (620, 700), (450, 700), (280, 700), (140, 700), (0, 700)) for r in COMUM]
L0 = [q[-3:] for q in FRENTE[0]]
FRENTE = [T(0, *[(f-48, l-(16 if l > 700 else 0), 118) for f, l, z in L0]), T(0, *[(f-4, l+(4 if l > 700 else 0), 118+(z-118)*.46) for f, l, z in L0]), T(0, *[(f-3, l, z-34*(1 if l < 700 else (z-118)/290)) for f, l, z in L0]), T(0, *[(f-34, l, z+7*(l < 700)) for f, l, z in L0])]+FRENTE[1:]
CAB = [T(0, (-645, 803, 696), (-600, 730, 706), (-500, 550, 716), (-400, 310, 723), (-352, 150, 727), (-335, 0, 728)),
       T(0, (-760, 803, 699), (-757, 738, 756), (-742, 668, 806), (-592, 360, 822), (-535, 170, 827), (-515, 0, 829)),
       T(0, (-900, 803, 700), (-896, 712, 800), (-884, 600, 898), (-765, 310, 908), (-718, 145, 912), (-700, 0, 913)),
       T(0, (-1045, 803, 700), (-1040, 690, 826), (-1022, 532, 968), (-940, 280, 984), (-882, 130, 983), (-862, 0, 982)),
       T(-1258, (803, 700), (682, 838), (517, 993), (280, 1050), (130, 1062), (0, 1064))]+[r[4:] for r in COMUM]


def B(P): P = np.asarray(P, float)/1000; return np.stack([-P[..., 1], P[..., 0]+I.A, P[..., 2]], -1)


class Pele:
    """Superficie de carenagem: casca fechada de 'esp' mm, que os solidos recortam. A normal lisa volta da superficie de origem depois dos cortes."""
    def __init__(s, nome, linhas, nu, nv, esp=4., cc={}, cr={}, meia=True):
        G = surf.patch(linhas, nu, nv, cc=cc, cr=cr); G = surf.mirror(G) if meia else G; N = surf.normals(G); s.G = G
        c = G.mean((0, 1)); N = N*(1 if (N*(G-c)).sum(-1).mean() > 0 else -1); s.N = N; s.n, s.m = G.shape[:2]; s.casca(nome, esp)

    def casca(s, nome, esp):
        n, m = s.n, s.m; o = n*m; V = np.concatenate([s.G.reshape(-1, 3), (s.G-esp*s.N).reshape(-1, 3)]); F = surf.grid_faces(n, m); q = F[len(F)//2]; g = np.cross(V[q[2]]-V[q[0]], V[q[3]]-V[q[1]]); F = F if g@s.N.reshape(-1, 3)[q[0]] > 0 else F[:, ::-1]
        d = np.arange(o).reshape(n, m); b = np.r_[d[0], d[1:, -1], d[-1, -2::-1], d[-2:0:-1, 0]]; b2 = np.roll(b, -1); E = np.stack([b, b2, b2+o, b+o], 1); me = bpy.data.meshes.new(nome); W = B(V)
        me.from_pydata(W.tolist(), [], np.concatenate([F, F[:, ::-1]+o, E]).tolist()); s.k = len(F)
        for x in ("livery", "dark"): me.materials.append(I.MAT[x])
        me.polygons.foreach_set("material_index", np.r_[np.zeros(len(F), "i4"), np.ones(len(F)+len(E), "i4")]); import bmesh; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
        s.o = bpy.data.objects.new(nome, me); bpy.context.collection.objects.link(s.o); s.kd = KDTree(o); [s.kd.insert(p, i) for i, p in enumerate(B(s.G).reshape(-1, 3))]; s.kd.balance(); Q = s.N.reshape(-1, 3); s.NB = np.stack([-Q[:, 1], Q[:, 0], Q[:, 2]], 1)

    def copia(s, nome): c = object.__new__(Pele); c.__dict__.update(s.__dict__); c.o = s.o.copy(); c.o.data = s.o.data.copy(); c.o.name = nome; bpy.context.collection.objects.link(c.o); return c

    def corta(s, tiras, op="DIFFERENCE"):
        for t in tiras if isinstance(tiras, (list, tuple)) else [tiras]:
            md = s.o.modifiers.new("b", "BOOLEAN"); md.operation = op; md.solver = "EXACT"; md.object = t; bpy.context.view_layer.objects.active = s.o; bpy.ops.object.modifier_apply(modifier="b")
        return s

    def fecha(s, mat=None, forro=False):
        """Tira a pele de dentro (fica a borda do corte; forro = True guarda, escura), poe UV de pintura e a normal da superficie."""
        me = s.o.data; import bmesh; bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); fora = {}
        for v in bm.verts: co, i, d = s.kd.find(v.co); n = s.NB[i]; fora[v.index] = abs((v.co.x-co.x)*n[0]+(v.co.y-co.y)*n[1]+(v.co.z-co.z)*n[2])
        if not forro: bmesh.ops.delete(bm, geom=[f for f in bm.faces if all(fora[v.index] > .0022 for v in f.verts)], context="FACES"); bm.to_mesh(me); bm.free(); me.update()
        nl = np.zeros((len(me.loops), 3), "f4"); uv = me.uv_layers.new(name="UVMap").data; U = np.zeros((len(me.loops), 2), "f4")
        nomes = [m.name for m in me.materials]
        for p in me.polygons:
            pele = nomes[p.material_index] == "livery"
            for li in p.loop_indices:
                v = me.vertices[me.loops[li].vertex_index].co; h = s.kd.find_n(v, 3); w = np.array([1/(x[2]+1e-5) for x in h]); a = (s.NB[[x[1] for x in h]]*w[:, None]).sum(0); a /= np.linalg.norm(a); nl[li] = a if pele else p.normal
            n = p.normal
            for li in p.loop_indices:
                v = me.vertices[me.loops[li].vertex_index].co; U[li] = pinta_uv(v, n)
        uv.foreach_set("uv", U.ravel()); me.shade_smooth(); me.attributes.new("custom_normal", "FLOAT_VECTOR", "CORNER").data.foreach_set("vector", nl.ravel()); me.update()
        if mat:
            me.materials.clear(); me.materials.append(I.MAT[mat]); me.polygons.foreach_set("material_index", np.zeros(len(me.polygons), "i4"))
        return s.o


def pinta_uv(v, n):
    """Mesmo mapa de mc40_pintura.py."""
    f, l, z = (v[1]-I.A)*1000, -v[0]*1000, v[2]*1000; k = 1/4600; x = (1250-f)*k
    y = (900+l)*k if abs(n[2])*1.15 > abs(n[0]) or abs(n[1]) > .8 else ((1830 if l > 0 else 2950)+1080-z)*k
    return x, 1-y


def prisma(nome, Q, eixo, a, b, r=0., mat="dark", inclina=None):
    """Solido cortante: contorno Q em (f, z) se eixo = l, (f, l) se z, (l, z) se f; de a ate b, em mm."""
    import painel
    Q = np.asarray(painel.rnd(Q, r, 6) if np.any(r) else Q, float); k = len(Q); mk = {"l": lambda p, h: (p[0], h, p[1]), "z": lambda p, h: (p[0], p[1], h), "f": lambda p, h: (h, p[0], p[1])}[eixo]; V = [mk(p, a) for p in Q]+[mk(p, b) for p in Q]
    me = bpy.data.meshes.new(nome); me.from_pydata(B(V).tolist(), [], [tuple(range(k))[::-1], tuple(range(k, 2*k))]+[(i, (i+1) % k, k+(i+1) % k, k+i) for i in range(k)]); me.materials.append(I.MAT[mat]); import bmesh; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(nome, me); bpy.context.collection.objects.link(o); CORT.append(o); return o


CORT = []
esp = lambda Q: [(a, -b) for a, b in Q[::-1]]
circ = lambda f, z, r, n=72: [(f+r*math.cos(t), z+r*math.sin(t)) for t in np.linspace(0, 2*math.pi, n, endpoint=False)]
def par(nome, Q, eixo, a, b, r=0.):
    """O mesmo corte dos dois lados do carro."""
    if eixo == "l": return [prisma(nome+"E", Q, "l", a, b, r), prisma(nome+"D", Q, "l", -b, -a, r)]
    return [prisma(nome+"E", Q, eixo, a, b, r), prisma(nome+"D", esp(Q) if eixo == "z" else [(-x, y) for x, y in Q[::-1]], eixo, a, b, r)]


def materiais(ano):
    mat("paint", (.012, .012, .014) if ano == 2022 else (.76, .765, .76), .22, 0, 1.); mat("accent", (.62, .012, .014), .3, 0, 1.); mat("white", (.85, .86, .88), .4, 0, .5); mat("carbon", (.0045, .0045, .005), .78, .0, .0); mat("rubber", (.016, .016, .017), .82); mat("rim", (.02, .02, .022), .35, .7); mat("tampao", (.012, .013, .016), .30, .1, .4)
    mat("metal", (.55, .56, .58), .28, 1.); mat("disc", (.07, .065, .06), .55, .5); mat("glass", (.30, .36, .40), .03, 0, 0, .16); mat("dark", (.008, .008, .009), .9); mat("linha", (.004, .004, .005), .95); mat("mesh", (.035, .035, .037), .6, .5); mat("screen", (.05, .55, .75), .4, 0, 0, 1, 1.2); mat("red_light", (.75, .02, .015), .25, 0, .6, 1, .5); mat("caliper", (.80, .50, .02), .4)
    mat("suit", (.35, .02, .02), .85); mat("visor", (.02, .02, .03), .06, .6, 1.); mat("cage", (.03, .03, .033), .5); mat("ouro", (.70, .52, .10), .28, .7, .6); mat("fume", (.55, .58, .62), .08, 0, 0, .45)
    im = bpy.data.images.load(os.path.join(R_, "build/tex/colmeia.png")); im.pack(); t = I.MAT["mesh"].node_tree; x = t.nodes.new("ShaderNodeTexImage"); x.image = im; t.links.new(x.outputs[0], t.nodes["Principled BSDF"].inputs["Base Color"])
    im = bpy.data.images.load(os.path.join(R_, f"build/tex/mc40_{ano}.png")); im.pack(); mat("livery", (1, 1, 1), .22, .0, 1.); t = I.MAT["livery"].node_tree; x = t.nodes.new("ShaderNodeTexImage"); x.image = im; t.links.new(x.outputs[0], t.nodes["Principled BSDF"].inputs["Base Color"])


def carenagem(ano):
    fr = Pele("frente", FRENTE, 190, 9, cc={4: [40, 40, 40, 40, 50, 60, 70, 70, 70, 40, 14, 10, 10, 10]}); cb = Pele("cabine", CAB, 90, 9); tr = Pele("traseira", TRAS, 110, 9, cc={4: [10, 30, 80, 90, 90, 80, 60, 40]})
    # cortes
    para = [(-352, 0), (-368, 150), (-415, 310), (-515, 545), (-622, 712)]; topo = [(-1000, 505), (-930, 280), (-880, 130), (-866, 0)]; vidro_f = para+topo; vidro_f = vidro_f+[(a, -b) for a, b in vidro_f[::-1] if b > 0]
    vf = prisma("c_parabrisa", vidro_f, "z", 650, 1300); jan = par("c_janela", [(-775, 730), (-1105, 958), (-1330, 990), (-1535, 962), (-1535, 730)], "l", 300, 990, [18, 40, 60, 24, 18])
    base = [(-375, 0), (-392, 150), (-438, 310), (-535, 540), (-640, 700), (-720, 770), (-1700, 770)]; miolo = prisma("c_miolo", base+[(a, -b) for a, b in base[::-1] if b > 0], "z", 660, 900)
    corta_f = lambda nome, a, b: prisma(nome, [(a, -1200), (b, -1200), (b, 1200), (a, 1200)], "z", -100, 1500)
    fr.corta([miolo, corta_f("c_jf", JUNTA, -2200)]+par("c_arcoF", circ(0, RF*1000+6, 352), "l", 560, 1200)+par("c_sol", [(420, -50), (-862, -50), (-862, 60), (-850, 215), (-480, 215), (-380, 300), (420, 300)], "l", 880, 1200))
    # duto do capo, entradas ovais do bico
    duto = [(735, 340), (300, 395), (300, -395), (735, -340)]; fr.corta(prisma("c_duto", duto, "z", 380, 800, [26, 60, 60, 26])); fr.corta(par("c_oval", [(842+34*math.cos(t), 372+27*math.sin(t)) for t in np.linspace(0, 6.283, 28, endpoint=False)], "z", 380, 700))
    fr.corta(prisma("c_boca", [(-585, 366), (-560, 205), (-400, 158), (400, 158), (560, 205), (585, 366), (300, 378), (-300, 378)], "f", 985, 1400, [30, 30, 40, 40, 30, 30, 200, 200]))
    # ombro: entrada lateral atras da porta; triangulo atras da janela; venezianas; lanternas
    ent = [(-1690, 640), (-1700, 455), (-1765, 440), (-1800, 500), (-1795, 660), (-1755, 690)]; tri = [(-1690, 905), (-1960, 872), (-2065, 838), (-1905, 806), (-1730, 806)]
    tr.corta([corta_f("c_jt", JUNTA-4, 0)]+par("c_arcoT", circ(-WB*1000, RR*1000+6, 366), "l", 560, 1200)+par("c_ent", ent, "l", 820, 1100, [14, 16, 16, 26, 26, 16])+par("c_tri", tri, "l", 560, 1000, [16, 40, 14, 40, 16])+par("c_solT", [(-2110, -50), (-2700, -50), (-2700, 260), (-2110, 200)], "l", 700, 1200))
    for i in range(4): f = -2010-i*112; tr.corta(par(f"c_ven{i}", [(f, 40), (f-62, 40), (f-74, 345), (f-12, 345)], "z", 700, 1200, 7))
    cb.corta(corta_f("c_jc", JUNTA, -2200)); g1 = cb.copia("vidro_frente").corta(vf, "INTERSECT"); g2 = cb.copia("vidro_E").corta(jan[0], "INTERSECT"); g3 = cb.copia("vidro_D").corta(jan[1], "INTERSECT"); cb.corta([vf]+jan)
    mol = [prisma("c_mf", encolhe(vidro_f, 26), "z", 650, 1300)]+par("c_mj", encolhe([(-775, 730), (-1105, 958), (-1330, 990), (-1535, 962), (-1535, 730)], 20), "l", 300, 990, [12, 30, 50, 18, 12]); faixa = prisma("c_fx", [(-822, 0), (-842, 280), (-925, 500), (-960, 900), (-1200, 900), (-1200, -900), (-960, -900), (-925, -500), (-842, -280)], "z", 650, 1300)
    for g, m in ((g1, mol[0]), (g2, mol[1]), (g3, mol[2])): h = g.copia(g.o.name+"_mol").corta(m); h.fecha("dark"); g.corta(m, "INTERSECT")
    h = g1.copia("faixa_sol").corta(faixa, "INTERSECT"); h.fecha("dark"); g1.corta(faixa)
    for g in (g1, g2, g3):
        o = g.fecha("glass")
    for p in (fr, cb, tr): p.fecha(forro=p is cb)
    for o in CORT: bpy.data.objects.remove(o)
    CORT.clear()
    linha("porta_f", fr, [(-560, -800, 700), (-545, -930, 600), (-548, -950, 460), (-552, -950, 220)]); linha("capo", fr, [(-300, -10, 722), (-330, -330, 725), (-430, -560, 716), (-540, -760, 706)])
    linha("capo_l", fr, [(-120, -560, 700), (150, -575, 685), (450, -585, 625), (720, -590, 535), (900, -560, 470), (985, -300, 428), (1000, 0, 424)]); linha("saia", fr, [(-560, -950, 365), (-1000, -950, 365), (-1555, -950, 365)], 3); linha("saia_t", tr, [(-1566, -950, 365), (-1900, -960, 365), (-2130, -970, 365)], 3)
    linha("tampa_t", tr, [(-2960, 0, 822), (-2960, -500, 806), (-2950, -780, 780), (-2900, -940, 660)]); return fr, cb, tr


def encolhe(Q, d):
    """Contorno convexo recuado d mm para dentro."""
    Q = np.asarray(Q, float); k = len(Q); s = sum(Q[i-1, 0]*Q[i, 1]-Q[i, 0]*Q[i-1, 1] for i in range(k)); s = 1 if s > 0 else -1; out = []
    for i in range(k):
        a, p, c = Q[i-1], Q[i], Q[(i+1) % k]; u, v = surf.unit(p-a), surf.unit(c-p); n1, n2 = s*np.array([-u[1], u[0]]), s*np.array([-v[1], v[0]]); m = surf.unit(n1+n2); out.append(p+m*d/max(.35, m@n1))
    return [tuple(x) for x in out]


def linha(nome, S, Q, larg=4.):
    """Emenda de painel: fita escura rente a superficie S, dos dois lados. Q em (f, l, z), so para achar o ponto mais perto."""
    P = surf.curve(np.array(Q, float), 90); W, N = [], []
    for p in B(P): h = S.kd.find_n(p, 4); w = np.array([1/(x[2]+1e-4) for x in h]); w /= w.sum(); G = B(S.G).reshape(-1, 3) if not hasattr(S, "BG") else S.BG; S.BG = G; I_ = [x[1] for x in h]; n = surf.unit((S.NB[I_]*w[:, None]).sum(0)); q = np.array(p); c = (G[I_]*w[:, None]).sum(0); W.append(q-n*((q-c)@n)); N.append(n)
    W, N = np.array(W), np.array(N); t = surf.unit(np.gradient(W, axis=0)); s = np.cross(t, N)*larg/2000; V = np.concatenate([W+s+N*.0007, W-s+N*.0007]); n = len(W); F = [(i, i+1, n+i+1, n+i) for i in range(n-1)]
    for e, sg in (("E", 1), ("D", -1)):
        me = bpy.data.meshes.new(nome+e); me.from_pydata((V*(sg, 1, 1)).tolist(), [], F); me.materials.append(I.MAT["linha"]); o = bpy.data.objects.new(nome+e, me); bpy.context.collection.objects.link(o)


def quad(nome, P, m):
    o = obj(nome, [tuple(np.array(p)/1000) for p in P], [tuple(range(len(P)))], m, smooth=False)
    if m == "mesh":                                     # colmeia: 6 cm por repeticao, no plano mais de frente
        n = o.data.polygons[0].normal; uv = o.data.uv_layers.new(name="UVMap").data; e = [i for i in range(3) if i != max(range(3), key=lambda i: abs(n[i]))]
        for lp in o.data.loops: v = o.data.vertices[lp.vertex_index].co; uv[lp.index].uv = (v[e[0]]/.06, v[e[1]]/.06)
    return o


def aero(ano):
    # defletor com miolo alto, cercas e aletas de canto (2026), divisor
    h = [(1282, 0), (1276, 330), (1235, 620), (1130, 850), (1010, 962), (700, 985), (415, 985), (415, 600), (520, 0)]; plate("splitter", [(a/1000, b/1000) for a, b in h]+[(a/1000, -b/1000) for a, b in h[::-1] if b > 0], "z", .062, .076, "carbon", .003)
    plate("splitter_lip", [(1.262, -.38), (1.262, .38), (1.10, .38), (1.10, -.38)], "z", .10, .112, "carbon", .003)
    for s, t in ((1, "L"), (-1, "R")):
        plate("fence_"+t, [(.345, .44), (.372, .555), (.420, .550), (.520, .425), (.640, .255), (.765, .076), (.440, .076), (.385, .28)], "l", s*.968, s*.976, "carbon", .002)
        for n_, P in (("a", [(.83, .845, .285), (.45, .945, .47), (.405, .972, .535), (.560, .972, .365)]), ("b", [(.90, .82, .165), (.60, .93, .225), (.50, .972, .245), (.68, .972, .185)])):
            V = [(f, s*l, z) for f, l, z in P]+[(f, s*l, z+.006) for f, l, z in P]; obj(f"dive_{n_}_{t}", V, [(0, 1, 2, 3), (7, 6, 5, 4)]+[(i, (i+1) % 4, 4+(i+1) % 4, 4+i) for i in range(4)], "carbon", smooth=False)
        # flanco: degrau do assoalho e aba atras da roda dianteira
        plate("sill_"+t, [(-.40, .88), (-.40, .985), (-.86, .985), (-.86, .88)], "z", .205, .217, "carbon", .002); plate("skirt_"+t, [(-.86, .80), (-.86, .982), (-2.12, .982), (-2.12, .80)], "z", .046, .058, "carbon", .002); plate("aba_"+t, [(-.392, .10), (-.392, .46), (-.44, .52), (-.50, .30), (-.50, .10)], "l", s*.968, s*.974, "carbon", .002)
        # entrada lateral: tela no fundo; triangulo do quarto traseiro escuro
        quad("ent_"+t, [(-1670, s*835, 420), (-1670, s*835, 700), (-1830, s*860, 700), (-1830, s*860, 420)], "mesh"); quad("tri_"+t, [(-1660, s*600, 930), (-2080, s*600, 900), (-2080, s*640, 780), (-1660, s*640, 780)], "dark")
        # lanterna redonda, ponteira, tirante do difusor
        V, F = I.lathe([(0, .014), (.055, .012), (.070, 0), (.070, -.03)], 40, (0, 0, 0), 1); obj("lamp_"+t, [(-3.075-b, s*.62+a, .47+c) for a, b, c in V], F, "red_light"); tube("strut_"+t, [(-3.13, s*.50, .62), (-3.44, s*.52, .15)], .006, "metal", 8)
        # asa: suportes por cima, placas
        plate("rw_post_"+t, [(-2.985, .775), (-3.12, .765), (-3.235, 1.005), (-3.43, 1.045), (-3.52, 1.030), (-3.52, 1.062), (-3.41, 1.085), (-3.18, 1.060)], "l", s*.40, s*.408, "carbon", .002)
        import painel; P = painel.rnd([(-3335, 1010), (-3700, 1012), (-3712, 850), (-3400, 822), (-3330, 880)], [40, 40, 50, 60, 40]); plate("rw_end_"+t, [(a/1000, b/1000) for a, b in P], "l", s*1.018, s*1.026, "carbon", .002)
        # retrovisor de haste sobre o para-lama (2026) ou na porta (2022)
        if ano == 2026: tube("mirror_arm_"+t, [(-.25, s*.755, .70), (-.26, s*.765, .845)], .009, "metal", 10); loft("mirror_"+t, [(-.33, .665, .865, .835, .925, 4, 0), (-.27, .660, .870, .832, .925, 3.4, 0), (-.205, .700, .835, .850, .905, 2.4, 0)], 14, 28, ["carbon"], side=s); plate("mirror_glass_"+t, [(-.333, .845), (-.333, .915), (-.331, .915), (-.331, .845)], "l", s*.675, s*.855, "metal", 0)
        else: tube("mirror_arm_"+t, [(-.83, s*.80, .73), (-.86, s*.87, .79)], .012, "paint", 10); loft("mirror_"+t, [(-.93, .83, .985, .755, .875, 3, 0), (-.87, .825, .985, .755, .875, 2.6, 0), (-.80, .86, .95, .785, .845, 2.2, 0)], 14, 28, ["ouro"], side=s); plate("mirror_glass_"+t, [(-.933, .765), (-.933, .865), (-.931, .865), (-.931, .765)], "l", s*.84, s*.975, "metal", 0)
        loft("scoop_"+t, [(-1.760, .275, .385, .945, 1.045, 4, .15), (-1.70, .270, .390, .94, 1.050, 4, .15), (-1.60, .285, .375, .95, 1.035, 3, .15)], 14, 28, "carbon", side=s); quad("scoop_in_"+t, [(-1761.5, s*288, 985), (-1761.5, s*372, 985), (-1761.5, s*365, 1035), (-1761.5, s*295, 1035)], "dark")
        for f, l, z in ((.40, .56, .628), (-2.62, .80, .822), (-2.05, .80, .790)): tube(f"trinco_{t}_{f}", [(f-.03, s*l, z), (f+.03, s*l, z)], .007, "metal", 8)
    foil("rw_main", [(0, -3.36, 1.000, .27, 6), (1.018, -3.36, 1.000, .27, 6)], "carbon", .11); foil("rw_flap", [(0, -3.60, 1.022, .105, 22), (1.018, -3.60, 1.022, .105, 22)], "carbon", .10)
    # assoalho e difusor chato com aletas
    H = [(-.38, .60), (-.40, .90), (-.86, .955), (-2.10, .955), (-2.12, .62), (-2.60, .62)]; plate("floor", [(.52, .60), (-.38, .60)][0:1]+H+[(a, -b) for a, b in H[::-1]]+[(.52, -.60)], "z", .048, .060, "carbon"); plate("diffuser", [(-2.60, .055), (-3.58, .150), (-3.58, .160), (-2.60, .068)], "l", -.76, .76, "carbon", 0)
    for l in np.linspace(-.76, .76, 7): plate(f"dif_{l:.2f}", [(-2.75, .066), (-3.585, .152), (-3.585, .050), (-3.0, .045)], "l", l-.003, l+.003, "carbon", 0)
    # traseira aberta: anteparo escuro, tela, escape
    quad("tail_in", [(-2990, -830, 250), (-2990, 830, 250), (-3190, 700, 748), (-3190, -700, 748)], "dark"); tube("exhaust", [(-3.00, .16, .36), (-3.22, .17, .35)], .042, "metal", 24); tube("exhaust_in", [(-3.221, .17, .35), (-3.223, .17, .35)], .036, "dark", 24)
    # frente: radiador e telas da boca
    quad("quina_fundo", [(905, -775, 90), (905, 775, 90), (905, 775, 385), (905, -775, 385)], "dark"); quad("boca_fundo", [(960, -620, 140), (960, 620, 140), (960, 620, 388), (960, -620, 388)], "dark")
    for s in (1, -1): quad(f"boca_tela{s}", [(1072, s*375, 150), (1010, s*590, 180), (1010, s*600, 376), (1072, s*375, 382)], "mesh")
    # duto do capo: rampa funda na frente e rasa atras (2026); vao com radiador (2022)
    if ano == 2026: P = [(742, 345, 360), (298, 400, 622), (298, -400, 622), (742, -345, 360)]; quad("duto_rampa", P, "paint")
    else: P = [(742, 345, 330), (298, 400, 470), (298, -400, 470), (742, -345, 330)]; quad("duto_fundo", P, "mesh")
    for s in (1, -1): quad(f"duto_l{s}", [(742, s*345, P[0][2]-5), (742, s*345, 492), (298, s*400, 618), (298, s*400, P[1][2]-5)], "paint" if ano == 2026 else "dark")
    quad("duto_f", [(741, -345, P[0][2]-5), (741, 345, P[0][2]-5), (741, 345, 490), (741, -345, 490)], "dark"); ano == 2022 and quad("duto_t", [(299, -400, P[1][2]-5), (299, 400, P[1][2]-5), (299, 400, 612), (299, -400, 612)], "dark")
    for s in (1, -1): quad(f"oval{s}", [(890, s*330, 415), (890, s*415, 415), (795, s*415, 445), (795, s*330, 445)], "dark")
    # barbatana de tubarao, argola de icar, limpador, antena, tomada de ar da base do vidro
    rec, bx = (-.25, .018) if ano == 2026 else (0, 0); q = np.linspace(0, 1, 14); a = [(-1.372-.298*(1-math.cos(u*math.pi/2)), 1.045+.185*math.sin(u*math.pi/2)) for u in q]; b = [(-1.670+.075*math.sin(math.pi*u)*(1-u*.4)+.075*u, 1.230-.192*u) for u in q[1:]]; plate("barbatana", [(f+rec, z-bx) for f, z in a+b], "l", -.005, .005, "ouro" if ano == 2026 else "fume", .001); plate("barb_base", [(-1.36+rec, 1.030-bx), (-1.36+rec, 1.056-bx), (-1.60+rec, 1.050-bx), (-1.60+rec, 1.020-bx)], "l", -.018, .018, "carbon", .002)
    tube("argola", [(-.985, .034*math.cos(x), 1.055+.034*math.sin(x)) for x in np.linspace(0, 2*math.pi, 25)], .006, "metal", 8); tube("antena", [(-1.27, .10, 1.055), (-1.34, .10, 1.21)], .0025, "dark", 6); tube("limpador", [(-.375, .10, .765), (-.66, -.20, .905)], .009, "dark", 8); tube("limpador2", [(-.56, -.05, .862), (-.80, -.36, .962)], .007, "dark", 8)
    loft("tomada", [(-.36, -.17, .17, .70, .765, 3, .3), (-.26, -.19, .19, .68, .752, 3, .3), (-.10, -.12, .12, .66, .708, 3, .3)], 20, 32, "carbon")


def rodas(ano):
    for t, o, r, w, s in (("FL", (0, TF/2, RF), RF, WF, 1), ("FR", (0, -TF/2, RF), RF, WF, -1), ("RL", (-WB, TR/2, RR), RR, WR, 1), ("RR", (-WB, -TR/2, RR), RR, WR, -1)):
        h = w/2; k = 96; b = .030; rim = .232; lado = [(rim+(r-b-rim)*u, h*(.93+.09*math.sin(math.pi*min(1, u*1.1)))) for u in np.linspace(0, 1, 7)]; sh = [(r-b+b*math.sin(x), h-b*.9+b*math.cos(x)) for x in np.linspace(.35, 1.45, 6)]; half = lado+sh; V, F = I.lathe(half+[(r, 0)]+[(a, -y) for a, y in half[::-1]], k, o, s); M = [0]*len(F)
        def add(v, f, m): n = len(V); V.extend(v); F.extend(tuple(x+n for x in q) for q in f); M.extend([m]*len(f))
        add(*I.lathe([(rim, h*.90), (rim+.004, h*.955), (rim-.008, h*.955), (rim-.016, h*.86), (rim-.022, -h*.8), (rim, -h*.9)], k, o, s), 1); add(*I.lathe([(0, h*.93), (.012, h*.93), (.014, h*.985), (.026, h*.985), (.033, h*.90), (.036, h*.62), (0, h*.62)], 32, o, s), 2); add(*I.lathe([(.034, h*.80), (.036, h*.93), (.043, h*.93), (.046, h*.78)], 32, o, s), 5)
        add(*I.lathe([(.05, h*.10), (.170, h*.10), (.170, h*-.06), (.05, h*-.06)], 48, o, s), 3)
        if ano == 2026: add(*I.lathe([(.040, h*.74), (.075, h*.80), (.150, h*.865), (.214, h*.885), (.220, h*.86)], k, o, s), 4)      # tampao liso
        else:
            for j in range(14):                         # 14 raios finos em pares
                x = 2*math.pi*j/14; P = []
                for rr, da, y0, y1, hw in ((.045, 0, .74, .50, .0075), (.13, .02, .80, .60, .0060), (rim*.955, .05, .90, .74, .0080)):
                    ca, sa = math.cos(x+da), math.sin(x+da)
                    for y in (y0, y1):
                        for q in (-hw, hw): P.append((o[0]+rr*ca-q*sa, o[1]+s*h*y, o[2]+rr*sa+q*ca))
                add(P, [f for e in (0, 4) for f in ((e, e+1, e+5, e+4), (e+2, e+3, e+7, e+6), (e, e+2, e+6, e+4), (e+1, e+3, e+7, e+5))], 1)
            add(*I.lathe([(.04, h*.72), (.062, h*.74), (.066, h*.50)], 40, o, s), 1)
        obj("wheel_"+t, V, F, ["rubber", "rim", "metal", "disc", "tampao", "accent"], M, origin=o)
    for s, t in ((1, "L"), (-1, "R")):
        for ax, cz, r, tr, w in ((0, RF+.006, .352, TF, WF), (-WB, RR+.006, .366, TR, WR)):
            q = np.linspace(-.42, math.pi+.42, 44); V = [(ax+r*math.cos(x), s*y, cz+r*math.sin(x)) for y in (.55, .925) for x in q]; n = len(q); obj(f"well_{t}_{ax}", V+[(ax, s*.55, cz)], [(i, i+1, n+i+1, n+i) for i in range(n-1)]+[(i, i+1, 2*n) for i in range(n-1)], "dark"); tube(f"hub_{t}_{ax}", [(ax, s*.55, cz), (ax, s*(tr/2-w*.1), cz)], .07, "carbon", 16)
            plate(f"pinca_{t}_{ax}", [(ax-.185, cz-.06), (ax-.185, cz+.08), (ax-.115, cz+.07), (ax-.115, cz-.05)], "l", s*(tr/2-.045), s*(tr/2+.045), "caliper", .006)


def build(ano):
    bpy.ops.wm.read_factory_settings(use_empty=True); materiais(ano); carenagem(ano); aero(ano); rodas(ano)
    for s, t in ((1, "L"), (-1, "R")):
        plate("door_in_"+t, [(-.55, .08), (-.55, .66), (-1.60, .69), (-1.60, .08)], "l", s*.70, s*.71, "carbon", 0)
        # gaiola
        tube("cage_a_"+t, [(-.60, s*.60, .30), (-.62, s*.56, .70), (-.98, s*.43, .915), (-1.15, s*.41, .965), (-1.64, s*.41, .965), (-1.70, s*.58, .60), (-1.70, s*.60, .10)], .019, "cage", 12)
        for a, b in ((.22, .52), (.50, .24)): tube(f"cage_d_{t}_{a}", [(-.62, s*.62, a), (-1.70, s*.62, b)], .017, "cage", 10)
    for n_, x, z in (("f", -1.15, .965), ("r", -1.64, .965)): tube("cage_"+n_, [(x, -.41, z), (x, 0, z+.03), (x, .41, z)], .019, "cage", 12)
    tube("cage_x", [(-1.70, -.58, .30), (-1.66, .41, .94)], .017, "cage", 10)
    # habitaculo: assoalho, parede corta-fogo, painel, tela, banco e piloto no centro
    plate("cab_floor", [(-.45, -.70), (-.45, .70), (-1.74, .70), (-1.74, -.70)], "z", .076, .085, "dark", 0); plate("firewall", [(-1.74, .08), (-1.74, .95), (-1.755, .95), (-1.755, .08)], "l", -.52, .52, "carbon", 0); plate("bulkhead", [(-.45, .08), (-.45, .62), (-.46, .62), (-.46, .08)], "l", -.70, .70, "dark", 0)
    loft("dash", [(-.50, -.60, .60, .46, .655, 5, .02), (-.66, -.64, .64, .48, .672, 5, .02), (-.74, -.64, .64, .50, .655, 5, .02)], 14, 48, "dark"); plate("dash_screen", [(-.742, .565), (-.742, .650), (-.744, .650), (-.744, .565)], "l", SEAT-.40, SEAT-.24, "screen", 0)
    for i in range(6): plate(f"switch_{i}", [(-.742, .52), (-.742, .535), (-.752, .535), (-.752, .52)], "l", SEAT-.42+.035*i, SEAT-.40+.035*i, ("accent", "white")[i % 2], .001)
    loft("seat", [(-1.00, SEAT-.21, SEAT+.21, .12, .26, 4, 0), (-1.30, SEAT-.22, SEAT+.22, .12, .34, 4, .1), (-1.52, SEAT-.22, SEAT+.22, .14, .70, 4, .15), (-1.64, SEAT-.19, SEAT+.19, .16, .90, 4, .2)], 20, 32, "dark"); loft("headpad", [(-1.60, SEAT-.15, SEAT+.15, .74, .94, 4, 0), (-1.55, SEAT-.14, SEAT+.14, .75, .93, 4, 0)], 4, 32, "dark")
    loft("driver", [(-1.05, SEAT-.17, SEAT+.17, .22, .46, 3, .2), (-1.28, SEAT-.20, SEAT+.20, .24, .60, 3, .3), (-1.48, SEAT-.20, SEAT+.20, .26, .66, 3, .3)], 16, 32, "suit")
    for s in (1, -1): tube(f"arm_{s}", [(-1.38, SEAT+s*.20, .58), (-1.15, SEAT+s*.25, .50), (-.88, SEAT+s*.15, .615)], [.055, .045, .035], "suit", 14)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=40, ring_count=24, radius=1); h = bpy.context.object; h.name = "helmet"; h.scale = (.125, .145, .132); h.location = I.B3((-1.40, SEAT, .815)); h.data.materials.append(I.MAT["accent"]); h.data.materials.append(I.MAT["visor"]); h.data.shade_smooth()
    for p in h.data.polygons: p.material_index = int(p.center.y > .35 and -.35 < p.center.z < .30)
    quad("tampa_painel", [(-385, 0, 706), (-400, 150, 704), (-446, 310, 700), (-540, 540, 694), (-640, 690, 688), (-690, 690, 668), (-690, -690, 668), (-640, -690, 688), (-540, -540, 694), (-446, -310, 700), (-400, -150, 704)], "dark")
    I.steering((-.84, SEAT, .640)); o = (-.84, SEAT, .640); I.mat("display", (.02, .02, .025), .25); q = I.obj("wheel_display", [(o[0]-.0165, o[1]-x, o[2]+y) for x, y in ((-.056, -.020), (.056, -.020), (.056, .040), (-.056, .040))], [(0, 1, 2, 3)], "display", smooth=False, origin=o); uv = q.data.uv_layers.new(name="UVMap").data
    for lp in q.data.loops: v = q.data.vertices[lp.vertex_index].co; uv[lp.index].uv = (float(v.x > 0), float(v.z > .01))
    if q.data.polygons[0].normal.y > 0: q.data.flip_normals()
    q.parent = bpy.data.objects["steering_rim"]; q.location = (0, 0, 0)


if __name__ == "__main__":
    ano = 2022 if "2022" in sys.argv else 2026; nome = "mc40" if ano == 2026 else "mc40_2022"; build(ano)
    if ano == 2026:                                       # em 2026 a asa anda 5 cm mais baixa
        for o in bpy.data.objects:
            if o.name.startswith(("rw_main", "rw_flap", "rw_end")): o.location.z -= .05
            if o.name.startswith("rw_post"):
                for v in o.data.vertices: v.co.z -= .05 if v.co.z > .9 else 0
    I.export(nome)
    if "--preview" in sys.argv: I.preview(nome)
