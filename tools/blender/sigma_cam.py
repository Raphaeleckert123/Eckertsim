"""Sete fotos do Sigma G5 (no 12 em Tarumã, 2023; no 121 nas Mil Milhas de 2024, mesma carroceria) resolvidas de uma vez: camera de cada foto, pontos do carro (um lado espelhado no outro), bitolas, aro e esterco.
Saida em dados_sigma/cam.npy, na unidade "entre-eixos = 2900"; S_ passa para mm (docs/sigma_medidas.md). cam_cima.npy e a oitava foto, de cima, resolvida depois por pontos ja medidos.
Pixels tirados das fotos abertas em tela cheia (tamanho em TAM). As fotos ficam fora do repositorio: enderecos no mesmo documento. Uso: python sigma_cam.py -> refaz a conta e mostra o residuo."""
import os
import numpy as np
from scipy.optimize import least_squares
F={
'l1':((934,122.6),dict(MTL=(629,27),MTR=(606,29),MBL=(629,58),MBR=(605,59),GTL=(584,115),GBL=(583,172),DAL=(635,171),DBL=(766,166),DCL=(757,107),FSL=(749,277),FXL=(749,291),FAL=(601,366),FCL=(634,365),BFL=(818,184),BTL=(1022,172),TSL=(1073,330),RSL=(1115,292),LTL=(1139,220),TUL=(1465,178),TLL=(1465,196),TPL=(1473,298),E1L=(1422,90),E2L=(1541,69),E3L=(1537,119),E4L=(1422,113),E1R=(1147,78),E4R=(1147,95),E2R=(1266,57),SPR=(0,347)),
  dict(f=(432,573,219,371),r=(1235,1368,181,329))),
'l2':((806,112.6),dict(MTL=(625,24),MBL=(617,72),GTL=(513,124),GBL=(492,180),DAL=(536,188),DBL=(676,198),DCL=(676,138),FSL=(535,328),FXL=(535,341),FAL=(378,392),FCL=(413,394),BFL=(721,223),BTL=(979,231),TSL=(901,417),RSL=(919,393),LTL=(945,327),TUL=(1309,329),TLL=(1309,345),TPL=(1305,447),E1L=(1259,243),E2L=(1392,236),E3L=(1387,284),E4L=(1262,270),E1R=(1407,93),E2R=(1537,87),SPL=(15,350),ViL=(266,180),VoL=(249,202),WoL=(345,211),WiL=(365,194)),
  dict(f=(215,355,241,384),r=(1051,1196,311,456))),
'l3':((729,129),dict(MTL=(607,20),MBL=(603,53),GTL=(525,131),GBL=(503,189),DAL=(556,190),DBL=(702,183),DCL=(700,118),FSL=(618,341),FXL=(618,353),FAL=(441,425),FCL=(480,425),BFL=(760,211),BTL=(1000,195),TSL=(997,395),RSL=(1037,371),LTL=(1071,305),TUL=(1442,266),TLL=(1442,283),E1L=(1407,181),E2L=(1538,165),E3L=(1531,214),E4L=(1407,203),E1R=(1208,43),E2R=(1313,33),E4R=(1208,55),ViL=(286,213),VoL=(281,235),WiL=(389,219),WoL=(385,236)),
  dict(f=(249,411,271,425),r=(1172,1326,265,415))),
'sen':((814.6,439.5),dict(MTL=(766,37),MTR=(711,33),MBL=(767,77),MBR=(707,72),GTL=(790,133),GBL=(786,200),DAL=(832,201),FSL=(1024,346),FXL=(1024,362),FAL=(915,447),FCL=(940,447),TSL=(1204,428),LTL=(1281,310),TUL=(1470,286),TLL=(1470,303),TPL=(1465,420),E1L=(1456,190),E2L=(1520,168),E3L=(1517,225),E4L=(1455,220),SPR=(30,382),POL=(424,377),POR=(320,373),HLL=(657,332),HLR=(168,290),HTL=(752,262),NWC=(345,299)),
  dict(f=(815,909,245,446),r=(1335,1409,276,449))),
'cov':((771.5,390.6),dict(MTR=(742,22),MTL=(861,25),MBR=(741,92),MBL=(862,98),GBL=(1063,316),GBR=(556,302),POR=(764,632),POL=(986,641),HLL=(1361,543),HLR=(380,508),HTL=(1423,418),HTR=(297,372),SPR=(232,686),SPL=(1510,727),NWC=(890,518),WCC=(835,293)),{}),
'fre':((671.5,447),dict(MTR=(612,27),MTL=(703,27),MBR=(609,72),MBL=(707,72),GBL=(868,291),GBR=(453,288),POR=(573,697),POL=(780,697),HLL=(1131,566),HLR=(220,574),HTL=(1185,430),HTR=(155,435),SPR=(65,783),SPL=(1281,773),NWC=(672,603),WCC=(661,300),ViL=(1060,317),VoL=(1168,326),WiL=(1046,293),WoL=(1155,293),ViR=(285,325),VoR=(172,327),WiR=(290,304),WoR=(187,303)),{}),
'rea':((671.5,447),dict(TUR=(953,416),TLR=(958,464),TPR=(975,795),E1R=(999,180),E4R=(1001,216),E2R=(917,2)),
  dict(r=(1037,1103,440,835),f=(1275,1311,562,803)))}
