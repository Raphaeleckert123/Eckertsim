"""Aldee Spyder, passo 2: corta rodas, piloto e volante, espelha o banco e marca a cor de cada lugar. Uso: aldee_spyder_limpa.py <pasta de trabalho>"""
import numpy as np, cv2
from scipy.spatial import cKDTree
D=__import__("sys").argv[1].rstrip("/")+"/"; z=np.load(D+'uv.npz'); P,U,F=z['P'],z['U'],z['F']; pos=np.load(D+'pos.npy'); C=np.load(D+'b.npz')['C']
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
_,w=np.unique(np.round(P,2),axis=0,return_inverse=True); w=w.ravel(); f=w[F]; n=w.max()+1
isl=connected_components(coo_matrix((np.ones(len(f)*2),(np.r_[f[:,0],f[:,1]],np.r_[f[:,1],f[:,2]])),(n,n)),False)[1][f[:,0]]
T=P[F]; c=T.mean(1); cf,cl,cz=c.T; mata=np.zeros(len(F),bool)
ids,ct=np.unique(isl,return_counts=True)
for i,k in zip(ids,ct):
    m=c[isl==i]; print(i,k,m.min(0).round(),m.max(0).round())
    if abs(m.mean(0)[0])<40 and k<60000: mata|=isl==i                       # rodas da frente
esc=np.isin(isl,[i for i,k in zip(ids,ct) if k<30000])
for i in (2,3):
    s=np.sign(C[i,1]); q=np.hypot(cf-C[i,0],cz-C[i,2]); mata|=(q<C[i,3]+7)&(cl*s>640)      # rodas de tras, fundidas
def cav(l):
    a=(cf>-1530)&(cf<-500)&(l>=0)&(l<405)&(cz>200)&(cz<1100)&((cf<-668)|(cz<535))
    a&=~((cf<-1425)&(cz>1033)); a&=~((cf<-1380)&(cz>760)&(l>352)); a&=~((cz>675)&(cf>-1530)&(cf<-1130)&(l>350)); return a
esq=cav(cl); mata|=esq; dr=cav(-cl)&(cz<760); G=F[dr]
sob=((cf<-740)&(cf>-870)&(cl<=0)&(cl>-45)&(cz>510))|((cf<-1150)&(cf>-1500)&(cl<=0)&(cl>-75)&(cz>695)); mata|=sob; dr&=~sob&~((cz>640)&(cf>-1290)&(cl<-290)&(cl>-405)); G=F[dr]
# volante e coluna estao dentro da caixa; confere sobras
V2=P[G]*[1,-1,1]; k=len(G); P2=V2.reshape(-1,3); U2=U[G].reshape(-1,2); F2=np.arange(3*k).reshape(-1,3)[:,::-1]+len(P)

def borda(P,F):
    _,w=np.unique(np.round(P,2),axis=0,return_inverse=True); w=w.ravel(); f=w[F]; E=np.sort(np.r_[f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]],1); e,c=np.unique(E,axis=0,return_counts=True); b=np.zeros(w.max()+1,bool); b[e[c==1].ravel()]=True; us=np.zeros(len(P),bool); us[F.ravel()]=True; return np.where(b[w]&us)[0]
P=P.copy(); a=borda(P,F[~mata]); b=borda(P2,F2-len(P)); a=a[(P[a,1]>-60)&(P[a,1]<440)&(P[a,0]<-480)&(P[a,0]>-1560)&(P[a,2]>200)]; k0=len(P)
d,i=cKDTree(P2[b]).query(P[a]); o=d<28; P[a[o]]=P2[b[i[o]]]; d,i=cKDTree(P[a]).query(P2[b]); o=d<28; P2[b[o]]=P[a[i[o]]]; print('costura',len(a),len(b),d.max())
Fn=np.r_[F[~mata],F2]; Pn=np.r_[P,P2]; Un=np.r_[U,U2]; e=np.r_[esc[~mata],np.zeros(k,bool)]
print('faces',len(F),'->',len(Fn),'espelhadas',k)
# ---- pintura
im=cv2.cvtColor(cv2.imread(D+'tex.jpg'),cv2.COLOR_BGR2RGB).astype('f4'); N=2048; ok=np.isfinite(pos[...,0]); X=pos[ok]; Q=im[ok]; mx=np.maximum(Q[:,1],Q[:,2]); v=Q.max(1)
cls=np.where((Q[:,0]>62)&(Q[:,0]>1.75*mx),1,np.where((v<105)|((Q[:,2]>=Q[:,0])&(v<150)),0,2))       # 1 vermelho, 0 escuro, 2 claro
t=cKDTree(X); 
def vota(c,r):
    d,i=t.query(X,k=24,distance_upper_bound=r,workers=-1); i=np.minimum(i,len(X)-1); H=np.stack([((c[i]==a)&np.isfinite(d)).sum(1) for a in range(3)],1); H[np.arange(len(c)),c]+=1; return H.argmax(1)
