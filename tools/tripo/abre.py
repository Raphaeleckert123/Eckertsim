import bpy,numpy as np
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=__import__('sys').argv[1]+'/d.glb'); o=[o for o in bpy.data.objects if o.type=='MESH'][0]; o.data.transform(o.matrix_world)
me=o.data; V=np.empty(len(me.vertices)*3,'f4'); me.vertices.foreach_get('co',V); V=V.reshape(-1,3); F=np.empty(len(me.loops),'i4'); me.loops.foreach_get('vertex_index',F); F=F.reshape(-1,3)
K=np.unique(np.round(V*1e5).astype(int),axis=0,return_inverse=True); W=K[1].ravel(); G=W[F]; n=W.max()+1
_,c=connected_components(coo_matrix((np.ones(len(G)*2),(np.r_[G[:,0],G[:,1]],np.r_[G[:,1],G[:,2]])),(n,n)),False); b=np.bincount(c[G[:,0]]); P=np.zeros((n,3)); P[W]=V
print(len(b),'ilhas')
for i in np.argsort(-b)[:45]: q=P[c==i]; print(i,b[i],np.round(q.min(0),3),np.round(q.max(0),3))
np.savez(__import__('sys').argv[1]+'/m.npz',V=V,F=F,W=W,c=c)
