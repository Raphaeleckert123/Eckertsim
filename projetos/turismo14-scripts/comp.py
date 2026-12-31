import sys,numpy as np,cv2; from vista import *; from scipy.ndimage import gaussian_filter as G,label,binary_dilation,binary_erosion
def bordas(D,N,px,thr=.045,lim=3.):
    """linha de vinco: normal foge da media em volta, ou degrau"""
    M=np.stack([G(N[...,i],2.5/px*2) for i in range(3)],-1); cv=np.linalg.norm(N-M,axis=-1); B=(cv>thr)|np.isnan(D); return B
if __name__=='__main__':
    from PIL import Image
    c,thr=sys.argv[1],float(sys.argv[2]); z=np.load(c+'-m1.npz'); V,F=z['V'].astype(float),z['F']; rng=np.random.default_rng(3); cor=(rng.random((9999,3))*200+55).astype('u1')
    for n,cx,px in (('lado',(V[:,0].min()-20,V[:,0].max()+20,180,V[:,2].max()+20),2.),('frente',(-1000,10,130,1560),1.5),('tras',(-10,1000,130,1560),1.5),('topo',(-3300,900,-10,1000),2.)):
        D,N,I,o=mapa(V,F,n,px,cx=cx); B=bordas(D,N,px,thr); L,k=label(~B); s=np.bincount(L.ravel()); s[0]=0; g=np.where(s>1500/px/px)[0]; m=np.zeros(k+1,int); m[g]=np.arange(1,len(g)+1); L=m[L]; im=cor[L]; im[L==0]=0; Image.fromarray(im).save(f'c-{c}-{n}.png')
