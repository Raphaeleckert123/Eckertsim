import bpy,sys;from mathutils import Vector,Matrix
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=sys.argv[1]);bpy.context.view_layer.update()
dg=bpy.context.evaluated_depsgraph_get();c=bpy.data.objects['wheel_FL'];a=sum((c.matrix_world@Vector(q) for q in c.bound_box),Vector())/8;b=bpy.data.objects['wheel_RL'];r=sum((b.matrix_world@Vector(q) for q in b.bound_box),Vector())/8;sg=1 if a.y>r.y else -1
for l,z in((.55,.50),(.55,.45),(.50,.55),(.45,.50)):
    o=Vector((-l*sg,a.y+sg*3,z));d=Vector((0,-sg,0));
    for _ in range(3):
        h,p,n,i,ob,_m=bpy.context.scene.ray_cast(dg,o,d)
        if not h:break
        me=ob.data;print('V',[[round(x,3) for x in ((me.vertices[k].co.y-0),me.vertices[k].co.x,me.vertices[k].co.z)] for k in me.polygons[i].vertices] if 'cab' in ob.name else '');print(l,z,ob.name,me.materials[me.polygons[i].material_index].name,'f',round((p.y-a.y)*sg,3));o=p+d*.002
