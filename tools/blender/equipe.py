"""Pace car, caminhonete de resgate, ambulancia e pessoas -> game/carros/apoio/{pace,resgate,ambulancia}.glb e game/pessoas/pessoa.glb. Uso: blender -b --factory-startup -P equipe.py
Veiculos genericos, sem marca. Medidas estimadas por classe: cupe esportivo 4,63 x 1,93 x 1,23 m; picape cabine dupla 5,89 x 2,03 x 1,95 m; ambulancia de bau 6,60 x 2,35 x 2,75 m. +Y = frente, rodas soltas: wheel_FL..RR."""
import math, os
import bpy, numpy as np
from mathutils import Matrix, Vector
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "game"); MAT = {}


def mat(n, c, r=.5, m=0., coat=0., emit=0., alpha=1.):
    k = bpy.data.materials.new(n); k.use_nodes = True; b = k.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Roughness"].default_value = r; b.inputs["Metallic"].default_value = m; b.inputs["Coat Weight"].default_value = coat; b.inputs["Alpha"].default_value = alpha
    if emit: b.inputs["Emission Color"].default_value = (*c, 1); b.inputs["Emission Strength"].default_value = emit
    MAT[n] = k; return k


def clean():
    bpy.ops.wm.read_factory_settings(use_empty=True); MAT.clear()
    mat("tinta", (.80, .80, .82), .25, 0, 1.); mat("faixa", (.85, .28, .03), .3, 0, 1.); mat("vidro", (.015, .02, .025), .06, 0, 1.); mat("preto", (.02, .02, .022), .6); mat("pneu", (.018, .018, .02), .85); mat("roda", (.45, .46, .48), .3, .9)
    mat("cromo", (.6, .6, .62), .2, 1.); mat("farol", (.95, .95, .9), .15, 0, 1., 1.2); mat("lanterna", (.65, .02, .02), .2, 0, 1., .8); mat("giro_a", (1., .55, .05), .2, 0, 1., 3.); mat("giro_b", (1., .08, .05), .2, 0, 1., 3.); mat("branco", (.85, .85, .85), .5)


def obj(n, V, F, m, bev=0., seg=2, smooth=True, parent=None):
    me = bpy.data.meshes.new(n); me.from_pydata([tuple(v) for v in V], [], F); me.update(); o = bpy.data.objects.new(n, me); bpy.context.collection.objects.link(o); me.materials.append(MAT[m])
    import bmesh; b = bmesh.new(); b.from_mesh(me); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(me); b.free()
    if bev: x = o.modifiers.new("b", "BEVEL"); x.width = bev; x.segments = seg; x.limit_method = "ANGLE"; x.angle_limit = math.radians(35)
    for p in me.polygons: p.use_smooth = smooth
    if smooth: x = o.modifiers.new("n", "WEIGHTED_NORMAL"); x.keep_sharp = True
    o.parent = parent; return o


def box(n, c, s, m, bev=.01, rot=None, parent=None):
    V = [Vector((x*s[0]/2, y*s[1]/2, z*s[2]/2)) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]; R = rot or Matrix.Identity(3); V = [R @ v+Vector(c) for v in V]
    return obj(n, V, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], m, bev, 2, True, parent)


def tube(n, a, b, r, m, r2=None, k=14, parent=None):
    a, b = Vector(a), Vector(b); d = (b-a).normalized(); u = d.orthogonal().normalized(); w = d.cross(u); V = [p+q*(u*math.cos(t)+w*math.sin(t)) for p, q in ((a, r), (b, r if r2 is None else r2)) for t in np.linspace(0, 2*math.pi, k, endpoint=False)]
    return obj(n, V, [(i, (i+1) % k, k+(i+1) % k, k+i) for i in range(k)]+[tuple(range(k)), tuple(range(k, 2*k))], m, min(r, r2 or r)*.25, 2, True, parent)


def spl(T, y):
    T = np.array(T, float); T = T[T[:, 0].argsort()]; out = []
    for j in range(1, T.shape[1]):                                  # monotonica por partes (sem ondular)
        x, v = T[:, 0], T[:, j]; h = np.diff(x); d = np.diff(v)/h; m = np.r_[d[0], [0 if a*b <= 0 else 2*a*b/(a+b) for a, b in zip(d, d[1:])], d[-1]]; i = np.clip(np.searchsorted(x, y)-1, 0, len(x)-2); t = (y-x[i])/h[i]
        out.append(v[i]*(1+2*t)*(1-t)**2+h[i]*m[i]*t*(1-t)**2+v[i+1]*t*t*(3-2*t)+h[i]*m[i+1]*t*t*(t-1))
    return np.stack(out, 1)


