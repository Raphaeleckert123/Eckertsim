"""Vida em volta da pista -> game/pistas/comum/ambiente.glb: carros comuns (sem marca), barraca, churrasqueira de tambor, mesa e mastro. Uso: blender -b --factory-startup -P tools/blender/ambiente.py"""
import math, os
import bpy, bmesh
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
bpy.ops.wm.read_factory_settings(use_empty=True); M = {}
for n, c, r, m in (("tinta", (.8, .8, .8), .35, .1), ("vidro", (.02, .025, .03), .08, 0), ("pneu", (.02, .02, .02), .9, 0), ("roda", (.45, .45, .47), .4, .7), ("lona", (.8, .8, .8), .85, 0), ("metal", (.35, .36, .38), .5, .6), ("preto", (.03, .03, .03), .7, 0), ("luz", (.8, .75, .65), .2, 0), ("lant", (.4, .02, .02), .3, 0), ("madeira", (.32, .20, .11), .85, 0), ("carne", (.26, .075, .035), .38, 0), ("gordura", (.62, .42, .22), .42, 0), ("linguica", (.42, .11, .05), .32, 0), ("brasa", (1, .22, .03), .9, 0)):
    k = bpy.data.materials.new(n); k.use_nodes = True; b = k.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Roughness"].default_value = r; b.inputs["Metallic"].default_value = m; M[n] = k
def novo(nome, V, F, mt, bev=0.):
    me = bpy.data.meshes.new(nome); me.from_pydata(V, [], F); me.update(); o = bpy.data.objects.new(nome, me); bpy.context.scene.collection.objects.link(o); me.materials.append(M[mt]); b = bmesh.new(); b.from_mesh(me); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(me); b.free()
    if bev: d = o.modifiers.new("b", "BEVEL"); d.width = bev; d.segments = 2; d.limit_method = "ANGLE"; d.angle_limit = .5
    for p in me.polygons: p.use_smooth = True
    return o
def caixa(n, x0, x1, y0, y1, z0, z1, mt, bev=0.): return novo(n, [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], mt, bev)
def perfil(n, pts, larg, mt, bev, afina=0.):      # pts (y, z), extrudado em x; afina: estreita para cima
    z0 = min(p[1] for p in pts); V = [(s*(larg/2-afina*(z-z0)), y, z) for s in (-1, 1) for y, z in pts]; k = len(pts); return novo(n, V, [tuple(range(k)), tuple(range(2*k-1, k-1, -1))]+[(i, (i+1) % k, k+(i+1) % k, k+i) for i in range(k)], mt, bev)
def cil(n, c, r, h, eixo, mt, seg=16):
    V, F = [], []; ex = {"x": lambda a, t: (c[0]+t, c[1]+r*math.cos(a), c[2]+r*math.sin(a)), "z": lambda a, t: (c[0]+r*math.cos(a), c[1]+r*math.sin(a), c[2]+t)}[eixo]
    for t in (-h/2, h/2): V += [ex(2*math.pi*i/seg, t) for i in range(seg)]
    return novo(n, V, [tuple(range(seg)), tuple(range(2*seg-1, seg-1, -1))]+[(i, (i+1) % seg, seg+(i+1) % seg, seg+i) for i in range(seg)], mt, .01)
def junta(nome, os_):
    bpy.ops.object.select_all(action="DESELECT")
    for o in os_:
        bpy.context.view_layer.objects.active = o; o.select_set(True)
        for m in list(o.modifiers): bpy.ops.object.modifier_apply(modifier=m.name)
    bpy.ops.object.join(); o = bpy.context.object; o.name = o.data.name = nome; m = o.modifiers.new("n", "WEIGHTED_NORMAL"); bpy.ops.object.modifier_apply(modifier="n"); print(nome, sum(len(p.vertices)-2 for p in o.data.polygons)); return o
def carro(nome, comp, larg, alt, corpo, cab, vid, eixos):
    ps = [perfil("c", corpo, larg, "tinta", .05), perfil("k", cab, larg-.12, "tinta", .05, .22), perfil("v", vid, larg-.10, "vidro", .02, .22)]
    for y in eixos:
        for s in (-1, 1): ps += [cil("p", (s*(larg/2-.10), y, .31), .31, .20, "x", "pneu"), cil("r", (s*(larg/2-.005), y, .31), .19, .03, "x", "roda", 10)]
    f = max(p[0] for p in corpo); t = min(p[0] for p in corpo)
    for s in (-1, 1): ps += [caixa("f", s*(larg/2-.32)-.16, s*(larg/2-.32)+.16, f-.10, f+.012, .60, .73, "luz", .02), caixa("l", s*(larg/2-.20)-.10, s*(larg/2-.20)+.10, t-.012, t+.08, .72, .90, "lant", .02)]
    ps += [caixa("g", -.45, .45, f-.05, f+.010, .36, .50, "preto"), caixa("e", -.22, .22, t-.012, t+.02, .52, .62, "roda")]; return junta(nome, ps)
