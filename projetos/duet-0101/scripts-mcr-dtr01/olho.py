# sonda: raios na malha p0/p1 do carro em metros. uso: olho.py blend  "eixo x y z" ...
import bpy,sys
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
bpy.ops.wm.open_mainfile(filepath=sys.argv[1]);b=BVHTree.FromObject(bpy.data.objects['carro'],bpy.context.evaluated_depsgraph_get())
D={'c':(0,0,-1),'f':(0,1,0),'t':(0,-1,0),'e':(-1,0,0),'d':(1,0,0)}
for q in sys.argv[2:]:
    k,x,y,z=q.split(',');d=V(D[k]);p=V((float(x),float(y),float(z)));r=[]
    for _ in range(6):
        h=b.ray_cast(p,d)
        if h[0] is None: break
        r.append(tuple(round(c,3) for c in h[0]));p=h[0]+d*.001
    print(q,r)
