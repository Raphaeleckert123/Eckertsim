import bpy,sys,json,numpy as np; from mathutils import Matrix; from PIL import Image
bpy.ops.wm.open_mainfile(filepath=sys.argv[1]); C=json.load(open('cams.json')); s=bpy.context.scene; s.cycles.samples=8; K=3
bx={'3662':(440,215,920,390),'0267':(810,260,1125,430),'0256':(115,415,465,580)}; lin=[]
for k,(x0,y0,x1,y1) in bx.items():
    c=bpy.data.cameras.new(k); o=bpy.data.objects.new(k,c); s.collection.objects.link(o); o.matrix_world=Matrix(C[k]['M']); c.sensor_width=36; c.lens=C[k]['f']*36/1342; c.clip_end=500; s.camera=o
    r=s.render; r.resolution_x=1342*K; r.resolution_y=898*K; r.use_border=True; r.use_crop_to_border=True; r.border_min_x=x0/1342; r.border_max_x=x1/1342; r.border_min_y=1-y1/898; r.border_max_y=1-y0/898; r.filepath=f'/home/user/t9/c_{k}.png'; bpy.ops.render.render(write_still=True)
    a=Image.open(f'/home/user/f{k}.png').convert('RGB').crop((x0,y0,x1,y1)); w=800; h=int(w*a.size[1]/a.size[0]); lin.append((a.resize((w,h),3),Image.open(r.filepath).convert('RGB').resize((w,h),3)))
H=sum(a.size[1] for a,_ in lin); W=Image.new('RGB',(1600,H)); y=0
for a,b in lin: W.paste(a,(0,y)); W.paste(b,(800,y)); y+=a.size[1]
W.save('cmp.jpg',quality=88)
