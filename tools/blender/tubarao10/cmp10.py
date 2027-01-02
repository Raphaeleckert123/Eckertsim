# render do modelo na camera de cada foto, ao lado dela. uso: cmp10.py m.blend fotos(p03,p01..) saida.jpg
import bpy,sys,json,logging; from mathutils import Matrix,Vector; from PIL import Image
logging.disable(50); bpy.ops.wm.open_mainfile(filepath=sys.argv[1]); C=json.load(open('cams.json')); S=bpy.context.scene
BX={'p03':(40,115,850,335),'p01':(50,120,870,430),'p02':(80,300,1000,770),'p05':(40,190,930,570),'p07':(0,150,813,700)}
def cena():
    w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; n=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND'); n.inputs[0].default_value=(.80,.85,.92,1); n.inputs[1].default_value=.45
    for r,e in(((-.75,-.75,0),2.6),((.9,.3,.4),.9)): l=bpy.data.lights.new('s','SUN'); l.energy=e; l.angle=.12; o=bpy.data.objects.new('s',l); o.rotation_euler=r; S.collection.objects.link(o)
    bpy.ops.mesh.primitive_plane_add(size=300); q=bpy.data.materials.new('chao'); q.use_nodes=True; b=q.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(.20,.20,.21,1); b.inputs['Roughness'].default_value=.9; bpy.context.object.data.materials.append(q); bpy.context.object.name='chao'
    S.render.engine='CYCLES'; S.cycles.samples=10; S.cycles.use_denoising=True; S.cycles.max_bounces=4; S.view_settings.view_transform='Standard'; S.render.image_settings.file_format='PNG'
cena(); cd=bpy.data.cameras.new('c'); cam=bpy.data.objects.new('c',cd); S.collection.objects.link(cam); S.camera=cam; cd.sensor_fit='HORIZONTAL'; cd.clip_end=3000
L=[]
if __name__=='__main__':
    for k in sys.argv[2].split(','):
        c=C[k]; w,h=c['wh']; b=BX[k]; M=Matrix(c['M']); dist=M.translation.length; cam.matrix_world=M; cd.clip_start=max(.1,dist*.2); cd.clip_end=dist*6+50; cd.lens=36*c['f']/w; z=1000/(b[2]-b[0]); S.render.resolution_x=w; S.render.resolution_y=h; S.render.resolution_percentage=int(round(100*z)); S.render.use_border=S.render.use_crop_to_border=True; S.render.border_min_x=b[0]/w; S.render.border_max_x=b[2]/w; S.render.border_min_y=1-b[3]/h; S.render.border_max_y=1-b[1]/h
        S.render.filepath=f'/home/user/t10/r_{k}.png'; bpy.ops.render.render(write_still=True); r=Image.open(S.render.filepath).convert('RGB'); H=int((b[3]-b[1])*z); f=Image.open(k+'.png').crop(b).resize((1000,H),3); m=Image.new('RGB',(2000,H)); m.paste(f,(0,0)); m.paste(r.resize((1000,H)),(1000,0)); L.append(m)
    W=Image.new('RGB',(2000,sum(m.size[1] for m in L))); y=0
    for m in L: W.paste(m,(0,y)); y+=m.size[1]
    W.save(sys.argv[3],quality=90)
