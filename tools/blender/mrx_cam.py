"""Seis fotos do MRX 28 de 2009 resolvidas de uma vez: posicao, giro e lente de cada camera, pontos do carro (um lado espelhado no outro), bitolas, aro e esterco.
Saida em dados_mrx/cam.npy, na unidade "entre-eixos = 2400"; S passa para mm (ver docs/mrx_medidas.md). As fotos ficam fora do repositorio: enderecos no mesmo documento.
Pixels tirados das fotos abertas em tela cheia (tamanho em TAM). Uso: python mrx_cam.py -> refaz a conta e mostra o residuo."""
import os
import numpy as np
from scipy.optimize import least_squares
# obs: nome -> (u,v); sufixo L/R = lado do carro
F={'lado':((783,149),dict(NBL=(62,217),MIL=(524,156),MIR=(539,133),FIL=(852,198),SCL=(998,205),SPL=(882,271),SQL=(865,392),SIL=(376,334),SJL=(1076,436),AFL=(203,305),PFL=(1430,194),PRL=(1520,197),RCL=(1380,432),RFL=(1271,446),TSL=(1395,342),PFR=(1410,158)),
   dict(f=(None,None,None,None,296,244),r=(None,None,None,None,1181,369))),
 'frente':((769,390),dict(NBR=(940,530),NBL=(1056,530),TPR=(561,581),TPL=(1391,603),CSL=(1490,626),MIR=(580,258),MIL=(1112,272),SCR=(288,215),SCL=(1069,229),SPR=(228,335),SQR=(226,563),SIR=(383,604),SJR=(150,577),AFR=(427,592),WLR=(86,89),WLL=(1000,104),PFL=(999,92),PRL=(971,75),PFR=(85,66),PRR=(58,56),XAR=(818,111),XBL=(898,110)),
   dict(f=(392,432,350,567,None,None),r=(118,155,327,531,None,None))),
 'tq':((763,394),dict(NBR=(574,570),NBL=(660,560),TPR=(338,645),TPL=(923,570),CSR=(281,666),MIR=(524,377),MIL=(896,322),SCL=(1095,250),SCR=(548,327),FIL=(980,290),SPL=(1140,342),SQL=(1168,498),SIL=(1060,560),SJL=(1224,490),AFL=(1020,563),WLR=(592,222),WLL=(1225,131),PFL=(1226,117),PRL=(1243,104),XAR=(821,215),XBL=(877,206)),
   dict(f=(1006,1043,378,529,None,None),r=(1210,1240,320,450,None,None))),
 'tqb':((763,394),dict(NBR=(388,540),NBL=(463,531),TPR=(197,625),TPL=(717,521),MIR=(462,328),MIL=(795,258),SCL=(1112,145),FIL=(962,204),SPL=(1126,236),SQL=(1155,389),SIL=(928,478),SJL=(1282,360),AFL=(843,497),WLR=(767,125),WLL=(1333,16),RFL=(1348,312),XAR=(811,135),XBL=(859,122)),
   dict(f=(815,902,323,473,None,None),r=(1263,1330,187,330,None,None))),
 'tqc':((784,303),dict(NBR=(381,557),NBL=(463,549),TPR=(153,646),TPL=(748,553),CSR=(85,670),MIR=(447,349),SCL=(1159,205),SCR=(595,300),SPL=(1180,299),SQL=(1200,470),AFL=(884,538),WLR=(743,196),WLL=(1395,92),PFL=(1397,62),PRL=(1438,49),RCL=(1426,382),RFL=(1394,421),TSL=(1416,265)),
   dict(f=(865,938,344,524,None,None))),
 'det':((763,394),dict(TPL=(243,775),MIR=(450,431),MIL=(668,391),FIL=(1083,281),SCL=(1325,218),SPL=(1248,353),SQL=(1288,538),SIL=(664,699),AFL=(442,737),XAR=(958,192),XBL=(984,178)),
   dict(f=(424,597,516,702,None,None)))}
