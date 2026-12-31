"""fnp.py malha.npz(V,F mm) ba.npz saida i:foto:x0,y0,x1,y1:k ... : malha crua da camera da foto, ao lado da foto"""
import sys,os,numpy as np,bpy;sys.path.insert(0,'/home/user/w');import olho as O;from PIL import Image
g=np.load(sys.argv[1]);C=np.load(sys.argv[2]);s=O.cena();O.malha(g['V'],g['F'],None,None);s.cycles.samples=8;L=[]
for v in sys.argv[4:]:
    i,f,bx,k=v.split(':');i=int(i);k=float(k);bx=[int(x) for x in bx.split(',')];im=Image.open(f).convert('RGB');W,H=im.size
    O.camera(s,C['C'][i],W,H,C['pp'][i]);r=s.render;r.resolution_x=int(W*k);r.resolution_y=int(H*k);r.use_border=r.use_crop_to_border=True;r.border_min_x=bx[0]/W;r.border_max_x=bx[2]/W;r.border_min_y=1-bx[3]/H;r.border_max_y=1-bx[1]/H;r.filepath='/tmp/fnp%d.png'%os.getpid();bpy.ops.render.render(write_still=True);a=Image.open(r.filepath).convert('RGB');p=im.crop(bx).resize(a.size,3);L.append((a,p,Image.blend(a,p,.5)))
S=Image.new('RGB',(max(3*a[0].width for a in L),sum(a[0].height for a in L)));y=0
for t in L:
    for j,m in enumerate(t):S.paste(m,(j*m.width,y))
    y+=t[0].height
S.save(sys.argv[3],quality=88)
