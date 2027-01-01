import numpy as np, geo, marcos
from geo import *
VW.update({'50':(0,550,1300/1932),'51':(0,550,1300/1850),'53':(0,560,1300/1800),'48':(0,500,1200/1800)})
EX='''
cuboRR 50 528 914
cuboRF 50 1213 406 51 1163 570 53 918 763
portaRBd 50 867 640 51 533 851
portaCintd 50 873 375 51 428 543
portaRTd 50 772 33 51 280 115
vidPRTd 50 820 60 51 347 147
vidPRBd 50 902 362 51 495 536
qFBd 50 850 378 51 400 556
frisoRd 50 688 688 51 133 940
frisoFd 50 1178 392 51 1052 548 53 600 843
macaRd 50 916 440 51 497 637
macaFd 50 974 400 51 620 590
chaved 50 912 481 51 513 685
portaFTd 51 1075 282 53 566 404
portaFBd 51 1060 598 53 652 862
spoR 50 247 168 48 887 142
tetoR 50 255 127 48 838 106
spoL 48 203 140
tetoL 48 215 125
antena 48 440 107
fech 48 300 790
limpT 48 240 565
lantTR 50 62 578 48 950 563
lantBLd 48 800 908 47 1148 722
tampaBR 48 808 957 47 1142 772
cantoR 48 815 660 47 1135 497
cantoL 45 665 735 47 18 660
capoRd 53 690 416
capoFR 53 1225 363 55 338 1122
esgR 53 810 191 55 380 555
esgL 53 634 62 55 752 467
parachR 53 1110 600
farolR 53 1190 508 55 155 1140
luzTeto 55 252 112
pbTL 55 500 125
capoR 55 772 372
'''
obs={k:list(v) for k,v in marcos.obs.items()}
# rótulos ruins
for k in ('lantBL',): obs.pop(k)
obs['lantTR']=[]; 
for l in EX.split('\n'):
    t=l.split()
    if t: obs.setdefault(t[0],[]).extend([(t[i],o(t[i],(float(t[i+1]),float(t[i+2])))) for i in range(1,len(t),3)])
names=sorted(P)+['55']
def rod(w):
    t=np.linalg.norm(w)+1e-15;k=w/t;K=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]]);return np.eye(3)+np.sin(t)*K+(1-np.cos(t))*K@K
cam=dict(P)
# resseção da 55: DLT dos marcos conhecidos + LM
def refine(M,prs,it=60):
    lam=1e-2
    def res(M): 
        p,z=proj(M,np.array([a for a,_ in prs])); return (np.array([b for _,b in prs])-p).ravel()
    r=res(M)
    for _ in range(it):
        J=np.zeros((len(r),6))
        for j in range(6):
            d=np.zeros(6);d[j]=1e-5; J[:,j]=(res(upd(M,d))-r)/1e-5
        d=np.linalg.solve(J.T@J+lam*np.diag(np.diag(J.T@J)+1e-9),-J.T@r); N=upd(M,d); q=res(N)
        if q@q<r@r: M,r,lam=N,q,lam/3
        else: lam*=4
    return M,r
def upd(M,d): R_=rod(d[:3]); return np.c_[R_@M[:,:3],R_@M[:,3]+d[3:]]
X0={}
for k,v in obs.items():
    v=[q for q in v if q[0] in P]
    if len(v)>1: X0[k]=tri(v)[0]
# pontos esparsos
S=[]
id2={im.image_id:im for im in R.images.values()}
for p in R.points3D.values():
    el=p.track.elements
    if len(el)>=3: S.append((p.xyz,[(id2[e.image_id].name[:2],id2[e.image_id].points2D[e.point2D_idx].xy) for e in el]))
