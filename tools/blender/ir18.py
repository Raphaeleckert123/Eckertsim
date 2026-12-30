"""Dallara IR-18 (kit de superspeedway) -> game/carros/ir18/ir18.glb
Coordenadas de projeto: f = metros a frente do eixo dianteiro, l = esquerda, z = altura do solo.
Medidas da carroceria tiradas da vista lateral; 5000 x 2011 mm, entre-eixos 3050 mm."""
import math, os, sys
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
import bpy, bmesh, numpy as np
from mathutils import Vector
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
WB, FRONT = 3.05, .466; A = WB*(1-FRONT)                       # origem: no chao, sob o centro de massa
RF, RR, TF, TR = .325, .352, 1.72, 1.64; WF, WR = .285, .365
B3 = lambda p: (-p[1], p[0]+A, p[2])
MAT = {}


def mat(n, c, rough=.35, metal=0., coat=0., alpha=1., emit=0.):
    m = bpy.data.materials.new(n); m.use_nodes = True; p = m.node_tree.nodes["Principled BSDF"].inputs
    p["Base Color"].default_value = (*c, 1); p["Roughness"].default_value = rough; p["Metallic"].default_value = metal
    p["Coat Weight"].default_value = coat; p["Alpha"].default_value = alpha
    if emit: p["Emission Color"].default_value = (*c, 1); p["Emission Strength"].default_value = emit
    if alpha < 1: m.surface_render_method = "BLENDED"
    MAT[n] = m


def obj(name, v, f, mats, idx=None, smooth=True, origin=None, sub=0, bevel=0.):
    me = bpy.data.meshes.new(name); o0 = np.array(origin or (0, 0, 0)); me.from_pydata([B3(np.array(p)-o0) if origin is None else Vector((-(p[1]-o0[1]), p[0]-o0[0], p[2]-o0[2])) for p in v], [], [tuple(q) for q in f])
    for m in ([mats] if isinstance(mats, str) else mats): me.materials.append(MAT[m])
    if idx is not None: me.polygons.foreach_set("material_index", idx)
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    if smooth: me.shade_smooth()
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    if origin is not None: o.location = B3(origin)
    if bevel: b = o.modifiers.new("b", "BEVEL"); b.width = bevel; b.segments = 2; b.limit_method = "ANGLE"
    if smooth: o.modifiers.new("e", "EDGE_SPLIT").split_angle = math.radians(38)
    return o


def livery_tex():
    n = 2048; a = np.zeros((4, n, 4), "f4"); u = (np.arange(n)+.5)/n-.5; a[..., 3] = 1
    a[..., :3] = np.where((u < -.006)[None, :, None], (.85, .16, .01), np.where((u < .006)[None, :, None], (.85, .85, .87), (.012, .035, .16)))
    im = bpy.data.images.new("livery", n, 4); im.colorspace_settings.name = "sRGB"; a[..., :3] = np.where(a[..., :3] < .0031308, a[..., :3]*12.92, 1.055*a[..., :3]**(1/2.4)-.055)
    im.pixels.foreach_set(a.ravel()); im.pack(); mat("livery", (1, 1, 1), .28, .2, 1.); t = MAT["livery"].node_tree; x = t.nodes.new("ShaderNodeTexImage"); x.image = im; t.links.new(x.outputs[0], t.nodes["Principled BSDF"].inputs["Base Color"])


def pchip(x, y, q):
    """Interpolacao monotona: superficies lisas sem ondular entre as estacoes."""
    x, y = np.asarray(x, float), np.asarray(y, float); h = np.diff(x); d = np.diff(y, axis=0)/h[:, None]; m = np.zeros_like(y); m[0], m[-1] = d[0], d[-1]
    a, b = d[:-1], d[1:]; w1, w2 = (2*h[1:]+h[:-1])[:, None], (h[1:]+2*h[:-1])[:, None]
    with np.errstate(divide="ignore", invalid="ignore"): m[1:-1] = np.where(a*b > 0, (w1+w2)/(w1/a+w2/b), 0)
    i = np.clip(np.searchsorted(x, q)-1, 0, len(x)-2); t = ((q-x[i])/h[i])[:, None]; H = h[i][:, None]
    return (1+2*t)*(1-t)**2*y[i]+t*(1-t)**2*H*m[i]+t*t*(3-2*t)*y[i+1]+t*t*(t-1)*H*m[i+1]


