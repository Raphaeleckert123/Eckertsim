# render do blend na camera resolvida, lado a lado com a foto. sobre.py blend cam.npy k foto saida [objeto escala ja aplicada]
import bpy,sys,numpy as np
from mathutils import Matrix
from scipy.spatial.transform import Rotation as Rr
f,cam,k,foto,out=sys.argv[1:6];k=int(k);ap=len(sys.argv)>6   # ap: modelo ja em metros com esc
p=np.load(cam);sy,sz=p[:2];r=p[2+k*7:9+k*7]
if ap: esc=float(sys.argv[6])
bpy.ops.wm.open_mainfile(filepath=f);s=bpy.context.scene
R=Rr.from_rotvec(r[:3]).as_matrix();t=np.array([r[3],r[4],np.exp(r[5])]);g=np.exp(r[6])*1000
if ap: t=t*esc
else:
    for o in bpy.data.objects: o.scale=(1,sy,sz)
W2C=np.eye(4);W2C[:3,:3]=np.diag([1,-1,-1])@R;W2C[:3,3]=np.diag([1,-1,-1])@t
cd=bpy.data.cameras.new('c');c=bpy.data.objects.new('c',cd);s.collection.objects.link(c);s.camera=c;c.matrix_world=Matrix(np.linalg.inv(W2C).tolist());cd.sensor_width=36;cd.lens=36*g/1100;cd.clip_start=.01;cd.clip_end=500
s.render.resolution_x=1100;s.render.resolution_y=850;s.render.engine='CYCLES';s.cycles.samples=12;s.cycles.use_denoising=True;s.view_settings.view_transform='Standard'
m=bpy.data.materials.new('g');m.use_nodes=True;b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED');b.inputs['Base Color'].default_value=(.4,.4,.41,1);b.inputs['Roughness'].default_value=.4;s.view_layers[0].material_override=m
w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;n=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND');n.inputs[0].default_value=(.8,.85,.95,1);n.inputs[1].default_value=.8
l=bpy.data.lights.new('s','SUN');l.energy=2.5;l.angle=.1;lo=bpy.data.objects.new('s',l);lo.rotation_euler=(.6,.3,.5);s.collection.objects.link(lo)
s.render.film_transparent=True;s.render.filepath='/tmp/sb.png';bpy.ops.render.render(write_still=True)
from PIL import Image
a=Image.open('/tmp/sb.png').convert('RGBA');F=Image.open(foto).convert('RGBA');m2=a.split()[3].point(lambda v:int(v*.55));mi=F.copy();mi.paste(a,(0,0),m2)
bb=a.getbbox();bb=(max(0,bb[0]-60),max(0,bb[1]-60),min(1100,bb[2]+60),min(850,bb[3]+60));fundo=Image.new('RGBA',a.size,(150,158,170,255));fundo.alpha_composite(a)
ims=[x.crop(bb).convert('RGB') for x in (F,fundo,mi)];w_,h_=ims[0].size;q=2 if w_<560 else 1.5;S=Image.new('RGB',(int(w_*q)*3 if w_<h_ else int(w_*q),int(h_*q) if w_<h_ else int(h_*q)*3))
for i,x in enumerate(ims): S.paste(x.resize((int(w_*q),int(h_*q)),3),((i*int(w_*q),0) if w_<h_ else (0,i*int(h_*q))))
S.save(out,quality=88)