def casca(n, T, m, ny=70, na=26, ex=.32, ez=.45, flat=None):
    """Casca por secoes: T = [(y, meia largura, baixo, topo, abaulado)]; secao de superelipse, mais reta quanto menor ex/ez."""
    Y = np.linspace(min(t[0] for t in T), max(t[0] for t in T), ny); S = spl(T, Y); A = np.linspace(0, math.pi, na); V, F = [], []
    for y, (w, a, b, k) in zip(Y, S):
        for t in A:
            c, s = math.cos(t), math.sin(t); V.append((w*math.copysign(abs(c)**ex, c)*(1-k*s**2), y, a+(b-a)*s**ez))
    for i in range(ny-1):
        for j in range(na-1): F.append((i*na+j, i*na+j+1, (i+1)*na+j+1, (i+1)*na+j))
        F.append((i*na+na-1, i*na, (i+1)*na, (i+1)*na+na-1))
    F += [tuple(range(na)), tuple(range((ny-1)*na, ny*na))]; return obj(n, V, F, m)


def corta(o, cx, r, w=3.):
    """Caixas de roda: tira cilindros da casca e pinta o interior de preto."""
    o.data.materials.append(MAT["preto"])
    for y, z in cx:
        for s in (-1, 1):
            c = tube("c", (s*.52, y, z), (s*w, y, z), r, "preto", None, 40); c.modifiers.clear(); x = o.modifiers.new("x", "BOOLEAN"); x.object = c; x.operation = "DIFFERENCE"; x.solver = "EXACT"; o.modifiers.move(len(o.modifiers)-1, 0); bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier="x"); bpy.data.objects.remove(c)


def roda(t, x, y, r, w, raios=5):
    """Pneu torneado e roda de raios; origem no centro."""
    P = [(.60*r, -w*.42), (.72*r, -w*.50), (.93*r, -w*.47), (r, -w*.36), (r, w*.36), (.93*r, w*.47), (.72*r, w*.50), (.60*r, w*.42)]; k = 40; V = [(l, q*math.cos(a), q*math.sin(a)) for a in np.linspace(0, 2*math.pi, k, endpoint=False) for q, l in P]; n = len(P)
    o = obj("wheel_"+t, V, [(i*n+j, i*n+(j+1) % n, ((i+1) % k)*n+(j+1) % n, ((i+1) % k)*n+j) for i in range(k) for j in range(n)], "pneu"); o.location = (x, y, r); s = 1 if x > 0 else -1; f = s*w*.34
    tube("aro", (-w*.40, 0, 0), (w*.40, 0, 0), .605*r, "preto", None, 32, o); tube("cubo", (f*.5, 0, 0), (f*1.18, 0, 0), .15*r, "roda", None, 18, o); tube("disco", (f*.15, 0, 0), (f*.3, 0, 0), .46*r, "cromo", None, 28, o)
    for i in range(raios):
        a = 2*math.pi*i/raios; d = Vector((0, math.cos(a), math.sin(a))); R = Matrix((Vector((1, 0, 0)), d.cross(Vector((1, 0, 0))), d)).transposed(); box("raio", Vector((f*.95, 0, 0))+d*.34*r, (.035, .105*r, .52*r), "roda", .008, R, o)
    k = 36; V = [(f*z, q*math.cos(a), q*math.sin(a)) for a in np.linspace(0, 2*math.pi, k, endpoint=False) for q, z in ((.55*r, .9), (.61*r, .9), (.61*r, 1.2), (.55*r, 1.12))]; obj("borda", V, [(i*4+j, i*4+(j+1) % 4, ((i+1) % k)*4+(j+1) % 4, ((i+1) % k)*4+j) for i in range(k) for j in range(4)], "roda", 0, 2, True, o)


def rodas(tf, tr, yf, yr, r, w, raios=5):
    for t, x, y in (("FL", -tf/2, yf), ("FR", tf/2, yf), ("RL", -tr/2, yr), ("RR", tr/2, yr)): roda(t, x, y, r, w, raios)


def lado(n, y0, y1, z0, z1, x, m, slant=0., esp=.012):
    """Chapa lateral (vidro, faixa, porta) nos dois lados."""
    for s in (-1, 1):
        V = [(s*(x+e), y+slant*(z-z0), z) for e in (0, esp) for y, z in ((y0, z0), (y1, z0), (y1, z1), (y0, z1))]; obj(n, V, [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], m, .004)