# frente = +Y no Blender (-Z no jogo)
carro("hatch", 3.9, 1.68, 1.48, [(1.95, .28), (1.97, .62), (1.80, .80), (.95, .93), (-1.75, .96), (-1.93, .80), (-1.95, .30)], [(.95, .90), (.25, 1.42), (.0, 1.47), (-1.25, 1.46), (-1.80, .92)], [(.86, .95), (.24, 1.37), (.0, 1.40), (-1.22, 1.39), (-1.72, .97)], (1.22, -1.20))
carro("seda", 4.4, 1.72, 1.46, [(2.20, .28), (2.22, .62), (2.05, .79), (1.15, .92), (-1.55, .96), (-2.15, .93), (-2.20, .80), (-2.20, .30)], [(1.10, .90), (.35, 1.40), (.05, 1.45), (-.95, 1.43), (-1.75, .93)], [(1.0, .95), (.34, 1.35), (.05, 1.38), (-.92, 1.36), (-1.62, .97)], (1.38, -1.30))
carro("picape", 4.7, 1.76, 1.62, [(2.35, .36), (2.37, .74), (2.20, .92), (1.30, 1.04), (-2.30, 1.04), (-2.34, .40)], [(1.28, 1.0), (.62, 1.54), (.35, 1.59), (-.35, 1.58), (-.55, 1.02)], [(1.18, 1.07), (.60, 1.49), (.35, 1.52), (-.33, 1.51), (-.46, 1.07)], (1.45, -1.45))
pe = [cil("p", (x, y, 1.05), .025, 2.1, "z", "metal", 8) for x in (-1.45, 1.45) for y in (-1.45, 1.45)]; q = 1.55
junta("barraca", pe+[novo("t", [(-q, -q, 2.1), (q, -q, 2.1), (q, q, 2.1), (-q, q, 2.1), (0, 0, 2.95), (-q, -q, 1.85), (q, -q, 1.85), (q, q, 1.85), (-q, q, 1.85)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (0, 5, 6, 1), (1, 6, 7, 2), (2, 7, 8, 3), (3, 8, 5, 0)], "lona")])
# tambor cortado ao meio: brasa no fundo, grelha de barras, costela, picanhas e linguicas em espetos atravessados
import random; rc = random.Random(5); ch = []
ch += [novo("t", [(x, .29*math.cos(a), .98+.29*math.sin(a)*1.15) for x in (-.44, .44) for a in [math.pi+math.pi*i/14 for i in range(15)]], [(i, i+1, 16+i, 15+i) for i in range(14)]+[tuple(range(15)), tuple(range(29, 14, -1))], "preto")]
ch += [caixa("b", x-.045, x+.045, y-.04, y+.04, .84, .90+rc.random()*.04, "brasa" if rc.random() < .6 else "preto", .012) for x in [-.38+.085*i for i in range(10)] for y in (-.15, -.06, .03, .12)]
ch += [cil("g", (0, y, 1.02), .005, .88, "x", "metal", 6) for y in [-.27+.06*i for i in range(10)]]+[caixa("a", x-.01, x+.01, -.30, .30, 1.0, 1.015, "metal") for x in (-.42, .42)]
ch += [cil("p", (x, y, .36), .018, .74, "z", "metal", 6) for x in (-.36, .36) for y in (-.18, .18)]
for k, x in enumerate((-.34, -.22, -.10)):      # espetos de linguica e de picanha, cabo de madeira para fora
    ch += [caixa("e", x-.004, x+.004, -.50, .36, 1.060, 1.068, "metal"), caixa("c", x-.014, x+.014, -.62, -.50, 1.05, 1.078, "madeira", .006)]
    for y in (-.20, -.07, .06, .19):
        if k == 1: ch += [caixa("m", x-.045, x+.045, y-.045, y+.045, 1.03, 1.10, "carne", .02), caixa("o", x-.040, x+.040, y+.040, y+.056, 1.035, 1.10, "gordura", .007)]
        else: ch += [caixa("l", x-.022, x+.022, y-.058, y+.058, 1.042, 1.086, "linguica", .02)]
