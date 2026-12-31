"""bruto -> <c>.npz: soldado, no plano de simetria, em mm (f,l,z), com entre-eixos/comprimento/largura/altura de fabrica"""
import sys,numpy as np,json,time; sys.path[:0]=['/home/user/ferr/tools/tripo']
import malha as K, tintas as T
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
# comprimento, entre-eixos, largura, altura publicados
REAL={'corsa-2p':(3741,2443,1608,1420),'polo':(4057,2565,1751,1468),'ka':(3886,2491,1695,1525),'corsa':(3822,2491,1646,1432),'celta':(3748,2443,1608,1429),'etios':(3884,2460,1695,1510),'onix-hatch':(4163,2551,1730,1475),'onix-sedan':(4474,2600,1730,1474)}
c=sys.argv[1]; L,WB,LA,AL=REAL[c]; t0=time.time()
v=np.fromfile(f'../{c}.0.pos',np.float32).reshape(-1,3).astype(float); F=np.fromfile(f'../{c}.0.idx',np.uint32).reshape(-1,3).astype(np.int64)
V=np.c_[v[:,0],-v[:,2],v[:,1]]; s=L/np.ptp(V[:,0]); V=(V-[V[:,0].min(),0,V[:,2].min()])*s
V,F,_,_=T.solda(V,F,2)
A=np.linalg.norm(np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]),axis=1)
rng=np.random.default_rng(0); N=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]])/np.maximum(A,1e-9)[:,None]
def amostra(n): k=rng.choice(len(F),n,p=A/A.sum()); return V[F[k]].mean(1),N[k]
# plano de simetria: l = a + b f + d z
p,n=amostra(400000); tr=cKDTree(p); m=np.zeros(3); q=p[:60000]; nq=n[:60000]
for it in range(25):
    ax=np.array([-m[1],1,-m[2]]); k=np.linalg.norm(ax); ax/=k; o=np.array([0,m[0],0]); 
    r=q-2*((q-o)@ax)[:,None]*ax; nr=nq-2*(nq@ax)[:,None]*ax; d,i=tr.query(r); g=(d<40/(1+it/4))&((n[i]*nr).sum(1)>.8); e=((p[i]-r)*n[i]).sum(1)[g]; w=2*n[i][g,1]; J=np.c_[w,w*q[g,0],w*q[g,2]]; m+=np.linalg.lstsq(J,e,rcond=None)[0]
print(c,'simetria a,yaw,rol',m.round(4),'erro mediano',np.median(abs(e)).round(2))
yaw,rol=m[1],m[2]; V=np.c_[V[:,0]+yaw*V[:,1],V[:,1]-m[0]-yaw*V[:,0]-rol*V[:,2],V[:,2]+rol*V[:,1]]
z0=np.percentile(V[:,2],.02); V[:,2]-=z0
def roda(fr):
    k=(V[:,2]<118)&(V[:,2]>25)&((V[:,0]>V[:,0].mean())==fr); X=V[k]; m=abs(X[:,1]).max(); Q=[]
    for s in (1,-1):
        Y=X[X[:,1]*s>0]
        for h in range(30,115,6): y=Y[abs(Y[:,2]-h)<3]; Q+=[(np.percentile(y[:,0],.5),h),(np.percentile(y[:,0],99.5),h)] if len(y)>50 else []
    Q=np.array(Q,float); f=lambda i:np.linalg.lstsq(np.c_[2*Q[i],np.ones(len(i))],(Q[i]**2).sum(1),rcond=None)[0]; i=np.arange(len(Q))
    for _ in range(4): x=f(i); R_=np.sqrt(x[2]+x[0]**2+x[1]**2); e=abs(np.hypot(*(Q-x[:2]).T)-R_); i=np.where(e<max(3,np.median(e)*2.5))[0]
    return x[0],R_,x[1],e.max()
r=[roda(True),roda(False)]; print('rodas f,raio,zc,erro',np.round(r,1))
f1,f2=r[0][0],r[1][0]; V[:,0]-=f1
wb=f1-f2; a,b=V[:,0].max(),V[:,0].min()
bal=L-WB; kf=bal/(a+(-wb-b)); frente=a*kf          # balancos: mesma proporcao, somando o comprimento publicado
f=V[:,0]; g=np.where(f>0,f*frente/a,np.where(f<-wb,-WB+(f+wb)*kf,f*WB/wb))
# suaviza a emenda da escala em +-250 mm dos eixos
for c0,k1,k2 in ((0,WB/wb,kf),(-wb,kf,WB/wb)): 
    x=(f-c0)/250; h=abs(x)<1; g[h]+=250*(k2-k1)*((x[h]+1)**2/4-np.maximum(x[h],0))
g-=0; V[:,0]=g
corpo=(V[:,2]>.30*AL)&(V[:,2]<.44*AL); la=2*np.percentile(abs(V[corpo,1]),99.9)
al=max(np.percentile(V[(abs(V[:,1])<200)&(abs(V[:,0]+x*WB)<40),2],90) for x in np.linspace(.35,.8,14))
print('balancos',round(a*1),round(-wb-b),'-> frente',round(frente),'| entre-eixos',round(wb),WB,'| largura',round(la),LA,'x%.3f'%(LA/la),'| altura',round(al),AL,'x%.3f'%(AL/al))
V[:,1]*=LA/la; V[:,2]*=AL/al
_,q=connected_components(coo_matrix((np.ones(2*len(F)),(np.r_[F[:,0],F[:,1]],np.r_[F[:,1],F[:,2]])),(len(V),)*2),False); b_=np.bincount(q[F[:,0]]); o=np.argsort(-b_)[:8]; print('ilhas',len(b_),b_[o])
for i in o[:6]: x=V[q==i]; print('  ',b_[i],x.min(0).round(),x.max(0).round())
R=[(0,r[0][1],AL/al),(-WB,r[1][1],AL/al)]; np.savez(f'{c}.npz',V=V.astype('f4'),F=F.astype('i4'),R=R,q=q.astype('i4')); print('t',round(time.time()-t0))