def giroflex(y, z, w=1.15, d=.26):
    box("base_giro", (0, y, z), (w, d, .05), "preto", .012)
    for i in range(6): box("giro_%d" % i, ((i-2.5)*w/6.2, y, z+.055), (w/6.8, d*.85, .07), "giro_a" if i % 2 else "giro_b", .012)


def salva(n):
    for o in bpy.data.objects: o.select_set(True)
    tri = sum(len(o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.polygons) for o in bpy.data.objects if o.type == "MESH"); p = os.path.abspath(os.path.join(OUT, "pessoas" if n.startswith("pessoa") else "carros/apoio", n+".glb")); bpy.ops.export_scene.gltf(filepath=p, export_apply=True, export_yup=True); D = [o.matrix_world @ Vector(c) for o in bpy.data.objects if o.type == "MESH" for c in o.bound_box]; print(n, "faces", tri, "tamanho", [round(max(d[i] for d in D)-min(d[i] for d in D), 2) for i in range(3)])


def pace():
    clean(); L = 2.31
    b = casca("corpo", [(-L, .80, .34, .84, 0), (-L+.10, .90, .24, .93, 0), (-1.75, .955, .17, .95, 0), (-1.2, .965, .15, .90, 0), (-.4, .945, .14, .80, 0), (.4, .935, .14, .77, 0), (1.0, .955, .14, .80, 0), (1.45, .96, .15, .76, 0), (1.9, .92, .16, .62, 0), (L-.08, .80, .17, .46, 0), (L, .66, .22, .36, 0)], "tinta", 90, 34, .22, .42); corta(b, ((1.36, .335), (-1.36, .345)), .385)
    casca("cabine", [(-1.95, .50, .80, .90, 0), (-1.5, .62, .75, 1.03, 0), (-1.0, .70, .72, 1.16, 0), (-.5, .74, .70, 1.225, 0), (-.05, .75, .70, 1.21, 0), (.35, .74, .70, 1.08, 0), (.75, .70, .70, .90, 0), (1.05, .62, .70, .78, 0)], "vidro", 60, 26, .42, .62); casca("teto", [(-1.15, .50, 1.05, 1.145, 0), (-.8, .56, 1.08, 1.205, 0), (-.4, .57, 1.10, 1.24, 0), (.0, .55, 1.10, 1.222, 0), (.10, .53, 1.10, 1.19, 0)], "tinta", 30, 18, .3, .4)
    for x in (-.30, .30): box("faixa_capo", (x*.9, 1.55, .757), (.20, .9, .012), "faixa", .004, Matrix.Rotation(-.235, 3, "X"))
    lado("faixa_lado", -.85, .85, .30, .42, .945, "faixa", .25); box("asa", (0, -2.18, 1.06), (1.62, .26, .03), "preto", .012)
    for s in (-1, 1): box("pe", (s*.55, -2.14, .97), (.03, .12, .20), "preto"); box("farol", (s*.68, 2.02, .565), (.30, .20, .06), "farol", .02, Matrix.Rotation(-.5, 3, "X")); box("lant", (s*.60, -2.295, .74), (.42, .05, .08), "lanterna", .015); box("espelho", (s*1.0, .52, .88), (.17, .10, .11), "tinta", .03); tube("esc", (s*.18, -2.20, .30), (s*.18, -2.36, .30), .05, "cromo")
    box("grade", (0, 2.27, .30), (1.05, .08, .13), "preto", .02); box("divisor", (0, 2.18, .145), (1.62, .30, .02), "preto", .006); box("difusor", (0, -2.20, .25), (1.30, .22, .14), "preto", .03); giroflex(-.42, 1.255, .95, .20); rodas(1.63, 1.60, 1.36, -1.36, .345, .30); salva("pace")


def cabine_picape(z0, y_tras, cor="tinta", dupla=True):
    casca("cabine", [(y_tras, .90, z0-.1, 1.83, .06), (y_tras+.08, .92, z0-.1, 1.92, .10), (y_tras+.9, .93, z0-.1, 1.95, .12), (.55, .92, z0-.1, 1.93, .12), (.85, .90, z0-.1, 1.84, .11), (1.55, .88, z0-.1, z0+.14, .02)], cor, 60, 30, .16, .30)
    lado("vidro_f", .10, 1.02, z0+.12, 1.76, .855, "vidro", -.62, .05); lado("vidro_t", y_tras+.20, .02, z0+.12, 1.76, .855, "vidro", 0, .05)
    box("parabrisa", (0, 1.13, 1.56), (1.52, .02, .72), "vidro", .01, Matrix.Rotation(.80, 3, "X")); box("vigia", (0, y_tras-.005, 1.56), (1.35, .03, .40), "vidro")


