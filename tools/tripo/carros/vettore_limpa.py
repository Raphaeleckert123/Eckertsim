"""Metalmoro Vettore, passo 2: fica com a metade direita e espelha, corta rodas e a travessa do para-brisa, alisa a porta e marca as cores. Uso: vettore_limpa.py <pasta de trabalho>"""
import numpy as np,sys,cv2; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))); import tintas as T
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
D=sys.argv[1].rstrip('/')+'/'; z=np.load(D+'uv.npz'); V,F,_,_=T.solda(z['P'].astype(float),z['F']); pos=np.load(D+'pos.npy'); im=cv2.imread(D+'tex.jpg')[...,::-1].astype('f4'); ok=np.isfinite(pos[...,0]); q=T.vota_cor(V,pos[ok],im[ok])
V,F,q=T.plano(V,F,-V[:,1],q); print('metade',len(F))
C=np.load(D+'b.npz')['C']; c=V[F].mean(1); f,l,h=c.T; al=-l; mata=np.zeros(len(F),bool)
for i,y0 in ((1,645),(3,672)): mata|=(np.hypot(f-C[i,0],h-C[i,2])<C[i,3]+7)&(al>y0)
fl=-340-(h-805)*380/315; mata|=(al<34)&(abs(f-fl)<60)&(h>815)&(h<1038)   # travessa grossa no meio do para-brisa
F=F[~mata]; u,i=np.unique(F,return_inverse=True); V,F,q=V[u],i.reshape(-1,3),q[u]
# solta pedacos perdidos
e=np.r_[F[:,:2],F[:,1:]]; k=connected_components(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(len(V),)*2),False)[1]; n=np.bincount(k[F[:,0]]); print('ilhas',[(int(a),V[k==j].min(0).round().tolist(),V[k==j].max(0).round().tolist()) for j,a in enumerate(n) if a>60])
V,F,q=T.espelha(V,F,q); 
V,F,q=T.refina(V,F,lambda c:(abs(c[:,1])>740)&(c[:,0]>-1480)&(c[:,0]<-700)&(c[:,2]>300)&(c[:,2]<800),5.,q); V,F,q=T.refina(V,F,lambda c:c[:,2]>60,14.,q)
for i in (0,2): V=T.arco(V,F,(C[i,0],C[i,2]),C[i,3]*.8,C[i,3]*1.35,620,960)
def livre(ry,O,p):
    D=p-O; L_=np.linalg.norm(D,axis=1); lo,ir,_=ry.intersects_location(O,D/L_[:,None],multiple_hits=False); t=np.full(len(O),1e9); t[ir]=np.linalg.norm(lo-O[ir],axis=1); return t>L_
def normais(V,F): n=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); N=np.zeros_like(V); [np.add.at(N,F[:,i],n) for i in range(3)]; return N/np.maximum(np.linalg.norm(N,axis=1),1e-12)[:,None]
N=normais(V,F); f,l,h=V.T; al=abs(l)
def liso(k,x,y,d,g,tol,borda,eixo,larg=14):                      # troca o relevo borrado por uma superficie suave, com transicao na borda
    A=lambda i:np.stack([x[i]**a*y[i]**b for a in range(g+1) for b in range(g+1-a)],1); i=np.where(k)[0]; w=np.ones(len(i))
    for _ in range(8): c=np.linalg.lstsq(A(i)*w[:,None],d[i]*w,rcond=None)[0]; r=d[i]-A(i)@c; w=1/(1+(r/2)**2)*(1+8*(borda[i]<30))
    print('liso',len(i),'desvio',np.percentile(abs(r),[50,95]).round(1)); t=np.clip(borda[i]/larg,0,1)*(abs(r)<tol); V[i]-=(r*t)[:,None]*np.asarray(eixo)[None] if np.ndim(eixo)==1 else (r*t)[:,None]*eixo[i]
