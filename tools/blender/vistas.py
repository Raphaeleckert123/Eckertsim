# cinza em vistas livres: vistas.py modelo.glb saida
import bpy,sys; from mathutils import Vector
glb,out=sys.argv[1:3]; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=glb); sc=bpy.context.scene
W=bpy.data.worlds.new('w'); sc.world=W; W.use_nodes=True; W.node_tree.nodes['Background'].inputs[0].default_value=(.75,.8,.9,1); W.node_tree.nodes['Background'].inputs[1].default_value=.7
s=bpy.data.lights.new('s','SUN'); s.energy=3; s.angle=.1; so=bpy.data.objects.new('s',s); so.rotation_euler=(.6,.5,0); sc.collection.objects.link(so)
for m in bpy.data.materials:
    if m.name.split('.')[0] in('livery','preto_b') and m.use_nodes: m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.42,.44,.47,1)
b=[o.matrix_world@Vector(c) for o in bpy.data.objects if o.type=='MESH' for c in o.bound_box]; lo=Vector([min(v[k] for v in b) for k in range(3)]); hi=Vector([max(v[k] for v in b) for k in range(3)]); print('CAIXA',lo,hi)
c=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',c); sc.collection.objects.link(co); sc.camera=co; r=sc.render; r.engine='CYCLES'; sc.cycles.samples=12; sc.cycles.use_denoising=True; r.resolution_x,r.resolution_y=800,450; r.film_transparent=False
m=(lo+hi)/2; tras=lo.y; t=Vector((0,tras+.25,.6))
for n,p,a,f in(('lado',(9,m.y,.9),m,80),('tq',(2.4,tras-3.2,1.5),(0,tras+1.1,.45),50),('asa',(2.6,tras+.3,.75),t,62),('frente34',(2.8,hi.y+3.2,1.7),(0,hi.y-1.6,.4),50)):
    co.location=p; co.rotation_euler=(Vector(a)-Vector(p)).to_track_quat('-Z','Y').to_euler(); c.lens=f; r.filepath=out%n; bpy.ops.render.render(write_still=True)