def resgate():
    clean(); b = casca("corpo", [(-2.94, .96, .55, 1.32, 0), (-2.88, .99, .45, 1.36, 0), (-1.0, 1.0, .42, 1.36, 0), (.8, 1.0, .42, 1.32, 0), (1.5, 1.0, .42, 1.30, 0), (2.4, .985, .42, 1.25, 0), (2.85, .95, .45, 1.16, 0), (2.95, .90, .52, 1.05, 0)], "tinta", 80, 34, .14, .20); corta(b, ((1.85, .42), (-1.75, .42)), .49); cabine_picape(1.32, -.95)
    box("equip", (0, -1.95, 1.58), (1.80, 1.75, .50), "tinta", .03); lado("porta_eq", -2.75, -2.05, 1.38, 1.78, .902, "cromo", 0, .008); lado("porta_eq2", -1.98, -1.15, 1.38, 1.78, .902, "cromo", 0, .008); lado("faixa1", -2.85, 1.35, .86, 1.02, 1.0, "faixa"); lado("faixa2", -2.85, 1.35, .80, .83, 1.0, "preto")
    for s in (-1, 1): tube("rack", (s*.80, -2.75, 1.98), (s*.80, -1.1, 1.98), .025, "preto"); tube("ext", (s*.5, -2.6, 1.95), (s*.5, -2.0, 1.95), .09, "giro_b"); box("farol", (s*.74, 2.90, 1.0), (.34, .10, .18), "farol", .03); box("lant", (s*.90, -2.93, 1.05), (.14, .06, .34), "lanterna", .02); box("espelho", (s*1.13, .95, 1.42), (.22, .12, .26), "preto", .03)
    for y in (-2.7, -1.9, -1.15): tube("trav", (-.80, y, 1.98), (.80, y, 1.98), .025, "preto")
    box("grade", (0, 2.93, .98), (1.10, .08, .30), "preto", .03); box("parachoque", (0, 2.98, .62), (1.90, .16, .22), "cromo", .04); box("parachoque_t", (0, -2.99, .62), (1.90, .16, .18), "cromo", .04); giroflex(.10, 1.985, 1.45, .30); rodas(1.74, 1.74, 1.85, -1.75, .42, .29, 6); salva("resgate")


def ambulancia():
    clean(); b = casca("corpo", [(-3.3, 1.02, .50, 1.05, 0), (-.6, 1.02, .42, 1.10, 0), (.9, 1.0, .42, 1.18, 0), (1.9, .985, .42, 1.25, 0), (2.9, .95, .42, 1.18, 0), (3.22, .90, .48, 1.02, 0), (3.30, .82, .55, .92, 0)], "tinta", 80, 34, .14, .22); corta(b, ((2.25, .40), (-1.65, .40)), .47)
    casca("cabine", [(.05, .92, 1.0, 2.10, .05), (.9, .94, 1.0, 2.16, .10), (1.35, .93, 1.0, 2.05, .10), (2.15, .90, 1.0, 1.30, .02)], "tinta", 50, 30, .16, .30); lado("vidro_f", .55, 1.62, 1.30, 1.92, .89, "vidro", -.60, .05); box("parabrisa", (0, 1.70, 1.70), (1.55, .02, .86), "vidro", .01, Matrix.Rotation(.76, 3, "X"))
    box("bau", (0, -1.62, 1.72), (2.35, 3.36, 1.98), "tinta", .05); lado("faixa1", -3.28, .04, 1.42, 1.72, 1.177, "faixa"); lado("faixa2", -3.28, .04, 1.34, 1.38, 1.177, "preto"); lado("janela", -1.5, -.6, 1.95, 2.35, 1.177, "vidro")
    for s in (-1, 1):
        for a, bb in (((.56, .16, .0)), ((.16, .56, .0))) and (((.56, .16)), ((.16, .56))): box("cruz", (s*1.187, -2.45, 2.15), (.012, a, bb), "giro_b", .003)
        box("porta_t", (s*.55, -3.31, 1.72), (1.02, .03, 1.75), "tinta", .02); box("vid_t", (s*.55, -3.33, 2.15), (.62, .02, .50), "vidro"); box("farol", (s*.74, 3.22, .95), (.32, .12, .18), "farol", .03); box("lant", (s*1.0, -3.33, 1.05), (.16, .05, .30), "lanterna", .02); box("espelho", (s*1.12, 1.55, 1.50), (.22, .12, .30), "preto", .03)
        for y in (-3.1, -.2): box("giro_x", (s*1.18, y, 2.60), (.03, .22, .11), "giro_a", .01)
    box("grade", (0, 3.27, .90), (1.05, .08, .28), "preto", .03); box("parachoque", (0, 3.32, .58), (1.86, .16, .22), "cromo", .04); giroflex(-.02, 2.75, 1.9, .24); rodas(1.72, 1.76, 2.25, -1.65, .40, .28, 6); salva("ambulancia")


