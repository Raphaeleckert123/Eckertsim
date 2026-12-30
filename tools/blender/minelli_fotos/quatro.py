# render cinza nas quatro cameras das fotos, ao lado e por cima
import os
import sys,bpy,numpy as np;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
glb,out=sys.argv[1:3];cinza='cinza' in sys.argv;from px import *;from mathutils import Matrix,Vector;from PIL import Image
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=glb);sc=bpy.context.scene
W=sc.world or bpy.data.worlds.new('w');sc.world=W;W.use_nodes=True;W.node_tree.nodes['Background'].inputs[0].default_value=(.75,.8,.9,1);W.node_tree.nodes['Background'].inputs[1].default_value=.7
s=bpy.data.lights.new('s','SUN');s.energy=3;s.angle=.1;so=bpy.data.objects.new('s',s);so.rotation_euler=(.6,.5,0);sc.collection.objects.link(so)
if cinza:
    g=bpy.data.materials.new('cinza');g.use_nodes=True;b=g.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(.5,.5,.52,1);b.inputs['Roughness'].default_value=.35
    for m in bpy.data.materials:
        if m.name.split('.')[0]=='livery': m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.42,.44,.47,1)
c=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',c);sc.collection.objects.link(co);sc.camera=co;c.sensor_width=36;c.sensor_fit='HORIZONTAL';c.clip_start=.05
ax=lambda v:Vector((-v[1],v[0],v[2]));r=sc.render;r.engine='CYCLES';sc.cycles.samples=10;sc.cycles.use_denoising=True;sc.cycles.max_bounces=3;r.film_transparent=True
F=os.environ.get('MINELLI_FOTOS','fotos')+'/';J=dict(L=(F+'fotos/azul-1000339512.jpg',(739,415),(130,80,720,320)),Q=(F+'fotos/azul-1000339513.jpg',(554,554),(130,155,500,405)),F=(F+'fotos/azul-1000339514.jpg',(554,554),(77,120,478,434)),V=(F+'foto-traseira-3-4.jpg',(1292,930),(0,30,1292,930)))
import os
quais=[a for a in sys.argv[3:] if a in J] or list(J);A0=1.494
for k in quais:
    f,(w,h),bx=J[k];m=(1.6 if w<800 else 1.)
    if k=='V':
        A=(KK.BASE@KK.rot(R[1:4]) if 0 else (KK.rot(R[1:4]).T@KK.BASE.T)).T;rt,dn,fw=A;up=-dn;p=R[4:7]+[-2.49,0,.2665];fo=R[0]*1000;cx,cy=646,484
    else: q=D[k];rt,up,fw=base(*q[4:7]);p=q[1:4];fo=q[0]*1000;cx,cy=C[k]
    co.matrix_world=Matrix.Translation(ax(p)+Vector((0,A0,0)))@Matrix((ax(rt),ax(up),-ax(fw))).transposed().to_4x4();c.lens=fo*36/w;c.shift_x=(w/2-cx)/w;c.shift_y=(cy-h/2)/w
    r.resolution_x,r.resolution_y=int(w*m),int(h*m);r.filepath='/tmp/q_%s_%d.png'%(k,os.getpid());bpy.ops.render.render(write_still=True)
    a=Image.open(r.filepath).convert('RGBA').resize((w,h),1).crop(bx);b=Image.open(f).convert('RGBA').crop(bx);z=960/(bx[2]-bx[0]);t=(960,int((bx[3]-bx[1])*z));a,b=a.resize(t,1),b.resize(t,1)
    l=Image.new('RGBA',t,(222,224,227,255));l.alpha_composite(a);v=a.copy();v.putalpha(a.getchannel('A').point(lambda x:int(x*.5)));o=b.copy();o.alpha_composite(v);I=Image.new('RGB',(960*(3 if 'tres' in sys.argv else 2),t[1]));I.paste(b.convert('RGB'),(0,0))
    if 'tres' in sys.argv: I.paste(l.convert('RGB'),(960,0));I.paste(o.convert('RGB'),(1920,0))
    else: I.paste(l.convert('RGB'),(0,0));I.paste(o.convert('RGB'),(960,0))
    I.save(out%k)
