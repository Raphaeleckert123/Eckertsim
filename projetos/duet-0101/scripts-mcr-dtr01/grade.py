# grade.py blend saida vista x0 x1 y0 y1 : vista ortografica com grade em metros (eixos da peca)
import bpy,sys,math
from mathutils import Vector
f,out,v,a0,a1,b0,b1=sys.argv[1:8];a0,a1,b0,b1=map(float,(a0,a1,b0,b1))
bpy.ops.wm.open_mainfile(filepath=f);s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=8;s.cycles.use_denoising=True;s.view_settings.view_transform='Standard'
w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;n=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND');n.inputs[0].default_value=(1,1,1,1);n.inputs[1].default_value=1.3
cd=bpy.data.cameras.new('c');c=bpy.data.objects.new('c',cd);s.collection.objects.link(c);s.camera=c;cd.type='ORTHO';W=1500;H=int(W*(b1-b0)/(a1-a0));s.render.resolution_x=W;s.render.resolution_y=H;cd.ortho_scale=max(a1-a0,b1-b0);ca,cb=(a0+a1)/2,(b0+b1)/2
if v=='c': c.location=(cb,ca,6);c.rotation_euler=(0,0,math.pi/2)   # horizontal y, vertical x (x+ embaixo)
if v=='e': c.location=(6,ca,cb);c.rotation_euler=(math.pi/2,0,math.pi/2)
if v=='f': c.location=(ca,-6,cb);c.rotation_euler=(math.pi/2,0,0)
if v=='t': c.location=(-ca,6,cb);c.rotation_euler=(math.pi/2,0,math.pi)
s.render.filepath='/tmp/gr.png';bpy.ops.render.render(write_still=True)
from PIL import Image,ImageDraw
im=Image.open('/tmp/gr.png').convert('RGB');d=ImageDraw.Draw(im);p=.1;k=W/(a1-a0)
i=math.ceil(a0/p)
while i*p<=a1:
    X=(i*p-a0)*k;d.line([X,0,X,H],fill=(255,150,0) if i%5==0 else (120,160,120),width=1);i%5==0 and d.text((X+2,2),'%.1f'%(i*p),fill=(255,0,255));i+=1
i=math.ceil(b0/p)
while i*p<=b1:
    Y=(i*p-b0)*k if v=='c' else H-(i*p-b0)*k;d.line([0,Y,W,Y],fill=(255,150,0) if i%5==0 else (120,160,120),width=1);d.text((2,Y+1),'%.1f'%(i*p),fill=(255,0,255));i+=1
im.save(out,quality=85)
