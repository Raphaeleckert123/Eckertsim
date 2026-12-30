"""Pessoa com esqueleto -> game/pessoas/pessoa_osso.glb: corpo real (Human Base Meshes, Blender Studio, CC0) vestido com macacao, luvas, botas e capacete.
Uso: blender -b --factory-startup --disable-autoexec -P tools/blender/pessoa.py [-- --foto]
Os ossos ficam todos alinhados aos eixos do carro (frente +Y no Blender), entao no jogo cada junta gira a partir de zero com os bracos para baixo."""
import math, os, sys
import bpy, bmesh, numpy as np
from mathutils import Matrix, Vector
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); ALT = 1.78
SRC = os.path.join(R, "data/raw/pessoas/corpo/human-base-meshes-bundle-v1.4.1/human_base_meshes_bundle.blend")
bpy.ops.wm.read_factory_settings(use_empty=True)
with bpy.data.libraries.load(SRC) as (a, b): b.objects = ["GEO-body_male_realistic"]
src = b.objects[0]; bpy.context.scene.collection.objects.link(src); src.modifiers.clear(); bpy.context.view_layer.update()
P = np.array([src.matrix_world @ v.co for v in src.data.vertices]); c = (P.min(0)+P.max(0))/2; k = ALT/(P[:, 2].max()-P[:, 2].min())
P = (P-[c[0], 0, P[:, 2].min()])*[-k, -k, k]; P[:, 1] -= .0                    # frente vira +Y, esquerda = -X
F = [tuple(p.vertices) for p in src.data.polygons]; bpy.data.objects.remove(src)
J = {"quadril": (0, 0, .955), "tronco": (0, -.01, 1.03), "cabeca": (0, -.035, 1.535)}      # juntas medidas nas secoes do corpo (m, ja em 1,78 m)
for s, n in ((-1, "E"), (1, "D")):
    J |= {"braco_"+n: (s*.185, -.045, 1.40), "ante_"+n: (s*.322, -.045, 1.135), "mao_"+n: (s*.398, .055, .905), "perna_"+n: (s*.095, -.005, .925), "canela_"+n: (s*.150, -.015, .505), "pe_"+n: (s*.180, -.055, .085)}
PAI = {"tronco": "quadril", "cabeca": "tronco", **{f"{a}_{n}": (f"{b}_{n}" if b in ("braco", "ante", "perna", "canela") else b) for n in "ED" for a, b in (("braco", "tronco"), ("ante", "braco"), ("mao", "ante"), ("perna", "quadril"), ("canela", "perna"), ("pe", "canela"))}}
MAT = {}
def mat(n, c, r, m=0.): k_ = bpy.data.materials.new(n); k_.use_nodes = True; b = k_.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Roughness"].default_value = r; b.inputs["Metallic"].default_value = m; MAT[n] = k_
for a in (("macacao", (.8, .25, .03), .85), ("luva", (.025, .025, .028), .8), ("bota", (.02, .02, .022), .6), ("reflet", (.72, .75, .70), .35), ("capacete", (.85, .85, .85), .22), ("viseira", (.012, .014, .018), .06), ("gola", (.05, .05, .055), .9)): mat(*a)


def malha(n, V, F):
    me = bpy.data.meshes.new(n); me.from_pydata([tuple(map(float, v)) for v in V], [], F); me.update(); o = bpy.data.objects.new(n, me); bpy.context.scene.collection.objects.link(o); return o


def usa(o): bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
def aplica(o): usa(o); [bpy.ops.object.modifier_apply(modifier=m.name) for m in list(o.modifiers)]


def corta(o, fica):
    b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.delete(b, geom=[f for f in b.faces if not fica(f.calc_center_median())], context="FACES"); b.to_mesh(o.data); b.free()


