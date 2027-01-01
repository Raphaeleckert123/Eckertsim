# ve.py arquivo.blend saida.png [cor|cinza] vistas... : folha de vistas no Cycles
import bpy,sys,math,os
from mathutils import Vector
f,out,modo,*vs=sys.argv[1:]
bpy.ops.wm.open_mainfile(filepath=f);s=bpy.context.scene
obs=[o for o in bpy.data.objects if o.type=='MESH' and not o.hide_render]
P=[o.matrix_world@Vector(c) for o in obs for c in o.bound_box]
lo=Vector(min(p[i] for p in P) for i in range(3));hi=Vector(max(p[i] for p in P) for i in range(3));c=(lo+hi)/2;L=max(hi-lo)
s.render.engine='CYCLES';s.cycles.samples=12;s.cycles.use_denoising=True;s.cycles.max_bounces=3
if modo=='mat': pass
if modo=='cinza':
    g=bpy.data.materials.new('g');g.use_nodes=True;b=next(n for n in g.node_tree.nodes if n.type=='BSDF_PRINCIPLED');b.inputs['Base Color'].default_value=(.35,.35,.36,1);b.inputs['Roughness'].default_value=.38
    s.view_layers[0].material_override=g
w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;n=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND');n.inputs[0].default_value=(.75,.8,.9,1);n.inputs[1].default_value=.7
l=bpy.data.lights.new('s','SUN');l.energy=3;l.angle=.15;lo_=bpy.data.objects.new('s',l);lo_.rotation_euler=(.6,.3,.5);s.collection.objects.link(lo_)
cd=bpy.data.cameras.new('c');cam=bpy.data.objects.new('c',cd);s.collection.objects.link(cam);s.camera=cam;cd.clip_start=L*.001;cd.clip_end=L*50
W,H=800,500;s.render.resolution_x=W;s.render.resolution_y=H;s.view_settings.view_transform='Standard'
D={'e':(1,0,0),'d':(-1,0,0),'f':(0,-1,0),'t':(0,1,0),'c':(0,0,1),'b':(0,0,-1),'34f':(.75,-1,.45),'34t':(.75,1,.5),'34l':(.42,1,.2),'34p':(.9,.55,.75),'34g':(-.75,-1,.45)}
fs=[]
for v in vs:
    k,*z=v.split(':');d=Vector(D[k]).normalized();alvo=c.copy();zoom=1
    if z: a=[float(x) for x in z[0].split(',')];alvo=lo+Vector((a[0]*(hi-lo)[0],a[1]*(hi-lo)[1],a[2]*(hi-lo)[2]));zoom=a[3]
    if '3' in k: cd.type='PERSP';cd.lens=85;cam.location=alvo+d*L*2.7/zoom
    else: cd.type='ORTHO';cd.ortho_scale=L*1.05/zoom*(.62 if k in 'ft' else 1);cam.location=alvo+d*L*2
    cam.rotation_euler=d.to_track_quat('Z','Y').to_euler()
    if k in 'cb': cam.rotation_euler=(0 if k=='c' else math.pi,0,math.pi/2)
    s.render.filepath=f'/tmp/v{os.getpid()}_{len(fs)}.png';bpy.ops.render.render(write_still=True);fs.append(s.render.filepath)
from PIL import Image
n=len(fs);C=2 if n>1 else 1;S=Image.new('RGB',(W*C,H*((n+C-1)//C)))
for i,p in enumerate(fs): S.paste(Image.open(p).convert('RGB'),(i%C*W,i//C*H))
S.save(out,quality=88)