top=774+.1*(-900-f); base=325+np.maximum(0,-1200-f)*.25; bd=np.minimum.reduce([f+1480,-712-f,h-base,top-h]); k=(bd>0)&(al>740)
an=k&((f<-1312)|(f>-742)|(h<345)|(bd<14)); X=lambda i:np.stack([((f[i]+1100)/400)**a*((h[i]-540)/200)**b for a in range(4) for b in range(4-a)],1); i=np.where(an)[0]; w=np.ones(len(i))
for _ in range(20): c=np.linalg.lstsq(X(i)*w[:,None],al[i]*w,rcond=None)[0]; r_=al[i]-X(i)@c; w=1/(1+(r_/1.5)**2)
print('porta',len(i),np.percentile(abs(r_),[50,90]).round(1)); i=np.where(k)[0]; d=(al[i]-X(i)@c); print('relevo do numero',np.percentile(d,[2,50,98]).round(1)); V[i,1]-=np.sign(l[i])*d*np.clip(bd[i]/22,0,1)*(abs(d)<45)
s_=(-f*.768+h*.640); d_=f*.640+h*.768; bd=np.minimum(np.minimum(s_-(340*.768+1040*.640+190),0)+1e3,480-al); ft=-340-(h-805)*380/315; k=(abs(f-ft)<70)&(h>1026)&(h<1088)&(al<475)&(N[:,0]*.64+N[:,2]*.768>.6)
liso(k,l/480,(s_-s_[k].mean())/40,d_,4,25,np.minimum(np.minimum(h-1026,1088-h),475-al)+4,np.array([.640,0,.768]))
np.savez(D+'g.npz',P=V,F=F,U=np.zeros((len(V),2)),q=q); print('inteiro',len(F))
# ---- cores: 0 escuro, 1 pintura, 2 metal, 3 lanterna, 4 farol
q=T.alisa(F,q,3); L=q@[.3,.59,.11]; ch=q[:,0]-q[:,1]; r=lambda x,a,b:(x>a)&(x<b); cl=np.ones(len(V),int); N=normais(V,F)
dentro=((V-[-1150,0,750])*N).sum(1)<0
sala=(r(f,-1500,-560)&(al<572)&r(h,228,790))|(r(f,-1500,-700)&(al<540)&r(h,228,1000))|(r(f,-1790,-640)&(al<592)&r(h,228,1112)&dentro)|(r(f,-1500,-700)&(al<500)&r(h,228,1012))|(r(f,-660,-395)&(al<592)&(h<572)&(h>225)&dentro)
sala|=r(f,-1470,-600)&(al<585)&(h>840)&(N[:,1]*l<0)&(h<1100)
import trimesh
ry=trimesh.ray.ray_pyembree.RayMeshIntersector(trimesh.Trimesh(V,F,process=False)); cx=np.where(r(f,-1800,-330)&(al<640)&r(h,220,1115))[0]; ve=np.zeros(len(V),bool)
for p in ((-1100,250,700),(-1100,-250,700),(-760,250,920),(-760,-250,920),(-1200,0,1010),(-1620,0,800),(-600,280,450),(-600,-280,450),(-1000,0,900)):      # o que se ve de dentro da cabine e interior
    d=np.array(p)-V[cx]; m=(d*N[cx]).sum(1)>0; q_=cx[m]; ve[q_]|=livre(ry,V[q_]+N[q_]*1.5,np.array(p,float))
sala&=(al<np.interp(h,[840,1065],[585,425])); sala|=ve
cl[sala]=0
cl[(al<96)&(f>-380)&(h>90)&((N[:,2]>.2)|(f>690))&((L<150)|(al<58))]=0
cl[(al<84)&(h>1085)&r(f,-1790,-690)&(N[:,2]>.3)]=0
cl[(f>480)&r(h,120,352)&(al<650)&(L<112)]=0; cl[r(al,600,900)&r(f,-605,-330)&r(h,315,705)&(L<118)]=0
cl[(f<-2650)&(h<345)&(al<760)&(L<110)]=0; cl[(f<-2640)&((h>930)|(r(al,225,345)&(((h>745)&(L<100))|(h>865))))]=0
cl[(al>640)&(h>845)&r(f,-720,-420)&((L<105)|(h>868))]=0; cl[(al>690)&(h>838)&r(f,-720,-470)]=0; cl[r(al,540,830)&r(h,845,1010)&r(f,-1770,-1430)&(L<168)&~sala]=2
import trimesh; from scipy.ndimage import binary_dilation,gaussian_filter
nn=np.array([.64,0,.768]); up=np.array([-.768,0,.64]); o0=np.array([-340,-640,805.])+nn*300-up*60; gl,gs=np.meshgrid(np.arange(256),np.arange(120),indexing='ij'); O=o0+gl[...,None]*5*np.array([0,1.,0])+gs[...,None]*5*up; ry=trimesh.ray.ray_pyembree.RayMeshIntersector(trimesh.Trimesh(V,F,process=False)); lo,ir,_=ry.intersects_location(O.reshape(-1,3),np.broadcast_to(-nn,(256*120,3)),multiple_hits=False); D_=np.full(256*120,1e9); D_[ir]=((lo-O.reshape(-1,3)[ir])@-nn); M=(D_.reshape(256,120)>375)&(abs(O[...,1])<560); M=binary_dilation(M,iterations=8); M[:,0:0]=0
topo=np.zeros_like(M); ii=np.where(M.any(1))[0]
for i in ii: j=np.where(M[i])[0].max(); topo[i,j-2:j+20]=True
M=gaussian_filter((M|topo).astype(float),2.5)>.5; p=V-o0; a=np.clip((p[:,1]/5).round().astype(int),0,255); b=np.clip((p@up/5).round().astype(int),0,119); cl[M[a,b]&(abs(p@nn+300)<110)&(N@nn>-.7)]=0; cl[r(f,-330,-180)&(al<160)&(h>770)]=0; cl[(L<75)&(h>930)&r(f,-2120,-1690)]=0
for i in (0,2):
    d=np.hypot(f-C[i,0],h-C[i,2]); cl[(d<C[i,3]*1.5)&r(al,430,930)&(((f-C[i,0])*N[:,0]+(h-C[i,2])*N[:,2]<-.35*d)|((al<760)&(abs(N[:,1])>.7)))&(L<175)&(h<C[i,2]+C[i,3]*1.25)]=0
