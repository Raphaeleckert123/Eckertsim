"""Aldee 118, passo 2: corta rodas, volante, haste do para-brisa e a chapa da janela direita, e marca a cor de cada lugar. Uso: aldee118_limpa.py <pasta de trabalho>"""
import numpy as np,sys,os,trimesh; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))); import tintas as T
from scipy.spatial import cKDTree; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
D=sys.argv[1].rstrip('/')+'/'; b=np.load(D+'b.npz'); V,F,C=b['V'].astype(float),b['F'].astype(int),b['C']; X=np.fromfile(D+'v.f32','f4').reshape(-1,3); X=np.c_[-X[:,1],X[:,0],X[:,2]]; X=(X-b['o'])@b['M'].T*b['k']; arv=cKDTree(X); Q=np.load(D+'cor0.npy')
cor=lambda V:Q[arv.query(V,k=2,workers=-1)[1]].mean(1)
def normais(V,F): n=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); N=np.stack([sum(np.bincount(F[:,i],n[:,j],len(V)) for i in range(3)) for j in range(3)],1); return N/np.maximum(np.linalg.norm(N,axis=1),1e-12)[:,None]
def livre(ry,O,p):
    d=p-O; L_=np.linalg.norm(d,axis=1); lo,ir,_=ry.intersects_location(O,d/L_[:,None],multiple_hits=False); t=np.full(len(O),1e9); t[ir]=np.linalg.norm(lo-O[ir],axis=1); return t>L_
r=lambda x,a,b:(x>a)&(x<b)
# ---- o que sai: rodas, volante, haste do para-brisa, chapa da janela direita
jp=lambda c:np.minimum.reduce([(1047-c[:,2]),c[:,2]-734,c[:,0]+1531,(790+(-877-c[:,0])*1.012-c[:,2])*.70,-868-c[:,0]])      # contorno da janela direita, positivo dentro
V,F=T.refina(V,F,lambda c:(c[:,1]<-540)&(c[:,1]>-770)&(abs(jp(c))<30),5.); V,F=T.refina(V,F,lambda c:(abs(c[:,1])<60)&r(c[:,0],-620,-370)&(c[:,2]>730),8.)
c=V[F].mean(1); f,l,h=c.T; al=abs(l); n=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); n/=np.maximum(np.linalg.norm(n,axis=1),1e-9)[:,None]; mata=np.zeros(len(F),bool)
for i,y0 in enumerate((585,585,585,585)): mata|=(np.hypot(f-C[i,0],h-C[i,2])<C[i,3]+7)&(l*np.sign(C[i,1])>y0)
o=np.array([-845,335,635.]); e=np.array([.965,0,-.263]); u=c-o; ax=u@e; ra=np.linalg.norm(u-ax[:,None]*e,axis=1); mata|=(ra<195)&(abs(ax)<52)|(ra<78)&r(ax,-90,112)
mata|=(al<34)&r(f,-1000,-405)&(h>762)
q=cor(c); k=(l<-560)&(jp(c)>0)&(abs(n[:,1])>.35)&(l<-600+0*l)&(abs(l-(-752+(h-728)*.56))<30); print('chapa',k.sum(),np.percentile(c[k],[0,2,98,100],0).round()); mata|=k
F=F[~mata]; i_,j_=np.unique(F,return_inverse=True); V,F=V[i_],j_.reshape(-1,3)
k=connected_components(coo_matrix((np.ones(len(F)*2),(np.r_[F[:,0],F[:,1]],np.r_[F[:,1],F[:,2]])),(len(V),)*2),False)[1]; nb=np.bincount(k[F[:,0]],minlength=k.max()+1)
for j in np.argsort(-nb)[:25]: 
    if nb[j]: print('ilha',nb[j],V[k==j].min(0).round(),V[k==j].max(0).round())
