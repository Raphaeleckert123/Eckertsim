"""olho.py malha.npz(V mm,F) cams.npz fotos... : rende cinza da camera de cada foto e poe do lado e por cima"""
import sys,numpy as np,bpy,os
from mathutils import Matrix
from scipy.spatial.transform import Rotation as Rt
from PIL import Image
def malha(V,F,cl=None,cores=None,ang=.6):
    me=bpy.data.meshes.new('m');me.vertices.add(len(V));me.vertices.foreach_set('co',(V/1000).ravel().astype('f4'));me.loops.add(F.size);me.loops.foreach_set('vertex_index',F.ravel().astype('i4'));me.polygons.add(len(F));me.polygons.foreach_set('loop_start',np.arange(0,F.size,3,dtype='i4'))
    for i,c in enumerate(cores or [(.30,.31,.33)]):
        m=bpy.data.materials.new(str(i));m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=.3;b.inputs['Coat Weight'].default_value=.6;me.materials.append(m)
    if cl is not None:me.polygons.foreach_set('material_index',cl.astype('i4'))
    me.update();me.shade_smooth();me.set_sharp_from_angle(angle=ang);o=bpy.data.objects.new('m',me);bpy.context.scene.collection.objects.link(o);return o
def cena():
    bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;nt=w.node_tree;bg=nt.nodes['Background'];t=nt.nodes.new('ShaderNodeTexCoord');se=nt.nodes.new('ShaderNodeSeparateXYZ');cr=nt.nodes.new('ShaderNodeValToRGB');nt.links.new(t.outputs['Generated'],se.inputs[0]);nt.links.new(se.outputs[2],cr.inputs[0]);nt.links.new(cr.outputs[0],bg.inputs[0]);e=cr.color_ramp;e.elements[0].color=(.12,.13,.12,1);e.elements[1].position=.55;e.elements[1].color=(.35,.5,.8,1);q=e.elements.new(.06);q.color=(.9,.93,1,1)
    L=bpy.data.lights.new('s','SUN');L.energy=2.5;L.angle=.05;lo=bpy.data.objects.new('s',L);lo.rotation_euler=(.75,.25,2.4);s.collection.objects.link(lo)
    s.render.engine='CYCLES';s.cycles.samples=10;s.cycles.max_bounces=3;s.cycles.use_denoising=False;return s
def camera(s,c,W,H,centro):
    R=Rt.from_rotvec(c[:3]).as_matrix();e=-R.T@(c[3:6]*[1,1,10]);cam=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',cam);s.collection.objects.link(co);s.camera=co;m=Matrix.Identity(4)
    for j,a in enumerate((R[0],-R[1],-R[2])):
        for q in range(3):m[q][j]=a[q]
    for q in range(3):m[q][3]=e[q]
    co.matrix_world=m;cam.sensor_fit='HORIZONTAL';cam.sensor_width=36;cam.lens=c[6]*1000/W*36;cam.shift_x=(W/2-centro[0])/W;cam.shift_y=(centro[1]-H/2)/W;cam.clip_end=500
    s.render.resolution_x=W;s.render.resolution_y=H
if __name__=='__main__':
    g=np.load(sys.argv[1]);C=np.load(sys.argv[2])['C'];s=cena();malha(g['V'],g['F'])
    for i,a in enumerate(sys.argv[3:]):
        f,b=a.split(':');b=[int(x) for x in b.split(',')];im=Image.open(f).convert('RGB');W,H=im.size;pp=np.load(sys.argv[2]);pp=pp['pp'][i] if 'pp' in pp.files else (697,432);camera(s,C[i],W,H,pp);s.render.use_border=True;s.render.use_crop_to_border=False;s.render.border_min_x=b[0]/W;s.render.border_max_x=b[2]/W;s.render.border_min_y=1-b[3]/H;s.render.border_max_y=1-b[1]/H;s.render.film_transparent=True
        s.render.filepath='/tmp/ol.png';bpy.ops.render.render(write_still=True);r=Image.open('/tmp/ol.png').convert('RGBA').crop(b);p=im.crop(b);al=np.asarray(r)[...,3]>128;q=np.asarray(p).copy();e=al^(np.roll(al,1,0)&np.roll(al,-1,0)&np.roll(al,1,1)&np.roll(al,-1,1)&al);bd=al&e;q[bd]=(255,0,255)
        fundo=Image.new('RGBA',r.size,(70,75,80,255));fundo.alpha_composite(r);S=Image.new('RGB',(r.width,r.height*2+4),'white');S.paste(Image.fromarray(q),(0,0));S.paste(fundo.convert('RGB'),(0,r.height+4));S=S.resize((S.width*3//2,S.height*3//2));S.save(f'{sys.argv[1][:-4]}_{i}.jpg',quality=88)
