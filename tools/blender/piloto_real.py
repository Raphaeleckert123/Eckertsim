"""Piloto de verdade para qualquer carro: o corpo de game/pessoas/pessoa_osso.glb (pessoa.py) sentado no banco, com capacete, gola e cinto.
Bracos e maos continuam sendo os de cabine.py, que o jogo move com o volante. Eixos do carro: f a frente, l para a esquerda, z para cima, em metros."""
import math, os
import bpy, bmesh, numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
import ir18 as I
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PAI = {"tronco": "quadril", "cabeca": "tronco", "braco": "tronco", "perna": "quadril", "canela": "perna", "pe": "canela"}


def carrega():
    antes = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(R, "game/pessoas/pessoa_osso.glb")); novos = [o for o in bpy.data.objects if o not in antes]
    arm = next(o for o in novos if o.type == "ARMATURE"); o = next(o for o in novos if o.type == "MESH" and o.vertex_groups); M = arm.matrix_world; J = {b.name: np.array(M @ b.head_local) for b in arm.data.bones}; me = o.data
    V = np.array([o.matrix_world @ v.co for v in me.vertices]); nomes = [g.name for g in o.vertex_groups]; W = np.zeros((len(V), len(nomes)))
    for v in me.vertices:
        for g in v.groups: W[v.index, g.group] = g.weight
    F = [tuple(p.vertices) for p in me.polygons]; mt = [me.materials[p.material_index].name.split(".")[0] for p in me.polygons]; W /= np.maximum(W.sum(1, keepdims=True), 1e-9)
    for x in novos: bpy.data.objects.remove(x, do_unlink=True)
    return V, W, nomes, F, mt, J


