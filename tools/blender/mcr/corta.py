"""Corte da malha na linha entre duas cores, no Blender: cada campo vale 0 na linha."""
import numpy as np,bpy
def corta(V,F,val,eps=.0006):
    """Divide os triangulos onde val (um por ponto) troca de sinal."""
    val=np.where(abs(val)<eps,np.where(val<0,-eps,eps),val);s=val>0;E=np.sort(np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]),1);x=s[E[:,0]]!=s[E[:,1]];U,inv=np.unique(E[x],axis=0,return_inverse=True);inv=inv.ravel()
    if not len(U): return V,F,val
    t=val[U[:,0]]/(val[U[:,0]]-val[U[:,1]]);t=np.clip(t,.04,.96);P=V[U[:,0]]+(V[U[:,1]]-V[U[:,0]])*t[:,None];n=len(V);m=len(F);novo=-np.ones(3*m,int);novo[x]=n+inv;novo=novo.reshape(3,m).T   # lado k: F[k],F[k+1]
    k=(novo>=0).sum(1);R=[F[k==0]];G=F[k==2];N=novo[k==2]
    for c in range(3):                    # c: ponto sozinho, lados c e c-1 cortados
        q=(N[:,c]>=0)&(N[:,(c+2)%3]>=0);a,b,d=G[q,c],G[q,(c+1)%3],G[q,(c+2)%3];p,r=N[q,c],N[q,(c+2)%3];R+=[np.stack([a,p,r],1),np.stack([p,b,d],1),np.stack([p,d,r],1)]
    return np.concatenate([V,P]),np.concatenate(R),np.concatenate([val,np.zeros(len(P))])
def dist(P,Q):
    """Distancia com sinal (positivo dentro) de cada ponto Q (n,2) ao contorno P."""
    P=np.asarray(P,float);A=P;B=np.roll(P,-1,0);d=np.full(len(Q),9.);c=np.zeros(len(Q),bool)
    for a,b in zip(A,B):
        e=b-a;t=np.clip(((Q-a)@e)/max(e@e,1e-12),0,1);d=np.minimum(d,np.linalg.norm(Q-a-t[:,None]*e,axis=1));y=(a[1]>Q[:,1])!=(b[1]>Q[:,1])
        if b[1]!=a[1]: c^=y&(Q[:,0]<(b[0]-a[0])*(Q[:,1]-a[1])/(b[1]-a[1])+a[0])
    return np.where(c,d,-d)
def arr(o):
    m=o.data;V=np.empty(len(m.vertices)*3,'f4');m.vertices.foreach_get('co',V);m.calc_loop_triangles();F=np.empty(len(m.loop_triangles)*3,'i4');m.loop_triangles.foreach_get('vertices',F);M=np.empty(len(m.loop_triangles),'i4');m.loop_triangles.foreach_get('material_index',M);return V.reshape(-1,3).astype(float),F.reshape(-1,3).astype(int),M
