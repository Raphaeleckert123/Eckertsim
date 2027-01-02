import bpy,bmesh,logging; logging.disable(50); bpy.ops.wm.open_mainfile(filepath='x10.blend'); dg=bpy.context.evaluated_depsgraph_get(); T={}
for o in bpy.data.objects:
    if o.type!='MESH' or o.hide_render: continue
    me=o.evaluated_get(dg).to_mesh(); T[o.name]=sum(len(p.vertices)-2 for p in me.polygons)
    if o.name=='carroceria': b=bmesh.new(); b.from_mesh(me); print('abertas',sum(e.is_boundary for e in b.edges),'nao manifold',sum(not e.is_manifold for e in b.edges))
print('TRI',sum(T.values()),sorted(T.items(),key=lambda a:-a[1])[:8]); print(sorted({m.name for m in bpy.data.materials}))
