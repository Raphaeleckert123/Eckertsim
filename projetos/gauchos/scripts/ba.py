"""ba.py: resolve juntos os pontos 3D (simetricos) e as cameras das fotos; depois compara com o bruto do Tripo"""
import numpy as np,sys
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Rt
def resolve(ob,ini,cam0,centro,pr={},wb=None,fixos=None):
    nm=list(ini);ix={k:i for i,k in enumerate(nm)};X0=np.array([ini[k] for k in nm],float);nc=len(cam0)
    def un(p):return p[7*nc:].reshape(-1,3)*1000,p[:7*nc].reshape(nc,7)
    def pj(c,P,i=0):
        Q=Rt.from_rotvec(c[:3]).apply(P/1000)+c[3:6]*np.array([1,1,10]);return Q[:,:2]/Q[:,2:]*c[6]*1000+(centro[i] if np.ndim(centro)>1 else centro)
    def r(p,out=False):
        X,C=un(p);R=[]
        for i,o in enumerate(ob):
            P=np.array([X[ix[k]]*[1,s,1] for k,s,_,_ in o]);R.append(pj(C[i],P,i)-np.array([(a,b) for *_,a,b in o]))
        if out:return R
        e=[(X-X0).ravel()/250]                                   # prior fraco no bruto
        for k,q in pr.items():
            for a,v,w in (q if isinstance(q,list) else [q]):e.append([(X[ix[k]][a]-v)/w])
        return np.r_[np.concatenate(R).ravel(),np.concatenate(e)]
    p0=np.r_[np.array(cam0).ravel(),X0.ravel()/1000];o=least_squares(r,p0,loss='soft_l1',f_scale=3,max_nfev=2000,x_scale='jac');X,C=un(o.x)
    return nm,X,C,r(o.x,True),o.cost
def cam(yaw,pit,dist,f,alvo):   # yaw do observador a partir da frente (+ = esquerda do carro)
    y,t=np.radians(yaw),np.radians(pit);u=np.array([np.cos(t)*np.cos(y),np.cos(t)*np.sin(y),np.sin(t)]);d=-u;rr=np.cross(d,[0,0,1]);rr/=np.linalg.norm(rr);b=np.cross(d,rr);R=np.array([rr,b,d]);t_=-R@(np.array(alvo)/1000+u*dist);return np.r_[Rt.from_matrix(R).as_rotvec(),t_/np.array([1,1,10]),f]