N=list(F); PT=sorted({k[:-1] for n in N for k,v in F[n][1].items() if v is not None}); iP={k:i for i,k in enumerate(PT)}
def rod(w):
    t=np.linalg.norm(w)+1e-12; k=w/t; K=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]]); return np.eye(3)+np.sin(t)*K+(1-np.cos(t))*K@K
C0=np.array([-1100,0,300.])
def proj(c,X,o): q=(X-C0)@rod(c[:3]).T+np.array([c[3],c[4],np.exp(c[5])]); return np.array(o)+np.exp(c[6])*q[...,:2]/q[...,2:3]
def olha(az,el,rol):
    a,e=np.radians(az),np.radians(el); v=np.array([np.cos(e)*np.cos(a),np.cos(e)*np.sin(a),np.sin(e)]); z=-v; x=np.cross(z,[0,0,1]); x/=np.linalg.norm(x); y=np.cross(z,x); M=np.array([x,y,z]); r=np.radians(rol); return np.array([[np.cos(r),-np.sin(r),0],[np.sin(r),np.cos(r),0],[0,0,1]])@M
def rv(M):
    from scipy.spatial.transform import Rotation as Q; return Q.from_matrix(M).as_rotvec()
# eixos (f,l,z): x=cross(z,up). az = azimute da camera (0 = frente, +90 = lado esquerdo)
ch={'lado':(88,6,8,18000,8000),'frente':(-14,7,2,16000,7000),'tq':(30,8,-10,16000,7000),'tqb':(38,9,-17,14000,7000),'tqc':(32,6,-11,14000,7000),'det':(60,4,-14,14000,7000)}
P0=dict(NB=(950,130,330),MI=(-560,480,700),FI=(-1500,330,650),SC=(-1900,600,750),SP=(-1600,850,520),SQ=(-1640,850,130),SI=(-260,860,60),SJ=(-2100,860,60),AF=(240,880,80),PF=(-2950,850,800),PR=(-3100,850,850),RF=(-2650,850,0),TS=(-2850,850,300),XA=(-1500,200,750),XB=(-1500,150,750),RC=(-2800,930,220),TP=(560,760,110),CS=(600,980,70),WL=(-2900,950,900))
WB0=2400.
np_=len(PT)*3
def separa(x): return x[:np_].reshape(-1,3),x[np_:np_+8],x[np_+8:].reshape(len(N),8)
# globais: tf (face do aro), tr, R aro, dz traseiro, camber nao
def circ(c,yaw,R,sd,m=48):
    t=np.linspace(0,2*np.pi,m,endpoint=False); u=np.array([np.cos(yaw),np.sin(yaw),0]); return c+R*(np.cos(t)[:,None]*u+np.sin(t)[:,None]*np.array([0,0,1.]))
S={'L':1.,'R':-1.}
def erros(x,prior=True):
    P,G,CM=separa(x); o=[]; nomes=[]
    for i,n in enumerate(N):
        oo,pt,rd=F[n]; c=CM[i][:7]
        for k,q in pt.items():
            if q is None: continue
            X=P[iP[k[:-1]]]*np.array([1,S[k[-1]],1]); e=proj(c,X,oo)-q; o+=list(e); nomes+=[(n,k)]*2
        sd=-1 if n=='frente' else 1
        for w,b in rd.items():
            ctr=np.array([0,sd*G[0],0]) if w=='f' else np.array([-WB0,sd*G[1],G[3]]); q=proj(c,circ(ctr,CM[i][7] if w=='f' else 0,G[2],sd),oo); cc=proj(c,ctr,oo)
            pr=(q[:,0].min(),q[:,0].max(),q[:,1].min(),q[:,1].max(),cc[0],cc[1])
            for a,b_ in zip(pr,b):
                if b_ is not None: o.append(a-b_); nomes.append((n,'aro_'+w))
    if prior:
        for i,n in enumerate(N): o+=[(CM[i][6]-np.log(ch[n][4]))*3,CM[i][7]*20]
        
        k=iP['SI'];j=iP['SJ']; o+=[(P[k][1]-P[j][1])/10,(P[k][2]+197)/4,(P[j][2]+200)/4,(G[3]-6)/2]
    return np.array(o),nomes
