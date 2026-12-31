import sys,pickle,json,subprocess,time,numpy as np; sys.path[:0]=['/home/user/ferr/tools/tripo','.']
import tintas as T; from vista import *; from cont import ficha,caixa; from scipy.spatial import cKDTree; from scipy.ndimage import gaussian_filter as G,distance_transform_edt as edt
TAG=['livery','friso','vidro','farol','lanterna','escuro','espelho']
def dist(P,x,y,n=None):
    Q=np.array(P,float)
    if n in('frente','tras') : Q[abs(Q[:,0])<6,0]=80 if n=='frente' else -80
    if n=='topo': Q[abs(Q[:,1])<6,1]=-80
    Q=np.r_[Q,Q[:1]]; t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))]; s=np.arange(0,t[-1],.4); X=np.stack([np.interp(s,t,Q[:,i]) for i in (0,1)],1); d=np.full(len(x),-99.); m=(x>X[:,0].min()-30)&(x<X[:,0].max()+30)&(y>X[:,1].min()-30)&(y<X[:,1].max()+30); q=np.c_[x[m],y[m]]; e=cKDTree(X).query(q,workers=-1)[0]; d[m]=np.where(T.dentro(Q[:-1],q[:,0],q[:,1]),e,-e); return d
def corta(V,F,tag,p,novo,quais=None):
    p=p.copy(); p[abs(p)<.02]=.02; S=p[F]>0; k=S.sum(1); ok=np.ones(len(F),bool) if quais is None else np.isin(tag,quais); tag=tag.copy(); tag[ok&(k==3)]=novo; m=np.where(ok&(k>0)&(k<3))[0]
    if not len(m): return V,F,tag
    f=F[m]; s=S[m]; um=s.sum(1)==1; so=np.where(um[:,None],s,~s).argmax(1); f=np.take_along_axis(f,(so[:,None]+[0,1,2])%3,1); E=np.sort(np.r_[f[:,[0,1]],f[:,[0,2]]],1); u,inv,_=T.arestas(E); t=np.clip(p[u[:,0]]/(p[u[:,0]]-p[u[:,1]]),.02,.98)[:,None]; n0=len(V); V=np.r_[V,V[u[:,0]]*(1-t)+V[u[:,1]]*t]; a,b=n0+inv[:len(m)],n0+inv[len(m):]
    velho=tag[m]; keep=np.ones(len(F),bool); keep[m]=False; F2=np.r_[F[keep],np.c_[f[:,0],a,b],np.c_[a,f[:,1],f[:,2]],np.c_[a,f[:,2],b]]; tg=np.r_[tag[keep],np.where(um,novo,velho),np.where(um,velho,novo),np.where(um,velho,novo)]
    # vizinhas de fora de quais que dividem a aresta: raro, so na borda; costura por ponto repetido fica a cargo da solda
    return V,F2,tg
def nv(V,F):
    N=np.zeros_like(V); fn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); [np.add.at(N,F[:,k],fn) for k in range(3)]; return N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-12)
def cantos(V,F,N,ang=34.,perto=9.):
    """normal por canto: pesada pela area entre as faces do mesmo lado do vinco; onde bate com a da malha cheia, fica a da cheia"""
    _,w=np.unique(np.round(V,2),axis=0,return_inverse=True); w=w.ravel()[F]; fn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); A=np.linalg.norm(fn,axis=1); fu=fn/np.maximum(A,1e-12)[:,None]; c=np.arange(F.size); vv=w.ravel(); fc=c//3; o=np.argsort(vv,kind='stable'); vs=vv[o]; ini=np.r_[0,np.where(np.diff(vs))[0]+1]; q=np.diff(np.r_[ini,len(vs)]); S=np.zeros((F.size,3)); L=np.cos(np.radians(ang)); m=q.max(); gr=np.repeat(np.arange(len(ini)),q); p0=ini[gr]; n_=q[gr]
    for k in range(m):
        ok=k<n_; i=o[ok]; j=o[p0[ok]+k]; d=(fu[fc[i]]*fu[fc[j]]).sum(1); S[i]+=np.where(d>L,1.,0.)[:,None]*fn[fc[j]]
    S/=np.maximum(np.linalg.norm(S,axis=1,keepdims=True),1e-12); H=N[F].reshape(-1,3); b=(S*H).sum(1)>np.cos(np.radians(perto)); S[b]=H[b]; X=V[F].reshape(-1,3); z=abs(X[:,1])<.05; S[z,1]=0; S/=np.maximum(np.linalg.norm(S,axis=1,keepdims=True),1e-12); return S.reshape(-1,3,3)
