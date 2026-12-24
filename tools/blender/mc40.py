"""MC Tubarao MC40 #5 -> game/models/mc40.glb. Silhueta de Ford GT40 sobre chassi tubular, pintura preta com faixas vermelhas.
Forma e pintura observadas em videos publicos da equipe; medidas estimadas a partir do GT40 (4,2 x 1,95 x 1,08 m)."""
import math, os, sys
import bpy, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ir18 as I
from ir18 import loft, foil, tube, plate, text, obj, mat, wheel, pchip
WB, FRONT = 2.50, .44; I.A = WB*(1-FRONT); RF, RR, TF, TR, WF, WR = .315, .330, 1.62, 1.62, .27, .30; SEAT = 0.   # volante central (confirmado pelo usuario)
#        f     meia largura, baixo, centro, crista do para-lama
BODY = np.array([(.86, .50, .20, .345, .330), (.80, .68, .15, .405, .420), (.62, .84, .11, .500, .570), (.35, .94, .10, .590, .705), (0, .968, .10, .665, .775), (-.35, .955, .10, .715, .755), (-.70, .930, .10, .730, .690), (-1.10, .915, .10, .730, .650), (-1.60, .930, .10, .745, .710),
                 (-2.05, .970, .10, .780, .825), (-2.50, .988, .11, .800, .880), (-2.95, .975, .15, .800, .850), (-3.25, .950, .24, .785, .800), (-3.32, .93, .30, .765, .770)])
#        f     meia base, topo
CAB = np.array([(-.47, .20, .715), (-.56, .43, .770), (-.75, .585, .885), (-1.00, .655, 1.005), (-1.20, .675, 1.060), (-1.40, .675, 1.080), (-1.70, .655, 1.060), (-2.05, .600, .990), (-2.45, .500, .900), (-2.80, .38, .815)])
tab = lambda T, f: pchip(-T[:, 0], T[:, 1:], -np.atleast_1d(np.asarray(f, float)))


def body_pt(f, a):
    """Ponto da carenagem: a = 0 na soleira, 1 no eixo do carro."""
    w, zb, zc, zs = tab(BODY, f)[0]; t = a*math.pi/2; x = math.cos(t)**.52; u = math.sin(t)**.50; top = zc+(zs-zc)*math.exp(-((x-.78)/.21)**2)
    return np.array((f, w*x*(1-.05*(1-u)), zb+(top-zb)*u))


def cab_pt(f, a, k=1.):
    w, zt = tab(CAB, f)[0]; t = a*math.pi/2; u = math.sin(t)**.85; return np.array((f, k*w*math.cos(t)**.72*(1-.20*u), .64+(k*(zt-.64))*u))


def livery():
    """Preto com faixas vermelhas inclinadas; textura de uma dimensao ao longo de x - 0,9 z."""
    n = 2048; w = np.linspace(-1.5, 3.5, n); a = np.ones((4, n, 4), "f4"); red = np.zeros(n, bool)
    for p, q in ((.62, .74), (.92, 1.08), (1.28, 1.48), (1.72, 9)): red |= (w > p) & (w < q)
    a[..., :3] = np.where(red[None, :, None], (.80, .045, .05), (.045, .045, .05)); im = bpy.data.images.new("mc40_livery", n, 4); im.pixels.foreach_set(a.ravel()); im.pack()
    mat("livery", (1, 1, 1), .22, .0, 1.); t = I.MAT["livery"].node_tree; x = t.nodes.new("ShaderNodeTexImage"); x.image = im; t.links.new(x.outputs[0], t.nodes["Principled BSDF"].inputs["Base Color"])


def paint_uv(o):
    me = o.data; uv = me.uv_layers.new(name="UVMap").data; co = o.matrix_world
    for lp in me.loops:
        c = me.vertices[lp.vertex_index].co; f, z = c.y-I.A, c.z; uv[lp.index].uv = (min(.999, max(.001, (-f-.9*z+1.5)/5)), .5)


def shell(name, fn, F, na, mats, pick, arches=()):
    """Casca simetrica fn(f, a). Vertices perto dos arcos de roda vao para o circulo: corte limpo."""
    A = np.linspace(0, 1, na); V = [fn(f, a) for f in F for a in A]; V = np.array(V); keep = np.ones(len(V), bool)
    for cf, cz, r in arches:
        d = np.hypot(V[:, 0]-cf, V[:, 2]-cz); near = (d < r) & (d > r-.03) & (V[:, 1] > .5); s = r/np.maximum(d[near], 1e-6); V[near, 0] = cf+(V[near, 0]-cf)*s; V[near, 2] = cz+(V[near, 2]-cz)*s; keep &= ~((d < r-.03) & (V[:, 1] > .5))
    n = len(V); W = np.vstack([V, V*(1, -1, 1)]); Q, M = [], []
    for i in range(len(F)-1):
        for j in range(na-1):
            q = (i*na+j, i*na+j+1, (i+1)*na+j+1, (i+1)*na+j)
            if not keep[list(q)].all(): continue
            c = V[list(q)].mean(0); m = pick(c, (A[j]+A[j+1])/2)
            if m is None: continue
            Q += [q, tuple(n+x for x in q)]; M += [m, m]
    return obj(name, W, Q, mats, M)


