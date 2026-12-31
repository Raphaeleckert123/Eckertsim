import sys,numpy as np,cv2; from vista import *; from scipy.ndimage import gaussian_filter as G,gaussian_filter1d as G1,map_coordinates as mc,median_filter
PXM=1.5
def forca(D,N):
    M=np.stack([G(N[...,i],4) for i in range(3)],-1); cv=np.linalg.norm(N-M,axis=-1); cv[np.isnan(D)]=.3; return G(np.minimum(cv,.35),1.)
def encaixa(P,E,o,px,alc=13.,passo=5.,meio=False,ej=0):
    """leva cada lado do contorno para a linha de vinco mais forte por perto; quinas ficam"""
    P=np.array(P,float); n=len(P); c=np.sum(P*np.roll(P[:,::-1]*[1,-1],-1,0)[:, :]) ; Q=np.roll(P,-1,0); d=Q-P; an=np.arctan2(d[:,1],d[:,0]); giro=abs((an-np.roll(an,1)+np.pi)%(2*np.pi)-np.pi); q=np.where(giro>np.radians(32))[0]
    if not len(q): q=np.array([0])
    saida=[]; m=np.arange(-alc,alc+.1,1.)
    lados=[]
    for a,b in zip(q,np.roll(q,-1)):
        k=[a]; 
        while True:
            k.append((k[-1]+1)%n)
            if k[-1]==b: break
        L=P[k]; t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(L,axis=0),axis=1))]; s=np.linspace(0,t[-1],max(4,int(t[-1]/passo)+1))
        if len(k)>3:
            from scipy.interpolate import PchipInterpolator as PI; X=np.stack([PI(t,L[:,i])(s) for i in (0,1)],1)
        else: X=np.stack([np.interp(s,t,L[:,i]) for i in (0,1)],1)
        T=np.gradient(X,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; Nn=np.c_[-T[:,1],T[:,0]]; Y=X[:,None]+m[None,:,None]*Nn[:,None]
        S=mc(E,[(o[1]-Y[...,1])/px-.5,(Y[...,0]-o[0])/px-.5],order=1,mode='nearest')-.0022*abs(m)
        # caminho otimo (programacao dinamica): linha continua
        C=S.copy(); B=np.zeros(S.shape,int); J=np.arange(len(m))
        for i in range(1,len(S)):
            best=np.full(len(m),-1e9); bi=np.zeros(len(m),int)
            for dj in range(-2,3):
                v=np.full(len(m),-1e9); lo,hi=max(0,-dj),min(len(m),len(m)-dj); v[lo:hi]=C[i-1,lo+dj:hi+dj]-.02*abs(dj); u=v>best; best[u]=v[u]; bi[u]=J[u]+dj
            C[i]+=best; B[i]=bi
        j=C[-1].argmax(); path=[j]
        for i in range(len(S)-1,0,-1): j=B[i,j]; path.append(j)
        of=m[np.array(path[::-1])]; of=of*0 if meio and np.ptp(X[:,ej])<1 and abs(X[0,ej])<6 else of; of=G1(of.astype(float),2.5,mode='nearest'); lados.append((X+of[:,None]*Nn,T))
    for i,(X,T) in enumerate(lados):                    # quina = encontro das duas linhas
        X0,T0=lados[i-1]; a,ta=X0[-3 if len(X0)>6 else -1],T0[-3 if len(X0)>6 else -1]; b,tb=X[2 if len(X)>6 else 0],T[2 if len(X)>6 else 0]; M=np.c_[ta,-tb]
        if abs(np.linalg.det(M))>.25: h=a+ta*np.linalg.solve(M,b-a)[0]
        else: h=(X0[-1]+X[0])/2
        if np.linalg.norm(h-(X0[-1]+X[0])/2)>25: h=(X0[-1]+X[0])/2
        saida.append((h,X[2:-2] if len(X)>6 else X[1:-1]))
    return np.concatenate([np.r_[h[None],x] for h,x in saida])
def arredonda(P,r):
    """quina com raio r, por filtro no sinal da distancia"""
    return P
def caixa(V,n): 
    e,u=[np.array(x,float) for x in VS[n]]; X,Y=V@e,V@u; return (X.min()-10,X.max()+10 if n not in('frente',) else 60,Y.min()-10 if n!='topo' else -60,Y.max()+10)
def ficha(c): g={}; exec(open(f'f/{c}.py').read(),g); return g
if __name__=='__main__':
    from PIL import Image,ImageDraw; c=sys.argv[1]; z=np.load(c+'-m1.npz'); V,F=z['V'].astype(float),z['F']; g=ficha(c); C=[]; cores=dict(vidro=(0,140,255),friso=(255,0,255),farol=(255,170,0),lanterna=(255,0,0),escuro=(0,190,0),espelho=(0,200,200))
    im={}; E={}
    for n in VS: D,N,I,o=mapa(V,F,n,PXM,cx=caixa(V,n)); E[n]=(forca(D,N),o); im[n]=Image.fromarray(sombra(D,N,n)).convert('RGB')
    p=lambda n,P:[((x-E[n][1][0])/PXM,(E[n][1][1]-y)/PXM) for x,y in P]
    enc=lambda n,P,al:encaixa(P,E[n][0],E[n][1],PXM,alc=al,meio=n!='lado',ej=1 if n=='topo' else 0) if al else np.array(P,float)
    for m,n,P,*r in g['reg']:
        al=r[0] if r else 13.; Q=enc(n,P,al); q2=enc('lado',r[1],al) if len(r)>1 else None; C.append((m,n,Q,q2))
        for v,X in ((n,Q),('lado',q2)):
            if X is not None: d=ImageDraw.Draw(im[v]); q=p(v,X); d.line(q+q[:1],fill=cores[m],width=2)
    for n,a,r,t in g['plano']:
        d=ImageDraw.Draw(im[n]); q=p(n,a if r==0 else [(a[0]+r*np.cos(x),a[1]+r*np.sin(x)) for x in np.linspace(0,6.283,40)]); d.line(q+q[:1],fill=(255,120,60),width=2)
    import pickle; pickle.dump(C,open(c+'-cont.pkl','wb')); [im[n].save(f'o-{c}-{n}.png') for n in VS]
    im['lado'].crop((0,0,im['lado'].width,im['lado'].height*3//4)).save('x1.png'); H=max(im['frente'].height,im['tras'].height); S=Image.new('RGB',(im['frente'].width+im['tras'].width,H)); S.paste(im['frente'],(0,0)); S.paste(im['tras'],(im['frente'].width,0)); S.save('x2.png')
