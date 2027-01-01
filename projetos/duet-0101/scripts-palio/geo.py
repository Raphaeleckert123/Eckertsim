import pycolmap,numpy as np
R=pycolmap.Reconstruction('sfm/out/0'); C=list(R.cameras.values())[0]; f=np.array(C.params[:4]); D=np.array(C.params[4:])
VW={'40':(0,620,1300/1450),'54':(0,600,1300/1450),'55':(400,600,1),'47':(0,520,1300/1700),'45':(0,520,1300/1650),'44':(0,520,1300/1600),'42':(0,600,1500/1700),'41':(0,650,1),'43':(0,600,1500/1560)}
def o(n,p): x0,y0,s=VW[n]; return np.array([x0+p[0]/s,y0+p[1]/s])
P={}
for im in R.images.values():
    T=im.cam_from_world() if callable(im.cam_from_world) else im.cam_from_world
    P[im.name[:2]]=np.array(T.matrix())
def dist(x):
    x=np.atleast_2d(x); k1,k2,p1,p2=D; r=(x**2).sum(1); a=1+k1*r+k2*r*r; u,v=x[:,0],x[:,1]
    return np.c_[u*a+2*p1*u*v+p2*(r+2*u*u), v*a+p1*(r+2*v*v)+2*p2*u*v]
def undist(uv):
    y=(np.atleast_2d(uv)-f[2:])/f[:2]; x=y.copy()
    for _ in range(8): x+=y-dist(x)
    return x
def proj(M,X):
    X=np.atleast_2d(X); c=X@M[:,:3].T+M[:,3]; return dist(c[:,:2]/c[:,2:])*f[:2]+f[2:],c[:,2]
def tri(obs,PP=P):
    A=[]
    for n,uv in obs:
        x=undist(uv)[0]; M=PP[n]; A+=[x[0]*M[2]-M[0],x[1]*M[2]-M[1]]
    X=np.linalg.svd(np.array(A))[2][-1]; X=X[:3]/X[3]
    for _ in range(6):
        J=[];r=[]
        for n,uv in obs:
            p,_=proj(PP[n],X); r.append(uv-p[0]); J.append(np.array([(proj(PP[n],X+e)[0][0]-p[0])/1e-5 for e in np.eye(3)*1e-5]).T)
        X=X+np.linalg.lstsq(np.vstack(J),np.hstack(r),rcond=None)[0]
    return X,np.array([np.linalg.norm(proj(PP[n],X)[0][0]-uv) for n,uv in obs])
