# resolve juntas as cameras de 5 fotos e a posicao 3D de marcas simetricas do Tubarao X. Eixos: x esquerda, y tras, z cima, origem no chao sob o eixo da frente
import json,numpy as np; from scipy.optimize import least_squares; from scipy.spatial.transform import Rotation as Q; from PIL import Image
WB=2.75
G=dict(WF=(.93,0,.325),WR=(.93,WB,.33),BF=(.93,0,0),BR=(.93,WB,0),finTR=(0,3.5,1.02),finTF=(0,2.2,1.08),hump=(.24,1.95,1.07),nariz=(0,-.72,.2),lam=(.72,-.55,.42),lam2=(.72,-.66,.28),sbR=(.95,2.2,.08),c1=(.95,.35,.58),c2=(.95,.68,.57),c3=(.95,1.97,.52),c4=(.95,2.23,.5),pTR=(.95,3.4,.62),pBR=(.95,3.4,.2),pBF=(.95,3.08,.12),crista=(.75,0,.70),eTF=(.92,3.2,1.1),eTR=(.92,3.6,1.1),tOF=(.95,-.62,.07))
O={'p03':dict(y=1.35,s=1,p=[('WF',1,163,254.5),('WR',1,561,266),('BF',1,163,302),('BR',1,561,316),('hump',1,455,134),('c1',1,212,216),('c2',1,260,220),('c3',1,449,235),('c4',1,486,239),('sbR',1,478,308),('pTR',1,652,218),('pBR',1,651,276),('pBF',1,605,292),('pBR',-1,762,276),('pTR',-1,762,218),('crista',1,160,198),('eTF',1,624,136),('eTR',1,690,138),('tOF',1,105,290)]),
'p01':dict(y=.9,s=1,p=[('WF',1,523,339),('WR',1,783,342),('BF',1,523,408),('BR',1,783,410),('hump',-1,463,138),('hump',1,515,142),('finTR',0,656,154),('nariz',0,250,350),('lam',-1,134,283),('lam',1,433,314),('lam2',-1,108,313),('lam2',1,420,346),('c1',1,556,282),('c2',1,591,284),('c3',1,705,300),('c4',1,730,302),('sbR',1,738,402),('pTR',1,822,280),('pBR',1,803,376),('eTF',1,827,165),('eTR',1,863,165)]),
'p02':dict(y=-.25,s=1,p=[('hump',-1,427,318),('hump',1,547,318),('nariz',0,660,700),('lam',-1,373,607),('lam',1,895,611),('lam2',-1,367,656),('lam2',1,910,661),('tOF',1,972,735),('tOF',-1,272,732)]),
'p05':dict(y=-.9,s=1,p=[('WF',-1,432,461),('WR',-1,107,405),('BF',-1,432,532),('nariz',0,728,485),('sbR',-1,165,455),('hump',-1,330,245)]),
'p07':dict(y=-2.5,s=1,p=[('WF',-1,768,353),('WR',-1,522,560),('BR',-1,515,676),('finTR',0,61,275),('finTF',0,418,215),('hump',-1,466,217),('c3',-1,617,432),('c4',-1,588,440),('sbR',-1,583,562),('pTR',-1,385,525),('pBR',-1,383,676),('pBF',-1,461,667)])}
N=list(G); X0=np.array([G[n] for n in N]); SZ={k:Image.open(k+'.png').size for k in O}; K=list(O)
def cam0(yaw,d,f): # camera do lado esquerdo-frente: yaw 0 = de frente (em -y)
    c=np.array([np.sin(yaw)*d,1.4-np.cos(yaw)*d,1.6]); z=c-np.array([0,1.4,.5]); z/=np.linalg.norm(z); r=np.cross([0,0,1],z); r/=np.linalg.norm(r); u=np.cross(z,r); M=np.stack([r,u,z]); return np.r_[Q.from_matrix(M).as_rotvec(),0,0,np.log(d),np.log(f)]
ID=[N.index(n) for n in N]
def proj(p,X): w=Q.from_rotvec(p[:3]).apply(X-[0,1.4,.5])+[p[3],p[4],-np.exp(p[5])]; F=np.exp(p[6]); return np.stack([-F*w[:,0]/w[:,2],-F*w[:,1]/w[:,2]],1)
def monta(k): o=O[k]['p']; return np.array([N.index(a[0]) for a in o]),np.array([a[1] for a in o],float),np.array([[a[2]-SZ[k][0]/2,-(a[3]-SZ[k][1]/2)] for a in o],float)
D={k:monta(k) for k in K}; lf={'p03':3500,'p01':3000,'p02':4000,'p05':1300,'p07':900}; ld={'p03':20,'p01':17,'p02':20,'p05':7,'p07':4.5}
W3=np.full(X0.shape,.10)
for n in('WF','WR','BF','BR'): W3[N.index(n)]=[.05,.002,.012]
for n in('finTR','finTF','nariz'): W3[N.index(n),0]=1e-4
def P3(X,k): i,s,_=D[k]; q=X[i].copy(); q[:,0]*=s; return q
cs=[]
for k in K:
    f=lambda p:np.r_[((proj(p,P3(X0,k))-D[k][2])/4).ravel(),(p[6]-np.log(lf[k]))*2]
    best=min((least_squares(f,cam0(O[k]['y']+a,ld[k],lf[k]),loss='soft_l1',max_nfev=200) for a in(-.3,0,.3)),key=lambda r:r.cost); cs.append(best.x); print(k,'ini',round(best.cost,1))
def R(v):
    X=X0+v[7*len(K):].reshape(-1,3); r=[]
    for j,k in enumerate(K): p=v[7*j:7*j+7]; r+=[((proj(p,P3(X,k))-D[k][2])/1.5).ravel(),[(p[6]-np.log(lf[k]))*2]]
    return np.r_[np.concatenate(r),((X-X0)/W3).ravel()]
s=least_squares(R,np.r_[np.concatenate(cs),np.zeros(X0.size)],loss='soft_l1',max_nfev=400); X=X0+s.x[7*len(K):].reshape(-1,3)
C={}
for j,k in enumerate(K):
    p=s.x[7*j:7*j+7]; e=np.linalg.norm(proj(p,P3(X,k))-D[k][2],axis=1); print(k,'f',round(np.exp(p[6])),'d',round(np.exp(p[5]),1),' '.join(f'{N[i]}{"+" if q>0 else "-"}{a:.0f}' for i,q,a in zip(D[k][0],D[k][1],e)))
    q=Q.from_rotvec(p[:3]).as_matrix(); M=np.eye(4); M[:3,:3]=q; M[:3,3]=np.array([p[3],p[4],-np.exp(p[5])])-q@np.array([0,1.4,.5]); C[k]=dict(M=np.linalg.inv(M).tolist(),f=float(np.exp(p[6])),wh=SZ[k])
json.dump(C,open('cams.json','w'))
for n,a in zip(N,X): print(n,a.round(3))
