"""mapas de profundidade e normal do meio carro (l>0), 2 mm por pixel: lado, frente, tras, topo"""
import sys,numpy as np; from PIL import Image,ImageDraw
PX=2.
VS={'lado':([1,0,0],[0,0,1]),'frente':([0,-1,0],[0,0,1]),'tras':([0,1,0],[0,0,1]),'topo':([1,0,0],[0,1,0])}
def eixos(n): 
    e,u=[np.array(x,float) for x in VS[n]]; w=np.cross(e,u); return e,u,(-w if n in('lado',) else w)
def olho(n): return {'lado':np.array([0,1.,0]),'frente':np.array([1.,0,0]),'tras':np.array([-1.,0,0]),'topo':np.array([0,0,1.])}[n]
import ctypes,os
_L=ctypes.CDLL(os.path.join(os.path.dirname(os.path.abspath(__file__)),'ras.so'))
def ras(P,F,w,h):
    w,h=int(w),int(h)
    P=np.ascontiguousarray(P,'f4'); F=np.ascontiguousarray(F,'i4'); Z=np.empty(w*h,'f4'); I=np.empty(w*h,'i4'); g=lambda a:a.ctypes.data_as(ctypes.c_void_p); _L.ras(g(P),g(F),ctypes.c_long(len(F)),w,h,g(Z),g(I)); return Z.reshape(h,w),I.reshape(h,w)
def mapa(V,F,n,px=PX,cx=None):
    """x cresce para e, y para u (linha 0 em cima). devolve altura H ao longo do olho, normal, face, origem"""
    e,u=[np.array(x,float) for x in VS[n]]; d=olho(n); X,Y=V@e,V@u; x0,x1,y0,y1=cx or (X.min()-10,X.max()+10,Y.min()-10,Y.max()+10)
    w,h=int((x1-x0)/px),int((y1-y0)/px); Z,I=ras(np.c_[(X-x0)/px,(y1-Y)/px,V@d],F,w,h); ok=I>=0; T=V[F[I[ok]]]; nn=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); nn/=np.maximum(np.linalg.norm(nn,axis=1,keepdims=True),1e-12); nn*=np.sign(nn@d)[:,None]
    D=np.where(ok,Z,np.nan); N=np.zeros((h,w,3)); N[ok]=nn; return D,N,I,(x0,y1)
def sombra(D,N,n):
    d=olho(n); e,u=[np.array(x,float) for x in VS[n]]; li=d*.6+u*.55-e*.45; li/=np.linalg.norm(li); s=.25+.75*np.clip(N@li,0,1)
    from scipy.ndimage import gaussian_filter as G
    cv=np.linalg.norm(N-np.stack([G(N[...,i],3) for i in range(3)],-1),axis=-1); s=s*np.clip(1.15-1.6*cv,.15,1.15); s[np.isnan(D)]=.1; return (np.clip(s,0,1)*255).astype('u1')
if __name__=='__main__':
    c=sys.argv[1]; z=np.load(c+'.npz'); V,F=z['V'].astype(float),z['F']; F=F[(V[F,1]>-3).all(1)]; R=None
    for n in VS:
        D,N,I,o=mapa(V,F,n,PX); np.savez(f'm-{c}-{n}.npz',D=D.astype('f4'),N=N.astype('f4'),o=o); im=Image.fromarray(sombra(D,N,n)).convert('RGB'); dr=ImageDraw.Draw(im); W,H=im.size
        for x in range(int(np.ceil(o[0]/200))*200,int(o[0]+W*PX),200): p=(x-o[0])/PX; dr.line([(p,0),(p,H)],fill=(90,60,60) if x%1000 else (200,60,60)); dr.text((p+2,1),str(x),fill=(255,220,0))
        for y in range(int(o[1]//200)*200,int(o[1]-H*PX),-200): p=(o[1]-y)/PX; dr.line([(0,p),(W,p)],fill=(60,60,90)); dr.text((2,p),str(y),fill=(0,255,255))
        im.save(f'm-{c}-{n}.png')
    print(c,'ok')
