"""gv.py glb ba.npz esc saida [F:i:foto:x0,y0,x1,y1 | P:az,el,larg,f,l,z] ... : GLB pronto, da camera da foto ou de perto"""
import sys,os,math,bpy,numpy as np;sys.path.insert(0,'/home/user/w');from mathutils import Vector,Matrix;from PIL import Image
glb,ba,E,o=sys.argv[1],sys.argv[2],float(sys.argv[3]),sys.argv[4]
import olho as O
s=O.cena();bpy.ops.import_scene.gltf(filepath=glb);bpy.context.view_layer.update()
def ce(n):w=bpy.data.objects[n];return sum((w.matrix_world@Vector(c) for c in w.bound_box),Vector())/8
a,b=ce('wheel_FL'),ce('wheel_RL');sg=1 if a.y>b.y else -1
# leva o carro para f,l,z em metros na escala das fotos
M=Matrix([[0,sg,0,-a.y*sg],[-sg,0,0,0],[0,0,1,0],[0,0,0,1]]);S=Matrix.Scale(1/E,4)
for ob in bpy.context.scene.objects:
    if ob.parent is None and ob.type in('MESH','EMPTY'):ob.matrix_world=S@M@ob.matrix_world
bpy.context.view_layer.update();print('rodas',ce('wheel_FL'),ce('wheel_RL'))
bpy.ops.mesh.primitive_plane_add(size=80,location=(0,0,-.004));g=bpy.data.materials.new('chao');g.use_nodes=True;q=g.node_tree.nodes['Principled BSDF'].inputs;q['Base Color'].default_value=(.17,.17,.18,1);q['Roughness'].default_value=.8;bpy.context.object.data.materials.append(g)

if os.environ.get('FOSCO'):
    for m_ in bpy.data.materials:
        if m_.use_nodes:
            for n_ in m_.node_tree.nodes:
                if n_.type=='BSDF_PRINCIPLED':n_.inputs['Roughness'].default_value=.9;n_.inputs['Coat Weight'].default_value=0;n_.inputs['Specular IOR Level'].default_value=.1
s.cycles.samples=int(os.environ.get('AM','14'));s.cycles.max_bounces=2;s.cycles.transparent_max_bounces=6;s.cycles.caustics_reflective=s.cycles.caustics_refractive=False;s.cycles.use_adaptive_sampling=True;s.render.use_persistent_data=True;C=np.load(ba);pp=C['pp'] if 'pp' in C.files else None;ims=[]
s.world.node_tree.nodes['Background'].inputs[1].default_value=.9
import time;t0=time.time()
for v in sys.argv[5:]:
    print('T',round(time.time()-t0),flush=True)
    if v[0]=='F':
        _,i,f,bx=v.split(':');i=int(i);bx=[int(x) for x in bx.split(',')];im=Image.open(f).convert('RGB');W,H=im.size;k=float(os.environ.get('K','1.4'));s.render.film_transparent=False;O.camera(s,C['C'][i],W,H,pp[i] if pp is not None else (697,432));s.render.resolution_x=int(W*k);s.render.resolution_y=int(H*k);s.render.use_border=True;s.render.use_crop_to_border=True;s.render.border_min_x=bx[0]/W;s.render.border_max_x=bx[2]/W;s.render.border_min_y=1-bx[3]/H;s.render.border_max_y=1-bx[1]/H;s.render.filepath='/tmp/gv%d.png'%os.getpid();bpy.ops.render.render(write_still=True);r=Image.open('/tmp/gv%d.png'%os.getpid()).convert('RGB');p=im.crop(bx).resize(r.size,3);J=Image.new('RGB',(r.width,r.height*2+6),'white');J.paste(p,(0,0));J.paste(r,(0,r.height+6));ims.append(J)
    else:
        a,e,d,f,l,z=[float(x) for x in v[2:].split(',')];a,e=math.radians(a),math.radians(e);u=Vector((math.cos(e)*math.cos(a),math.cos(e)*math.sin(a),math.sin(e)));cam=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',cam);s.collection.objects.link(co);s.camera=co;cam.lens=85;cam.clip_end=200;co.location=Vector((f,l,z))/1000+u*(d/1000*85/36);co.rotation_euler=(-u).to_track_quat('-Z','Y').to_euler();s.render.use_border=False;s.render.resolution_x=1000;s.render.resolution_y=667;s.render.filepath='/tmp/gv%d.png'%os.getpid();bpy.ops.render.render(write_still=True);ims.append(Image.open('/tmp/gv%d.png'%os.getpid()).convert('RGB'))
for i,m in enumerate(ims):m.save(f'{o}_{i}.jpg',quality=90)