def mao_(q): s = -1 if q.x < 0 else 1; w, e = Vector(J["mao_"+"ED"[s > 0]]), Vector(J["ante_"+"ED"[s > 0]]); return abs(q.x) > .30 and q.z < 1.15 and (q-w).dot((w-e).normalized())
# macacao: corpo engordado, refeito em malha de tecido (some com dedos do pe e detalhes de pele) e com dobras
o = malha("roupa", P, F); m = o.modifiers.new("d", "DISPLACE"); m.strength = .024; m.mid_level = 0; aplica(o)
o.data.remesh_voxel_size = .016; usa(o); bpy.ops.object.voxel_remesh()
m = o.modifiers.new("s", "SMOOTH"); m.factor = .5; m.iterations = 22; t = bpy.data.textures.new("n", "CLOUDS"); t.noise_scale = .085; t.noise_depth = 1; m = o.modifiers.new("n", "DISPLACE"); m.texture = t; m.strength = .017; m.mid_level = .5; m.texture_coords = "GLOBAL"; m = o.modifiers.new("s2", "SMOOTH"); m.factor = .5; m.iterations = 2; aplica(o)
corta(o, lambda q: q.z < 1.535 and not (mao_(q) and mao_(q) > .012))
# luvas: as maos originais, com dedos
h = malha("maos", P, F); m = h.modifiers.new("d", "DISPLACE"); m.strength = .005; m.mid_level = 0; aplica(h); corta(h, lambda q: mao_(q) and mao_(q) > -.055)
b = bmesh.new(); b.from_mesh(o.data)                              # corta a malha nas faixas: borda reta
for z in (.17, .30, .345, .99, 1.03, 1.20, 1.245, 1.475, 1.498): bmesh.ops.bisect_plane(b, geom=b.verts[:]+b.edges[:]+b.faces[:], plane_co=(0, 0, z), plane_no=(0, 0, 1))
bmesh.ops.delete(b, geom=[f for f in b.faces if f.calc_center_median().z > 1.498], context="FACES")      # gola reta: sem resto de queixo por baixo do capacete
b.to_mesh(o.data); b.free()
for x in (o, h):
    for n in MAT: x.data.materials.append(MAT[n])
idx = {n: i for i, n in enumerate(MAT)}
for f in h.data.polygons: f.material_index = idx["luva"]
for f in o.data.polygons:
    q = f.center; z, x = q.z, abs(q.x); perna = z < .9; braco = x > .23 and z < 1.40
    t_b = 0
    if braco: s = "ED"[q.x > 0]; a, b_ = Vector(J["braco_"+s]), Vector(J["ante_"+s]); t_b = (q-a).dot((b_-a).normalized())
    f.material_index = idx["bota" if z < .17 else "gola" if z > 1.475 else "reflet" if .30 < z < .345 or (not braco and 1.20 < z < 1.245) else "gola" if not braco and .99 < z < 1.03 else "macacao"]
# capacete fechado de corrida, 25 x 34 x 28 cm: casco, queixeira avancada, viseira recuada com borracha em volta e entrada de ar
n, CX = 72, Vector((0, -.004, 1.668)); ABRE = 100.; NIV = [(0, 6), (1, 10), (2, 14)]      # niveis: barra -> viseira -> topo
def limites(u):      # alturas (m, do centro do casco) da barra, da base e do alto da viseira neste angulo; 0 grau = frente
    d = min(u, 360-u); c_ = math.cos(math.radians(d)); f = min(1., d/ABRE); return -.135+.012*max(0, c_)+.016*max(0, -c_), -.040+.016*f**3, .056-.012*f**3
def casca(u, z):
    a = math.radians(u); x, y = math.sin(a), math.cos(a); r = (1-(z/.136)**2.35)**(1/2.15) if z > 0 else 1-.13*(-z/.135)**2.2
    fr = max(0., y)**2; q = .020*fr*math.exp(-((z+.075)/.045)**2)      # queixeira
    return Vector((.125*r*x, (.158*r+q)*y if y > 0 else .164*r*y, z))
V, FF, MI, LIN = [], [], [], []
for k_, q_ in NIV: LIN += [(k_, t/q_) for t in range(q_)]
for k_, t in LIN+[(3, 0.)]:
    for j in range(n):
        u = 360*j/n; l = (*limites(u), .1358); z = l[3] if k_ == 3 else l[k_]+(l[k_+1]-l[k_])*(t if k_ < 2 else math.sin(t*math.pi/2)); p = casca(u, z); d = min(u, 360-u)
        if k_ == 1 and .05 < t and d < ABRE-1: p *= .972
        V.append(CX+p)
