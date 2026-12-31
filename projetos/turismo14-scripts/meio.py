"""<c>.npz -> <c>-m.npz: metade esquerda, so o que se ve de fora, sem rodas, sem casca de laranja"""
import sys,time,ctypes,numpy as np; sys.path[:0]=['/home/user/ferr/tools/tripo','.']
import tintas as T, malha as K; from vista import ras
c=sys.argv[1]; t0=time.time(); z=np.load(c+'.npz'); V,F,R=z['V'].astype(float),z['F'],z['R']
lado=1 if len(sys.argv)<3 else int(sys.argv[2]); V[:,1]*=lado; F=F if lado>0 else F[:,::-1]
# tira rodas: cilindro do pneu, do lado de fora
C=V[F].mean(1); k=np.ones(len(F),bool)
for f0,r,_ in R:
    zc=r*R[0][2] if 0 else r; d=np.hypot(C[:,0]-f0,(C[:,2]-zc*_)/_); k&=~((d<r+12)&(abs(C[:,1])>430))
F=F[k]
V,F=T.plano(V,F,V[:,1]+0.)[:2]; V[abs(V[:,1])<.01,1]=0
G=np.r_[F,F[:,::-1]+len(V)]; P=np.r_[V,V*[1,-1,1]]; vis=np.zeros(len(G),bool); px=2.5
for d in K.esfera(44):
    if d[2]<-.35: continue
    e=np.cross([0,0,1.],d); e/=np.linalg.norm(e); u=np.cross(d,e); X=np.c_[P@e,P@u,P@d]; lo=X.min(0); X[:,:2]=(X[:,:2]-lo[:2])/px+1; w,h=(X[:,:2].max(0)+2).astype(int); I=ras(X,G,w,h)[1]; vis[np.unique(I[I>=0])]=True
n=len(F); ve=vis[:n]|vis[n:]; a=ve.sum()
for _ in range(2): vp=np.zeros(len(V),bool); vp[F[ve]]=True; ve=vp[F].any(1)
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
F=F[ve]; u,i=np.unique(F,return_inverse=True); V,F=V[u],i.reshape(-1,3)
q=connected_components(coo_matrix((np.ones(2*len(F)),(np.r_[F[:,0],F[:,1]],np.r_[F[:,1],F[:,2]])),(len(V),)*2),False)[1]; b=np.bincount(q[F[:,0]]); F=F[b[q[F[:,0]]]>400]; u,i=np.unique(F,return_inverse=True); V,F=V[u],i.reshape(-1,3).astype('i4')
print(c,'meio',n,'vistas',a,'ficam',len(F),'t',round(time.time()-t0))
E_=np.r_[F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]].astype('i8'); m=len(F); key=np.minimum(E_[:,0],E_[:,1])<<32|np.maximum(E_[:,0],E_[:,1]); o=np.argsort(key,kind='stable'); s=key[o]; A=np.full(3*m,-1,'i4'); par=np.where((s[1:]==s[:-1]))[0]; A[o[par]]=o[par+1]%m; A[o[par+1]]=o[par]%m
bd=np.where(A==-1)[0]; l0=(abs(V[E_[bd,0],1])<.02)&(abs(V[E_[bd,1],1])<.02); A[bd[l0]]=-2; A=A.reshape(3,m).T.copy(); tr=np.zeros(len(V),'u1'); tr[E_[bd[~l0]]]=1; tr[E_[bd[l0]]]=2
np.savez(c+'-m0.npz',V=V.astype('f4'),F=F,A=A,tr=tr)
