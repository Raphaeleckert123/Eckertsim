# MCR, passo 1 no Blender: escala, tira o espelho que nao existe, alisa so o que e liso
import bpy,bmesh,numpy as np,sys,time
from mathutils import Matrix,Vector
from scipy.sparse import coo_matrix,diags
t0=time.time();W='/home/claude/w/mcr/'
ESC=4.1;SZ=1.09
bpy.ops.wm.open_mainfile(filepath=W+'bruto.blend');o=bpy.data.objects['bruto'];bpy.context.view_layer.objects.active=o
o.data.transform(Matrix.Diagonal((ESC,ESC,ESC*SZ,1)));o.name='carro';me=o.data
for a in list(me.materials): pass
def co(m): v=np.empty(len(m.vertices)*3,'f4');m.vertices.foreach_get('co',v);return v.reshape(-1,3).astype(float)
def ed(m): e=np.empty(len(m.edges)*2,'i4');m.edges.foreach_get('vertices',e);return e.reshape(-1,2)
# reduz (quadricas) para 1,2 mi
d=o.modifiers.new('d','DECIMATE');d.ratio=1200000/len(me.polygons);bpy.ops.object.modifier_apply(modifier='d');me=o.data;print('reduzido',len(me.polygons),time.time()-t0)
# espelho inventado do para-lama direito: regiao = haste + casco acima da lataria
V=co(me);L=.9808*1.05/800*ESC
print('caixa',V.min(0).round(3),V.max(0).round(3))
def grupo(V,E,anda=4,lim=.9965):
    n=len(V);N=np.empty(n*3,'f4');me.vertices.foreach_get('normal',N);N=N.reshape(-1,3).astype(float)
    A=coo_matrix((np.ones(2*len(E)),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),shape=(n,n)).tocsr();D=diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1));A=D@A
    M=N.copy()
    for _ in range(14): M=A@M
    k=np.linalg.norm(M,axis=1);w=np.clip((k-.982)/.012,0,1)      # 1: liso, 0: quina
    for _ in range(6): w=np.minimum(w,A@w)
    return A,w
E=ed(me);A,w=grupo(V,E);print('liso',(w>.5).mean(),time.time()-t0)
# alisa pelo modificador do Blender, pesado pelo grupo
g=o.vertex_groups.new(name='liso')
for k in range(1,11):
    i=np.where((w*10).round()==k)[0]
    if len(i): g.add(i.tolist(),k/10,'REPLACE')
m=o.modifiers.new('s','LAPLACIANSMOOTH');m.iterations=3;m.lambda_factor=float(sys.argv[1]) if len(sys.argv)>1 else 2.;m.lambda_border=0;m.use_volume_preserve=False;m.vertex_group='liso'
bpy.ops.object.modifier_apply(modifier='s');V2=co(o.data);dd=np.linalg.norm(V2-V,axis=1)*1000;print('andou mm media/99/max',dd.mean().round(3),np.percentile(dd,99).round(2),dd.max().round(2),time.time()-t0)
bpy.ops.wm.save_as_mainfile(filepath=W+'p1.blend')