def loft(name, st, n=64, k=56, mats="paint", edge=None, drop=None, side=1, cap=True, **kw):
    """st: linhas (f, l_dentro, l_fora, z_baixo, z_cima, expoente, estreitamento no topo)."""
    st = np.array(sorted(st), float); q = np.linspace(st[0, 0], st[-1, 0], n); P = pchip(st[:, 0], st[:, 1:], q); a = np.linspace(0, 2*np.pi, k, endpoint=False)
    V = []
    for f, (li, lo, zb, zt, e, tp) in zip(q, P):
        c, s = np.cos(a), np.sin(a); y = np.sign(c)*abs(c)**(2/e); z = np.sign(s)*abs(s)**(2/e); u = (z+1)/2
        V += [(f, side*((li+lo)/2+(lo-li)/2*yy*(1-tp*uu**1.5)), zb+(zt-zb)*uu) for yy, uu in zip(y, u)]
    V = np.array(V); F, I = [], []
    for i in range(n-1):
        for j in range(k):
            fc = (i*k+j, i*k+(j+1) % k, (i+1)*k+(j+1) % k, (i+1)*k+j); c = V[list(fc)].mean(0)
            if drop and drop(c): continue
            F.append(fc); I.append(0)
    if cap:
        for i in (0, n-1): F.append(tuple(range(i*k, i*k+k))); I.append(0)
    o = obj(name, V, F, "livery" if edge else mats, I, **kw)
    if edge:
        me = o.data; uv = me.uv_layers.new(name="UVMap").data
        for lp in me.loops:
            c = me.vertices[lp.vertex_index].co; f, l, z = c.y-A, -c.x, c.z; uv[lp.index].uv = (min(.999, max(.001, .5+(z-edge(f))*.6)), .5)
    return o


def skin(name, st, crease=(), n=90, per=7, mats="paint", edge=None, drop=None, side=1, both=False, caps=(False, False), thick=0.):
    """Superficie de carroceria: st = [(f, [(l, z), ...])], mesma quantidade de pontos por secao, do topo para baixo.
    Curva suave entre pontos; em 'crease' a tangente quebra e nasce uma linha de carater. both: espelha e fecha (l=0 nas pontas)."""
    st = sorted(st, key=lambda q: q[0]); f0 = np.array([q[0] for q in st]); C = np.array([q[1] for q in st], float); K = C.shape[1]; q = np.linspace(f0[0], f0[-1], n); P = pchip(f0, C.reshape(len(f0), -1), q).reshape(n, K, 2); brk = {0, K-1} | set(crease)
    ring = []
    for j in range(K-1):
        a, b = P[:, j], P[:, j+1]; pa = P[:, j-1] if j not in brk else (a*np.array([-1, 1]) if both and j == 0 and False else a); pb = P[:, j+2] if j+1 not in brk else b
        ma = (b-pa)/2 if j not in brk else (b-a)*.9; mb = (pb-a)/2 if j+1 not in brk else (b-a)*.9
        if both and j == 0 and 0 not in crease: ma[:, 1] = 0
        if both and j == K-2 and K-1 not in crease: mb[:, 1] = 0
        for t in np.linspace(0, 1, per, endpoint=False): ring.append((1+2*t)*(1-t)**2*a+t*(1-t)**2*ma+t*t*(3-2*t)*b+t*t*(t-1)*mb)
    ring.append(P[:, -1]); G = np.stack(ring, 1)
    if both: G = np.concatenate([G, (G*np.array([-1, 1]))[:, -2:0:-1]], 1)
    k = G.shape[1]; V = np.concatenate([np.repeat(q[:, None, None], k, 1), G*np.array([side, 1])], 2).reshape(-1, 3); m = k if both else k-1; F = []
    for i in range(n-1):
        for j in range(m):
            fc = (i*k+j, i*k+(j+1) % k, (i+1)*k+(j+1) % k, (i+1)*k+j)
            if drop and drop(V[list(fc)].mean(0)): continue
            F.append(fc)
    for on, i in zip(caps, (0, n-1)):
        if on: F.append(tuple(range(i*k, i*k+k)))
    o = obj(name, V, F, "livery" if edge else mats)
    if thick: md = o.modifiers.new("s", "SOLIDIFY"); md.thickness = thick; md.offset = 0; o.modifiers.move(len(o.modifiers)-1, 0)
    if edge:
        me = o.data; uv = me.uv_layers.new(name="UVMap").data
        for lp in me.loops: c = me.vertices[lp.vertex_index].co; uv[lp.index].uv = (min(.999, max(.001, .5+(c.z-edge(c.y-A))*.6)), .5)
    return o


def seam(o, pts, w=.0022):
    """Emenda de painel: fita escura fina assentada na superficie de o."""
    pts = [Vector(B3(p)) for p in pts]; dg = bpy.context.evaluated_depsgraph_get(); ev = o.evaluated_get(dg); V, F = [], []
    fine = [a.lerp(b, t) for a, b in zip(pts, pts[1:]) for t in np.linspace(0, 1, 14, endpoint=False)]+[pts[-1]]; hit = []
    for p in fine:
        ok, loc, nn, _ = ev.closest_point_on_mesh(p)
        if ok: hit.append((loc, nn))
    for i, (loc, nn) in enumerate(hit):
        d = (hit[min(i+1, len(hit)-1)][0]-hit[max(i-1, 0)][0]); a = d.cross(nn)
        if a.length < 1e-6: a = Vector((1, 0, 0))
        a.normalize(); nn = nn if nn.dot(loc-Vector((0, loc.y, .4))) > 0 else -nn; V += [loc+a*w+nn*.0012, loc-a*w+nn*.0012]
    me = bpy.data.meshes.new("seam"); me.from_pydata(V, [], [(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(len(hit)-1)]); me.materials.append(MAT["gap"]); q = bpy.data.objects.new("seam", me); bpy.context.collection.objects.link(q); return q


def decal(txt, size, p, side, m, on):
    """Texto projetado na lateral, colado na superficie."""
    o = text(txt, size, p, (math.pi/2, 0, math.pi/2 if side < 0 else -math.pi/2), m, "decal"); bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); o.select_set(False)
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.subdivide_edges(bm, edges=bm.edges, cuts=3, use_grid_fill=True); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()
    w = o.modifiers.new("w", "SHRINKWRAP"); w.target = on; w.wrap_method = "PROJECT"; w.use_project_x = True; w.use_project_y = w.use_project_z = False; w.use_negative_direction = w.use_positive_direction = True; w.offset = .0025; w.wrap_mode = "ABOVE_SURFACE"; return o


