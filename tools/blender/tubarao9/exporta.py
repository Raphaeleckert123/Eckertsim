import bpy,json,struct,numpy as np,math
from mathutils import Matrix
bpy.ops.wm.open_mainfile(filepath='/home/user/t9/ix3.blend')
for o in list(bpy.data.objects):
    if o.type!='MESH' or o.hide_render and o.name.startswith('corte_') or o.name=='chao':
        if not o.name.startswith('corte_'): bpy.data.objects.remove(o)
dg=bpy.context.evaluated_depsgraph_get()
for o in [o for o in bpy.data.objects if not o.name.startswith('corte_')]: me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data=me; o.matrix_world=Matrix.Rotation(math.pi,4,'Z')@o.matrix_world
for o in [o for o in bpy.data.objects if o.name.startswith('corte_')]: bpy.data.objects.remove(o)
print('TRI',sum(len(p.vertices)-2 for o in bpy.data.objects for p in o.data.polygons))
c=bpy.data.objects['carroceria'].data; import bmesh; b=bmesh.new(); b.from_mesh(c); print('abertas',sum(e.is_boundary for e in b.edges),'nao manifold',sum(not e.is_manifold for e in b.edges))
bpy.ops.export_scene.gltf(filepath='/home/user/t9/tubarao9_pintado.glb',export_format='GLB',export_apply=True)
print('MAT',sorted({m.name for o in bpy.data.objects for m in o.data.materials}))