N=list(F); PT=sorted({k[:-1] for n in N for k in F[n][1]}); iP={k:i for i,k in enumerate(PT)}
P0=dict(MT=(-1180,100,1100),MB=(-1180,110,1010),GT=(-1050,480,900),GB=(-900,560,700),DA=(-1080,600,700),DB=(-1560,600,720),DC=(-1540,520,920),FS=(-870,900,400),FX=(-870,900,350),FA=(-360,930,90),FC=(-470,930,90),BF=(-1740,560,680),BT=(-2450,500,720),TS=(-2020,900,180),RS=(-2180,900,280),LT=(-2270,900,500),TU=(-3480,880,560),TL=(-3480,880,500),TP=(-3480,880,120),E1=(-3300,880,880),E2=(-3740,880,960),E3=(-3730,880,780),E4=(-3300,880,800),SP=(900,980,60),Vi=(80,650,690),Vo=(100,850,650),Wi=(-280,650,700),Wo=(-270,850,660),PO=(980,230,130),HL=(720,790,360),HT=(520,860,560),NW=(980,0,330),WC=(-440,0,700))
def rod(w):
    t=np.linalg.norm(w)+1e-12; k=w/t; K=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]]); return np.eye(3)+np.sin(t)*K+(1-np.cos(t))*K@K
C0=np.array([-1400,0,300.]); WB0=2900.; S={'L':1.,'R':-1.,'C':0.}
def proj(c,X,o): q=(X-C0)@rod(c[:3]).T+np.array([c[3],c[4],np.exp(c[5])]); return np.array(o)+np.exp(c[6])*q[...,:2]/q[...,2:3]
def olha(az,el,rol):
    a,e=np.radians(az),np.radians(el); v=np.array([np.cos(e)*np.cos(a),np.cos(e)*np.sin(a),np.sin(e)]); z=-v; x=np.cross(z,[0,0,1]); x/=np.linalg.norm(x); y=np.cross(z,x); M=np.array([x,y,z]); r=np.radians(rol); return np.array([[np.cos(r),-np.sin(r),0],[np.sin(r),np.cos(r),0],[0,0,1]])@M
def rv(M):
    from scipy.spatial.transform import Rotation as Q; return Q.from_matrix(M).as_rotvec()
# azimute (0 = de frente, +90 = lado esquerdo), altura, giro, distancia, foco
ch={'l1':(68,5,2,30000,10000),'l2':(105,14,-2,30000,10000),'l3':(92,14,0,25000,8000),'sen':(48,5,-3,25000,9000),'cov':(-8,10,-3,14000,5000),'fre':(0,20,0,7000,2200),'rea':(-165,2,0,4000,2000)}
np_=len(PT)*3
def separa(x): return x[:np_].reshape(-1,3),x[np_:np_+4],x[np_+4:].reshape(len(N),8)
def circ(c,yaw,R,m=48):
    t=np.linspace(0,2*np.pi,m,endpoint=False); u=np.array([np.cos(yaw),np.sin(yaw),0]); return c+R*(np.cos(t)[:,None]*u+np.sin(t)[:,None]*np.array([0,0,1.]))
def erros(x,prior=True):
    P,G,CM=separa(x); o=[]; nm=[]
    for i,n in enumerate(N):
        oo,pt,rd=F[n]; c=CM[i][:7]
        for k,q in pt.items(): X=P[iP[k[:-1]]]*np.array([1,S[k[-1]],1]); o+=list(proj(c,X,oo)-q); nm+=[(n,k)]*2
        sd=-1 if n=='rea' else 1
        for w,b in rd.items():
            ct=np.array([0,sd*G[0],0]) if w=='f' else np.array([-WB0,sd*G[1],G[3]]); q=proj(c,circ(ct,CM[i][7] if w=='f' else 0,G[2]),oo)
            for a,b_ in zip((q[:,0].min(),q[:,0].max(),q[:,1].min(),q[:,1].max()),b): o.append((a-b_)*1.5); nm.append((n,'aro_'+w))
    if prior:
        for i,n in enumerate(N): o+=[(CM[i][6]-np.log(ch[n][4]))*2,CM[i][7]*15]
        for a,b in (('E1','E4'),('E1','E2'),('E1','E3'),('TU','TL'),('MT','MB')): o.append((P[iP[a]][1]-P[iP[b]][1])/8)
        o.append((G[3])/4)
    return np.array(o),nm