def x_ini():
    return np.r_[np.array([P0[k] for k in PT],float).ravel(),[820,820,205,0,0,0,0,0],np.concatenate([np.r_[rv(olha(*ch[n][:3])),0,0,np.log(ch[n][3]),np.log(ch[n][4]),0] for n in N])]
def ajusta(fora=(),fsv=(60,15,4),x=None):
    global F
    x=x_ini() if x is None else x; sc=np.r_[np.full(np_,50.),[50,50,10,20,1,1,1,1],np.tile([.05,.05,.05,100,100,.1,.1,.05],len(N))]; g={n:dict(F[n][1]) for n in N}
    for n,k in fora: F[n][1].pop(k)
    for fs in fsv: r=least_squares(lambda x:erros(x)[0],x,loss='soft_l1',f_scale=fs,max_nfev=150,x_scale=sc); x=r.x
    for n in N: F[n][1].clear(); F[n][1].update(g[n])
    return x
ARQ=os.path.join(os.path.dirname(os.path.abspath(__file__)),'dados_mrx','cam.npy'); S_=1.15; CH=219.
TAM={'lado':(1565,548),'frente':(1538,781),'tq':(1527,789),'tqb':(1527,789),'tqc':(1565,730),'det':(1527,789)}
FOTO=dict(lado='lado09.png',frente='frente09.png',tq='tq_site.jpg',tqb='tqb09.png',tqc='tqc09.png',det='det09.png')     # nomes na pasta de fotos; tq e a versao do site do fabricante, com enquadramento proprio
def camera(n):
    """Origem em mm (f, l, z do chao), eixos (direita, baixo, frente), foco em px e centro da foto."""
    c=separa(np.load(ARQ))[2][N.index(n)]; M=rod(c[:3]); o=-M.T@np.array([c[3],c[4],np.exp(c[5])])+C0; return (o+[0,0,CH])*S_,M,np.exp(c[6]),F[n][0]
def px(n,P):
    """mm -> pixel da foto n."""
    o,M,f,c=camera(n); q=(np.atleast_2d(P)-o)@M.T; return np.array(c)+f*q[:,:2]/q[:,2:3]
def em(n,p,eixo,v):
    """Pixel -> mm, dado o valor v da coordenada 'f', 'l' ou 'z'."""
    o,M,f,c=camera(n); d=M.T@np.array([(p[0]-c[0])/f,(p[1]-c[1])/f,1.]); k='flz'.index(eixo); return o+d*(v-o[k])/d[k]
if __name__=='__main__':
    x=x_ini(); sc=np.r_[np.full(np_,50.),[50,50,10,20,1,1,1,1],np.tile([.05,.05,.05,100,100,.1,.1,.05],len(N))]
    for n in N: # translada para centrar
        pass
    for fs in (60,15,4):
        r=least_squares(lambda x:erros(x)[0],x,loss='soft_l1',f_scale=fs,max_nfev=400,x_scale=sc); x=r.x
        print(fs,r.cost)
    e,nm=erros(x); e=e[:len(nm)]
    P,G,CM=separa(x); print('G',G[:4].round(1))
    for k in PT: print(k,P[iP[k]].round(0))
    for i,n in enumerate(N):
        m=[abs(a) for a,b in zip(e,nm) if b[0]==n]; print(n,'px medio %.1f max %.1f'%(np.mean(m),max(m)),'dist %.1f foco %.0f est %.1f'%(np.exp(CM[i][5])/1000,np.exp(CM[i][6]),np.degrees(CM[i][7])))
        print('  ',' '.join('%s:%.0f'%(b[1],a) for a,b in zip(e,nm) if b[0]==n and abs(a)>4))
    np.save(ARQ,x); print()

    J=r.jac; s2=2*r.cost/max(1,J.shape[0]-J.shape[1]); C=np.linalg.pinv(J.T@J)*s2*1.; sd=np.sqrt(np.diag(C)); print('sd G',sd[np_:np_+4].round(1)); 
    for k in PT: print(k,sd[:np_].reshape(-1,3)[iP[k]].round(0),end=' ')
