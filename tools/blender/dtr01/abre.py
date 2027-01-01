import bpy,sys,time
import bmesh
d=sys.argv[1];t=time.time()
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=d+'/orig.glb')
o=[x for x in bpy.data.objects if x.type=='MESH'][0]
bpy.context.view_layer.objects.active=o;o.select_set(True)
bpy.ops.object.parent_clear(type='CLEAR_KEEP_TRANSFORM');bpy.ops.object.transform_apply()
o.name='bruto'
m=o.data
if m.has_custom_normals: bpy.ops.mesh.customdata_custom_splitnormals_clear()
bm=bmesh.new();bm.from_mesh(m);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=2e-6);bm.to_mesh(m);bm.free()
print('soldado',len(m.vertices),len(m.polygons),[tuple(round(v,3) for v in c) for c in (o.bound_box[0],o.bound_box[6])],time.time()-t)
bpy.ops.wm.save_as_mainfile(filepath=d+'/bruto.blend');print(time.time()-t)
