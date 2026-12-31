import sys,numpy as np; from vista import ras; from PIL import Image
COR=np.array([[.78,.78,.78],[.05,.05,.055],[.30,.42,.50],[.85,.85,.80],[.75,.05,.05],[.10,.10,.11],[.45,.65,.75]])
def foto(V,F,N,tag,az,el,W=1000,H=620,zoom=1.,alvo=None,ss=2):
    a,e=np.radians(az),np.radians(el); d=np.array([np.cos(e)*np.cos(a),np.cos(e)*np.sin(a),np.sin(e)]); r=np.cross([0,0,1.],d); r/=np.linalg.norm(r); u=np.cross(d,r); c=np.array(alvo if alvo is not None else (V.max(0)+V.min(0))/2); k=9000; P=V-c; z=P@d; q=k/(k-z); s=W*ss/4700*zoom; X=np.c_[P@r*q*s+W*ss/2,H*ss/2-P@u*q*s,z]; Z,I=ras(X,F,W*ss,H*ss); ok=I>=0; f=I[ok]; T=X[F[f]]; yy,xx=np.where(ok); x,y=xx+.5,yy+.5
    D=(T[:,1,0]-T[:,0,0])*(T[:,2,1]-T[:,0,1])-(T[:,2,0]-T[:,0,0])*(T[:,1,1]-T[:,0,1]); b1=((x-T[:,0,0])*(T[:,2,1]-T[:,0,1])-(y-T[:,0,1])*(T[:,2,0]-T[:,0,0]))/D; b2=((y-T[:,0,1])*(T[:,1,0]-T[:,0,0])-(x-T[:,0,0])*(T[:,1,1]-T[:,0,1]))/D; n=N[f]; n=n[:,0]*(1-b1-b2)[:,None]+n[:,1]*b1[:,None]+n[:,2]*b2[:,None]; n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9; n*=np.where((n@d)<0,-1,1)[:,None]
    R=2*(n@d)[:,None]*n-d; env=np.where(R[:,2]>0,.35+.65*np.clip(R[:,2],0,1)**.5,.22+.1*R[:,2]); env=env+.25*np.exp(-((R[:,2]-.55)/.05)**2); fr=.06+.94*(1-np.clip(n@d,0,1))**5; li=np.array([.35,.35,.87]); dif=.30+.70*np.clip(n@li,0,1); co=COR[tag[f]]; esp=np.where(np.isin(tag[f],(0,1,2,6)),1.,.35); im=np.ones((H*ss,W*ss,3))*.16; im[ok]=co*dif[:,None]+(fr*env*esp)[:,None]; im=np.clip(im,0,1)**(1/1.5); im=im.reshape(H,ss,W,ss,3).mean((1,3)); return Image.fromarray((im*255).astype('u1'))
def carrega(c):
    z=np.load(c+'-corpo.npz'); V,F,N,t=z['V'].astype(float),z['F'],z['N'],z['tag']; n=len(V); return np.r_[V,V*[1,-1,1]],np.r_[F,F[:,::-1]+n],np.r_[N,N[:,::-1]*[1,-1,1]],np.r_[t,t]
if __name__=='__main__':
    M=carrega(sys.argv[1]); S=Image.new('RGB',(2000,1240)); [S.paste(foto(*M,a,e,zoom=z_),((i%2)*1000,(i//2)*620)) for i,(a,e,z_) in enumerate(((40,14,1.1),(215,16,1.1),(90,4,1.05),(12,8,1.7)))]; S.save('p-'+sys.argv[1]+'.png')