print('esparsos',len(S))
def run(pts,sig,F0,cam,it=12):
    nm=sorted(cam); ix={n:i for i,n in enumerate(nm)}; nc=len(nm)*6+3; F=np.array(F0,float); lam=1e-3
    I=np.array([ix[n] for i,(x,ob) in enumerate(pts) for n,_ in ob]);K=np.array([i for i,(x,ob) in enumerate(pts) for _ in ob]);UV=np.array([u for x,ob in pts for _,u in ob]);W=1/np.array([sig[i] for i,(x,ob) in enumerate(pts) for _ in ob])
    Xs=np.array([x for x,_ in pts]); Ms=np.array([cam[n] for n in nm])
    def pr(Ms,Xs,F):
        c=np.einsum('nij,nj->ni',Ms[I][:,:,:3],Xs[K])+Ms[I][:,:,3]; x=c[:,:2]/c[:,2:]; r=(x**2).sum(1); return x*(1+F[1]*r+F[2]*r*r)[:,None]*F[0]+[966,1288],c
    def cost(Ms,Xs,F):
        p,c=pr(Ms,Xs,F); e=(UV-p)*W[:,None]; n=np.linalg.norm(e,axis=1); return e,n,np.where(n<2,n*n,4*n-4).sum()
    e,n,c0=cost(Ms,Xs,F)
    for t in range(it):
        p,c=pr(Ms,Xs,F); h=1e-6
        def dc(dcam): 
            q=c+dcam; x=q[:,:2]/q[:,2:]; r=(x**2).sum(1); return ((x*(1+F[1]*r+F[2]*r*r)[:,None]*F[0]+[966,1288])-p)/h
        Jc=np.stack([dc(h*np.eye(3)[j]) for j in range(3)],2)
        rc=np.einsum('nij,nj->ni',Ms[I][:,:,:3],Xs[K]); Rc=c
        sk=np.zeros((len(c),3,3)); sk[:,0,1]=c[:,2];sk[:,0,2]=-c[:,1];sk[:,1,0]=-c[:,2];sk[:,1,2]=c[:,0];sk[:,2,0]=c[:,1];sk[:,2,1]=-c[:,0]
        A=np.concatenate([Jc@sk,Jc],2); B=Jc@Ms[I][:,:,:3]
        G=np.stack([(pr(Ms,Xs,F+d)[0]-p)/s for d,s in ((np.array([1e-3,0,0]),1e-3),(np.array([0,1e-6,0]),1e-6),(np.array([0,0,1e-6]),1e-6))],2)
        w=W*np.sqrt(np.where(n<2,1,2/np.maximum(n,1e-9))); A*=w[:,None,None];B*=w[:,None,None];G*=w[:,None,None]; e_=(UV-p)*w[:,None]
        N=len(Xs); V=np.zeros((N,3,3)); np.add.at(V,K,np.einsum('nij,nik->njk',B,B)); gb=np.zeros((N,3)); np.add.at(gb,K,np.einsum('nij,ni->nj',B,e_))
        V+=np.einsum('nii->ni',V)[:,:,None]*np.eye(3)*lam+np.eye(3)*1e-9; Vi=np.linalg.inv(V)
        H=np.zeros((nc,nc)); g=np.zeros(nc)
        Full=np.zeros((len(K),2,nc))
        for j in range(6): Full[np.arange(len(K)),:,I*6+j]=A[:,:,j]
        Full[:,:,-3:]=G
        H=np.einsum('nij,nik->jk',Full,Full,optimize=True); g=np.einsum('nij,ni->j',Full,e_)
        Wc=np.zeros((N,nc,3)); np.add.at(Wc,K,np.einsum('nij,nik->njk',Full,B))
        H[np.diag_indices(nc)]*=1+lam; H[np.diag_indices(nc)]+=1e-6
        S_=H-np.einsum('nij,njk,nlk->il',Wc,Vi,Wc,optimize=True); gs=g-np.einsum('nij,njk,nk->i',Wc,Vi,gb)
        d=np.linalg.solve(S_,gs); dx=np.einsum('nij,nj->ni',Vi,gb-np.einsum('nji,j->ni',Wc,d))
        Mn=np.array([upd(Ms[i],d[i*6:i*6+6]) for i in range(len(nm))]); en,nn,cn=cost(Mn,Xs+dx,F+d[-3:])
        if cn<c0: Ms,Xs,F,e,n,c0=Mn,Xs+dx,F+d[-3:],en,nn,cn; lam/=4
        else: lam*=8
    return {k:Ms[i] for k,i in ix.items()},Xs,F,n/W*1,K,I,nm
keep=[k for k in obs if k in X0]
pts=[(X0[k],[q for q in obs[k] if q[0] in cam]) for k in keep]+S; sig=[3.]*len(keep)+[1.5]*len(S)
cam,Xs,F,n,K,I,nm=run(pts,sig,[f[0],0,0],cam,14)
print('1',F,'med marcos',np.median(n[K<len(keep)]),'med esp',np.median(n[K>=len(keep)]))
f[0]=f[1]=F[0]; f[2:]=[966,1288]; D[:]=[F[1],F[2],0,0]
Xd=dict(zip(keep,Xs)); pr55=[(Xd[k],q[1]) for k in keep for q in obs[k] if q[0]=='55']; print('55 com',len(pr55))
best=None
ctr=np.mean([x for x,_ in pr55],0)
up=-np.mean([cam[n][:,:3].T@[0,1,0] for n in cam],0); up/=np.linalg.norm(up)
for a in np.linspace(0,2*np.pi,24,endpoint=False):
    u=np.cross(up,[1,0,0]);u/=np.linalg.norm(u);v=np.cross(up,u); pos=ctr+3*(np.cos(a)*u+np.sin(a)*v)+1.0*up; z=ctr-pos;z/=np.linalg.norm(z);x=np.cross(-up,z);x/=np.linalg.norm(x);y=np.cross(z,x); Rm=np.array([x,y,z])
    M,r=refine(np.c_[Rm,-Rm@pos],pr55,50)
    if best is None or r@r<best[0]: best=(r@r,M)
cam['55']=best[1]; print('55 rms',np.sqrt(best[0]/len(pr55)))
pts=[(Xd[k],obs[k]) for k in keep]+[(Xs[len(keep)+i],S[i][1]) for i in range(len(S))]
cam,Xs,F,n,K,I,nm=run(pts,sig,F,cam,14)
print('2',F,'med marcos',np.median(n[K<len(keep)]),'med esp',np.median(n[K>=len(keep)]))
for j,k in enumerate(keep): print(k,Xs[j].round(3),[(nm[i],round(float(e),1)) for i,e in zip(I[K==j],n[K==j])])
np.savez('ba.npz',F=F,nomes=nm,cams=np.array([cam[q] for q in nm]),marcos=keep,X=Xs[:len(keep)],esp=Xs[len(keep):])
