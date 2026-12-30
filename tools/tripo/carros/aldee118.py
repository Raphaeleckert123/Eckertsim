"""Aldee 118, passo 3: carroceria reduzida, vidros, rodas e piloto. Uso: aldee118.py <pasta de trabalho> <triangulos> <saida.glb>"""
import os,sys,numpy as np; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))); import comum as Q, math, tintas as T
from comum import *
D=sys.argv[1].rstrip('/')+'/'; alvo=int(sys.argv[2]); saida=os.path.abspath(sys.argv[3]); comeca(2.35,.42); S=.335
A=lambda n:D+n
g=np.load(D+'g2_.npz'); V0,F0=g['P'],g['F']; cl=np.load(D+'cor.npz')['cl']
# abafadores laterais: tira os calombos e guarda eixo e raio para as cintas
n=np.cross(V0[F0[:,1]]-V0[F0[:,0]],V0[F0[:,2]]-V0[F0[:,0]]); N0=np.zeros_like(V0); [np.add.at(N0,F0[:,i],n) for i in range(3)]; N0/=np.maximum(np.linalg.norm(N0,axis=1),1e-12)[:,None]; al=abs(V0[:,1])
CANO=[T.tubo(V0,N0,(cl==7)&(V0[:,1]*s>450)&(V0[:,2]>800),a,b,48.) for s,a,b in ((1,(-1500,775,945),(-2440,570,925)),(-1,(-2330,-600,930),(-2500,-600,925)))]
V,F,cor=T.corta(V0,F0,cl,10,8,22)
m=I.mat; m('livery',(.006,.015,.075),.24,0,1.); m('escuro',(.013,.013,.015),.55); m('verde',(.012,.42,.020),.35); m('branco',(.72,.72,.70),.35); m('lanterna',(.42,.008,.010),.22); m('pisca',(.75,.20,.010),.25); m('farol',(.30,.32,.34),.10,.5); m('escape',(.27,.25,.23),.42,.35); m('cinza',(.16,.17,.16),.45,.2); m('banco',(.045,.045,.05),.8)
co=corpo(V,F,cor,['escuro','livery','verde','branco','lanterna','pisca','farol','escape','cinza','banco'],alvo,plana=True)
up=np.array([-.896,0,.444]); no=np.array([.444,0,.896]); o0=np.array([-400,-700,765])+no*300-up*60
def fora(O,E): p=O-no*300; f,l=p[...,0],abs(p[...,1]); return (E>318)&(f<-376-(l/660)**2.8*218)&(l<648+(f+620)*.35)&(l<648)&(p[...,2]<1076)
m('friso',(.010,.010,.011),.45); m('inox2',(.42,.41,.39),.30,.9)
friso('friso_frente',V0,F0,((-346.24,0,711.24),(0,1,0),(-.896,0,.444)),[(0,70),(200,73),(300,83),(400,99),(490,123),(565,160),(630,207),(664,252),(668,285),(652,345),(612,480),(575,620),(552,740),(538,800),(500,836),(400,860),(250,880),(140,889),(0,893)],30.,3.)
for s_ in (1,-1): letreiro('l118_%d'%s_,co,'118',(-2.768,s_*.8,.580),.158,(0,-s_,0),(0,0,1),'branco'); letreiro('laldee_%d'%s_,co,'ALDEE',(-1.120,s_*.83,.560),.144,(0,-s_,0),(0,0,1),'branco')
letreiro('l118_t',co,'118',(-2.99,0,.600),.110,(1,0,0),(0,0,1),'branco'); letreiro('l118_c',co,'118',(.160,.548,.62),.144,(0,0,-1),(-.966,.26,0),'branco')
# cintas e suportes dos abafadores, presos na lataria
import trimesh; f_=F0[~((cl[F0]==7).any(1))]; RY=trimesh.ray.ray_pyembree.RayMeshIntersector(trimesh.Trimesh(V0,f_,process=False))
for (a,b,q),ts in zip(CANO,((.16,.46,.74),(.35,))):
    x=(b-a)/np.linalg.norm(b-a); L_=np.linalg.norm(b-a); s_=np.sign(a[1])
    for t in ts:
        c=a+(b-a)*t; r=np.interp(t,q[:,0],q[:,1]); e1=np.cross(x,[0,0,1.]); e1/=np.linalg.norm(e1); e2=np.cross(x,e1); w=np.linspace(0,2*np.pi,40,endpoint=False); An=[c+x*d+(np.cos(w)[:,None]*e1+np.sin(w)[:,None]*e2)*(r+h) for d,h in ((-13,-3),(-13,3.5),(13,3.5),(13,-3))]
        obj('cinta',[tuple(p/1000) for A_ in An for p in A_],[(i*40+j,i*40+(j+1)%40,(i+1)*40+(j+1)%40,(i+1)*40+j) for i in range(3) for j in range(40)],'inox2')
        for d in (-9,9):
            D_=np.array([0,-s_*.80,-.60]); lo,ir,_=RY.intersects_location([c+x*d+D_*(r-4)],[D_],multiple_hits=False); fim=lo[0]+D_*12 if len(lo) and np.linalg.norm(lo[0]-c)<r+260 else c+D_*(r+90); print('suporte',t,np.linalg.norm(fim-c).round(),'raio',r.round()); tube('suporte',[tuple((c+x*d+D_*(r-4))/1000),tuple(fim/1000)],.006,'inox2',10)
vidro('vidro_frente',V0,F0,(o0,(0,1,0),up,140,84),-no,10,fora,4,4)
def lado(O,E): f,h=O[...,0],O[...,2]; g=np.minimum.reduce([1047-h,h-734,f+1531,(790+(-877-f)*1.012-h)*.70,-868-f]); return (E>1400-752+(h-728)*.56+45)&(g>-6)
e=np.array([1,-1,1.])
for t,A_,B_ in (('R',V0,F0),('L',V0,F0)): ob=vidro('vidro_'+t,A_,B_,(np.array([-1570,-1400,715]),(1,0,0),(0,0,1),76,36),(0,1,0),10,lado,3); vs=ob.data.vertices; q=[v.co.x for v in vs]; (t=='L') and ([setattr(v.co,'x',-x) for v,x in zip(vs,q)],ob.data.flip_normals())
rodas(.276,.286,1.476,1.534,.225,.245,.170,('raios',8),.58)
for t,f,r in (('FL',0,.276),('FR',0,.276),('RL',-2.35,.286),('RR',-2.35,.286)): poco(t,f,r,.565,.80,.325,.15)
o=(-.845,S,.635); piloto(o,(-1.215,.345),(-1.375,.725),(-1.345,.905),(-.870,.450),(-.560,.300),cor='suit_az',vol='118')
pedais(-.545,S,.235); chaves(-.730,-.085,.085,.592,.690); C.extras([('radio',-.680,.0,.548),('fusiveis',-.682,-.36,.640),('freio',-.672,.560,.665),('luzes',-.664,-.30,.700),('extintor',-.86,-.40,chao(V0,F0,-.86,-.40))]); tube('coluna_f',[(-.70,S,.600),(-.730,S,.606)],.045,'dark',28)
for t,s in (('L',1),('R',-1)): espelho(t,(-.905,s*.880,.768),(-.87,-.49*s,0),.135,.085)
grava(saida)
