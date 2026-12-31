import bpy,sys,math
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=sys.argv[1]);s=bpy.context.scene
P=[o.matrix_world@Vector(c) for o in bpy.data.objects if o.type=='MESH' for c in o.bound_box];c=sum(P,Vector())/len(P);c=(Vector([max(p[i] for p in P) for i in range(3)])+Vector([min(p[i] for p in P) for i in range(3)]))/2
w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.8,.85,.9,1);L=bpy.data.lights.new('s','SUN');L.energy=3;lo=bpy.data.objects.new('s',L);lo.rotation_euler=(.7,.3,.5);s.collection.objects.link(lo)
cam=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',cam);s.collection.objects.link(co);s.camera=co;cam.lens=60
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=24;s.cycles.use_denoising=False;s.render.resolution_x=900;s.render.resolution_y=520
import itertools
for i,(a,e,d) in enumerate([(float(x) for x in v.split(',')) for v in sys.argv[3:]]):
    a,e=math.radians(a),math.radians(e);v=Vector((math.cos(e)*math.cos(a),math.cos(e)*math.sin(a),math.sin(e)));co.location=c+v*d;co.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler();s.render.filepath=f'{sys.argv[2]}{i}.png';bpy.ops.render.render(write_still=True)
