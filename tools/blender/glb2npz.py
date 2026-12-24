import bpy,sys,numpy as np
a=sys.argv[sys.argv.index('--')+1:]; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=a[0]); V,T,C=[],[],[]; o=0
for ob in bpy.context.scene.objects:
    if ob.type!='MESH': continue
    me=ob.data; me.calc_loop_triangles(); n=len(me.vertices); v=np.empty(n*3); me.vertices.foreach_get('co',v); M=np.array(ob.matrix_world); v=v.reshape(-1,3)@M[:3,:3].T+M[:3,3]; t=np.empty(len(me.loop_triangles)*3,'i4'); me.loop_triangles.foreach_get('vertices',t); mi=np.empty(len(me.loop_triangles),'i4'); me.loop_triangles.foreach_get('material_index',mi)
    nm=[m.name.split('.')[0] if m else '' for m in me.materials] or ['']; V.append(v); T.append(t.reshape(-1,3)+o); C+= [nm[i] if i<len(nm) else '' for i in mi]; o+=n
V=np.concatenate(V); np.savez(a[1],V=V,T=np.concatenate(T),C=np.array(C)); print('verts',len(V),'tris',len(C),V.min(0),V.max(0))
