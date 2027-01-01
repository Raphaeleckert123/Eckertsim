# câmeras no referencial do carro: x frente (0 = eixo dianteiro), y esquerda, z cima (0 = chão)
import numpy as np, io, contextlib
b=np.load('ba.npz'); e=np.load('eixo.npz'); A,o0=e['A'],e['o']; F=b['F']
s=np.linalg.norm(A[0]); Rt=A/s
# nivela: cubos dianteiro e traseiro a 0,276 (raio com carga)
c=dict(zip(b['marcos'],b['X']))
q=lambda p:(p-o0)@A.T
lf,lr=q(c['cuboLF']),q(c['cuboLR']); t=np.arctan2(lf[2]-lr[2],lf[0]-lr[0]); G=np.array([[np.cos(t),0,np.sin(t)],[0,1,0],[-np.sin(t),0,np.cos(t)]])
lf2=G@lf; sh=np.array([-lf2[0],0.008,0.276-lf2[2]])
Rc=G@Rt
import os
if os.path.exists('simet.npz') :
    _m=np.load('simet.npz'); Rc=_m['M']@Rc; sh=_m['M']@sh+[0,float(_m['dy']),0]
CAM={}
for n,M in zip(b['nomes'],b['cams']):
    # X = o0 + Rc^T (Y-sh)/s
    CAM[str(n)]=np.c_[M[:,:3]@Rc.T/s, M[:,3]+M[:,:3]@o0-M[:,:3]@Rc.T@sh/s]
def carro(p): return (np.atleast_2d(p)-o0)@Rc.T*s+sh
VW={'40':(0,620,1300/1450),'54':(0,600,1300/1450),'55':(400,600,1),'47':(0,520,1300/1700),'45':(0,520,1300/1650),'44':(0,520,1300/1600),'42':(0,600,1500/1700),'41':(0,650,1),'43':(0,600,1500/1560),'50':(0,550,1300/1932),'51':(0,550,1300/1850),'53':(0,560,1300/1800),'48':(0,500,1200/1800)}
def px(n,p): p=np.atleast_2d(p); return np.array(VW[n][:2])+p/VW[n][2]
def proj(n,Y):
    M=CAM[n]; c=np.atleast_2d(Y)@M[:,:3].T+M[:,3]; x=c[:,:2]/c[:,2:]; r=(x**2).sum(1); return x*(1+F[1]*r+F[2]*r*r)[:,None]*F[0]+[966,1288],c[:,2]
def und(uv):
    y=(np.atleast_2d(uv)-[966,1288])/F[0]; x=y.copy()
    for _ in range(6): r=(x**2).sum(1); x=y/(1+F[1]*r+F[2]*r*r)[:,None]
    return x
def raio(n,uv):
    M=CAM[n]; R=M[:,:3]; k=np.linalg.norm(R[0]); R_=R/k; C=-R_.T@(M[:,3]/k); d=np.c_[und(uv),np.ones(len(np.atleast_2d(uv)))]@R_; return C,d/np.linalg.norm(d,axis=1)[:,None]
def tri(obs): # (foto, vista px, sinal do lado)
    H=np.zeros((3,3));g=np.zeros(3);L=[]
    for n,p,sg in obs:
        C,d=raio(n,px(n,p)); d=d[0]*[1,sg,1]; C=C*[1,sg,1]; Q=np.eye(3)-np.outer(d,d); H+=Q;g+=Q@C; L.append((C,d))
    X=np.linalg.solve(H,g); return X,max(np.linalg.norm(np.cross(X-C,d)) for C,d in L)
def corta(n,p,f): # raio x plano/superficie: f(Y)=0, bisseção por marcha
    C,d=raio(n,px(n,p)); out=[]
    for di in d:
        t=np.linspace(.3,8,1540); v=f(C+t[:,None]*di); i=np.where(np.sign(v[:-1])!=np.sign(v[1:]))[0]
        if len(i)==0: out.append([np.nan]*3); continue
        a,b_=t[i[0]],t[i[0]+1]
        for _ in range(30):
            m=(a+b_)/2
            if np.sign(f((C+m*di)[None])[0])==np.sign(v[i[0]]): a=m
            else: b_=m
        out.append(C+a*di)
    return np.array(out)
