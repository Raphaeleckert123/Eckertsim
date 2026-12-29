"""Publico das arquibancadas -> game/pessoas/publico.glb: cinco poses do corpo CC0 (Human Base Meshes), com roupa comum, em malha leve e sem esqueleto.
Cor do vertice: R = peca (0 pele, .25 camisa, .5 calca, .75 cabelo ou bone, 1 tenis), G = sombra. A roupa de cada um e sorteada no jogo.
Uso: blender -b --factory-startup -P tools/blender/publico.py"""
import math, os
import bpy, bmesh, numpy as np
from mathutils import Matrix, Vector
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
bpy.ops.wm.read_factory_settings(use_empty=True)
SRC = os.path.join(R, "data/raw/pessoas/corpo/human-base-meshes-bundle-v1.4.1/human_base_meshes_bundle.blend")
with bpy.data.libraries.load(SRC) as (a, b): b.objects = ["GEO-body_male_realistic", "GEO-body_female_realistic"]
print("corpos", [o and o.name for o in b.objects])
corpos = [o for o in b.objects if o]
J0 = {"quadril": (0, 0, .955), "tronco": (0, -.01, 1.03), "cabeca": (0, -.035, 1.535)}
for s, n in ((-1, "E"), (1, "D")): J0 |= {"braco_"+n: (s*.185, -.045, 1.40), "ante_"+n: (s*.322, -.045, 1.135), "mao_"+n: (s*.398, .055, .905), "perna_"+n: (s*.095, -.005, .925), "canela_"+n: (s*.150, -.015, .505), "pe_"+n: (s*.180, -.055, .085)}
S = lambda x: max(0., min(1., x))**2*(3-2*max(0., min(1., x)))
def usa(o): bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
rot = lambda g, ax="X": Matrix.Rotation(math.radians(g), 3, ax)
def base(src, alt, cabelo):
    """Corpo parado, vestido: camisa e calca com folga sobre a pele."""
    if src.name not in bpy.context.scene.collection.objects: bpy.context.scene.collection.objects.link(src)
    src.modifiers.clear(); bpy.context.view_layer.update(); P = np.array([src.matrix_world @ v.co for v in src.data.vertices]); c = (P.min(0)+P.max(0))/2; k = 1.78/np.ptp(P[:, 2]); P = (P-[c[0], 0, P[:, 2].min()])*[-k, -k, k]
    me = bpy.data.meshes.new("b"); me.from_pydata([tuple(map(float, v)) for v in P], [], [tuple(p.vertices) for p in src.data.polygons]); me.update(); o = bpy.data.objects.new("b", me); bpy.context.scene.collection.objects.link(o)
    n = np.array([v.normal for v in me.vertices]); z, x = P[:, 2], np.abs(P[:, 0]); braco = (x > .24) & (z < 1.36); d = np.where((z < 1.50) & (z > .10) & ~(braco & (z < 1.16)), .016, .0); d = np.where((z > .10) & (z < .93) & ~braco, .020, d); d = np.where(z < .10, .014, d); d = np.where((z > 1.665) & (P[:, 1] < .07), cabelo, d)
    for v, q, n_, d_ in zip(me.vertices, P, n, d): v.co = Vector(q)+Vector(n_)*float(d_)
    usa(o); m = o.modifiers.new("r", "REMESH"); m.mode = "VOXEL"; m.voxel_size = .014; bpy.ops.object.modifier_apply(modifier="r"); return o
def peca(q):
    x = abs(q.x)
    if q.z < .10: return 1.
    if x > .24 and q.z < 1.17: return 0.                          # antebraco e mao
    if q.z > 1.668 and q.y < .075 or q.z > 1.60 and q.y < -.045: return .75
    return 0. if q.z > 1.475 else .25 if q.z > .93 or x > .24 else .5
def pose(q, A):
    """Gira cada parte em volta da junta (graus), dos dedos para o corpo."""
    s = "ED"[q.x > 0]; g = -1 if s == "E" else 1; p = Vector(q); j = {k: Vector(v) for k, v in J0.items()}; br = abs(q.x) > .165+max(0, q.z-1.30)*.0 and q.z < 1.47 and (abs(q.x) > .165+max(0, 1.25-q.z)*.25) and q.z > .62
    if br:
        w = S((abs(q.x)-.150)/.08); e = S(((q-j["ante_"+s]).dot((j["mao_"+s]-j["ante_"+s]).normalized()))/.09+.5); baixa = rot(g*24, "Y")
        if e > 0: p = p.lerp(j["ante_"+s]+rot(A["ante_"+s]) @ (p-j["ante_"+s]), e)
        o_ = j["braco_"+s]; p = p.lerp(o_+rot(A.get("abre_"+s, 0)*-g, "Y") @ rot(A["braco_"+s]) @ baixa @ (p-o_), w)
    elif q.z < .97:
        k_ = S((j["canela_"+s].z-q.z)/.12+.5); l = 1-S((q.z-.83)/.16)
        if k_ > 0: p = p.lerp(j["canela_"+s]+rot(A["canela_"+s]) @ (p-j["canela_"+s]), k_)
        o_ = j["perna_"+s]; p = p.lerp(o_+rot(A["perna_"+s]) @ (p-o_), l)
    if q.z > 1.47: w = S((q.z-1.48)/.07); o_ = j["cabeca"]; p = p.lerp(o_+rot(A.get("vira", 0), "Z") @ rot(A.get("cabeca", 0)) @ (p-o_), w)
    if q.z > .97 or br: w = 1. if br else S((q.z-.97)/.14); o_ = j["tronco"]; p = p.lerp(o_+rot(A["tronco"]) @ (p-o_), w)
    p.z += A.get("z", 0); return p
