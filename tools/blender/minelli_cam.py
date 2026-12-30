"""Camera da foto 3/4 traseira do Minelli M3 pelos aros aro 13 (raio do labio 179 mm). f a frente do eixo TRASEIRO, l esquerda, z cima."""
import numpy as np
C=lambda P,z,o:np.array(P,float)/z+np.array(o,float)
RL=C([(250,275),(330,360),(385,440),(430,530),(452,620),(440,690),(370,755),(300,735),(230,680),(160,590),(100,470),(82,370),(100,295),(170,258)],2.6,(380,590))
RR=C([(280,248),(360,265),(440,320),(500,400),(532,480),(537,540),(520,610),(480,665),(410,688),(330,675),(155,320),(190,282)],3.1,(850,310))
FR=C([(90,250),(120,205),(170,190),(230,203),(280,245),(320,300),(350,360),(370,420),(378,455)],4,(255,0))
R0=.179
def rot(w):
    a=np.linalg.norm(w)+1e-12;k=w/a;K=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]]);return np.eye(3)+np.sin(a)*K+(1-np.cos(a))*K@K
def proj(p,X): f=p[0]*1000;q=(X-p[4:7])@rot(p[1:4]).T@BASE.T;return np.stack([646+f*q[:,0]/q[:,2],PY+f*q[:,1]/q[:,2]],1)
PY=484.
c0=np.array([-1.8,1.6,1.9]);d=np.array([1.2,-.3,.2])-c0;d/=np.linalg.norm(d);r=np.cross(d,[0,0,1]);r/=np.linalg.norm(r);BASE=np.array([r,np.cross(d,r),d])
t=np.linspace(0,2*np.pi,120,endpoint=False)
def aro(f,l,z,s=0,cam=0): e=np.array([np.cos(s),np.sin(s),0]);u=np.array([-np.sin(s)*np.sin(cam),np.cos(s)*np.sin(cam),np.cos(cam)]);return np.array([f,l,z])+R0*(np.cos(t)[:,None]*e+np.sin(t)[:,None]*u)
def dist(P,Q):
    A,B=Q,np.roll(Q,-1,0);v=B-A;w=P[:,None]-A;u=np.clip((w*v).sum(2)/(v*v).sum(1),0,1);D=np.linalg.norm(w-u[...,None]*v,axis=2);k=D.argmin(1);i=np.arange(len(P));n=np.stack([v[k][:,1],-v[k][:,0]],1);n/=np.linalg.norm(n,axis=1)[:,None];return ((w[i,k]-u[i,k][:,None]*v[k])*n).sum(1)
def res(p,full=True):
    wb,tr,tf,s,cr,cf=p[7:13]
    a=dist(RL,proj(p,aro(0,tr/2+.113,0,0,cr)));b=dist(RR,proj(p,aro(0,-tr/2+.113,0,0,-cr)));c=dist(FR,proj(p,aro(wb,-tf/2+.100,-.019,s,-cf)))
    return np.r_[a,b,c,(s/.15),(cr/.02),(cf/.02),(tr-tf)/.05*.5]
def lm(p):
    l=1e-2;r=res(p);
    for _ in range(300):
        J=np.stack([(res(p+np.eye(13)[i]*1e-5)-r)/1e-5 for i in range(13)],1);H=J.T@J;q=p-np.linalg.solve(H+l*np.diag(np.diag(H)+1e-9),J.T@r);n=res(q)
        if n@n<r@r:
            if r@r-n@n<1e-9: p,r=q,n;break
            p,r,l=q,n,l*.4
        else:
            l*=4
            if l>1e12:break
    return p,r,np.linalg.inv(H+1e-9*np.eye(13))
if __name__=='__main__':
    for PY in (464.,484.):
        best=None
        for f in (1.,1.5,2.):
            for dd in ([-1.8,1.6,1.9],[-1.2,2.2,2.2],[-2.2,1.,1.7]):
                p=np.r_[f,0,0,0,dd,2.6,1.4,1.45,0,0,0]
                try:o=lm(p)
                except Exception as e:continue
                if best is None or o[1]@o[1]<best[1]@best[1]:best=o
        p,r,H=best;s=np.sqrt(np.diag(H)*max(1,r@r/(len(r)-13)));print('PY',PY,'rms px',np.sqrt((r[:35]**2).mean()).round(2))
        for n,i in zip(('f','','','','cx','cy','cz','entre-eixos','bitola tras','bitola frente','esterco','cambagem t','cambagem f'),range(13)): n and print(' ',n,p[i].round(3),'+-',s[i].round(3))
        np.save('minelli_cam.npy',p)
