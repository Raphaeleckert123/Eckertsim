"""perto.py malha.npz saida az,el,larg,f,l,z ... : closes ortograficos (mm; az 0 = de frente, + = esquerda)"""
import sys,numpy as np,bpy,math;sys.path.insert(0,'/home/user/w');from olho import *;from mathutils import Vector
g=np.load(sys.argv[1]);s=cena();cl=g['cl'] if 'cl' in g.files else None
PAL=[(.02,.02,.022),(.33,.34,.36),(.05,.10,.14),(.5,.03,.03),(.8,.8,.8),(.10,.16,.2),(.03,.03,.035),(.6,.25,.05)]
malha(g['V'],g['F'],cl,PAL if cl is not None else None);cam=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',cam);s.collection.objects.link(co);s.camera=co;cam.type='ORTHO';cam.clip_end=100
s.render.resolution_x=1000;s.render.resolution_y=750;ims=[]
for i,v in enumerate(sys.argv[3:]):
    a,e,d,f,l,z=[float(x) for x in v.split(',')];a,e=math.radians(a),math.radians(e);u=Vector((math.cos(e)*math.cos(a),math.cos(e)*math.sin(a),math.sin(e)));cam.ortho_scale=d/1000;co.location=Vector((f,l,z))/1000+u*8;co.rotation_euler=(-u).to_track_quat('-Z','Y').to_euler();s.render.filepath=f'/tmp/pt{i}.png';bpy.ops.render.render(write_still=True);ims.append(Image.open(s.render.filepath).convert('RGB'))
import os
if os.environ.get('GR'):
    from PIL import ImageDraw
    for i,m in enumerate(ims):
        q=[float(x) for x in sys.argv[3+i].split(',')];a,e=math.radians(q[0]),math.radians(q[1]);r=np.array([-math.sin(a),math.cos(a),0]);u=np.array([-math.sin(e)*math.cos(a),-math.sin(e)*math.sin(a),math.cos(e)]);c=np.array(q[3:6]);cx,cy=c@r,c@u;k=1000/q[2];D=ImageDraw.Draw(m)
        for w in range(-60,60):
            X=(w*100-cx)*k+500;Y=375-(w*100-cy)*k
            if 0<X<1000:D.line([(X,0),(X,750)],fill=(200,60,60));D.text((X+2,1),str(w*100),fill='yellow')
            if 0<Y<750:D.line([(0,Y),(1000,Y)],fill=(200,60,60));D.text((1,Y+1),str(w*100),fill='yellow')
n=len(ims);S=Image.new('RGB',(2000,750*((n+1)//2)))
for i,m in enumerate(ims):S.paste(m,(i%2*1000,i//2*750))
S.save(sys.argv[2],quality=88)
