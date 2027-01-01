# render cinza: vista(obj list) ; x esq, y cima, z tras -> Blender (x, z, y) com z tras = +Y
import bpy, math, numpy as np
from mathutils import Vector
def cena(samples=20):
    s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.samples=samples; s.cycles.use_denoising=True; s.render.threads_mode='AUTO'
    s.view_settings.view_transform='AgX'
    w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.75,.8,.9,1); w.node_tree.nodes['Background'].inputs[1].default_value=.55
    for loc,e,sz in (((3,-5,5),420,3),((-5,0,4),260,3),((1,6,4),260,3)):
        l=bpy.data.lights.new('a','AREA'); l.energy=e; l.size=sz; o=bpy.data.objects.new('a',l); o.location=loc; o.rotation_euler=(Vector((0,1.3,.4))-Vector(loc)).to_track_quat('-Z','Y').to_euler(); s.collection.objects.link(o)
    bpy.ops.mesh.primitive_plane_add(size=40); p=bpy.context.object; p.name='chao'; m=bpy.data.materials.new('chao'); m.diffuse_color=(.3,.3,.3,1); m.use_nodes=True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.22,.22,.23,1); p.data.materials.append(m)
V={'cTopo':((.9,.1,3.2),(.35,.55,.4),52),'cLado':((2.9,.55,.75),(.6,1.05,.33),40),'cFrente':((-1.9,-2.6,1.05),(-.45,-.25,.33),60),'cTras':((2.6,4.6,1.15),(.4,2.9,.45),52),'cCab':((-1.7,-.3,1.75),(0,1.4,.6),48),'f34':((-4.2,-5.2,1.7),(0,1.15,.38),62),'f34e':((4.2,-5.2,1.7),(0,1.15,.38),62),'lado':((11,1.35,.9),(0,1.35,.45),85),'t34':((4.4,7.6,2.0),(0,1.5,.4),62),'cima':((.01,1.3,11),(0,1.35,0),85),'frente':((0,-9,1.0),(0,0,.45),110),'tras':((0,12,1.0),(0,3,.45),110)}
def foto(nome,arq,w=900,h=520):
    s=bpy.context.scene; loc,alvo,lente=V[nome] if isinstance(nome,str) else nome
    c=bpy.data.cameras.new('c'); c.lens=lente; o=bpy.data.objects.new('c',c); s.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(alvo)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    s.camera=o; s.render.resolution_x=w; s.render.resolution_y=h; s.render.filepath=arq; bpy.ops.render.render(write_still=True)