def foil(name, sec, mats="paint", t=.10, n=18, both=True):
    """Asa: sec = [(l, f_bordo_ataque, z, corda, angulo)]. Asa invertida, gera forca para baixo."""
    sec = sorted(sec); sec = [(-s[0], *s[1:]) for s in sec[::-1] if s[0] > 0]+sec if both else sec; V, F = [], []
    u = (1-np.cos(np.linspace(0, np.pi, n)))/2; th = 5*t*(.2969*np.sqrt(u)-.126*u-.3516*u**2+.2843*u**3-.1015*u**4); cam = -.045*4*u*(1-u)
    pr = np.r_[np.c_[u, cam+th], np.c_[u, cam-th][-2:0:-1]]; k = len(pr)
    for l, f, z, c, an in sec:
        s, co = math.sin(math.radians(an)), math.cos(math.radians(an)); V += [(f-c*(x*co+y*s), l, z+c*(y*co+x*s)) for x, y in pr]
    for i in range(len(sec)-1): F += [(i*k+j, i*k+(j+1) % k, (i+1)*k+(j+1) % k, (i+1)*k+j) for j in range(k)]
    F += [tuple(range(k)), tuple(range(len(V)-k, len(V)))]; return obj(name, V, F, mats)


def tube(name, pts, r, m="carbon", k=10, flat=1.):
    pts = [Vector(p) for p in pts]; V, F = [], []
    for i, p in enumerate(pts):
        d = (pts[min(i+1, len(pts)-1)]-pts[max(i-1, 0)]).normalized(); up = Vector((0, 0, 1)) if abs(d.z) < .9 else Vector((1, 0, 0)); a = d.cross(up).normalized(); b = a.cross(d); rr = r[i] if hasattr(r, "__len__") else r
        V += [tuple(p+a*rr*math.cos(t)*1.+b*rr*flat*math.sin(t)) for t in np.linspace(0, 2*math.pi, k, endpoint=False)]
    for i in range(len(pts)-1): F += [(i*k+j, i*k+(j+1) % k, (i+1)*k+(j+1) % k, (i+1)*k+j) for j in range(k)]
    F += [tuple(range(k)), tuple(range(len(V)-k, len(V)))]; return obj(name, V, F, m)


def plate(name, poly, axis, a, b, m, bevel=.004):
    """Chapa: poligono extrudado de a ate b. axis 'z': (f,l); 'l': (f,z)."""
    mk = (lambda p, q: (p[0], p[1], q)) if axis == "z" else (lambda p, q: (p[0], q, p[1])); n = len(poly); V = [mk(p, a) for p in poly]+[mk(p, b) for p in poly]
    return obj(name, V, [tuple(range(n)), tuple(range(n, 2*n))]+[(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)], m, smooth=False, bevel=bevel)


def lathe(prof, k, o, sgn):                                     # perfil (raio, lateral); + = para fora
    V = [(o[0]+r*math.cos(t), o[1]+sgn*y, o[2]+r*math.sin(t)) for r, y in prof for t in np.linspace(0, 2*math.pi, k, endpoint=False)]
    return V, [(i*k+j, i*k+(j+1) % k, (i+1)*k+(j+1) % k, (i+1)*k+j) for i in range(len(prof)-1) for j in range(k)]