def pessoa():
    """Boneco de 1,78 m em partes que giram nas juntas: tronco, cabeca, bracos (2) e pernas (2). Origem no chao; frente +Y."""
    clean(); mat("macacao", (.8, .25, .03), .8); mat("capacete", (.85, .85, .85), .3, 0, 1.); mat("pele", (.50, .31, .22), .6); mat("luva", (.03, .03, .035), .8); mat("reflet", (.75, .78, .70), .3); r = bpy.data.objects.new("pessoa", None); bpy.context.collection.objects.link(r)
    def junta(n, p, pai): e = bpy.data.objects.new(n, None); bpy.context.collection.objects.link(e); e.parent = pai; e.location = p; return e
    q = junta("quadril", (0, 0, .92), r); t = junta("tronco", (0, 0, .05), q)
    casca_p = lambda n, T, m, pai, ex=.75, ez=.75: lof(n, T, m, pai)
    def lof(n, T, m, pai, k=18):
        V = [(x+a*math.cos(u), y+b*math.sin(u), z) for z, a, b, x, y in T for u in np.linspace(0, 2*math.pi, k, endpoint=False)]; N = len(T); return obj(n, V, [(i*k+j, i*k+(j+1) % k, (i+1)*k+(j+1) % k, (i+1)*k+j) for i in range(N-1) for j in range(k)]+[tuple(range(k)), tuple(range((N-1)*k, N*k))], m, 0, 2, True, pai)
    lof("bacia", [(-.10, .13, .10, 0, 0), (-.04, .165, .125, 0, 0), (.06, .165, .12, 0, 0), (.10, .155, .11, 0, 0)], "macacao", q); lof("torso", [(.0, .155, .11, 0, 0), (.12, .165, .115, 0, 0), (.30, .19, .13, 0, .005), (.42, .195, .125, 0, 0), (.50, .15, .10, 0, -.005), (.54, .07, .065, 0, 0), (.60, .055, .055, 0, .005)], "macacao", t)
    lof("faixa_peito", [(.225, .184, .132, 0, 0), (.275, .192, .137, 0, 0)], "reflet", t); lof("cinto", [(.0, .162, .118, 0, 0), (.035, .163, .119, 0, 0)], "luva", t)
    h = junta("cabeca", (0, .005, .60), t); lof("rosto", [(-.02, .045, .05, 0, .01), (.03, .065, .08, 0, .015), (.10, .075, .09, 0, .01), (.18, .070, .085, 0, .005), (.22, .04, .05, 0, 0)], "pele", h); lof("casco", [(.075, .122, .138, 0, -.012), (.12, .130, .146, 0, -.008), (.18, .124, .138, 0, -.005), (.23, .095, .108, 0, -.005), (.262, .045, .05, 0, -.005)], "capacete", h); box("viseira", (0, .125, .085), (.17, .02, .06), "vidro", .008, None, h)
    for s, n in ((-1, "E"), (1, "D")):
        b = junta("braco_"+n, (s*.215, 0, .45), t); lof("br", [(.03, .045, .05, 0, 0), (0, .062, .065, 0, 0), (-.14, .052, .055, s*.01, 0), (-.29, .044, .046, s*.015, 0)], "macacao", b); c = junta("ante_"+n, (s*.015, 0, -.29), b); lof("ab", [(.02, .044, .046, 0, 0), (-.10, .042, .044, 0, .005), (-.24, .032, .034, 0, .01)], "macacao", c); lof("mao", [(-.235, .030, .036, 0, .01), (-.28, .032, .046, 0, .015), (-.34, .024, .038, 0, .02), (-.39, .014, .022, 0, .02)], "luva", c)
        p = junta("perna_"+n, (s*.09, 0, -.04), q); lof("cx", [(.03, .075, .085, 0, 0), (-.05, .085, .092, 0, 0), (-.22, .070, .076, 0, 0), (-.42, .054, .058, 0, 0)], "macacao", p); k = junta("canela_"+n, (0, 0, -.42), p); lof("cn", [(.03, .054, .058, 0, 0), (-.10, .056, .062, 0, -.008), (-.26, .044, .048, 0, -.004), (-.36, .042, .045, 0, 0)], "macacao", k); box("bota", (0, .055, -.42), (.095, .27, .10), "luva", .03, None, k)
    salva("pessoa")


for f in (pace, resgate, ambulancia, pessoa): f()