for i in range(len(LIN)):
    k_, t = LIN[i]
    for j in range(n):
        u = 360*(j+.5)/n; d = min(u, 360-u); FF.append((i*n+j, i*n+(j+1) % n, (i+1)*n+(j+1) % n, (i+1)*n+j)); borda_ = t < .05 or t > .85 or d > ABRE-6
        MI.append(("gola" if borda_ else "viseira") if k_ == 1 and d < ABRE else "gola" if (k_ == 0 and i == 0) or (k_ == 0 and i in (2, 3) and d < 20) else "capacete")
FF.append(tuple(range(len(LIN)*n, (len(LIN)+1)*n))); MI.append("capacete"); FF.append(tuple(reversed(range(n)))); MI.append("gola"); e = malha("casco", V, FF)
# pescoco com balaclava: entra no casco e na gola do macacao
V, F2 = [], []
for i, (z, r, y, w) in enumerate(((1.462, .125, -.050, 1.35), (1.488, .088, -.044, 1.1), (1.515, .069, -.036, 1.), (1.56, .066, -.026, 1.))): V += [(w*r*math.sin(2*math.pi*j/28), y+1.08*r*math.cos(2*math.pi*j/28), z) for j in range(28)]
for i in range(3): F2 += [(i*28+j, i*28+(j+1) % 28, (i+1)*28+(j+1) % 28, (i+1)*28+j) for j in range(28)]
g_ = malha("pescoco", V, F2)
for x in (e, g_):
    for n_ in MAT: x.data.materials.append(MAT[n_])
    bm_ = bmesh.new(); bm_.from_mesh(x.data); bmesh.ops.recalc_face_normals(bm_, faces=bm_.faces); bm_.to_mesh(x.data); bm_.free()
for f in g_.data.polygons: f.material_index = idx["gola"]
for f, q in zip(e.data.polygons, MI): f.material_index = idx[q]


# pesos por distancia ao osso, com transicao de alguns centimetros em volta da junta
def pesos(q):
    q = Vector(q); s = "ED"[q.x > 0]; sg = 1 if q.x > 0 else -1; S = lambda x: max(0., min(1., x))**2*(3-2*max(0., min(1., x)))
    g = lambda a, b, larg: S(((q-Vector(J[a])).dot((Vector(b)-Vector(J[a])).normalized()))/larg+.5)
    if q.z > 1.45 and abs(q.x) < .15: w = S((q.z-1.50)/.06); return {"cabeca": w, "tronco": 1-w}
    dentro = abs(q.x) < .165+max(0, (q.z-1.30))*.25 and q.z > .90
    if q.z > .86 and not (abs(q.x) > .20 and q.z < 1.25) :
        if q.z > 1.08 or not dentro:
            w = S((abs(q.x)-(.150 if q.z > 1.28 else .165))/.075) if q.z > 1.12 else 0.; e_ = g("ante_"+s, J["mao_"+s], .09); return {"tronco": 1-w, "braco_"+s: w*(1-e_), "ante_"+s: w*e_}
    if q.z > .55 and abs(q.x) > .21+max(0, 1.25-q.z)*.25:
        e_ = g("ante_"+s, J["mao_"+s], .09); f_ = S((mao_(q) or 0)/.04+.5); return {"braco_"+s: 1-e_, "ante_"+s: e_*(1-f_), "mao_"+s: e_*f_}
    if q.z > .80:
        w = S((q.z-.97)/.12); l = 1-S((q.z-.83)/.16); d = S(q.x*sg/.03*.5+.5); o_ = "DE"[s == "D"]; return {"tronco": w, "quadril": (1-w)*(1-l), "perna_"+s: (1-w)*l*d, "perna_"+o_: (1-w)*l*(1-d)}
    k_ = S((J["canela_"+s][2]-q.z)/.11+.5); p = S((J["pe_"+s][2]+.035-q.z)/.06+.5); return {"perna_"+s: 1-k_, "canela_"+s: k_*(1-p), "pe_"+s: k_*p}


for x in (o, h, e, g_):
    G = {n: x.vertex_groups.new(name=n) for n in J}
    for v in x.data.vertices:
        W = {"cabeca": 1.} if x is e else pesos(v.co)
        if x is h: s = "ED"[v.co.x > 0]; f_ = max(0., min(1., (mao_(v.co) or 0)/.04+.5)); W = {"ante_"+s: 1-f_, "mao_"+s: f_}
        for n, w in W.items():
            if w > .003: G[n].add([v.index], w, "REPLACE")