def wheel(tag, o, r, w, sgn, rim=.205):
    h = w/2; k = 96; b = .035
    side = [(rim+(r-b-rim)*u, h*(.90+.13*math.sin(math.pi*min(1, u*1.1)))) for u in np.linspace(0, 1, 7)]
    sh = [(r-b+b*math.sin(t), h-b*.9+b*math.cos(t)) for t in np.linspace(.35, 1.45, 6)]
    half = side+sh; prof = half+[(r, 0)]+[(a, -y) for a, y in half[::-1]]
    V, F = lathe(prof, k, o, sgn); I = [0]*len(F)
    # faixa fina na lateral do pneu (composto)
    for i in range(len(F)):
        if i//k == 5 and False: I[i] = 4
    def add(v, f, m):
        n = len(V); V.extend(v); F.extend(tuple(x+n for x in q) for q in f); I.extend([m]*len(f))
    add(*lathe([(rim, h*.9), (rim+.004, h*.93), (rim-.012, h*.93), (rim-.02, h*.80), (rim-.025, -h*.8), (rim, -h*.9)], k, o, sgn), 1)
    add(*lathe([(0, h*.80), (.022, h*.80), (.03, h*.72), (.03, h*.55), (.055, h*.52), (.06, h*.35), (0, h*.35)], 32, o, sgn), 2)
    add(*lathe([(.05, h*.12), (.165, h*.12), (.165, h*-.02), (.05, h*-.02)], 48, o, sgn), 3)               # disco de freio
    for s in range(6):
        for d in (-.13, .13):
            t = s*math.pi/3; a0, a1 = t+d*1.0, t+d*1.35; P = []
            for rr, aa, y0, y1, hw in ((.045, a0, .50, .34, .010), (rim*.93, a1, .74, .58, .012)):
                ca, sa = math.cos(aa), math.sin(aa)
                for y in (y0, y1):
                    for q in (-hw, hw): P.append((o[0]+rr*ca-q*sa, o[1]+sgn*h*y, o[2]+rr*sa+q*ca))
            add(P, [(0, 1, 5, 4), (2, 3, 7, 6), (0, 2, 6, 4), (1, 3, 7, 5), (4, 5, 7, 6)], 1)
    return obj("wheel_"+tag, V, F, ["rubber", "rim", "metal", "disc", "white"], I, origin=o)


def text(s, size, loc, rot, m, name):
    c = bpy.data.curves.new(name, "FONT"); c.body = s; c.size = size; c.align_x = "CENTER"; c.align_y = "CENTER"; c.extrude = .0015; c.offset = .006; c.shear = .15; o = bpy.data.objects.new(name, c); bpy.context.collection.objects.link(o)
    o.location = B3(loc); o.rotation_euler = rot; o.data.materials.append(MAT[m]); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); mw = o.matrix_world.copy(); bpy.data.objects.remove(o); n = bpy.data.objects.new(name, me); n.matrix_world = mw; bpy.context.collection.objects.link(n); return n


def steering(o):
    tl = math.radians(18); fr = lambda x, y, d: (o[0]+d, o[1]+x, o[2]+y); V, F, I = [], [], []   # sem inclinacao: o jogo inclina e gira em torno da coluna
    def add(v, f, m): n = len(V); V.extend(v); F.extend(tuple(a+n for a in q) for q in f); I.extend([m]*len(f))
    out = [(.135*math.copysign(abs(math.cos(t))**.55, math.cos(t)), .078*math.copysign(abs(math.sin(t))**.6, math.sin(t))) for t in np.linspace(0, 2*math.pi, 48, endpoint=False)]; n = 48
    add([fr(x*k, y*k, d) for k, d in ((.93, -.012), (1, -.004), (1, .010), (.93, .018)) for x, y in out], [(i*n+j, i*n+(j+1) % n, (i+1)*n+(j+1) % n, (i+1)*n+j) for i in range(3) for j in range(n)]+[tuple(range(n)), tuple(range(3*n, 4*n))], 0)
    add([fr(x, y, -.0135) for x, y in ((-.058, -.022), (.058, -.022), (.058, .042), (-.058, .042))], [(0, 1, 2, 3)], 1)
    for s in (1, -1):
        g = [fr(s*(.142+.012*math.cos(t)), y, .002+.016*math.sin(t)) for y in np.linspace(-.075, .07, 8) for t in np.linspace(0, 2*math.pi, 12, endpoint=False)]; add(g, [(i*12+j, i*12+(j+1) % 12, (i+1)*12+(j+1) % 12, (i+1)*12+j) for i in range(7) for j in range(12)]+[tuple(range(12)), tuple(range(84, 96))], 2)
        for q, y in enumerate((-.045, -.012, .021)):
            add([fr(s*.088+.0085*math.cos(t), y+.0085*math.sin(t), d) for d in (-.012, -.020) for t in np.linspace(0, 2*math.pi, 14, endpoint=False)], [(j, (j+1) % 14, 14+(j+1) % 14, 14+j) for j in range(14)]+[tuple(range(14, 28))], 3+(q+(s > 0)) % 3)
    obj("steering_rim", V, F, ["carbon", "screen", "dark", "accent", "white", "red_light"], I, origin=o); column(o)


def column(o):
    tl = math.radians(18); tube("column", [(o[0]+d*math.cos(tl), o[1], o[2]-d*math.sin(tl)) for d in (.012, .22)], .02, "metal")