ch += [caixa("m", .02, .40, -.20, .20, 1.03, 1.085, "carne", .022)]+[caixa("o", .04+.06*i, .062+.06*i, -.22, .215, 1.05, 1.093, "gordura", .008) for i in range(6)]
junta("churrasqueira", ch)
junta("mesa", [caixa("t", -.75, .75, -.38, .38, .70, .74, "madeira", .01)]+[caixa("b", -.75, .75, y-.13, y+.13, .40, .44, "madeira", .01) for y in (-.68, .68)]+[caixa("p", x-.03, x+.03, -.70, .70, .0, .40, "madeira") for x in (-.55, .55)]+[caixa("q", x-.03, x+.03, -.05, .05, .40, .70, "madeira") for x in (-.55, .55)])
junta("mastro", [cil("m", (0, 0, 3.), .035, 6., "z", "metal", 8)])
# Marina e aeroporto de St. Petersburg: lancha, veleiro, monomotor e tenda de evento (formas genericas, medidas estimadas)
def casco(n, comp, larg, bordo, mt):             # secoes da popa a proa: quilha, quina e borda
    V, F, k = [], [], 9
    for i in range(k): t = i/(k-1); y = comp*(t-.5); w = larg/2*(1-max(0., (t-.45)/.55)**2.2)*(.92+.08*min(1, t*4)); z = bordo*(1+.35*t*t); V += [(0, y, -.45*(1-t**5)), (-w*.86, y, .05), (-w, y, z), (w, y, z), (w*.86, y, .05)]
    for i in range(k-1): a = i*5; F += [(a+j, a+(j+1) % 5, a+5+(j+1) % 5, a+5+j) for j in range(5)]
    return novo(n, V, F+[(0, 1, 2, 3, 4)], mt)
junta("barco", [casco("c", 9., 3., 1.05, "tinta"), perfil("k", [(-2.6, 1.0), (1.6, 1.15), (.5, 2.3), (-2.2, 2.35)], 2.2, "tinta", .06, .12), perfil("v", [(-2.2, 1.5), (1.25, 1.55), (.62, 2.1), (-2.0, 2.1)], 2.25, "vidro", .02, .12), caixa("t", -1.2, 1.2, -2.6, .7, 2.9, 2.98, "lona")]+[cil("p", (x, y, 2.6), .025, .7, "z", "metal", 6) for x in (-1.05, 1.05) for y in (-2.4, .5)])
junta("veleiro", [casco("c", 10.5, 3.2, 1.1, "tinta"), perfil("k", [(-1.8, 1.1), (2.0, 1.25), (1.3, 1.65), (-1.6, 1.7)], 1.7, "tinta", .05, .15), cil("m", (0, 1.0, 7.6), .08, 13., "z", "roda", 8), caixa("r", -.07, .07, -3.4, 1.0, 2.35, 2.5, "roda"), perfil("s", [(-3.3, 2.5), (.9, 2.5), (.9, 2.95), (-3.2, 2.7)], .32, "lona", .05), caixa("z", -1.1, 1.1, .96, 1.04, 8.4, 8.46, "roda")])
def asa_(n, x1, y0, y1, z, e, mt): return caixa(n, -x1, x1, y0, y1, z, z+e, mt, .03)
junta("aviao", [perfil("f", [(3.1, .95), (3.15, 1.35), (1.7, 1.55), (1.0, 2.05), (-.6, 2.1), (-1.6, 1.6), (-4.6, 1.45), (-4.6, 1.2), (-1.4, .85), (2.6, .75)], 1.1, "tinta", .08, .10), perfil("v", [(1.62, 1.58), (1.02, 2.0), (-.55, 2.04), (-1.2, 1.62)], 1.12, "vidro", .02, .10), asa_("a", 5.5, -.65, .95, 2.08, .14, "tinta"), asa_("h", 1.75, -4.6, -3.8, 1.38, .06, "tinta"), perfil("d", [(-3.5, 1.4), (-4.75, 2.65), (-4.95, 2.65), (-4.65, 1.4)], .08, "tinta", 0.), caixa("e", -.07, .07, 3.16, 3.24, .35, 1.95, "preto")]+[cil("r", (x, y, .22), .22, .14, "x", "pneu", 12) for x, y in ((-1.2, -.2), (1.2, -.2), (0, 2.1))]+[caixa("p", x-.03, x+.03, y-.05, y+.05, .2, 1., "metal") for x, y in ((-1.1, -.2), (1.1, -.2), (0, 2.1))])
q = 3.; junta("tenda", [cil("p", (x, y, 1.3), .05, 2.6, "z", "metal", 8) for x in (-2.9, 2.9) for y in (-2.9, 2.9)]+[novo("t", [(-q, -q, 2.6), (q, -q, 2.6), (q, q, 2.6), (-q, q, 2.6), (-.7, -.7, 3.5), (.7, -.7, 3.5), (.7, .7, 3.5), (-.7, .7, 3.5), (0, 0, 4.6), (-q, -q, 2.25), (q, -q, 2.25), (q, q, 2.25), (-q, q, 2.25)], [(i, (i+1) % 4, 4+(i+1) % 4, 4+i) for i in range(4)]+[(4+i, 4+(i+1) % 4, 8) for i in range(4)]+[(i, 9+i, 9+(i+1) % 4, (i+1) % 4) for i in range(4)], "lona")])
out = os.path.join(R, "game/pistas/comum/ambiente.glb"); bpy.ops.export_scene.gltf(filepath=out, export_format="GLB"); print("KB", os.path.getsize(out)//1024)
