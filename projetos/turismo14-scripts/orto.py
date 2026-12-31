import sys,os,math,bpy,numpy as np
from PIL import Image,ImageDraw
b,out,lim=sys.argv[1:4]; l0,l1,z0,z1=map(float,lim.split(',')); vista=sys.argv[4]; S=int(sys.argv[5]) if len(sys.argv)>5 else 900
bpy.ops.wm.open_mainfile(filepath=b); from mathutils.bvhtree import BVHTree; from mathutils import Vector
dg=bpy.context.evaluated_depsgraph_get(); T=[(BVHTree.FromObject(o,dg),o,o.matrix_world.inverted()) for o in bpy.data.objects if o.name.startswith(('carroceria','saia','labio'))]
COR={'livery':(200,200,205),'escuro':(50,50,60),'friso':(20,20,20),'glass':(120,160,200),'lente':(240,240,160),'lanterna':(220,40,40)}
W=int((l1-l0)*S);H=int((z1-z0)*S); I=np.zeros((H,W,3),'u1')
d,org={'frente':((0,-1,0),lambda x,z:(-x,9,z)),'tras':((0,1,0),lambda x,z:(x,-9,z)),'lado':((1,0,0),lambda x,z:(-9,x,z)),'topo':((0,0,-1),lambda x,z:(-z,x,9))}[vista]; d=Vector(d)
for j in range(H):
    for i in range(W):
        o=Vector(org(l0+(i+.5)/S,z1-(j+.5)/S)); best=99
        for t,ob,m in T:
            q,n,k,e=t.ray_cast(o,d,20)
            if q and e<best: best=e; a=abs(n.dot(d))*.6+.4; c=COR.get(ob.material_slots[ob.data.polygons[k].material_index].name.split('.')[0],(200,80,200)); I[j,i]=[x*a for x in c]
G=Image.fromarray(I); D=ImageDraw.Draw(G)
for k in range(math.ceil(z0*20),int(z1*20)+1): D.line([(0,(z1-k/20)*S),(W,(z1-k/20)*S)],fill=(255,0,0) if k%2==0 else (120,60,60)); D.text((2,(z1-k/20)*S),f'{k/20:.2f}',fill=(255,255,0))
for k in range(math.ceil(l0*10),int(l1*10)+1): D.line([((k/10-l0)*S,0),((k/10-l0)*S,H)],fill=(60,120,60)); D.text(((k/10-l0)*S,2),f'{k/10:.1f}',fill=(0,255,0))
G.save(out)