usa(o); h.select_set(True); e.select_set(True); g_.select_set(True); bpy.ops.object.join(); o.name = "corpo"
for p in o.data.polygons: p.use_smooth = True


def esqueleto(nome, jj):
    a = bpy.data.armatures.new(nome); ob = bpy.data.objects.new(nome, a); bpy.context.scene.collection.objects.link(ob); usa(ob); bpy.ops.object.mode_set(mode="EDIT"); B = {}
    for n, p in jj.items(): b_ = a.edit_bones.new(n); b_.head = p; b_.tail = Vector(p)+Vector((0, .06, 0)); b_.roll = 0; B[n] = b_
    for n, p in PAI.items(): B[n].parent = B[p]
    bpy.ops.object.mode_set(mode="OBJECT"); return ob
# bracos da pose em A para a vertical: gira ombro e endireita o cotovelo, grava a forma e refaz o esqueleto nessa posicao
A = esqueleto("A", J); m = o.modifiers.new("a", "ARMATURE"); m.object = A; m.use_deform_preserve_volume = True; J2 = dict(J)
for s in "ED":
    a, b_, c_ = (Vector(J[n+"_"+s]) for n in ("braco", "ante", "mao")); g = -1 if s == "E" else 1; d1, d2 = Vector((g*.10, 0, -1)).normalized(), Vector((g*.03, .07, -1)).normalized()
    q1 = (b_-a).rotation_difference(d1); q2 = (c_-b_).rotation_difference(d2); p2 = a+d1*(b_-a).length; p3 = p2+d2*(c_-b_).length; J2["ante_"+s] = tuple(p2); J2["mao_"+s] = tuple(p3)
    for n, q_, org, dst in (("braco", q1, a, a), ("ante", q2, b_, p2), ("mao", q2, c_, p3)): pb = A.pose.bones[n+"_"+s]; pb.matrix = Matrix.Translation(dst) @ q_.to_matrix().to_4x4() @ Matrix.Translation(-org) @ pb.bone.matrix_local; bpy.context.view_layer.update()
aplica(o); bpy.data.objects.remove(A); E = esqueleto("pessoa", J2); o.parent = E; m = o.modifiers.new("a", "ARMATURE"); m.object = E
out = os.path.join(R, "game/pessoas/pessoa_osso.glb"); bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", export_animations=False)
print("PESSOA tris", sum(len(p.vertices)-2 for p in o.data.polygons), "KB", os.path.getsize(out)//1024, {k_: tuple(round(x, 3) for x in v) for k_, v in J2.items() if k_.endswith("_D") or "_" not in k_})
if "--foto" in sys.argv:
    sc = bpy.context.scene; w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[1].default_value = .7; l = bpy.data.lights.new("s", "SUN"); l.energy = 3.5; lo = bpy.data.objects.new("s", l); lo.rotation_euler = (.8, .2, 2.6); sc.collection.objects.link(lo)
    cm = bpy.data.cameras.new("c"); cm.lens = 70; co = bpy.data.objects.new("c", cm); sc.collection.objects.link(co); sc.camera = co; sc.render.engine = "BLENDER_EEVEE"; sc.render.resolution_x, sc.render.resolution_y = 500, 900
    def foto(n, p): co.location = p; co.rotation_euler = (Vector((0, 0, .9))-Vector(p)).to_track_quat("-Z", "Y").to_euler(); sc.render.filepath = os.path.join(R, "build/tmp", n); bpy.ops.render.render(write_still=True)
    foto("pes0.png", (0, 5.2, 1.2)); foto("pes1.png", (-4.4, -2.6, 1.3))
    for n, g in (("tronco", -40), ("braco_E", 70), ("braco_D", 60), ("ante_E", 40), ("ante_D", 40), ("perna_E", 95), ("perna_D", 14), ("canela_E", -106), ("canela_D", -100)): pb = E.pose.bones[n]; pb.rotation_mode = "XYZ"; pb.rotation_euler.x = math.radians(g)
    foto("pes2.png", (4.2, 3., 1.2))