def cheio(D):
    from scipy.ndimage import maximum_filter as mx; E=np.nan_to_num(D,nan=-1e6); return np.where(np.isnan(D),mx(E,5),E)
def xy(V,n): e,u=[np.array(x,float) for x in VS[n]]; return V@e,V@u,V@olho(n)
def bil(M,o,px,x,y): 
    from scipy.ndimage import map_coordinates as mc; return mc(M,[(o[1]-y)/px-.5,(x-o[0])/px-.5],order=1,mode='nearest')
def alisa_regiao(V,F,n,a,r,tipo,px=3.):
    P=np.array(a,float) if r==0 else np.array([(a[0]+r*np.cos(x),a[1]+r*np.sin(x)) for x in np.linspace(0,2*np.pi,64,endpoint=False)]); cx=(P[:,0].min()-40,P[:,0].max()+40,P[:,1].min()-40,P[:,1].max()+40)
    VV=np.r_[V,V*[1,-1,1]]; x,y,h=xy(VV,n); per=(x>cx[0]-20)&(x<cx[1]+20)&(y>cx[2]-20)&(y<cx[3]+20); FF=np.r_[F,F[:,::-1]+len(V)]; FF=FF[per[FF].all(1)]
    D,N,I,o=mapa(VV,FF,n,px,cx=cx); H,W=D.shape; gx=o[0]+(np.arange(W)+.5)*px; gy=o[1]-(np.arange(H)+.5)*px; X,Y=np.meshgrid(gx,gy); M=T.dentro(P,X.ravel(),Y.ravel()).reshape(H,W); D=np.where(np.isnan(D),np.nanmin(D),D)
    if tipo=='chapa':
        A=lambda X,Y:np.stack([0*X+1,X-P[:,0].mean(),Y-P[:,1].mean(),(X-P[:,0].mean())**2],-1); m=M&(D>np.percentile(D[M],55)); c=np.linalg.lstsq(A(X,Y)[m],D[m],rcond=None)[0]; Z=A(X,Y)@c
    elif tipo=='poli':
        sim=n!='lado' and P[:,1 if n=='topo' else 0].min()*P[:,1 if n=='topo' else 0].max()<0; a_=(lambda x,y:(y,x)) if n=='topo' else (lambda x,y:(x,y)); M2=T.dentro(P.mean(0)+(P-P.mean(0))*1.12,X.ravel(),Y.ravel()).reshape(H,W); f_=ajuste(*a_(X[M2],Y[M2]),D[M2],3,sim) if sim else ajuste(*a_(X[M2],Y[M2]),D[M2],2,True); Z=f_(*a_(X,Y)); res=np.clip(G(D,1.)-Z,-25,25); res[M]=0
        for _ in range(1500):
            med=(np.roll(res,1,0)+np.roll(res,-1,0)+np.roll(res,1,1)+np.roll(res,-1,1))/4; res=np.where(M,med,res)
        Z=Z+res
    else:
        from scipy.sparse import lil_matrix,csr_matrix,coo_matrix; from scipy.sparse.linalg import spsolve
        M[:2]=M[-2:]=False; M[:,:2]=M[:,-2:]=False; K=np.zeros((5,5)); K[2,2]=20; K[1,2]=K[3,2]=K[2,1]=K[2,3]=-8; K[1,1]=K[1,3]=K[3,1]=K[3,3]=2; K[0,2]=K[4,2]=K[2,0]=K[2,4]=1
        id_=-np.ones(M.shape,int); id_[M]=np.arange(M.sum()); i,j=np.where(M); D0=G(D,1.2); R_=[];C_=[];W_=[];b=np.zeros(len(i))
        for a_ in range(5):
            for b_ in range(5):
                if K[a_,b_]==0: continue
                q=id_[i+a_-2,j+b_-2]; d=q>=0; R_.append(np.where(d)[0]); C_.append(q[d]); W_.append(np.full(d.sum(),K[a_,b_])); b[~d]-=K[a_,b_]*D0[i+a_-2,j+b_-2][~d]
        Z=D.copy(); Z[M]=spsolve(coo_matrix((np.concatenate(W_),(np.concatenate(R_),np.concatenate(C_))),(len(i),)*2).tocsc(),b)
    x,y,h=xy(V,n); d=dist(P,x,y); alvo=np.full(len(V),-1e9); k=d>0; alvo[k]=bil(Z,o,px,x[k],y[k]); k&=h>alvo-60
    w=np.clip(d/(4 if tipo=='poli' else 8),0,1); w=w*w*(3-2*w); V=V.copy(); V[k]+=((alvo[k]-h[k])*w[k])[:,None]*olho(n); f=F[k[F].all(1)]; nn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]])@olho(n); F=F.copy(); ix=np.where(k[F].all(1)&(nn<=0))[0]; F[ix]=F[ix][:,::-1]; print('  liso',n,tipo,int(k.sum())); return V,F