def cosworth(o):
    """Volante Cosworth: placa de carbono, punhos grossos, leds e tela em cima, botoes coloridos nas laterais, tres seletores embaixo, borboletas atras."""
    V, F, I = [], [], []; names = ["carbon", "dark", "metal", "b_green", "b_blue", "b_yellow", "b_red", "b_purple", "b_orange", "b_grey", "white"]; pt = lambda x, y, d: (o[0]+d, o[1]-x, o[2]+y)   # x para a direita do piloto
    def add(v, f, m): n = len(V); V.extend(v); F.extend(tuple(a+n for a in q) for q in f); I.extend([m]*len(f))
    def slab(poly, d0, d1, m, ch=.003):
        n = len(poly); c = np.mean(poly, 0); inn = [tuple(c+(np.array(p)-c)*(1-ch/max(.01, np.hypot(*(np.array(p)-c))))) for p in poly]
        add([pt(x, y, d) for q, d in ((inn, d0), (poly, d0+ch), (poly, d1-ch), (inn, d1)) for x, y in q], [(i*n+j, i*n+(j+1) % n, (i+1)*n+(j+1) % n, (i+1)*n+j) for i in range(3) for j in range(n)]+[tuple(range(n)), tuple(range(3*n, 4*n))], m)
    def disc(x, y, r_, d0, d1, m, k=20): slab([(x+r_*math.cos(t), y+r_*math.sin(t)) for t in np.linspace(0, 2*math.pi, k, endpoint=False)], d0, d1, m, .0012)
    half = [(0, .088), (.060, .088), (.088, .078), (.112, .062), (.118, .030), (.112, -.020), (.108, -.052), (.080, -.068), (.052, -.078), (0, -.082)]
    slab(half+[(-x, y) for x, y in half[-2:0:-1]], -.010, .012, 0); slab([(-.066, -.018), (.066, -.018), (.069, -.012), (.069, .074), (.062, .081), (-.062, .081), (-.069, .074), (-.069, -.012)], -.020, -.008, 1)
    for s in (1, -1):                                             # punho ergonomico, mais grosso na palma, abraca o lado da placa
        path = [(.098, .092, .010), (.122, .082, .015), (.137, .056, .0175), (.140, .025, .016), (.137, -.008, .0165), (.139, -.040, .019), (.132, -.070, .018), (.112, -.090, .012)]; k = 14; g = []
        P = pchip(range(8), path, np.linspace(0, 7, 26))
        for i, (x, y, r_) in enumerate(P):
            a, b = P[max(i-1, 0)], P[min(i+1, 25)]; t = np.array([b[0]-a[0], b[1]-a[1]]); t /= np.hypot(*t); g += [pt(s*(x-t[1]*r_*math.cos(u)), y+t[0]*r_*math.cos(u), .002+r_*1.15*math.sin(u)) for u in np.linspace(0, 2*math.pi, k, endpoint=False)]
        add(g, [(i*k+j, i*k+(j+1) % k, (i+1)*k+(j+1) % k, (i+1)*k+j) for i in range(25) for j in range(k)]+[tuple(range(k)), tuple(range(25*k, 26*k))], 1)
        for (x, y), m in zip(((.083, .064), (.099, .044), (.083, .030), (.100, .012), (.083, -.004)), (3, 4, 5, 6, 7) if s < 0 else (3, 8, 4, 9, 3)): disc(s*x, y, .0092, -.0125, -.009, 1); disc(s*x, y, .0070, -.0185, -.011, m)
        disc(s*.092, -.034, .0135, -.013, -.009, 2, 28); disc(s*.092, -.034, .0105, -.024, -.012, 1, 12); slab([(s*.092-.0012, -.034), (s*.092+.0012, -.034), (s*.092+.0012, -.024), (s*.092-.0012, -.024)], -.0248, -.0235, 10, .0004)
        slab([(s*.050, .045), (s*.128, .058), (s*.132, .010), (s*.120, -.030), (s*.050, -.015)], .032, .036, 0, .001)                                                       # borboletas
    for x in (-.044, 0, .044):                                     # seletores numerados
        disc(x, -.046, .0165, -.012, -.009, 2, 32); disc(x, -.046, .0125, -.025, -.011, (4, 6, 5)[int(x > 0)+int(x >= 0)], 10); slab([(x-.0012, -.046), (x+.0012, -.046), (x+.0012, -.034), (x-.0012, -.034)], -.0258, -.0245, 10, .0004)
        for t in np.linspace(-2.3, 2.3, 9): disc(x+.0195*math.sin(t), -.046+.0195*math.cos(t), .0011, -.0112, -.0095, 10, 6)
    disc(0, 0, .034, .010, .030, 2, 32); disc(0, 0, .040, .016, .024, 8, 32)
    rim = obj("steering_rim", V, F, names, I, origin=o); q = obj("wheel_display", [pt(x, y, -.0206) for x, y in ((-.062, -.013), (.062, -.013), (.062, .076), (-.062, .076))], [(0, 1, 2, 3)], "display", smooth=False, origin=o)
    uv = q.data.uv_layers.new(name="UVMap").data
    for lp in q.data.loops: c = q.data.vertices[lp.vertex_index].co; uv[lp.index].uv = ((c.x+.062)/.124, (c.z+.013)/.089)
    q.parent = rim; q.location = (0, 0, 0); column(o)