F=F[nb[k[F[:,0]]]>1500]; i_,j_=np.unique(F,return_inverse=True); V,F=V[i_],j_.reshape(-1,3)
# ---- malha mais fina so onde passa linha de cor
num=lambda c:(abs(c[:,1])>560)&((r(c[:,0],-3000,-2610)&r(c[:,2],420,720))|(r(c[:,0],-1500,-690)&r(c[:,2],440,700)))|((c[:,0]<-2870)&(abs(c[:,1])<760)&r(c[:,2],490,690))|(r(c[:,0],-120,450)&r(c[:,1],330,760)&(c[:,2]>600))
V,F=T.refina(V,F,num,6.); V,F=T.refina(V,F,lambda c:(r(c[:,2],60,260)&(abs(c[:,1])>780))|((c[:,0]>250)&(c[:,2]<560))|((c[:,0]<-2550)&(c[:,2]<520))|((c[:,0]<-2040)&(abs(c[:,1])>470)&(c[:,2]>820))|(r(c[:,0],-1100,-360)&(c[:,2]>700)&(abs(c[:,1])<720)),12.); V,F=T.refina(V,F,lambda c:(c[:,0]>560)&(abs(c[:,1])>330)&(abs(c[:,1])<690)&r(c[:,2],110,550),7.); V,F=T.refina(V,F,lambda c:c[:,2]>60,30.); print('faces',len(F))
for i in range(0,4,2): V=T.arco(V,F,(C[i,0],C[i,2]),C[i,3]*.85,C[i,3]*1.35,700,960)
q=cor(V);
# ---- cores de cada lugar
c=V[F].mean(1); F=F[~(r(c[:,0],-1235,-1160)&r(c[:,1],-60,25)&r(c[:,2],945,1020))]
k=(abs(V[:,1])<135)&r(V[:,0],-700,-364); V[k,2]=np.minimum(V[k,2],np.interp(V[k,0],[-700,-615,-585,-550,-400,-376],[738,742,735,727,727,747])); np.savez(D+'g2_.npz',P=V,F=F); N=normais(V,F); f,l,h=V.T; al=abs(l)
# cores: 0 escuro 1 azul 2 verde 3 branco 4 lanterna 5 pisca 6 farol 7 escape 8 cinza 9 banco
q=T.alisa(F,q,2); L=q@[.3,.59,.11]; cl=np.ones(len(V),int)
ry=trimesh.ray.ray_pyembree.RayMeshIntersector(trimesh.Trimesh(V,F,process=False)); cx=np.where(r(f,-2560,-370)&(al<700)&(h>95))[0]; ve=np.zeros(len(V),bool)
for p in ((-1100,300,680),(-1100,-300,680),(-800,0,640),(-1000,300,450),(-1000,-300,450),(-620,300,350),(-620,-300,350),(-1250,0,930),(-1100,330,880),(-1100,-330,880),(-1500,0,950),(-1900,0,870),(-1900,330,870),(-1900,-330,870),(-2300,0,680),(-2300,350,640),(-2300,-350,640),(-1750,0,500),(-2000,300,450),(-2000,-300,450)):
    d=np.array(p)-V[cx]; m=((d*N[cx]).sum(1)>0)&((f[cx]<-660)|(p[2]<=680)); a=cx[m]; ve[a]|=livre(ry,V[a]+N[a]*1.5,np.array(p,float))
fb=-372-(al/660)**2.8*218; ve|=(f<fb)&(f>-700)&(al<652)&(h>690)&(h<775)&(N[:,2]>-.3); ve|=r(f,-1062,-560)&(al<650+(f+620)*.35)&(h>715)&(h<1078)&(f<fb); ve|=r(f,-1130,-900)&(al<560)&r(h,1020,1082)&(N[:,0]>.25)
ve|=r(f,-1600,-600)&r(h,110,1000)&(al<np.interp(h,[700,740,1000],[760,680,560])); ve|=r(f,-2170,-1600)&r(h,110,985)&(al<480)
cx=np.where(r(f,-2560,-380)&(al<690)&r(h,95,1060)&~ve)[0]; fo=np.zeros(len(V),bool)      # frestas de dentro: o que nao se ve de fora
for p in ((3000,0,900),(1500,3000,900),(1500,-3000,900),(-1200,4000,900),(-1200,-4000,900),(-4000,3000,1200),(-4000,-3000,1200),(-5000,0,1000),(-1200,0,5000),(1500,0,2500),(-3500,0,3500),(-1200,2500,3000),(-1200,-2500,3000),(500,1500,1500),(500,-1500,1500)):
    d=np.array(p)-V[cx]; m=((d*N[cx]).sum(1)>0)&~fo[cx]; a=cx[m]; fo[a]|=livre(ry,V[a]+N[a]*1.5,np.array(p,float))
