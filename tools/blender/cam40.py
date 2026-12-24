# Camera das 4 fotos do MC40 resolvida junto com os pontos 3D. Regua: pneu 650 mm. Eixos: f a frente do eixo dianteiro, r para a direita, z para cima (mm)
import numpy as np
from scipy.optimize import least_squares
F={'lado22':(512,384,dict(RH=(238,383),FH=(655,434),RT=(231,328),RB=(250,434),FT=(650,376),FB=(665,501),WRL=(378,325),WFL=(529,336),WRT=(387,274),WFT=(485,272),EN1=(72,258),EF1=(286,226))),
 'tras22':(512,384,dict(RH=(593,512),FH=(909,383),RT=(618,430),RB=(575,598),FT=(920,325),FB=(897,434),WRL=(716,352),WFL=(820,329),WRT=(666,294),WFT=(734,271),EN1=(232,405),EF1=(47,268))),
 'lado26':(640,426,dict(RH=(334,518),FH=(764,532),RT=(333,462),RB=(334,580),FT=(763,474),FB=(764,590),WRL=(500,456),WFL=(645,457),WRT=(501,411),WFT=(590,409),EN1=(140,397),EF1=(262,398))),
 'frente26':(640,426,dict(RH=(153,540),FH=(288,582),RT=(152,457),RB=(155,627),FT=(283,502),FB=(297,662),PBR=(316,457),PBL=(720,455),PTR=(362,378),PTL=(620,372)))}
N=list(F)
def pts(p):
    wb,tf,tr,WR,WF,WT,WU,E,PB,PT=p[0],p[1],p[2],p[3:6],p[6:9],p[9:12],p[12:15],p[15:18],p[18:21],p[21:24]; m=np.array([1,-1,1]); y=lambda f,r,z:np.array([f,r,z],float)
    return dict(RH=y(-wb,tr,325),FH=y(0,tf,325),RT=y(-wb,tr,650),RB=y(-wb,tr,0),FT=y(0,tf,650),FB=y(0,tf,0),WRL=WR,WFL=WF,WRT=WT,WFT=WU,EN1=E,EF1=E*m,PBR=PB,PBL=PB*m,PTR=PT,PTL=PT*m)
def R(w):
    t=np.linalg.norm(w)+1e-12; k=w/t; K=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]]); return np.eye(3)+np.sin(t)*K+(1-np.cos(t))*K@K
def proj(c,X,o): q=R(c[:3])@(X-np.array([-1200,0,400]))+np.array([c[3],c[4],np.exp(c[5])]); return np.array(o)+np.exp(c[6])*q[...,:2]/q[...,2:3]
def olha(az,el,d,foc):
    a,e=np.radians(az),np.radians(el); v=np.array([np.cos(e)*np.cos(a),np.cos(e)*np.sin(a),np.sin(e)]); z=-v; x=np.cross([0,0,1],z)*1.; x/=np.linalg.norm(x); s=-1; x=np.cross(z,[0,0,1]); x/=np.linalg.norm(x); y=np.cross(z,x); M=np.array([x,y,z]); return M,d,foc
def rv(M): t=np.arccos(np.clip((np.trace(M)-1)/2,-1,1)); return t/(2*np.sin(t)+1e-12)*np.array([M[2,1]-M[1,2],M[0,2]-M[2,0],M[1,0]-M[0,1]])
P0=np.r_[2450,830,830,[-1650,650,760],[-800,700,760],[-1600,520,1000],[-1150,520,1000],[-3300,900,1000],[-450,650,750],[-1100,480,1020]]
# eixo r para a direita: base (f,r,z) e canhota; troca r->-r dentro da projecao
S=np.array([1,-1,1])
ch={'lado22':(-70,12,6000,750),'tras22':(-140,20,5000,750),'lado26':(-75,4,40000,7500),'frente26':(-22,7,40000,9000)}
c0=[]
for n in N:
    az,el,d,fo=ch[n]; M,_,_=olha(az,el,d,fo); c0.append(np.r_[rv(M),0,0,np.log(d),np.log(fo)])
x0=np.r_[P0,np.concatenate(c0)]
def res(x):
    P=pts(x[:24]); o=[]
    for i,n in enumerate(N):
        cx,cy,d=F[n]; c=x[24+7*i:31+7*i]
        for k,q in d.items(): w=1. if k[1]=='H' else .6; o+=list(w*(np.array([0,1]) if k in('RT','RB','FT','FB') else 1)*(proj(c,P[k]*S,(cx,cy))-q)*(1 if cx<600 else .8))
        o.append((c[6]-np.log(ch[n][3]))*(60 if cx<600 else 6))
    o+=list((x[1:3]-830)/60); return np.array(o)
if __name__=='__main__':
    sc=np.r_[np.full(24,50.),np.tile([.05,.05,.05,100,100,.05,.05],4)]; r0=res(x0); print('inicio',np.abs(r0).max()); r=least_squares(res,x0,loss='soft_l1',f_scale=3,max_nfev=250,x_scale=sc); x=r.x; P=pts(x[:24]); print('custo',r.cost); print('entre-eixos %.0f  meia bitola (face de fora) %.0f %.0f'%tuple(x[:3]))
    for k in('WRL','WFL','WRT','WFT','EN1','PBR','PTR'): print(k,np.round(P[k]))
    for i,n in enumerate(N):
        c=x[24+7*i:31+7*i]; cx,cy,d=F[n]; e=[np.linalg.norm(proj(c,P[k]*S,(cx,cy))-q) for k,q in d.items()]; print('   ',' '.join('%s:%.0f,%.0f'%(k,*(proj(c,P[k]*S,(cx,cy))-q)) for k,q in d.items())); print(n,'erro px medio %.1f max %.1f'%(np.mean(e),max(e)),'dist %.1f m foco %.0f'%(np.exp(c[5])/1000,np.exp(c[6])))
    J=r.jac; s=np.sqrt(np.diag(np.linalg.pinv(J.T@J))*2*r.cost/max(1,len(r.fun)-len(x)))*1; print('incerteza entre-eixos %.0f, bitolas %.0f %.0f'%tuple(s[:3]))
    np.save('build/tmp/cam40.npy',x)
