# MCR: tira as bordas rasgadas do preto em volta do cockpit. O preto vira um campo liso que para nas quinas da peca, e a malha e cortada nele. p3 -> p4
import sys;sys.path.insert(0,'/home/claude/s')
from pecas import *; from corta import *
from scipy.sparse import coo_matrix,diags
W='/home/claude/w/mcr/';bpy.ops.wm.open_mainfile(filepath=W+'p3.blend');o=bpy.data.objects['carroceria'];ms=list(o.data.materials);nm=[m.name.split('.')[0] for m in ms];print(nm)
V,F,M=arr(o);esc=[i for i,n in enumerate(nm) if n in('preto','escuro')];PR=nm.index('preto');ES=nm.index('escuro');BR=nm.index('branco')
c=V[F].mean(1);x,y,z=c.T;ax=abs(x)
def reg(V):
    X,Y,Z=V[:,0],abs(V[:,1]*0)+V[:,1],V[:,2];A=abs(X)
    return ((Y>-1.02)&(Y<.60)&(Z>.30)&(A<.66))|((A>.40)&(A<.985)&(Y>-1.62)&(Y<-.60)&(Z>.33)&~((A>.63)&(A<.90)&(Y>-1.44)&(Y<-1.13)))
r=reg(c);b=np.isin(M,esc).astype(float)
# malha mais fina onde o corte passa
N=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);A=np.linalg.norm(N,axis=1)/2;N/=np.maximum(A*2,1e-12)[:,None]
E=np.sort(np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]),1);fi=np.tile(np.arange(len(F)),3);k=np.lexsort((E[:,1],E[:,0]));E=E[k];fi=fi[k];s=(E[1:]==E[:-1]).all(1);a,d=fi[:-1][s],fi[1:][s];L=np.linalg.norm(V[E[:-1][s][:,0]]-V[E[:-1][s][:,1]],axis=1);co=np.clip((N[a]*N[d]).sum(1),-1,1);ang=np.degrees(np.arccos(co));dc=np.linalg.norm(c[a]-c[d],axis=1)+1e-4
COC=[(-.06,-.97),(.44,-.97),(.52,-.3),(.49,.10),(-.02,.10),(-.09,-.3)]
di=np.array([.19,-.30,.95])-c;di/=np.linalg.norm(di,axis=1)[:,None];sg=1 if N[(z>.5)&(ax<.4)&(y>.5)&(y<.9),2].mean()>0 else -1;Nh=N*sg;tc=np.array([.19,-.30]);hz=tc-c[:,:2];hz/=np.linalg.norm(hz,axis=1)[:,None]+1e-9
b[(dist(COC,c[:,:2])>0)&(z<.72)&((Nh[:,:2]*hz).sum(1)>.35)]=1.;b[(abs(x-.19)<.035)&(y>-1.0)&(y<-.70)&(z>.60)&(Nh[:,2]<.75)]=1.
w=L/dc*np.exp(-(ang/22)**2)+1e-5
n=len(F);S=coo_matrix((np.r_[w,w],(np.r_[a,d],np.r_[d,a])),shape=(n,n)).tocsr();dt=.00010;G=diags(1/np.maximum(A,1e-9))
g=np.asarray(S.sum(1)).ravel();f=b.copy()
# difusao implicita: (A + dt L) f = A b
from scipy.sparse.linalg import cg
Q=diags(A)+dt*(diags(g)-S);f,inf=cg(Q,A*b,x0=b,rtol=1e-6,maxiter=800,M=diags(1/Q.diagonal()));print('cg',inf)
# por vertice
num=np.zeros(len(V));den=np.zeros(len(V))
for i in range(3): np.add.at(num,F[:,i],f*A);np.add.at(den,F[:,i],A)
fv=num/np.maximum(den,1e-12);b0=np.zeros(len(V))
val=np.where(reg(V),fv-.5,-1.)
# fora da regiao nada muda: corta so os triangulos de dentro; na divisa os valores ja concordam com a pintura
dentro_=r;Fi,Mi=F[dentro_],M[dentro_]
I=np.arange(len(Fi));V2,F2=V,Fi;
val2=fv-.5;n0=len(V)
# rotulo de origem acompanha o corte pelo centro mais perto
from scipy.spatial import cKDTree
V2,F2,vv=corta(V,Fi,val2);c2=V2[F2].mean(1);t=cKDTree(c[dentro_]);_,near=t.query(c2);m2=Mi[near]
preto=vv[F2].mean(1)>0
nb=~np.isin(Mi,esc);_,q=cKDTree(c[dentro_][nb]).query(c2);claro=Mi[nb][q]
_,q=cKDTree(c[dentro_][~nb]).query(c2);escu=Mi[~nb][q]
m3=np.where(preto,np.where(np.isin(m2,esc),m2,escu),np.where(np.isin(m2,esc),claro,m2))
X,Y,Z=c2.T
m3[(Z>.79)&(Y>-.96)&(Y<.24)]=PR
# corte da divisa: triangulos de fora que dividem aresta cortada
V3,F3,v3=corta(V,F[~dentro_],val2) if 0 else (V,F[~dentro_],None)
Fa=np.concatenate([F3,F2]);Ma=np.r_[M[~dentro_],m3]
print('mudou',(m3!=m2).sum(),len(m3))
me=bpy.data.meshes.new('carroceria');me.from_pydata(V2.tolist(),[],Fa.tolist());[me.materials.append(m) for m in ms];me.polygons.foreach_set('material_index',Ma.astype('i4'));me.update()
bb=bmesh.new();bb.from_mesh(me);bmesh.ops.remove_doubles(bb,verts=bb.verts,dist=3e-5);bmesh.ops.dissolve_degenerate(bb,edges=bb.edges,dist=1e-5);bb.to_mesh(me);bb.free();o.data=me;me.shade_smooth();me.set_sharp_from_angle(angle=math.radians(38));print(len(me.polygons))
bpy.ops.wm.save_as_mainfile(filepath=W+'p4.blend')