esc=np.zeros(len(V),bool); esc[cx]=~fo[cx]; ve|=esc
ve|=r(f,-2550,-2165)&(al<488)&(h<1090-(-2160-f)*.72-26)&(h>200)&~((al<152)&(h>930)&(f>-2400))
cl[ve]=0
cl[(f>fb-5)&(h>690)&(f>-640)&(al<770)]=1
cl[ve&r(l,130,570)&r(f,-1560,-965)&(h>175)&(h<960)&(f>-1450-(h-300)*.33)&~((h<330)&(f>-1000)&(N[:,2]<.2))&~((h>560)&(f>-1230))]=9
cl[(np.hypot(f+1995,l)<112)&r(h,655,745)&ve]=5; cl[r(f,-1905,-1690)&r(l,-160,62)&r(h,600,810)&ve]=8
G=q[:,1]-np.maximum(q[:,0],q[:,2]); cl[(al>770)&(h<262)&(G>28)&r(f,-2090,-240)]=2; cl[r(f,-985,-735)&(((al>800)&(h>720))|((al>872)&(h>690))|((al>758)&(h>764)))&(h<875)]=2; cl[r(f,-1000,-600)&r(al,640,801)&r(h,724,800)&(al>655+(f+620)*.1)&(cl!=2)&((h<724+(-(f+600))*.6)|(al>765))]=0
s=al; cl[(f<-2880)&r(al,362,800)&r(h,522,594)]=4; cl[(f<-2880)&r(al,362,800)&r(h,594,660)]=5; cl[(f<-2880)&r(al,362,448)&r(h,522,660)]=6; cl[(f>-2962)&(al>735)&np.isin(cl,(4,5))]=1
se=lambda x,y,a,b,e:(abs(x/a)**e+abs(y/b)**e)<1
cl[(f>560)&se(al-507,h-485,153,49,7)&(N[:,0]>.2)]=6; cl[(f>560)&se(al-590,h-310,64,42,6)]=0; cl[(f>560)&se(al-592,h-310,42,29,6)]=6
for x in (500,602): cl[(f>560)&(np.hypot(al-x,h-168)<37)]=0
k=r(h,372,425)&(f>200); fs=np.arange(200,960,20); lb=np.array([al[k&(abs(f-x)<14)].max() if (k&(abs(f-x)<14)).any() else 0 for x in fs]); print('largura',dict(zip(fs,lb.round()))); lb=np.where(lb>0,lb,lb[lb>0][-1])
cl[(f>255)&(h<345)&(al>np.interp(f,fs,lb)+7)]=0; cl[(f>250)&(h<118)]=0; cl[(f>650)&(al<262)&r(h,95,335)]=0; cl[(f>860)&(h<300)]=0
cl[(h<100)&(N[:,2]<-.4)]=0; cl[(h<92)]=0
cl[(f<-2585)&(h<424)]=0; cl[(f<-2985)&(h<440)]=0; cl[(f<-2880)&(h>1035)]=0; cl[(f<-3056)&r(h,483,1035)]=8; cl[(f<-2940)&r(h,752,1060)&(al<300)]=8; cl[(f<-2900)&(np.hypot(l,h-370)<75)]=7
for a,b_,R,f1 in (((-1500,775,945),(-2440,570,925),118,-1000),((-2060,-590,930),(-2440,-600,925),92,-2345)):
    a,b_=np.array(a,float),np.array(b_,float); t=np.clip(((V-a)@(b_-a))/((b_-a)@(b_-a)),-.02,1.1); w=V-a-t[:,None]*(b_-a); k=np.linalg.norm(w,axis=1)<R-26*np.clip(t,0,1)*(al<600); ax=((b_-a)/np.linalg.norm(b_-a)); cl[k&(f<f1)&(al>470)&(((w*N).sum(1)>.12*np.linalg.norm(w,axis=1))|(np.linalg.norm(w,axis=1)<62))&((h>850)|(al>640))&~((al<560)&(N[:,1]*l<0)&(h<900))]=7
cl[(f<-2335)&(l<-500)&(h>850)&(h<1030)]=7; cl[(cl==0)&(al>492)&(h>860)&r(f,-2345,-2030)&((N[:,1]*l>.1*al)|(N[:,2]>.35))]=1; cl[(h>1165)&(f>-2200)&(f<-2050)]=0
for i in range(4):
    d=np.hypot(f-C[i,0],h-C[i,2]); cl[(d<C[i,3]*1.5)&(l*np.sign(C[i,1])>400)&(((f-C[i,0])*N[:,0]+(h-C[i,2])*N[:,2]<-.35*d)|((al<745)&(abs(N[:,1])>.7)))&(h<C[i,2]+C[i,3]*1.3)&(cl==1)]=0
from PIL import Image,ImageDraw,ImageFont
def letra(tx):
    fo_=ImageFont.truetype('/usr/share/fonts/opentype/inter/InterDisplay-BoldItalic.otf',300); a=fo_.getbbox(tx); im=Image.new('L',(a[2]-a[0]+8,a[3]-a[1]+8)); ImageDraw.Draw(im).text((4-a[0],4-a[1]),tx,font=fo_,fill=255); return np.array(im)>127
def marca(tx,k,x,y,H):
    M=letra(tx); W=H*M.shape[1]/M.shape[0]; k=np.where(k&(abs(x)<W/2)&(abs(y)<H/2))[0]; k=k[M[((.5-y[k]/H)*M.shape[0]).astype(int)%M.shape[0],((x[k]/W+.5)*M.shape[1]).astype(int)%M.shape[1]]]; cl[k]=3; print(tx,round(W),len(k))
for s_ in (1,-1):
    k=(l*s_>640)&(N[:,1]*s_>.25)&(cl==1); marca('118',k,(f+2768)*-s_,h-580,165); marca('ALDEE',k,(f+1120)*-s_,h-560,150)
marca('118',(f<-2950)&(cl==1),-l,h-600,115); marca('118',(N[:,2]>.5)&(h>560)&(cl==1)&r(l,335,760),(l-548)*.97+(f-160)*.26,-(f-160)*.97+(l-548)*.26,150)
np.savez(D+'cor.npz',cl=cl); print(np.bincount(cl)); tab=np.array([(30,30,32),(25,45,120),(20,190,30),(235,235,235),(150,8,8),(230,110,10),(170,175,180),(140,130,120),(95,100,95),(75,75,80)])
np.savez(D+'gc.npz',P=V,F=F,U=np.zeros((len(V),2)),q=tab[cl].astype(float))