def aeroscreen():
    """Tela envolvente da PPG sobre estrutura de titanio: aro superior largo, pilar central que alarga em cima, faixas pretas nas bordas do vidro."""
    n = 61; U = np.linspace(-1, 1, n); base = lambda u: np.array((-.33-1.17*abs(u)**2.0, .300*math.copysign(abs(u)**.60, u), .722+.040*abs(u)**2)); topo = lambda u: np.array((-.74-.80*abs(u)**2.0, .290*math.copysign(abs(u)**.56, u), 1.000-.030*abs(u)**2))
    at = lambda u, q, off=0.: tuple(base(u)*(1-q)+topo(u)*q+np.array((.02*math.sin(math.pi*q)+off, 0, .016*math.sin(math.pi*q))))
    def sheet(nm, q0, q1, m, k=5, off=0.): obj(nm, [at(u, q, off) for q in np.linspace(q0, q1, k) for u in U], [(i*n+j, i*n+j+1, (i+1)*n+j+1, (i+1)*n+j) for i in range(k-1) for j in range(n-1)], m)
    sheet("aeroscreen_glass", .10, .90, "glass", 9); sheet("aero_band_top", .90, 1., "dark", 3); sheet("aero_band_base", -.04, .10, "carbon", 3)
    halo = [topo(u)+np.array((-.035, 0, -.012)) for u in U]; tube("aero_halo", [tuple(p) for p in halo], .024, "carbon", 14, 1.0); tube("aero_lip", [tuple(topo(u)) for u in U], .010, "carbon", 8)
    P = []                                                       # pilar: (fracao da altura, meia largura, profundidade)
    for q, hw, dp in ((-.05, .020, .075), (.25, .017, .065), (.55, .018, .060), (.75, .026, .055), (.90, .045, .050), (1.0, .080, .045)):
        c = np.array(at(0, q)); P += [(c[0]-.012-d, l, c[2]-.004) for l, d in ((-hw, dp*.35), (-hw*.55, 0), (hw*.55, 0), (hw, dp*.35), (hw*.8, dp), (-hw*.8, dp))]
    obj("aero_pillar", P, [(i*6+j, i*6+(j+1) % 6, (i+1)*6+(j+1) % 6, (i+1)*6+j) for i in range(5) for j in range(6)]+[tuple(range(6)), tuple(range(30, 36))], "carbon")
    for s in (1, -1): plate(f"aero_side_{s}", [(-1.30, .752), (-1.62, .76), (-1.66, .86), (-1.60, .965), (-1.47, .975), (-1.40, .955), (-1.36, .86)], "l", s*.276, s*.300, "paint")