cl[(h<70)&(N[:,2]<-.5)]=0
k=(f<-2900)&r(al,420,640)&(L<75)&(q[:,0]>q[:,2]-3)&r(h,600,800); c0=np.median(V[k&(l<0)],0); print('lanterna',c0.round(),np.percentile(V[k],[3,97],0).round()); la=(f<-2850)&((abs((al-abs(c0[1]))/92)**3.2+abs((h-c0[2])/43)**3.2)<1); cl[la]=3
k=(al<178)&(f<-3000)&r(h,520,665)&(L<125); print('placa',np.percentile(V[k],[2,98],0).round()); cl[(al<172)&(f<-3000)&r(h,*np.percentile(h[k],[3,97]))]=0
fa=r(f,380,690)&r(al,600,810)&r(h,455,610)&(ch>5); cl[fa]=4
# ---- contornos desenhados por cima da textura borrada (planta de cada vista em mm)
esp=lambda P:[(-x,y) for x,y in P]; dois=lambda c,P,*r:[(c,P,*r),(c,esp(P),*r)]; caixa=lambda x0,x1,y0,y1:[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
PRE=[(0,72),(200,77),(300,83),(400,90),(480,97),(545,103),(590,122),(612,160),(622,230),(619,322),(600,372),(560,462),(500,574),(462,642),(448,676),(436,640),(420,575),(404,551),(380,548),(300,544),(200,538),(100,536),(0,536)]
T.pinta(V,F,N,cl,((-40.64,0,1100),(0,1,0),(-.768,0,.64)),dois(1,[(0,-60),(660,-60),(660,330),(620,330),(456,690),(456,800),(0,800)],(0,1))+dois(0,PRE)+dois(0,caixa(0,85,530,800))+dois(0,caixa(0,96,-60,28))+dois(0,caixa(0,46,20,80))+dois(0,[(0,8),(122,8),(131,14),(131,26),(122,32),(0,32)]),40,veta=sala)
T.pinta(V,F,N,cl,((-40.64,0,1100),(0,1,0),(-.768,0,.64)),dois(1,[(530,-40),(660,-40),(660,140),(618,140),(600,108),(530,88)],(0,)),40)
for s_ in (1,-1):
    lat=((0,s_*1400,200),(-s_,0,0),(0,0,1)); X=lambda P,f0:[((x-f0)*s_,y) for x,y in P]      # x cresce para tras a partir de f0
    T.pinta(V,F,N,cl,lat,[(1,X([(-140,420),(250,470),(250,520),(-140,520)],-400),(0,1)),(1,X(caixa(-150,250,100,520),-400),(0,1)),(0,X([(-90,440),(150,476),(168,472),(176,458),(212,300),(206,115),(200,112),(12,108),(5,200),(-25,320),(-70,395),(-100,425)],-400))])
    T.pinta(V,F,N,cl,lat,[(1,X(caixa(540,800,640,900),-1000),(1,2)),(2,X([(562,668),(566,704),(588,734),(640,742),(690,726),(713,692),(713,676)],-1000),(1,2))],60)
    T.pinta(V,F,N,cl,lat,[(1,X(caixa(-600,-370,250,380),0),(1,4)),(4,X([(-682+0,268),(-640,300),(-600,333),(-500,349),(-416,361),(-409,350),(-420,318),(-440,290),(-478,276),(-560,272)],0))],60)
cl[cl==3]=1; T.pinta(V,F,N,cl,((-4000,0,40),(0,-1,0),(0,0,1)),dois(1,caixa(0,652,30,760),(0,1,2))+dois(1,caixa(650,800,118,760),(0,1,2))+dois(3,[(530+107*np.sign(np.cos(a))*abs(np.cos(a))**.5,676+47*np.sign(np.sin(a))*abs(np.sin(a))**.5) for a in np.linspace(0,2*np.pi,48,endpoint=False)])+dois(0,caixa(0,171,482,611))+dois(0,[(0,107),(655,107),(655,128),(636,168),(617,240),(598,293),(570,303),(0,303)]))
np.savez(D+'cor.npz',cl=cl); print(np.bincount(cl))
tab=np.array([(30,30,32),(225,222,212),(150,150,155),(150,8,8),(110,115,125)]); np.savez(D+'gc.npz',P=V,F=F,U=np.zeros((len(V),2)),q=tab[cl].astype(float))
