"""cinza.py g.npz saida a,e,d[,fx,fl,fz] ... : malha limpa com cor por classe, ortografica, sem montar o carro"""
import sys,math,numpy as np,bpy
from mathutils import Vector
g=np.load(sys.argv[1]);V,F,cl=g['P']/1000,g['F'],np.asarray(g['cl']);cl=np.median(cl[F],axis=1).astype(int) if len(cl)==len(V) else cl.copy()
for k in g.files:
    if k.endswith('_v'):
        q=k[:-2];F=np.r_[F,g[q+'_f']+len(V)];V=np.r_[V,g[k]/1000];cl=np.r_[cl,np.where(g[q+'_m']>0,0,9)]
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene
me=bpy.data.meshes.new('m');me.from_pydata([],[],[]);me=bpy.data.meshes.new('m');me.vertices.add(len(V));me.vertices.foreach_set('co',V.ravel().astype('f4'));me.loops.add(F.size);me.loops.foreach_set('vertex_index',F.ravel().astype('i4'));me.polygons.add(len(F));me.polygons.foreach_set('loop_start',np.arange(0,F.size,3,dtype='i4'))
C=[(.03,.03,.03),(.16,.165,.17),(.1,.5,.7),(.9,.9,.9),(.8,.05,.05),(.9,.8,.2),(.1,.7,.2),(.6,.1,.7),(.9,.4,.1),(.1,.5,.7)]
for i,c in enumerate(C):
    m=bpy.data.materials.new(str(i));m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=.18;b.inputs['Coat Weight'].default_value=1;me.materials.append(m)
f=cl;me.polygons.foreach_set('material_index',f.astype('i4'));me.update();me.shade_smooth();me.set_sharp_from_angle(angle=.6);o=bpy.data.objects.new('m',me);s.collection.objects.link(o)
w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.8,.85,.9,1);L=bpy.data.lights.new('s','SUN');L.energy=2.5;lo=bpy.data.objects.new('s',L);lo.rotation_euler=(.7,.3,.5);s.collection.objects.link(lo)
cam=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',cam);s.collection.objects.link(co);s.camera=co;cam.type='ORTHO'
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=32;s.render.resolution_x=1400;s.render.resolution_y=int(__import__("os").environ.get("RY","600"));s.cycles.max_bounces=3
for i,v in enumerate(sys.argv[3:]):
    q=[float(x) for x in v.split(',')];a,e,d=math.radians(q[0]),math.radians(q[1]),q[2];c=Vector(q[3:6]) if len(q)>3 else Vector((-1.3,0,.5));u=Vector((math.cos(e)*math.cos(a),math.cos(e)*math.sin(a),math.sin(e)));cam.ortho_scale=d;co.location=c+u*8;co.rotation_euler=(-u).to_track_quat('-Z','Y').to_euler();s.render.filepath=f'{sys.argv[2]}{i}.png';bpy.ops.render.render(write_still=True)