def wings(kit):
    if kit == "speedway":                                         # planos pequenos e unicos
        for s, t in ((1, "L"), (-1, "R")):
            plate("endplate_"+t, [(.99, .125), (.98, .30), (.60, .345), (.50, .36), (.54, .22), (.53, .115)], "l", s*.955, s*.968, "accent"); plate("foot_"+t, [(.99, s*.955), (.53, s*.955), (.53, s*1.0), (.93, s*1.0)], "z", .115, .125, "accent", .002)
            plate("rw_end_"+t, [(-3.20, .795), (-3.44, .785), (-3.60, .775), (-3.73, .615), (-3.55, .610), (-3.30, .70)], "l", s*.545, s*.556, "accent"); plate("rw_post_"+t, [(-3.28, .77), (-3.42, .77), (-3.30, .42), (-3.12, .42)], "l", s*.105, s*.117, "carbon")
        foil("fw_main", [(0, .93, .262, .33, 2), (.13, .93, .262, .33, 2), (.30, .90, .185, .33, 3), (.60, .88, .160, .33, 3), (.955, .86, .158, .33, 3)], "accent", .11)
        for s in (1, -1): foil(f"fw_flap_{s}", sorted([(s*.22, .64, .235, .14, 12), (s*.32, .63, .205, .15, 13), (s*.955, .60, .192, .15, 13)]), "carbon", .09, both=False)
        foil("rw_main", [(0, -3.27, .765, .27, 2), (.548, -3.27, .765, .27, 2)], "paint", .10); return
    road = kit == "road"                                          # misto e oval curto: muitos elementos e aletas altas
    foil("fw_main", [(0, 1.02, .255, .36, 3), (.13, 1.02, .255, .36, 3), (.30, 1.0, .150, .37, 5), (.60, .97, .118, .38, 6), (.945, .93, .115, .38, 6)], "accent", .11)
    for s, t in ((1, "L"), (-1, "R")):
        rise = .255 if road else .185; back = .36 if road else .46; gu, gv = 14, 22
        def fl(u, v, dz=0.): f = .93-(.93-back-.10*(1-u))*v; return (f, s*(.285+.665*u), .150-.030*u+rise*(.42+.58*u**.8)*v**1.55+dz)
        for i, (v0, v1, m_) in enumerate(((.02, .44, "paint"), (.465, .74, "paint"), (.765, 1., "accent"))): o_ = obj(f"fw_flap{i}_{t}", [fl(u, v, .012*i) for v in np.linspace(v0, v1, 9) for u in np.linspace(0, 1, gu)], [(x*gu+y, x*gu+y+1, (x+1)*gu+y+1, (x+1)*gu+y) for x in range(8) for y in range(gu-1)], m_); md = o_.modifiers.new("s", "SOLIDIFY"); md.thickness = .009; md.offset = 0; o_.modifiers.move(1, 0)
        fe = [fl(.34, v) for v in np.linspace(.05, 1, gv)]; plate("fw_fence_"+t, [(f, z-.012) for f, _, z in fe]+[(f, z+.055*math.sin(math.pi*min(1, i/gv*1.15))**.7+.004) for i, (f, _, z) in list(enumerate(fe))[::-1]], "l", s*.508, s*.515, "carbon", 0)
        k = 9; prof = [(1.00, .085, .235), (.90, .085, .285), (.70, .085, .350), (.50, .085, .415), (.36, .095, .455), (.27, .125, .450)]; Q = []        # aleta curva: abre para fora na traseira
        for f, z0, z1 in prof:
            for j in range(k): u = j/(k-1); Q.append((f, s*(.950+.045*(1-(f-.27)/.73)*u**1.5+.03*(1-u)**3), z0+(z1-z0)*u))
        n = len(Q); Q += [(f, l+s*.010, z) for f, l, z in Q]; fc = [(i*k+j, i*k+j+1, (i+1)*k+j+1, (i+1)*k+j) for i in range(5) for j in range(k-1)]; ed = [i*k for i in range(6)]+[5*k+j for j in range(1, k)]+[i*k+k-1 for i in range(4, -1, -1)]+[j for j in range(k-2, 0, -1)]
        obj("endplate_"+t, Q, fc+[tuple(a+n for a in q) for q in fc]+[(a, b, b+n, a+n) for a, b in zip(ed, ed[1:]+ed[:1])], "accent"); plate("foot_"+t, [(1.0, s*.955), (.27, s*.955), (.27, s*1.003), (.92, s*1.0)], "z", .078, .088, "carbon", .002)
        # asa traseira: aletas grandes com frestas, dois postes
        plate("rw_end_"+t, [(-3.10, .575), (-3.06, .80), (-3.13, .955), (-3.66, .985), (-3.74, .93), (-3.74, .60), (-3.60, .50), (-3.24, .50)], "l", s*.497, s*.509, "accent")
        for j in range(4): plate(f"rw_louver_{t}{j}", [(-3.16-.03*j, .905-.028*j), (-3.36-.02*j, .925-.028*j), (-3.36-.02*j, .915-.028*j), (-3.16-.03*j, .895-.028*j)], "l", s*.4945, s*.5115, "dark", 0)
        plate("rw_post_"+t, [(-3.24, .81), (-3.44, .81), (-3.32, .42), (-3.10, .42)], "l", s*.10, s*.112, "carbon")
        # defletores laterais, aletas do assoalho e do difusor
        plate("barge_"+t, [(-.40, .07), (-.46, .36), (-.62, .43), (-.86, .40), (-.94, .07)], "l", s*.745, s*.753, "carbon"); plate("barge2_"+t, [(-.34, .07), (-.42, .27), (-.60, .30), (-.66, .07)], "l", s*.60, s*.607, "carbon"); plate("barge_arm_"+t, [(-.70, s*.62), (-.70, s*.75), (-.80, s*.75), (-.80, s*.62)], "z", .385, .393, "carbon", .002)
        for l in (.17, .30, .43): plate(f"strake_{t}{l}", [(-2.70, .046), (-3.40, .05), (-3.44, .20), (-2.70, .07)], "l", s*l, s*(l+.006), "carbon", 0)
    foil("rw_main", [(0, -3.13, .800, .34, 7), (.50, -3.13, .800, .34, 7)], "paint", .11); foil("rw_flap1", [(0, -3.44, .862, .17, 24), (.50, -3.44, .862, .17, 24)], "carbon", .10)
    if road: foil("rw_flap2", [(0, -3.575, .935, .13, 36), (.50, -3.575, .935, .13, 36)], "accent", .10); foil("rw_beam", [(0, -3.26, .545, .20, 10), (.50, -3.26, .545, .20, 10)], "carbon", .10)


def materiais():
    mat("paint", (1, 1, 1), .30, .0, 1.); mat("accent", (.86, .135, .005), .3, 0, 1.); mat("white", (.80, .82, .85), .35, 0, .6); mat("carbon", (1, 1, 1), .38, .0, .35)
    mat("rubber", (.016, .016, .017), .82); mat("rim", (.13, .132, .138), .30, .9); mat("metal", (.55, .56, .58), .28, 1.); mat("disc", (.07, .065, .06), .55, .5); mat("glass", (.50, .62, .70), .02, 0, 0, .13)
    mat("dark", (.006, .006, .007), .9); mat("screen", (.05, .55, .75), .4, 0, 0, 1, 1.2); mat("red_light", (1, .03, .02), .4, 0, 0, 1, 2.); mat("display", (.02, .02, .025), .25); mat("gap", (.004, .004, .005), .9); mat("mesh", (.03, .03, .032), .7, .5); mat("suit", (.032, .036, .050), .88); mat("visor", (.02, .02, .03), .06, .6, 1.)
    mat("carbon2", (1, 1, 1), .16, .0, 1.); mat("preto", (.013, .013, .014), .42); mat("cinza", (.20, .20, .21), .34, .8); mat("ouro", (.62, .44, .22), .35, 1.); mat("inox", (.34, .28, .23), .34, 1.); mat("espuma", (.012, .012, .013), .92); mat("letra", (.74, .74, .74), .7); mat("luva", (.012, .035, .13), .78); mat("luva2", (.55, .56, .58), .8); mat("cinta", (.17, .014, .012), .85); mat("espelho", (.82, .84, .87), .03, 1.)
    for n_, c_ in (("green", (.02, .50, .08)), ("blue", (.02, .16, .75)), ("yellow", (.85, .62, .02)), ("red", (.75, .02, .02)), ("purple", (.32, .04, .55)), ("orange", (.90, .25, .01)), ("grey", (.35, .36, .38))): mat("b_"+n_, c_, .38)