def ajuste(x,y,h,g,sim,w=None):
    F_=_aj(x,y,h,g,sim); return F_
def _aj(x,y,h,g,sim):
    mx,my,s=np.median(x) if not sim else 0,np.median(y),max(np.ptp(x),np.ptp(y))/2
    A=lambda x,y:np.stack([((x-mx)/s)**i*((y-my)/s)**j for i in range(g+1) for j in range(g+1-i) if not(sim and i%2)],1)
    p=np.ones(len(x))
    B=A(x,y)
    if not sim:                                           # espelho e macaneta so saltam para fora: comeca por baixo
        B2=np.c_[np.ones(len(x)),(x-mx)/s,(y-my)/s,((y-my)/s)**2]; m=h<=np.percentile(h,97); 
        for q in (60,45,30,20,14,10,8): c=np.linalg.lstsq(B2[m],h[m],rcond=None)[0]; r=h-B2@c; m=(r<q*.6)&(r>-q)
        for g2 in (3,): 
            for q in (8,5): c=np.linalg.lstsq(B[m],h[m],rcond=None)[0]; r=h-B@c; m=abs(r)<q
        p=m.astype(float)+1e-6
    for _ in range(12): c=np.linalg.lstsq(B*p[:,None],h*p,rcond=None)[0]; r=h-B@c; p=1/(1+(r/max(.6,np.median(abs(r))*2))**2)
    return lambda x,y:(A(np.ravel(x),np.ravel(y))@c).reshape(np.shape(x))