def senta(centro_cabeca, l0, encosto, coxa, canela, abre=.05, cor="suit", casco="accent", escala=1.):
    """centro_cabeca: (f, z) do meio do capacete. encosto: graus que o tronco deita. coxa e canela: graus a partir da perna em pe, para a frente."""
    V, W, nomes, F, mt, J = carrega(); giro = lambda a: np.array(Matrix.Rotation(math.radians(a), 3, "X")); ang = {"quadril": encosto*.9, "tronco": encosto, "cabeca": encosto*.18, "perna": coxa, "canela": canela, "pe": canela+18, "braco": encosto, "ante": encosto, "mao": encosto}; P = {}
    def pos(n):
        if n not in P: b, _, t = n.partition("_"); q = PAI.get(b, {"ante": "braco", "mao": "ante"}.get(b)); q = q+"_"+t if q in ("perna", "canela", "braco", "ante") else q; P[n] = J[n] if q is None else pos(q)+giro(ang[q.partition("_")[0]])@(J[n]-J[q])
        return P[n]
    X = np.zeros_like(V)
    for i, n in enumerate(nomes):
        if n not in J: continue
        b = n.partition("_")[0]; g = giro(ang[b])
        if b in ("perna", "canela", "pe"): g = np.array(Matrix.Rotation(math.radians(-abre*57.3 if n.endswith("_D") else abre*57.3), 3, "Z"))@g
        X += W[:, i:i+1]*((V-J[n])@g.T+pos(n))
    X *= escala; cap = sorted({v for f, m in zip(F, mt) if m in ("capacete", "viseira") for v in f}); c = (X[cap].min(0)+X[cap].max(0))/2; alvo = np.array([-l0, centro_cabeca[0]+I.A, centro_cabeca[1]]); X += alvo-c
    fora = {i for i, n in enumerate(nomes) if n.startswith(("ante", "mao"))}; br = {i for i, n in enumerate(nomes) if n.startswith("braco")}; dom = W.argmax(1); pesado = W[:, list(br | fora)].sum(1); junta = np.min([np.linalg.norm(X-(pos("braco_"+s)*escala+alvo-c), axis=1) for s in "DE"], 0)      # a manga nasce por dentro do ombro do macacao
    def poe(nome, sel, mapa, origem):
        fs = [(f, mapa[m]) for f, m in zip(F, mt) if m in mapa and sel(f)]; us = sorted({v for f, _ in fs for v in f}); ix = {v: k for k, v in enumerate(us)}; ms = sorted({m for _, m in fs}); me = bpy.data.meshes.new(nome); me.from_pydata([Vector(X[v]-origem) for v in us], [], [[ix[v] for v in f] for f, _ in fs])
        for m in ms: me.materials.append(I.MAT[m])
        for p, (_, m) in zip(me.polygons, fs): p.material_index = ms.index(m)
        me.update(); o = bpy.data.objects.new(nome, me); bpy.context.collection.objects.link(o); o.location = Vector(origem); w = o.modifiers.new("s", "WELD"); w.merge_threshold = .0004; n = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data = n; n.shade_smooth(); return o
    tr = poe("driver", lambda f: all(pesado[v] < .35 or junta[v] < .115 for v in f), {"macacao": cor, "reflet": cor, "bota": "dark"}, np.zeros(3)); poe("helmet", lambda f: True, {"capacete": casco, "viseira": "visor", "gola": "dark"}, alvo)
    b_ = bmesh.new(); b_.from_mesh(tr.data); visto, ilhas = set(), []      # sobra so o corpo: retalho solto da manga antiga sai
    for f in b_.faces:
        if f in visto: continue
        fila, il = [f], [f]; visto.add(f)
        while fila:
            for e_ in fila.pop().edges:
                for g_ in e_.link_faces:
                    if g_ not in visto: visto.add(g_); fila.append(g_); il.append(g_)
        ilhas.append(il)
    bmesh.ops.delete(b_, geom=[f for il in ilhas if len(il) < 400 for f in il], context="FACES"); b_.to_mesh(tr.data); b_.free()
    for s, sg in (("D", 1), ("E", -1)):      # ombro cheio por dentro da manga e da cava
        oc = pos("braco_"+s)*escala+alvo-c; g = giro(encosto)
        for k, (d, r) in enumerate((((0, 0, -.012), (.070, .076, .078)), ((-sg*.050, .0, -.075), (.062, .092, .110)))):
            bpy.ops.mesh.primitive_uv_sphere_add(segments=28, ring_count=18, radius=1); q = bpy.context.object; q.name = f"ombro_{s}{k}"; q.scale = r; q.rotation_euler = (math.radians(encosto), 0, 0); q.location = Vector(oc+g@np.array(d)); q.data.materials.append(I.MAT[cor]); q.data.shade_smooth()
    m3 = lambda p: (p[1]-I.A, -p[0]-l0, p[2]); omb = {s: m3((pos("braco_"+s)*escala+alvo-c)) for s in "DE"}
    # cinto de cinco pontas, assentado no peito por raio
    bvh = BVHTree.FromPolygons([v.co for v in tr.data.vertices], [tuple(p.vertices) for p in tr.data.polygons]); e = math.radians(encosto); sobe, fr = np.array([-math.sin(e), math.cos(e)]), np.array([math.cos(e), math.sin(e)]); H = np.array([(pos("quadril")*escala+alvo-c)[1]-I.A, (pos("quadril")*escala+alvo-c)[2]])
    def peito(t, l):
        p = H+sobe*t; o_ = I.B3((*(p+fr*.5)[:1], l0+l, (p+fr*.5)[1])); d = Vector((0, -fr[0], -fr[1])); q = bvh.ray_cast(Vector(o_), d, .9)[0]; q = q if q is not None else Vector(I.B3((*(p+fr*.11)[:1], l0+l, (p+fr*.11)[1]))); return (q[1]-I.A+fr[0]*.004, -q[0], q[2]+fr[1]*.004)
    def fita(nome, Q, larg):
        Q = np.array(Q, float); u = np.linspace(0, len(Q)-1, len(Q)*6-5); Q = np.stack([np.interp(u, range(len(Q)), Q[:, k]) for k in range(3)], 1); d = np.gradient(Q, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; n = np.cross(d, [0, 1., 0]); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-6)[:, None]; n *= np.sign(n@np.array([fr[0], 0, fr[1]]))[:, None]; b = np.cross(n, d); V_ = [tuple(p+w*larg/2*s+q*.004*k) for p, q, w in zip(Q, n, b) for s, k in ((-1, 0), (1, 0), (1, 1), (-1, 1))]; k = len(Q)
        return I.obj(nome, V_, [(i*4+j, i*4+(j+1) % 4, i*4+4+(j+1) % 4, i*4+4+j) for i in range(k-1) for j in range(4)], "cinta")
    for s in (1, -1):
        top = peito(.44, s*.085); fita(f"cinto_{s}", [(top[0]-.16, l0+s*.085, top[2]-.01), (top[0]-.07, l0+s*.085, top[2]+.012)]+[peito(t, s*l) for t, l in ((.43, .085), (.38, .082), (.32, .076), (.25, .064), (.18, .048), (.11, .030), (.07, .022))], .050)
        fita(f"cinto_q{s}", [peito(t, s*l) for t, l in ((.055, .015), (.052, .06), (.045, .10), (.03, .135))], .045)
    a, b = np.array(peito(.062, 0)), np.array([fr[0], 0, fr[1]]); I.tube("fivela", [tuple(a), tuple(a+b*.020)], .030, "metal", 24); return omb
