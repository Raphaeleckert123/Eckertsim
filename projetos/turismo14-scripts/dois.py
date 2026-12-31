"""Celta de 5 portas -> 2 portas na malha densa: apaga vincos, macaneta e janela da porta de tras e refaz a porta longa"""
import sys,time,numpy as np; sys.path[:0]=['/home/user/ferr/tools/tripo','.']
from vista import *; import tintas as T; from scipy.spatial import cKDTree; from scipy.ndimage import gaussian_filter as G,shift; from scipy.sparse import coo_matrix; from scipy.sparse.linalg import spsolve
from limpo import bil
t0=time.time(); z=np.load('celta-m1.npz'); V,F=z['V'].astype(float),z['F']; px=2.; cx=(-2420,-1080,300,1420)
D,N,I,o=mapa(V,F,'lado',px,cx=cx); H,W=D.shape; gx=o[0]+(np.arange(W)+.5)*px; gy=o[1]-(np.arange(H)+.5)*px; X,Y=np.meshgrid(gx,gy); q=np.c_[X.ravel(),Y.ravel()]
def linha(P): P=np.array(P,float); t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; from scipy.interpolate import PchipInterpolator as PI; s=np.arange(0,t[-1],1.); return np.stack([PI(t,P[:,i])(s) for i in (0,1)],1)
def perto(P): return cKDTree(linha(P)).query(q,workers=-1)[0].reshape(H,W)
dentro=lambda P:T.dentro(np.array(P,float),X.ravel(),Y.ravel()).reshape(H,W)
bal=[(-1480,1362),(-1700,1366),(-1900,1362),(-2000,1354),(-2060,1322),(-2130,1250),(-2210,1150),(-2290,1030),(-2322,920),(-2300,830),(-2200,700),(-2100,605),(-2040,520),(-2010,440),(-2002,375),(-1985,354),(-1700,352),(-1440,350)]
col=[(-1478,1366),(-1455,1200),(-1420,1000),(-1405,880),(-1400,720),(-1408,560),(-1430,440),(-1438,345)]
M=(perto(bal)<17)|(perto(col)<17)|dentro([(-2225,770),(-2225,890),(-2020,890),(-2020,770)])|dentro([(-1365,735),(-1365,840),(-1150,840),(-1150,735)])|dentro([(-1352,905),(-1440,1330),(-1478,1385),(-1700,1388),(-1900,1384),(-2010,1375),(-2100,1310),(-2235,1100),(-2240,1000),(-2150,955),(-1600,925)])
M[:3]=M[-3:]=False; M[:,:3]=M[:,-3:]=False; D0=np.where(np.isnan(D),np.nanmean(D),D); Ds=G(D0,1.)
K=np.zeros((5,5)); K[2,2]=20; K[1,2]=K[3,2]=K[2,1]=K[2,3]=-8; K[1,1]=K[1,3]=K[3,1]=K[3,3]=2; K[0,2]=K[4,2]=K[2,0]=K[2,4]=1
id_=-np.ones(M.shape,int); id_[M]=np.arange(M.sum()); i,j=np.where(M); R_=[];C_=[];W_=[];b=np.zeros(len(i))
for a_ in range(5):
    for b_ in range(5):
        if K[a_,b_]==0: continue
        k=id_[i+a_-2,j+b_-2]; d=k>=0; R_.append(np.where(d)[0]); C_.append(k[d]); W_.append(np.full(d.sum(),K[a_,b_])); b[~d]-=K[a_,b_]*Ds[i+a_-2,j+b_-2][~d]
Z=D0.copy(); Z[M]=spsolve(coo_matrix((np.concatenate(W_),(np.concatenate(R_),np.concatenate(C_))),(len(i),)*2).tocsc(),b); B=Z.copy(); print('liso',len(i),round(time.time()-t0))
# macaneta da frente vai para o fim da porta longa
dx=-195; mac=dentro([(-1360,740),(-1360,835),(-1155,835),(-1155,740)]); rel=np.where(mac,D0-B,0.); Z+=shift(rel,(0,dx/px),order=1); MM=M|shift(mac.astype(float),(0,dx/px),order=0).astype(bool)
nova=[(-1470,1364),(-1560,1366),(-1610,1358),(-1634,1330),(-1642,1280),(-1634,1100),(-1622,940),(-1628,800),(-1630,650),(-1618,500),(-1594,420),(-1545,368),(-1490,353),(-1430,351)]
dn=perto(nova); Z-=5.*np.exp(-(dn/3.4)**2); MM|=dn<12
vid=[(-1690,952),(-1706,1285),(-1726,1312),(-1850,1318),(-1960,1312),(-2040,1294),(-2110,1254),(-2190,1180),(-2256,1100),(-2296,1032),(-2300,1002),(-2278,986),(-2000,970)]; v=linha(vid+[vid[0]]); dv=cKDTree(v).query(q,workers=-1)[0].reshape(H,W)*np.where(dentro(vid),1,-1); s=np.clip((dv+9)/7,0,1); Z-=5.*s*s*(3-2*s); MM|=dv>-12
import scipy.ndimage as nd; w=np.clip(nd.distance_transform_edt(MM)*px/5,0,1)
x,y,h=V[:,0],V[:,2],V[:,1]; k=(x>cx[0]+8)&(x<cx[1]-8)&(y>cx[2]+8)&(y<cx[3]-8); k&=h>bil(D0,o,px,x,y)-45; ww=np.zeros(len(V)); ww[k]=bil(w,o,px,x[k],y[k]); m=ww>1e-3; V[m,1]+=(bil(Z,o,px,x[m],y[m])-h[m])*ww[m]
f=m[F].all(1); nn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]])[:,1]; ix=np.where(f&(nn<0))[0]; F[ix]=F[ix][:,::-1]
np.savez('celta-2p-m1.npz',**{**{n:z[n] for n in z.files},'V':V.astype('f4'),'F':F}); r=np.load('celta.npz'); np.savez('celta-2p.npz',R=r['R']); print('movidos',m.sum(),round(time.time()-t0))
