"""igual.py carro.glb 0|1 saida cinza|cor : rende o modelo com a camera resolvida na foto de longe (camfit) e poe do lado"""
import bpy,sys,math,numpy as np
from mathutils import Matrix,Vector
from PIL import Image
glb,i,o,modo=sys.argv[1],int(sys.argv[2]),sys.argv[3],sys.argv[4]
p=np.load('/home/user/w/t_mr18/cams.npy')[3+7*i:10+7*i];foto='/home/user/w/ft/'+['estreia2013.jpg','n4_endurance.jpg'][i];W,H=Image.open(foto).size
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=glb);s=bpy.context.scene;bpy.context.view_layer.update()
w=[ob for ob in bpy.data.objects if ob.name.startswith('wheel_FL')][0];zf=sum((w.matrix_world@Vector(c) for c in w.bound_box),Vector())/8;zr=[ob for ob in bpy.data.objects if ob.name.startswith('wheel_RL')][0];r=sum((zr.matrix_world@Vector(c) for c in zr.bound_box),Vector())/8;print('rodas',zf,r)
from scipy.spatial.transform import Rotation as Rt
R=Rt.from_rotvec(p[:3]).as_matrix();k=.975;sg=1 if zf.y>r.y else -1
# mundo do blender -> carro (f,l,z) na escala da camera
def car(P):return np.array([(P.y-zf.y)*sg*1000/k,-P.x*sg*1000/k,P.z*1000/k+18])
B=np.array([[0,sg,0],[-sg,0,0],[0,0,1.]])*1000/k;b=np.array([-zf.y*sg*1000/k,0,18.])
c0=np.array([-1200,0,450.]);d=1/p[5]   # X=R(P-c0); cam em X=(0,0,-d)
eye=c0+R.T@np.array([0,0,-d]);M=np.linalg.inv(B);eyeb=M@(eye-b);ax=[M@R.T[:,j] for j in range(3)];ax=[a/np.linalg.norm(a) for a in ax]
cam=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',cam);s.collection.objects.link(co);s.camera=co;m=Matrix.Identity(4)
for j,a in enumerate((ax[0],-ax[1],-ax[2])):
    for q in range(3):m[q][j]=a[q]
for q in range(3):m[q][3]=eyeb[q]
co.matrix_world=m;f=p[6]/p[5];cam.sensor_fit='HORIZONTAL';cam.sensor_width=36;cam.lens=f/W*36;cam.shift_x=(W/2-p[3]*1000)/W;cam.shift_y=(p[4]*1000-H/2)/W;cam.clip_end=1000
s.render.resolution_x=W*3//2;s.render.resolution_y=H*3//2
if modo=='cinza':
    for mt in bpy.data.materials:
        n=mt.name.split('.')[0]
        if n in('rubber','rim_prata','rim','glass','friso','disc','lampada','cromo','dark','farol_capa','caliper','metal','lanterna'):continue
        q=mt.node_tree.nodes['Principled BSDF'].inputs;q['Base Color'].default_value=(.30,.31,.33,1);q['Metallic'].default_value=0;q['Roughness'].default_value=.28;q['Coat Weight'].default_value=.6
bpy.ops.mesh.primitive_plane_add(size=60,location=(0,0,0));g=bpy.data.materials.new('chao');g.use_nodes=True;g.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.16,.16,.17,1);g.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.8;bpy.context.object.data.materials.append(g)
wd=bpy.data.worlds.new('w');s.world=wd;wd.use_nodes=True;nt=wd.node_tree;bg=nt.nodes['Background'];t=nt.nodes.new('ShaderNodeTexCoord');se=nt.nodes.new('ShaderNodeSeparateXYZ');cr=nt.nodes.new('ShaderNodeValToRGB');nt.links.new(t.outputs['Generated'],se.inputs[0]);nt.links.new(se.outputs[2],cr.inputs[0]);nt.links.new(cr.outputs[0],bg.inputs[0]);e=cr.color_ramp;e.elements[0].position=.0;e.elements[0].color=(.12,.13,.12,1);e.elements[1].position=.55;e.elements[1].color=(.35,.5,.8,1);q=e.elements.new(.06);q.color=(.9,.93,1,1)
L=bpy.data.lights.new('s','SUN');L.energy=3.2;L.angle=.02;lo=bpy.data.objects.new('s',L);lo.rotation_euler=(.75,.25,2.4);s.collection.objects.link(lo)
s.render.engine='CYCLES';s.cycles.samples=48;s.cycles.use_denoising=False;s.render.filepath='/tmp/ig%d.png'%i;bpy.ops.render.render(write_still=True)
a=Image.open(foto).convert('RGB').resize((W*3//2,H*3//2));r=Image.open('/tmp/ig%d.png'%i).convert('RGB');X=[(90,370,1430,830),(60,240,1440,840)][i];a,r=a.crop(X),r.crop(X);S=Image.new('RGB',(a.width,a.height*2+8),'white');S.paste(a,(0,0));S.paste(r,(0,a.height+8));S.save(o,quality=90)