Z = dict(tronco=0, braco_E=0, braco_D=0, ante_E=0, ante_D=0, perna_E=0, perna_D=0, canela_E=0, canela_D=0)
SENTA = dict(perna_E=84, perna_D=84, canela_E=-84, canela_D=-84, z=-.47)
POSES = {"em_pe": (0, Z | dict(ante_E=12, ante_D=14, vira=12)), "filma": (0, Z | dict(tronco=-3, braco_E=52, braco_D=54, ante_E=74, ante_D=72, abre_E=14, abre_D=14)), "torce": (1, Z | dict(tronco=4, braco_E=150, braco_D=128, ante_E=22, ante_D=30, abre_E=16, abre_D=18, vira=-14)),
         "sentado": (0, Z | SENTA | dict(tronco=-16, braco_E=38, braco_D=34, ante_E=34, ante_D=40, vira=-10)), "sentada": (1, Z | SENTA | dict(tronco=-6, braco_E=26, braco_D=30, ante_E=44, ante_D=30, vira=16))}
mt = bpy.data.materials.new("publico"); mt.use_nodes = True; saida = []; B_ = [base(corpos[0], 1.78, .012), base(corpos[-1], 1.70, .028)]
for nome, (qual, A) in POSES.items():
    for lod, alvo in enumerate((1500, 220)):
        o = B_[qual].copy(); o.data = o.data.copy(); o.name = o.data.name = f"{nome}_{lod}"; bpy.context.scene.collection.objects.link(o); usa(o)
        c = o.data.color_attributes.new("Col", "FLOAT_COLOR", "CORNER"); cor = {}
        for f in o.data.polygons: cor[f.index] = peca(f.center)
        for f in o.data.polygons:
            for li in f.loop_indices: c.data[li].color = (cor[f.index], 1, 0, 1)
        for v in o.data.vertices: v.co = pose(v.co.copy(), A)
        m = o.modifiers.new("s", "SMOOTH"); m.iterations = 3; m.factor = .5; bpy.ops.object.modifier_apply(modifier="s"); m = o.modifiers.new("d", "DECIMATE"); m.ratio = alvo/sum(len(p.vertices)-2 for p in o.data.polygons); bpy.ops.object.modifier_apply(modifier="d")
        for p in o.data.polygons: p.use_smooth = True
        o.data.materials.append(mt); saida.append(o); zs = [v.co.z for v in o.data.vertices]; print(o.name, "tris", sum(len(p.vertices)-2 for p in o.data.polygons), "z %.2f a %.2f" % (min(zs), max(zs)))
bpy.ops.object.select_all(action="DESELECT")
for o in saida: o.select_set(True)
out = os.path.join(R, "game/pessoas/publico.glb"); bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", use_selection=True, export_vertex_color="ACTIVE", export_all_vertex_colors=True); print("KB", os.path.getsize(out)//1024)
sc = bpy.context.scene; w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[1].default_value = .7; l = bpy.data.lights.new("s", "SUN"); l.energy = 3; lo = bpy.data.objects.new("s", l); lo.rotation_euler = (.8, .2, 2.6); sc.collection.objects.link(lo)
nt = mt.node_tree; vc = nt.nodes.new("ShaderNodeVertexColor"); vc.layer_name = "Col"; rp = nt.nodes.new("ShaderNodeValToRGB"); sp = nt.nodes.new("ShaderNodeSeparateColor"); nt.links.new(vc.outputs[0], sp.inputs[0]); nt.links.new(sp.outputs[0], rp.inputs[0]); e = rp.color_ramp; e.interpolation = "CONSTANT"; e.elements[0].color = (.55, .33, .22, 1); e.elements[1].position = .9; e.elements[1].color = (.6, .6, .6, 1)
for p_, c_ in ((.12, (.1, .25, .6, 1)), (.37, (.05, .06, .1, 1)), (.62, (.03, .02, .015, 1))): e.elements.new(p_).color = c_
nt.links.new(rp.outputs[0], nt.nodes["Principled BSDF"].inputs["Base Color"])
for o in list(sc.collection.objects):
    if o.type == "MESH" and o not in saida: o.hide_render = True
for i, o in enumerate(saida): o.location.x = (i//2)*1.1-2.2+(i % 2)*6.2
cm = bpy.data.cameras.new("c"); cm.lens = 50; co = bpy.data.objects.new("c", cm); sc.collection.objects.link(co); sc.camera = co; co.location = (3.1, 12., 2.2); co.rotation_euler = (Vector((3.1, 0, .85))-co.location).to_track_quat("-Z", "Y").to_euler(); sc.render.engine = "BLENDER_EEVEE"; sc.render.resolution_x, sc.render.resolution_y = 1800, 480; sc.render.filepath = os.path.join(R, "build/tmp/publico.png"); bpy.ops.render.render(write_still=True)
