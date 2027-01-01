"""Monta o Tubarao IX com os nos que o jogo procura. Uso: python jogo.py <tubarao9_pintado.glb (exporta.py)> <game/carros/tubarao9/tubarao9.glb>
Origem do jogo: centro de massa no chao. Com 42% do peso na frente e entre-eixos 2,76, o eixo dianteiro fica 1,6008 m a frente."""
import bpy, sys, math, logging
from mathutils import Matrix, Vector
logging.disable(50); A, S = sys.argv[-2:]; CM = .58 * 2.76; R = .258
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=A)
T = [o for o in bpy.data.objects if o.type == 'MESH']
for o in T: o.data = o.data.copy(); o.data.transform(Matrix.Translation((0, CM, 0)) @ o.matrix_world); o.matrix_world = Matrix()
base = lambda o: o.name
def grupo(nome, filtro, origem=(0, 0, 0), rot=None):
    global T
    g = [o for o in T if filtro(base(o))]; assert g, nome; T = [o for o in T if o not in g]
    bpy.ops.object.select_all(action='DESELECT')
    for o in g: o.select_set(True)
    bpy.context.view_layer.objects.active = g[0]
    if len(g) > 1: bpy.ops.object.join()
    o = g[0]; o.name = nome + '_'; o['n'] = nome; M = Matrix.Translation(Vector(origem)) @ (rot[1] if rot else Matrix()); o.data.transform((rot[0].inverted() if rot else Matrix()) @ Matrix.Translation(-Vector(origem))); o.matrix_world = M; return o
def meio(n): P = [v.co for v in bpy.data.objects[n].data.vertices]; return Vector([(min(p[i] for p in P) + max(p[i] for p in P)) / 2 for i in range(3)])
for no, k, y in (('wheel_FL', '10', CM), ('wheel_FR', '-10', CM), ('wheel_RL', '12', CM - 2.76), ('wheel_RR', '-12', CM - 2.76)):
    grupo(no, lambda n: any(n == p + k for p in ('pneu', 'aro', 'cubo', 'disco')) or (n.startswith('raio' + k) and len(n) >= len('raio' + k) + 1), (meio('pneu' + k).x, y, R))
Rx = lambda g: Matrix.Rotation(math.radians(g), 4, 'X')
grupo('steering_rim', lambda n: n == 'volante', meio('volante'), (Rx(24), Rx(-24)))      # o topo do volante estava inclinado para o piloto: aqui vai para a frente
grupo('helmet', lambda n: n in ('capacete', 'viseira'), meio('capacete')); grupo('headpad', lambda n: n == 'encosto')
grupo('piloto', lambda n: n.startswith(('tronco', 'braco', 'luva', 'cinto')))
for l, k in (('L', '1'), ('R', '-1')): grupo('mirror_glass_' + l, lambda n: n == 'espelho_vidro' + k); grupo('vidro_farol_' + ('e' if l == 'L' else 'd'), lambda n: n == 'farol_lente' + k)
me = bpy.data.meshes.new('d'); w, h, y = .09, .034, CM - .932; c = Vector((-.17, y, .597)); me.from_pydata([c + Vector(p) for p in ((-w, 0, -h), (w, 0, -h), (w, 0, h), (-w, 0, h))], [], [(0, 1, 2, 3)])
uv = me.uv_layers.new(name='UVMap')
for i, q in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))): uv.data[i].uv = q
m = bpy.data.materials.new('display'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs[0].default_value = (.02, .02, .025, 1); me.materials.append(m); d = bpy.data.objects.new('wheel_display', me); bpy.context.collection.objects.link(d); d['n'] = 'wheel_display'
bpy.ops.mesh.primitive_cube_add(size=1, location=(-.17, y + .014, .585), scale=(.20, .024, .10)); k = bpy.context.object; k.data.transform(k.matrix_world); k.matrix_world = Matrix(); k.data.materials.append(bpy.data.materials['dark']); T.append(k)
grupo('carroceria', lambda n: True)
for o in list(bpy.data.objects):
    if 'n' not in o: bpy.data.objects.remove(o)
for o in bpy.data.objects: o.name = o['n']; del o['n']
for m in bpy.data.materials:      # a fibra do Blender e um xadrez de nos, que o GLB nao leva: sem isto sai branca
    if m.name.split('.')[0] == 'carbon': m.node_tree.nodes['Principled BSDF'].inputs[0].default_value = (.018, .019, .022, 1); m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .35
print('TRI', sum(len(p.vertices) - 2 for o in bpy.data.objects for p in o.data.polygons)); [print(o.name, [round(v, 3) for v in o.location], len(o.data.polygons)) for o in bpy.data.objects]
bpy.ops.export_scene.gltf(filepath=S, export_format='GLB')
