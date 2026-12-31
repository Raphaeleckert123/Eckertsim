"""foto.py carro.blend saida.png vista[,vista] : Cycles, cambagem de -3/-2,5 graus so na foto (o jogo aplica a dele)"""
import os,bpy,sys,math,numpy as np; from mathutils import Vector
b,out,vs=sys.argv[1:4]; W,H=(int(x) for x in (sys.argv[4] if len(sys.argv)>4 else '1000x600').split('x')); bpy.ops.wm.open_mainfile(filepath=b); s=bpy.context.scene
for t,g in (('FL',3),('FR',-3),('RL',2.5),('RR',-2.5)):
    o=bpy.data.objects['wheel_'+t]; o.rotation_mode='XYZ'; o.rotation_euler=(0,math.radians(g),0)
me=bpy.data.meshes.new('chao'); me.from_pydata([(-30,-30,0),(30,-30,0),(30,30,0),(-30,30,0)],[],[(0,1,2,3)]); g=bpy.data.objects.new('chao',me); s.collection.objects.link(g); m=bpy.data.materials.new('c'); m.use_nodes=True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.13,.13,.135,1); m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.8; me.materials.append(m)
w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; n=w.node_tree; bg=n.nodes['Background']; tc=n.nodes.new('ShaderNodeTexCoord'); sp=n.nodes.new('ShaderNodeSeparateXYZ'); r=n.nodes.new('ShaderNodeValToRGB'); n.links.new(tc.outputs['Generated'],sp.inputs[0]); n.links.new(sp.outputs['Z'],r.inputs[0]); n.links.new(r.outputs[0],bg.inputs[0]); r.color_ramp.elements[0].position=.0; r.color_ramp.elements[0].color=(.25,.26,.28,1); r.color_ramp.elements[1].position=.6; r.color_ramp.elements[1].color=(.95,.97,1,1); bg.inputs[1].default_value=.75
l=bpy.data.lights.new('sol','SUN'); l.energy=2.2; l.angle=.15; lo=bpy.data.objects.new('sol',l); lo.rotation_euler=(math.radians(38),math.radians(22),0); s.collection.objects.link(lo)
s.render.engine='CYCLES'; s.cycles.samples=20; s.cycles.use_denoising=True; s.cycles.max_bounces=5; s.cycles.transparent_max_bounces=12; s.render.resolution_x=W; s.render.resolution_y=H; s.view_settings.view_transform='AgX'; s.render.threads_mode='AUTO'
c=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',c); s.collection.objects.link(co); s.camera=co; car=bpy.data.objects['carroceria']; P=np.array([v.co for v in car.data.vertices]); mid=(P.max(0)+P.min(0))/2
V={'34':(38,12,14,36),'tras':(217,13,14,36),'lado':(90,3,20,36*1.38),'frente':(0,4,20,36*2.9),'baixo':(52,5,12,32),'dentro':(60,48,9,44)}
fs=[]
for i,v in enumerate(vs.split(',')):
    az,el,d,f=V[v] if v in V else (0,0,0,0)
    if v=='cabine':        # olho atras do piloto
        co.location=(.30,mid[1]-.80,1.08); alvo=Vector((-.22,mid[1]+.75,.60)); c.lens=17
    elif v=='piloto':
        h=bpy.data.objects['helmet']; co.location=(h.location.x,h.location.y+.02,h.location.z+.03); alvo=co.location+Vector((0,1,-.10)); c.lens=20
    elif v in('pf','pt'):
        q=1 if v=='pf' else -1; y=P[:,1].max() if q>0 else P[:,1].min(); alvo=Vector((-.25,y-q*.45,.33)); co.location=alvo+Vector((-1.9,q*4.6,.12)); c.lens=92
    else:
        a,e=math.radians(az),math.radians(el); alvo=Vector((0,mid[1],.62)); co.location=alvo+Vector((-math.sin(a)*math.cos(e),math.cos(a)*math.cos(e),math.sin(e)))*d; c.lens=f*d/4.7*.9
    esc=[x for x in bpy.data.objects if x.name in ('helmet','headpad')] if v=='piloto' else []; [setattr(x,'hide_render',True) for x in esc]
    if v=='dentro':
        md=car.modifiers.new('x','NODES') if 0 else None; 
    co.rotation_euler=(alvo-co.location).to_track_quat('-Z','Y').to_euler(); s.render.filepath=f'/tmp/f{os.getpid()}-{i}.png'; bpy.ops.render.render(write_still=True); fs.append(s.render.filepath); [setattr(x,'hide_render',False) for x in esc]
from PIL import Image
col=2 if len(fs)>1 else 1; S=Image.new('RGB',(W*col,H*math.ceil(len(fs)/col))); [S.paste(Image.open(f).convert('RGB'),((i%col)*W,(i//col)*H)) for i,f in enumerate(fs)]; S.save(out)