def x_ini(): return np.r_[np.array([P0[k] for k in PT],float).ravel(),[880,880,235,0],np.concatenate([np.r_[rv(olha(*ch[n][:3])),0,0,np.log(ch[n][3]),np.log(ch[n][4]),0] for n in N])]
sc=np.r_[np.full(np_,50.),[50,50,10,20],np.tile([.05,.05,.05,100,100,.1,.1,.05],len(N))]
def ajusta(x=None,fs=(60,15,4),fora=()):
    x=x_ini() if x is None else x; g={n:dict(F[n][1]) for n in N}
    for n,k in fora: F[n][1].pop(k)
    for f in fs: r=least_squares(lambda x:erros(x)[0],x,loss='soft_l1',f_scale=f,max_nfev=300,x_scale=sc); x=r.x
    for n in N: F[n][1].clear(); F[n][1].update(g[n])
    return x,r
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'dados_sigma'); ARQ=os.path.join(D,'cam.npy'); S_=.993; CH=305.
TAM={'l1':(1565,409),'l2':(1565,486),'l3':(1565,456),'sen':(1565,493),'cov':(1543,781),'fre':(1343,894),'rea':(1343,894),'top':(1343,894)}
_c={}
def camera(n):
    """Origem em mm (f, l, z do chao), eixos (direita, baixo, frente), foco em px e centro da foto."""
    if n not in _c:
        if n=='top': t=np.load(os.path.join(D,'cam_cima.npy')); _c[n]=(t[:3],t[3:12].reshape(3,3),t[12],(671.5,447))
        else: c=separa(np.load(ARQ))[2][N.index(n)]; M=rod(c[:3]); _c[n]=((-M.T@np.array([c[3],c[4],np.exp(c[5])])+C0)*S_+[0,0,CH],M,np.exp(c[6]),F[n][0])
    return _c[n]
def px(n,P):
    """mm -> pixel da foto n."""
    o,M,f,c=camera(n); q=(np.atleast_2d(np.asarray(P,float))-o)@M.T; return np.array(c)+f*q[:,:2]/q[:,2:3]
def em(n,p,eixo,v):
    """Pixel -> mm, dado o valor v da coordenada 'f', 'l' ou 'z'."""
    o,M,f,c=camera(n); d=M.T@np.array([(p[0]-c[0])/f,(p[1]-c[1])/f,1.]); k='flz'.index(eixo); return o+d*(v-o[k])/d[k]
def tri(O,x0=(-1000,700,500)):
    """Ponto 3D visto em varias fotos {nome: pixel}; '-' depois do nome = o ponto espelhado, do lado direito. Devolve o ponto e o residuo em px por foto."""
    fn=lambda X:np.concatenate([px(n.strip('-'),X*[1,-1 if '-' in n else 1,1])[0]-q for n,q in O.items()]); r=least_squares(fn,x0,loss='soft_l1',f_scale=3); return r.x,np.abs(r.fun).reshape(-1,2).max(1)
if __name__=='__main__':
    x,r=ajusta(); e,nm=erros(x); P,G,CM=separa(x); print('G',G.round(1),r.cost)
    J=r.jac; C=np.linalg.pinv(J.T@J)*2*r.cost/max(1,J.shape[0]-J.shape[1]); sd=np.sqrt(np.diag(C))[:np_].reshape(-1,3)
    for k in PT: print(k,P[iP[k]].round(0),'+-',sd[iP[k]].round(0))
    for i,n in enumerate(N):
        m=[abs(a) for a,b in zip(e,nm) if b[0]==n]; print(n,'px medio %.1f max %.1f'%(np.mean(m),max(m)),'dist %.1f foco %.0f est %.1f'%(np.exp(CM[i][5])/1000,np.exp(CM[i][6]),np.degrees(CM[i][7]))); print('  ',' '.join('%s:%.0f'%(b[1],a) for a,b in zip(e,nm) if b[0]==n and abs(a)>5))
    os.makedirs(D,exist_ok=True); np.save(ARQ,x)