if __name__=='__main__':
    c=sys.argv[1]; z=np.load(c+'-m1.npz'); V,F=z['V'].astype(float),z['F'].astype('i8'); g=ficha(c); C=pickle.load(open(c+'-cont.pkl','rb')); R=np.load(c+'.npz')['R']; t0=time.time(); AL=max(np.percentile(V[(abs(V[:,1])<200)&(abs(V[:,0]-f)<60),2],80) for f in np.linspace(-2000,-1100,10)); F=F[~(V[F,2]>AL+14).any(1)]
    for q in g['plano']: V,F=alisa_regiao(V,F,*q)
    ce=V[F].mean(1); 
    for f0,r,_ in R: F=F[~(((np.hypot(ce[:,0]-f0,ce[:,2]-r)<r+4)&(abs(ce[:,1])>250))|((abs(ce[:,0]-f0)<340)&(ce[:,2]<125)))]; ce=V[F].mean(1)
    fit={}; gl=[(i,n,P) for i,(m,n,P,_) in enumerate(C) if m=='vidro']; mapas={n:mapa(V,F,n,2.,cx=caixa(V,n)) for n in VS}
    for i,n,P in gl:                                     # vidro liso: polinomio + o que sobra bem borrado
        x,y,h=xy(V,n); d=dist(P,x,y,n); D,_,_,o=mapas[n]; Z=bil(cheio(D),o,2.,x,y); k=(d>6)&(abs(h-Z)<4); s=np.where(k)[0]; s=s[::max(1,len(s)//40000)]; sim=n!='lado' and (P[:,0].min()<30 or P[:,1].min()<30)
        # topo: simetria em y; troca eixos para ajustar
        a=(lambda x,y:(y,x)) if n=='topo' else (lambda x,y:(x,y)); f=ajuste(*a(x[s],y[s]),h[s],6 if sim else 5,sim); fit[i]=(f,a); r=h-f(*a(x,y)); k=(d>-1)&(r<160)&(r>-12) if n!='lado' else (d>-1)&(abs(r)<14); print('  vidro',n,'desvio mm',np.percentile(abs(r[s]),[50,90,99]).round(2)); w=np.clip((d[k]+1)/9,0,1); V[k]-=(r[k]*w)[:,None]*olho(n)
        nn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]])@olho(n); kk=k&(d>8); F=F[~(kk[F].all(1)&(nn<=0))]
    L=[i for i,n,_ in gl if n=='lado']; x,y,h=xy(V,'lado'); s=np.zeros(len(V),bool)
    for i in L: s|=(dist(C[i][2],x,y)>5)&(abs(h-fit[i][0](x,y))<2)
    s=np.where(s)[0][::9]; fl=ajuste(x[s],y[s],h[s],3,False); tag=np.zeros(len(F),int); mapas={n:mapa(V,F,n,2.,cx=caixa(V,n)) for n in VS}
    for i,(m,n,P,P2) in enumerate(C):
        for cor,off in ([(1,0.),(2,16.)] if m=='vidro' and n!='lado' else [(2,3.)] if m=='vidro' else [(TAG.index(m),0.)]):
            x,y,h=xy(V,n); d=dist(P,x,y,n)-off
            if m=='vidro': f,a=fit[i]; el=(abs(h-f(*a(x,y)))<6)&(nv(V,F)@olho(n)>.3)
            elif m=='friso': el=abs(h-fl(x,y))<38
            else: D,_,_,o=mapas[n]; Z=bil(cheio(D),o,2.,x,y); el=h>Z-(220 if m in('escuro',) else 25)
            if P2 is not None: d=np.minimum(d,dist(P2,*xy(V,'lado')[:2]))
            if m=='espelho': el&=V[:,0]>-1000
            p=np.where(el,d,np.minimum(d,-3)); V,F,tag=corta(V,F,tag,p,cor)
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    w=np.unique(np.round(V,2),axis=0,return_inverse=True)[1].ravel(); G_=w[F]; q=connected_components(coo_matrix((np.ones(2*len(F)),(np.r_[G_[:,0],G_[:,1]],np.r_[G_[:,1],G_[:,2]])),(w.max()+1,)*2),False)[1][w]; m=q.max()+1; hi=np.full((m,3),-1e9); lo=np.full((m,3),1e9); np.maximum.at(hi,q,V); np.minimum.at(lo,q,V); ruim=(np.linalg.norm(hi-lo,axis=1)<700)&(hi[:,2]<430)&(hi[:,0]<500)&(lo[:,0]>g.get('fim',-2700)); F,tag=F[~ruim[q[F[:,0]]]],tag[~ruim[q[F[:,0]]]]; print('  soltos tirados',int(ruim.sum()))
    # caixas de roda por dentro
    ce=V[F].mean(1); 
    for f0,r,_ in R: d=np.hypot(ce[:,0]-f0,ce[:,2]-r); ext=np.percentile(abs(V[abs(V[:,0]-f0)<300,1]),99.9); tag[(tag==0)&(d<r+75)&(abs(ce[:,1])<ext-60)&(ce[:,2]<2*r+90)]=5
    u,i=np.unique(F,return_inverse=True); V=V[u]; F=i.reshape(-1,3)
    N=np.zeros_like(V); fn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); [np.add.at(N,F[:,k],fn) for k in range(3)]
    eixo=abs(V[:,1])<.05; V[eixo,1]=0; N[eixo,1]=0; N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-12)
    np.savez(c+'-cheio.npz',V=V.astype('f4'),F=F.astype('i4'),tag=tag,N=N.astype('f4'),R=R); print(c,'cheio',len(F),np.bincount(tag,minlength=7),'t',round(time.time()-t0))