def build(kit="speedway", only=None, lado=4096, tempo=False):
    """only: lista de pecas de ir18_corpo.PECAS (desenvolvimento). Sem ela, o carro inteiro."""
    bpy.ops.wm.read_factory_settings(use_empty=True); materiais(); import ir18_corpo as C; C.I = sys.modules[__name__]; C.montar(kit, only, lado, tempo)


def preview(tag="car"):
    sc = bpy.context.scene; w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.75, .8, .88, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .55
    s = bpy.data.lights.new("s", "SUN"); s.energy = 3.5; so = bpy.data.objects.new("s", s); so.rotation_euler = (.6, .35, 0); sc.collection.objects.link(so); bpy.ops.mesh.primitive_plane_add(size=60); mat("ground", (.16, .16, .165), .8); bpy.context.object.data.materials.append(MAT["ground"])
    c = bpy.data.cameras.new("c"); co = bpy.data.objects.new("c", c); sc.collection.objects.link(co); sc.camera = co; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.render.engine = "BLENDER_EEVEE"; sc.render.resolution_x, sc.render.resolution_y = 1000, 560; sc.eevee.taa_render_samples = 24
    d = os.path.join(R, "build/shots"); os.makedirs(d, exist_ok=True)
    for n, p, t, f in (("side", (14, .25, 1.0), (0, .25, .5), 90), ("front", (0, 14, 1.4), (0, 0, .5), 170), ("q1", (4.6, 5.6, 2.3), (0, .1, .4), 48), ("q2", (-4.6, -5.4, 2.6), (0, -.1, .4), 48), ("top", (3.4, 4.7, 4.2), (0, 0, .3), 48)):
        co.location = p; co.rotation_euler = (Vector(t)-Vector(p)).to_track_quat("-Z", "Y").to_euler(); c.lens = f; sc.render.filepath = os.path.join(d, f"{tag}_{n}.png"); bpy.ops.render.render(write_still=True)


SOLTOS = ("wheel_", "steering_rim", "manga_", "ante_", "cockpit_leds", "helmet", "headpad", "piloto")      # nos que o jogo procura pelo nome


def lados(o, meio=.16):
    """Asa dianteira em tres: miolo preso ao bico (asa_M), metade esquerda (asa_E) e direita (asa_D), que o jogo arranca nas batidas."""
    for nome, s in (("asa_E", -1), ("asa_D", 1)):
        n = len(o.data.polygons); c = np.empty(3*n); o.data.polygons.foreach_get("center", c); sel = c.reshape(-1, 3)[:, 0]*s > meio
        antes = set(bpy.data.objects); bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
        bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_mode(type="FACE"); bpy.ops.mesh.select_all(action="DESELECT"); bpy.ops.object.mode_set(mode="OBJECT")
        o.data.polygons.foreach_set("select", sel); bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.separate(type="SELECTED"); bpy.ops.object.mode_set(mode="OBJECT"); (set(bpy.data.objects)-antes).pop().name = nome


def export(name, junta=False):
    """junta: une a carroceria parada num objeto so e o vidro em outro (menos chamadas de desenho)."""
    out = os.path.join(R, f"game/carros/{name.split(chr(95))[0]}/{name}.glb")
    if junta:
        import painel; ob = [o for o in bpy.data.objects if o.type == "MESH" and o.parent is None and not o.name.startswith(SOLTOS)]; vd = [o for o in ob if o.data.materials and o.data.materials[0].name == "glass"]
        asas = [o for o in ob if o.name.startswith(("fw_", "endplate_", "foot_"))]; tras = [o for o in ob if o.name.startswith("rw_")]
        halo = [o for o in ob if o.name.startswith("aero_") and o not in vd]; painel.junta_obj("halo", halo); painel.junta_obj("carroceria", [o for o in ob if o not in vd+asas+tras+halo]); painel.junta_obj("vidro", vd); painel.junta_obj("asa_T", tras); lados(painel.junta_obj("asa_M", asas))
    bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", export_apply=True)
    bpy.context.view_layer.update(); bb = np.array([o.matrix_world @ Vector(c) for o in bpy.data.objects for c in o.bound_box]); print("DIM (larg, comp, alt)", (bb.max(0)-bb.min(0)).round(3), "tris", sum(len(p.vertices)-2 for o in bpy.data.objects if o.type == "MESH" for p in o.data.polygons), "MB", round(os.path.getsize(out)/1e6, 1))


if __name__ == "__main__":
    kit = next((a for a in sys.argv if a in ("speedway", "short", "road")), "speedway")
    build(kit); export("ir18_"+kit, True)
    if "--preview" in sys.argv: preview(kit)