def patch(name, f0, f1, a0, a1, m, lift=.003, skew=0.):
    """Recorte de borda limpa sobre a carenagem, dos dois lados."""
    U, W = np.linspace(0, 1, 14), np.linspace(0, 1, 14); P = [body_pt(f0+(f1-f0)*u+skew*(w-.5), a0+(a1-a0)*w) for u in U for w in W]; c = np.array((0, .45, .30)); P = [p+lift*(d/np.linalg.norm(d)) for p in P for d in [(p-c)*(0, 1, 1)]]
    Q = [(i*14+j, i*14+j+1, (i+1)*14+j+1, (i+1)*14+j) for i in range(13) for j in range(13)]; obj(name, P+[p*(1, -1, 1) for p in P], Q+[tuple(196+x for x in q) for q in Q], m)


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mat("paint", (.012, .012, .014), .22, 0, 1.); mat("accent", (.62, .012, .014), .3, 0, 1.); mat("white", (.85, .86, .88), .4, 0, .5); mat("carbon", (.018, .019, .021), .42, .2, .3); mat("rubber", (.016, .016, .017), .82); mat("rim", (.02, .02, .022), .35, .7)
    mat("metal", (.55, .56, .58), .28, 1.); mat("disc", (.07, .065, .06), .55, .5); mat("glass", (.50, .58, .62), .03, 0, 0, .10); mat("dark", (.008, .008, .009), .9); mat("screen", (.05, .55, .75), .4, 0, 0, 1, 1.2); mat("red_light", (1, .03, .02), .4, 0, 0, 1, 2.)
    mat("suit", (.35, .02, .02), .85); mat("visor", (.02, .02, .03), .06, .6, 1.); mat("lamp", (.75, .78, .80), .12, .3, 1.); mat("cage", (.03, .03, .033), .5); livery()
    def skin(c, a):
        f, l, z = c
        if -1.74 < f < -.66 and l < .55 and a > .5: return None                       # vao da cabine
        return 0
    paint_uv(shell("body", body_pt, np.linspace(.86, -3.32, 260), 84, ["livery"], skin, ((0, RF, .372), (-WB, RR, .388))))
    patch("headlamps", .42, .63, .40, .66, "lamp", skew=-.06); patch("rad_out", -.16, -.40, .80, .93, "dark", skew=.05); patch("side_in", -1.66, -1.84, .13, .34, "dark", skew=.04); patch("deck_out", -2.18, -2.52, .60, .72, "dark")
    def cab(c, a):
        f, l, z = c
        if -1.10 < f and a > .508: return 2 if f < -.94 else 1                         # para-brisa e faixa branca no topo
        if -1.66 < f < -.74 and .10 < a < .458: return 1   # vidro lateral
        return 0
    paint_uv(shell("cabin", cab_pt, np.linspace(-.47, -2.80, 150), 60, ["livery", "glass", "white"], cab)); shell("cabin_liner", lambda f, a: cab_pt(f, a, .975), np.linspace(-.60, -1.80, 80), 60, ["dark"], lambda c, a: None if cab(c, a) == 1 else 0)
    # frente: boca, defletor e aletas; traseira: painel, lanternas, difusor
    nose = [body_pt(.86, a) for a in np.linspace(0, 1, 30)]; obj("nose", [(.86, y, z) for _, y, z in nose]+[(.86, -y, z) for _, y, z in nose[::-1]], [tuple(range(60))], "dark", smooth=False)
    tail = [body_pt(-3.32, a) for a in np.linspace(0, 1, 40)]; obj("tail", [(-3.32, y, z) for _, y, z in tail]+[(-3.32, -y, z) for _, y, z in tail[::-1]], [tuple(range(80))], "paint", smooth=False)
    half = [(1.02, 0), (1.0, .45), (.86, .80), (.42, .97), (.38, .97)]; plate("splitter", half+[(f, -l) for f, l in half[::-1]], "z", .070, .085, "accent")
    half = [(-.38, .90), (-.40, .97), (-2.08, .985), (-2.10, .60), (-3.0, .60)]; plate("floor", [(.38, .55), (-.38, .55)]+half+[(f, -l) for f, l in half[::-1]]+[(-.38, -.55), (.38, -.55)], "z", .060, .075, "carbon"); plate("diffuser", [(-2.95, .07), (-3.42, .24), (-3.42, .255), (-2.95, .085)], "l", -.62, .62, "carbon", 0)
    plate("tail_mesh", [(-3.325, .42), (-3.325, .62), (-3.33, .62), (-3.33, .42)], "l", -.45, .45, "dark", 0)
    for s, t in ((1, "L"), (-1, "R")):
        for y in (.60, .74): V, F = I.lathe([(0, 0), (.052, 0), (.052, -.02)], 32, (0, 0, 0), 1); obj(f"lamp_{t}_{y}", [(-3.335-b*0, s*y+a, .66+c) for a, b, c in V], F, "red_light", smooth=False)
        for z in (.26, .37): plate(f"dive_{t}_{z}", [(.62, s*.80), (.30, s*.925), (.30, s*1.0), (.52, s*.96)], "z", z, z+.008, "accent", .002)
        tube("exhaust_"+t, [(-3.10, s*.20, .34), (-3.40, s*.20, .34)], .034, "metal", 20)
        plate("rw_end_"+t, [(-3.12, .90), (-3.12, 1.10), (-3.52, 1.12), (-3.56, .92)], "l", s*.90, s*.912, "accent"); plate("rw_post_"+t, [(-3.05, .78), (-3.22, 1.0), (-3.38, 1.0), (-3.28, .74)], "l", s*.42, s*.432, "carbon")
        tube("mirror_arm_"+t, [(-.80, s*.80, .67), (-.82, s*.90, .76)], .012, "paint", 10); loft("mirror_"+t, [(-.90, .83, 1.0, .745, .845, 4, 0), (-.82, .82, 1.01, .74, .85, 3, 0), (-.74, .87, .96, .765, .825, 2.4, 0)], 14, 28, ["paint"], side=s); plate("mirror_glass_"+t, [(-.903, .755), (-.903, .835), (-.901, .835), (-.901, .755)], "l", s*.84, s*.99, "metal", 0)
        plate("door_in_"+t, [(-.55, .08), (-.55, .66), (-1.74, .70), (-1.74, .08)], "l", s*.70, s*.71, "carbon", 0)
        # contorno da porta
        P = [body_pt(f, a) for f, a in [(-.62, x) for x in np.linspace(.10, .56, 14)]]+[body_pt(f, .56) for f in np.linspace(-.7, -1.55, 12)]+[body_pt(f, a) for f, a in [(-1.60, x) for x in np.linspace(.56, .10, 14)]]; tube("door_"+t, [(p[0], s*(p[1]+.001), p[2]+.001) for p in P], .0035, "dark", 6)
        # gaiola
        tube("cage_a_"+t, [(-.60, s*.60, .30), (-.62, s*.56, .70), (-.98, s*.43, .915), (-1.15, s*.41, .965), (-1.64, s*.41, .965), (-1.70, s*.58, .60), (-1.70, s*.60, .10)], .019, "cage", 12)
        for a, b in ((.22, .52), (.50, .24)): tube(f"cage_d_{t}_{a}", [(-.62, s*.62, a), (-1.70, s*.62, b)], .017, "cage", 10)
        # cavas de roda e cubos
        for ax, cz, r, tr, w in ((0, RF, .372, TF, WF), (-WB, RR, .388, TR, WR)):
            q = np.linspace(-.35, math.pi+.35, 40); V = [(ax+r*math.cos(x), s*y, cz+r*math.sin(x)) for y in (.55, .945) for x in q]; obj(f"well_{t}_{ax}", V+[(ax, s*.55, cz)], [(i, i+1, 41+i, 40+i) for i in range(39)]+[(i, i+1, 80) for i in range(39)], "dark"); tube(f"hub_{t}_{ax}", [(ax, s*.55, cz), (ax, s*(tr/2-w*.1), cz)], .07, "carbon", 16)
    for n_, x, z in (("f", -1.15, .965), ("r", -1.64, .965)): tube("cage_"+n_, [(x, -.41, z), (x, 0, z+.03), (x, .41, z)], .019, "cage", 12)
    tube("cage_x", [(-1.70, -.58, .30), (-1.66, .41, .94)], .017, "cage", 10)
    foil("rw_main", [(0, -3.14, 1.05, .31, 7), (.905, -3.14, 1.05, .31, 7)], "carbon", .11); plate("rw_gurney", [(-3.445, 1.075), (-3.445, 1.10), (-3.45, 1.10), (-3.45, 1.075)], "l", -.90, .90, "accent", 0)
    plate("scoop_in", [(-1.50, 1.07), (-1.50, 1.135), (-1.505, 1.135), (-1.505, 1.07)], "l", -.10, .10, "dark", 0); loft("scoop", [(-1.505, -.12, .12, 1.03, 1.145, 4, .1), (-1.8, -.11, .11, .98, 1.12, 3.5, .1), (-2.2, -.05, .05, .90, .97, 3, .1)], 24, 32, "paint", cap=False)
    # habitaculo: assoalho, parede corta-fogo, painel, tela, banco e piloto no centro
    plate("cab_floor", [(-.45, -.70), (-.45, .70), (-1.74, .70), (-1.74, -.70)], "z", .076, .085, "dark", 0); plate("firewall", [(-1.74, .08), (-1.74, .95), (-1.755, .95), (-1.755, .08)], "l", -.52, .52, "carbon", 0); plate("bulkhead", [(-.45, .08), (-.45, .62), (-.46, .62), (-.46, .08)], "l", -.70, .70, "dark", 0)
    loft("dash", [(-.50, -.60, .60, .46, .655, 5, .02), (-.66, -.64, .64, .48, .672, 5, .02), (-.74, -.64, .64, .50, .655, 5, .02)], 14, 48, "dark"); plate("dash_screen", [(-.742, .565), (-.742, .650), (-.744, .650), (-.744, .565)], "l", SEAT-.40, SEAT-.24, "screen", 0)
    for i in range(6): plate(f"switch_{i}", [(-.742, .52), (-.742, .535), (-.752, .535), (-.752, .52)], "l", SEAT-.42+.035*i, SEAT-.40+.035*i, ("accent", "white")[i % 2], .001)
    loft("seat", [(-1.00, SEAT-.21, SEAT+.21, .12, .26, 4, 0), (-1.30, SEAT-.22, SEAT+.22, .12, .34, 4, .1), (-1.52, SEAT-.22, SEAT+.22, .14, .70, 4, .15), (-1.64, SEAT-.19, SEAT+.19, .16, .90, 4, .2)], 20, 32, "dark"); loft("headpad", [(-1.60, SEAT-.15, SEAT+.15, .74, .94, 4, 0), (-1.55, SEAT-.14, SEAT+.14, .75, .93, 4, 0)], 4, 32, "dark")
    loft("driver", [(-1.05, SEAT-.17, SEAT+.17, .22, .46, 3, .2), (-1.28, SEAT-.20, SEAT+.20, .24, .60, 3, .3), (-1.48, SEAT-.20, SEAT+.20, .26, .66, 3, .3)], 16, 32, "suit")
    for s in (1, -1): tube(f"arm_{s}", [(-1.38, SEAT+s*.20, .58), (-1.15, SEAT+s*.25, .50), (-.88, SEAT+s*.15, .615)], [.055, .045, .035], "suit", 14)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=40, ring_count=24, radius=1); h = bpy.context.object; h.name = "helmet"; h.scale = (.125, .145, .132); h.location = I.B3((-1.40, SEAT, .815)); h.data.materials.append(I.MAT["accent"]); h.data.materials.append(I.MAT["visor"]); h.data.shade_smooth()
    for p in h.data.polygons: p.material_index = int(p.center.y > .35 and -.35 < p.center.z < .30)
    I.steering((-.84, SEAT, .640))
    for t, o, r, w, s in (("FL", (0, TF/2, RF), RF, WF, 1), ("FR", (0, -TF/2, RF), RF, WF, -1), ("RL", (-WB, TR/2, RR), RR, WR, 1), ("RR", (-WB, -TR/2, RR), RR, WR, -1)): wheel(t, o, r, w, s, .235)
    # numeros nas portas e no capo
    for s in (1, -1):
        p = body_pt(-1.10, .28); plate(f"num_bg_{s}", [(-.94, .30), (-.94, .56), (-1.26, .56), (-1.26, .30)], "l", s*(.921), s*(.924), "white", 0); text("5", .24, (-1.10, s*.926, .43), (math.pi/2, 0, -s*math.pi/2), "paint", f"num_{s}")
    text("5", .26, (.12, 0, .652), (math.radians(11), 0, math.pi), "white", "num_nose"); text("MC TUBARAO", .075, (-1.018, 0, 1.020), (math.radians(20), 0, math.pi), "accent", "strip")


if __name__ == "__main__":
    build(); I.export("mc40")
    if "--preview" in sys.argv: I.preview("mc40")