for _ in range(3): cls=vota(cls,9.)
f_,l_,z_=X.T
np.savez(D+'cls.npz',ok=ok,cls=cls,X=X,Q=Q); np.savez(D+'g.npz',P=Pn,U=Un,F=Fn,esc=e); print(np.bincount(cls)/len(cls))

# regras por lugar (mm), por cima do voto de cor
f_,l_,z_=X.T; al=abs(l_); r=lambda x,a,b:(x>a)&(x<b); c0=cls.copy()
crista=np.interp(-f_,[600,700,850,1000,1150,1300,1530],[455,462,474,488,492,488,470])
sala=r(f_,-1530,-600); viga=((f_<-1425)&(z_>1000))|((f_<-1330)&(al>np.interp(z_,[700,800,1040],[440,430,360]))&(z_>700))
cls[sala&(al<crista-6)&~viga&((f_<-668)|(z_<535))&(z_>200)]=0; cls[r(f_,-675,-645)&(al<430)&r(z_,500,778)]=0     # painel sem reflexo
cls[sala&r(al,460,640)&(al>=crista-6)&(z_>440)&(z_<np.interp(-f_,[600,1530],[640,900]))&~(r(f_,-790,-640)&(z_>615))]=1
cls[r(f_,-1530,-1120)&r(l_,-470,-330)&r(z_,686,800)&~viga]=0; cls[r(f_,-800,-650)&r(al,500,680)&r(z_,672,820)]=0
cls[viga&(z_>690)&(f_<-1330)&(f_>-1700)&(cls!=2)&(al>330)&~(r(f_,-1700,-1560)&(al<430))]=1
ff=np.full(200,-1e9); q=(f_>300)&r(z_,100,300); np.maximum.at(ff,((l_[q]+1000)//10).astype(int),f_[q]); fr=ff[np.clip((l_+1000)//10,0,199).astype(int)]
n=f_>262; pele=f_>fr-28; pl0=r(f_,0,310)&(al<135)&(z_>420); cls[pl0]=1; cls[n&(z_>=236)]=1; cls[n&(z_<236)]=0; cls[n&r(z_,100,236)&pele]=1; cls[n&(al>640)&(z_>100)]=1; cls[(np.hypot(f_,z_-265)<303)&(al<900)&(al>560)&((c0!=1)|((np.hypot(f_,z_-265)<283)&(al<860)&(al>690)))]=0; est=n&(f_>788)&r(z_,62,232)&((abs(l_+3)<13)|(abs(al-348)<18)); print('hastes',est.sum())
far=np.zeros(len(X),bool); vid=far.copy()
for l0,z0 in ((249,467),(-238,474)): d=np.hypot(l_-l0,z_-z0); far|=(d<80)&r(f_,340,490)&((z_>418)|(d<30)); vid|=(d<47)&r(f_,452,492)
cls[far]=0; cls[vid]=2
t_=(f_<-2700)&(z_<760); fx=(abs(al-156)<38)|(abs(al-442)<32); cls[t_&(z_>362)&~(fx&((z_<450)|(f_<-2901)))]=1; cls[(f_<-2700)&(z_<=362)&(c0==2)]=0; cls[t_&(al<128)&r(z_,372,438)&(f_>-2886)]=0
cls[sala&(f_<-1120)&(z_>690)&(al>np.interp(z_,[690,1000],[447,365]))]=1; cls[r(f_,-1660,-1425)&r(z_,1030,1104)&(al<420)]=1; cap=(np.hypot(f_+1476,z_-798)<52)&(al>495); cls[cap]=2
lan=(f_<-2700)&(f_>-2872)&r(z_,496,612)&(al>395)&(al<840); cls[(f_<-2760)&(z_>893)]=1; cls[r(f_,-2700,-2440)&(al<300)&(z_>585)]=1
cls[(np.hypot(f_+2350,z_-283)<330)&(al<900)&(al>430)&(c0==2)]=0; ex=r(f_,-2215,-1515)&r(l_,498,690)&(z_>735)&~((l_<545)&(f_>-1600)); cls[ex]=0
solto=(cls==2)&~vid&~cap; cls[solto]=np.where(Q[solto,0]>1.12*Q[solto,1:].max(1),1,0)
np.savez(D+'cls2.npz',cls=np.where(ex,3,np.where(vid,0,np.where(est,6,np.where(lan,5,np.where(cap,2,np.where(cls==2,1,cls)))))),X=X)
