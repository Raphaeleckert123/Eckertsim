import bpy,json,struct,numpy as np,math
from mathutils import Matrix
bpy.ops.wm.open_mainfile(filepath='/home/user/t9/ix.blend')
for o in list(bpy.data.objects):
    if o.type!='MESH' or o.hide_render and o.name.startswith('corte_') or o.name=='chao':
        if not o.name.startswith('corte_'): bpy.data.objects.remove(o)
dg=bpy.context.evaluated_depsgraph_get()
for o in [o for o in bpy.data.objects if not o.name.startswith('corte_')]: me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data=me; o.matrix_world=Matrix.Rotation(math.pi,4,'Z')@o.matrix_world
for o in [o for o in bpy.data.objects if o.name.startswith('corte_')]: bpy.data.objects.remove(o)
print('TRI',sum(len(p.vertices)-2 for o in bpy.data.objects for p in o.data.polygons))
c=bpy.data.objects['carroceria'].data; import bmesh; b=bmesh.new(); b.from_mesh(c); print('abertas',sum(e.is_boundary for e in b.edges),'nao manifold',sum(not e.is_manifold for e in b.edges))
bpy.ops.export_scene.gltf(filepath='/home/user/t9/tubarao9_cinza.glb',export_format='GLB',export_apply=True)
def caixas(f):
    d=open(f,'rb').read(); n=struct.unpack('<I',d[12:16])[0]; g=json.loads(d[20:20+n]); r={}
    for m in g['meshes']:
        for p in m['primitives']:
            a=g['accessors'][p['attributes']['POSITION']]; k=g['materials'][p['material']]['name'] if 'material' in p else '?'; r[(m.get('name'),k)]=(np.round(a['min'],2).tolist(),np.round(a['max'],2).tolist())
    return g,r
for f in('mrx','gt40_p2','vettore'):
    g,r=caixas(f'/home/claude/eckertsim/game/carros/{f}/{f}.glb'); print(f,[ (n.get('name'),n.get('translation')) for n in g['nodes']][:14]); print({k:v for k,v in r.items() if any(w in str(k).lower() for w in('farol','head','lantern','volant','steer','capacete','helm','glove','luva'))})
