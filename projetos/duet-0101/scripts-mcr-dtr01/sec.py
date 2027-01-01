import bpy,sys,numpy as np
bpy.ops.wm.open_mainfile(filepath='/home/claude/w/mcr/p2.blend');m=bpy.data.objects['carro'].data
V=np.empty(len(m.vertices)*3,'f4');m.vertices.foreach_get('co',V);V=V.reshape(-1,3)
for x in (.5,-.3,.0): 
    q=V[(abs(V[:,0]-x)<.03)&(V[:,1]>1.55)&(V[:,2]>.78)]
    print(x,len(q));
    for a in np.arange(1.6,2.02,.04):
        r=q[abs(q[:,1]-a)<.012]
        if len(r): print(round(a,2),r[:,2].min().round(3),r[:,2].max().round(3))
for z in (.9,1.0): q=V[(abs(V[:,2]-z)<.01)&(V[:,1]>1.7)]; print(np.histogram(abs(q[:,0]),np.arange(.80,.92,.01)))
