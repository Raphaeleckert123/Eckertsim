import sys;sys.path.insert(0,'/home/user/eck/tools/tripo')
import numpy as np;from medida import Foto
g=np.load('t_ajr/forma.npz');V=g['V'];L=Foto('t_ajr/ba.npz',0);N=Foto('t_ajr/ba.npz',2)
def px(F,P):Q=(P-F.o)/1000@F.R.T;return Q[:,:2]/Q[:,2:]*F.f+F.pp,Q[:,2]
def cmp(F,nome,pts,mask):
    P=V[mask];q,d=px(F,P)
    for x,y in pts:
        k=np.where(abs(q[:,0]-x)<1.5)[0]
        if len(k)==0:continue
        j=k[q[k,1].argmin()];print(nome,x,'foto',y,'modelo',q[j,1].round(1),'dz mm',round(-(y-q[j,1])*d[j]/F.f*1000),'em',P[j].round())
m=(abs(V[:,1])<420)&(V[:,0]<200)&(V[:,0]>-3300)&(V[:,2]>560)
cmp(L,'lado',[(503.3,370.8),(511,365),(520,360),(537,351.7),(545,348.7),(553,344),(570,337.5),(587,332),(603,328.3),(609,320.8),(637,315.3)],m)
m=(abs(V[:,1])<420)&(V[:,0]<200)&(V[:,0]>-1800)&(V[:,2]>560)
cmp(N,'n28',[(545,400),(555,389),(565,378),(575,367),(585,357),(595,347),(605,338),(615,329),(625,321)],m)
