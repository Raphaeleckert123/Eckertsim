# foto.py m.blend cam.npy k foto saida.png ESC WB fr y0 z0 : render do carro montado na camera da foto; grava (foto, render) recortados
import bpy,sys,numpy as np,math
from mathutils import Matrix
from scipy.spatial.transform import Rotation as Rr
f,cam,k,foto,out,esc,wb,fr,y0,z0=sys.argv[1:11];k=int(k);esc,wb,fr,y0,z0=map(float,(esc,wb,fr,y0,z0))
modo=sys.argv[11] if len(sys.argv)>11 else 'cinza'
p=np.load(cam);r=p[2+k*7:9+k*7];bpy.ops.wm.open_mainfile(filepath=f);s=bpy.context.scene
M=Matrix.Translation((0,wb*(1-fr),z0))@Matrix.Rotation(math.pi,4,'Z')@Matrix.Translation((0,-y0,0))
R=Rr.from_rotvec(r[:3]).as_matrix();t=np.array([r[3],r[4],np.exp(r[5])])*esc;g=np.exp(r[6])*1000
W=np.eye(4);W[:3,:3]=np.diag([1,-1,-1])@R;W[:3,3]=np.diag([1,-1,-1])@t
cd=bpy.data.cameras.new('c');c=bpy.data.objects.new('c',cd);s.collection.objects.link(c);s.camera=c;c.matrix_world=M@Matrix(np.linalg.inv(W).tolist());cd.sensor_width=36;cd.lens=36*g/1100;cd.clip_start=.1;cd.clip_end=2000
s.render.resolution_x=1100;s.render.resolution_y=850;s.render.resolution_percentage=150;s.render.engine='CYCLES';s.cycles.samples=24;s.cycles.use_denoising=True;s.view_settings.view_transform='Standard'
w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;n=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND');n.inputs[0].default_value=(.8,.85,.95,1);n.inputs[1].default_value=.4
l=bpy.data.lights.new('s','SUN');l.energy=3;l.angle=.05;lo=bpy.data.objects.new('s',l);lo.rotation_euler=(-.5,-.4,0);s.collection.objects.link(lo)
bpy.ops.mesh.primitive_plane_add(size=200);pl=bpy.context.object;q=bpy.data.materials.new('ch');q.use_nodes=True;b=next(x for x in q.node_tree.nodes if x.type=='BSDF_PRINCIPLED');b.inputs['Base Color'].default_value=(.16,.16,.165,1);b.inputs['Roughness'].default_value=.9;pl.data.materials.append(q)
s.render.filepath=out;bpy.ops.render.render(write_still=True)
