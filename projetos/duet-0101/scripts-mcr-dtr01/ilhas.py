import bpy,sys,numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components as cc
bpy.ops.wm.open_mainfile(filepath=sys.argv[1]);o=bpy.data.objects['bruto'];m=o.data
V=np.empty(len(m.vertices)*3,'f4');m.vertices.foreach_get('co',V);V=V.reshape(-1,3)
E=np.empty(len(m.edges)*2,'i4');m.edges.foreach_get('vertices',E);E=E.reshape(-1,2)
n,l=cc(coo_matrix((np.ones(len(E),'i1'),(E[:,0],E[:,1])),shape=(len(V),)*2),directed=False)
c=np.bincount(l);print('ilhas',n)
for i in np.argsort(-c)[:70]: p=V[l==i];print(i,c[i],p.min(0).round(3),p.max(0).round(3))
f=np.array([0]);import bmesh
b=bmesh.new();b.from_mesh(m);print('bordas',sum(e.is_boundary for e in b.edges),'nao-variedade',sum(not e.is_manifold for e in b.edges))
