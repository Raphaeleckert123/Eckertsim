"""Acabamento da malha (metros, meia carroceria ou inteira; N por canto): borda de baixo limpa, frestas tapadas, farois e lanternas com fundo"""
import numpy as np,math; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as cc; from scipy.ndimage import maximum_filter1d,gaussian_filter1d,distance_transform_edt as edt
from vista import mapa
def nz(x): return x/np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),1e-12)
def corta(V,F,N,t,p):
    """fica o lado p>0"""
    p=np.where(abs(p)<1e-6,1e-6,p); S=p[F]>0; k=S.sum(1); V=list(map(tuple,V)); Fo=[*F[k==3].tolist()]; No=[*N[k==3].tolist()]; To=[*t[k==3].tolist()]; novo={}
    for i in np.where((k>0)&(k<3))[0]:
        P=[];M=[]
        for a in range(3):
            b=(a+1)%3; va,vb=F[i,a],F[i,b]
            if p[va]>0: P.append(int(va)); M.append(N[i,a])
            if (p[va]>0)!=(p[vb]>0):
                u=p[va]/(p[va]-p[vb]); c=(min(va,vb),max(va,vb))
                if c not in novo: novo[c]=len(V); V.append(tuple(np.array(V[va])*(1-u)+np.array(V[vb])*u))
                P.append(novo[c]); M.append(nz(N[i,a]*(1-u)+N[i,b]*u))
        for a in range(1,len(P)-1): Fo.append([P[0],P[a],P[a+1]]); No.append([list(M[0]),list(M[a]),list(M[a+1])]); To.append(int(t[i]))
    return np.array(V),np.array(Fo),np.array(No,float),np.array(To)
def solda(V,F,q=5): return np.unique(np.round(V,q),axis=0,return_inverse=True)[1].ravel()[F]
def bordas(U):
    b=(U[:,0]!=U[:,1])&(U[:,1]!=U[:,2])&(U[:,0]!=U[:,2]); fi=np.where(b)[0]; E=np.concatenate([U[b][:,[0,1]],U[b][:,[1,2]],U[b][:,[2,0]]]); fi=np.tile(fi,3); K=np.sort(E,1); _,i,ct=np.unique(K,axis=0,return_inverse=True,return_counts=True); m=ct[i.ravel()]==1; return E[m],fi[m]
def tapa(V,F,N,t,lim=.062,ilha=.041):
    V=np.round(V,4)                                      # pontos a menos de 0,1 mm viram um so, e continuam um so depois de mover o carro
    for _ in range(20):
        U=solda(V,F); n=U.max()+1; X=np.zeros((n,3)); X[U.ravel()]=V[F.ravel()]
        c=cc(coo_matrix((np.ones(2*len(U)),(np.r_[U[:,0],U[:,1]],np.r_[U[:,1],U[:,2]])),(n,n)),False)[1]; hi=np.full((c.max()+1,3),-9.); lo=np.full((c.max()+1,3),9.); np.maximum.at(hi,c,X); np.minimum.at(lo,c,X); pq=np.linalg.norm(hi-lo,axis=1)<ilha; dg=(U[:,0]==U[:,1])|(U[:,1]==U[:,2])|(U[:,0]==U[:,2]); k=~pq[c[U[:,0]]]&~dg; F,N,t,U=F[k],N[k],t[k],U[k]
        _,i_,c_=np.unique(np.sort(U,1),axis=0,return_inverse=True,return_counts=True); i_=i_.ravel(); vez=np.zeros(len(U),int); oo=np.argsort(i_,kind='stable'); ini=np.r_[0,np.cumsum(c_)[:-1]]; vez[oo]=np.arange(len(U))-np.repeat(ini,c_); dup=(c_[i_]>1)&((c_[i_]%2==0)|(vez>0))      # face repetida some; par de costas some inteiro
        if dup.any(): F,N,t,U=F[~dup],N[~dup],t[~dup],U[~dup]
        E3=np.sort(np.concatenate([U[:,[0,1]],U[:,[1,2]],U[:,[2,0]]]),1); ct=np.unique(E3,axis=0,return_inverse=True,return_counts=True); ct=ct[2][ct[1].ravel()].reshape(3,-1).T; aba=((ct==1).sum(1)>=1)&(ct>=3).any(1)&(np.linalg.norm(X[U].max(1)-X[U].min(1),axis=1)<.03)
        if aba.any(): F,N,t,U=F[~aba],N[~aba],t[~aba],U[~aba]
        E,fi=bordas(U); g=cc(coo_matrix((np.ones(len(E)),(E[:,0],E[:,1])),(n,n)),False)[1]; s=np.bincount(g[E[:,0]],np.linalg.norm(X[E[:,0]]-X[E[:,1]],axis=1),minlength=g.max()+1); al=np.where((s>0)&(s<lim))[0]
        if not len(al) and not aba.any() and not dup.any(): break
        if not len(al): continue
        ok=np.isin(g[E[:,0]],al); E,fi=E[ok],fi[ok]; ge=g[E[:,0]]; gr=np.bincount(E[:,0],minlength=n)-np.bincount(E[:,1],minlength=n); po=np.where(np.bincount(E.ravel(),minlength=n)%2==1)[0]; cad={}      # corrente aberta (aresta dividida por tres faces): fecha com uma aresta a mais
        for q_ in po: cad.setdefault(g[q_],[]).append(q_)
        ex=[]; ef=[]
        for q_,v_ in cad.items():
            if len(v_)==2: a_,b_=(v_[1],v_[0]) if gr[v_[0]]>0 else (v_[0],v_[1]); ex.append((a_,b_)); ef.append(fi[np.where(ge==q_)[0][0]])
        if ex: E=np.r_[E,np.array(ex)]; fi=np.r_[fi,ef]; ge=g[E[:,0]]
        o=np.argsort(ge); E,fi,ge=E[o],fi[o],ge[o]; cor=np.searchsorted(ge,al); base=len(V); cent=np.round(np.array([X[E[ge==a]].reshape(-1,3).mean(0) for a in al]),4); ix=np.searchsorted(al,ge); XV=np.r_[V,cent,X[E[:,0]],X[E[:,1]]]; m=len(al); L=len(E); nf=np.c_[base+m+L+np.arange(L),base+m+np.arange(L),base+ix]; nn=nz(np.cross(XV[nf[:,1]]-XV[nf[:,0]],XV[nf[:,2]]-XV[nf[:,0]])); med=nz(N[fi].mean(1)); nn=np.where((nn*med).sum(1,keepdims=True)>.2,med,med); V=XV; F=np.r_[F,nf]; N=np.r_[N,np.repeat(nn[:,None],3,1)]; t=np.r_[t,t[fi]]
    U=solda(V,F); E,fi=bordas(U); print('  tapa: voltas',_+1,'faces',len(F),'arestas abertas',len(E)); return V,F,N,t
def saia(V,F,f0,s):
    """faixa lisa por cima da borda de baixo do para-choque (esconde a borda ondulada do bruto). s=1 frente, -1 tras. devolve grade de pontos (angulo x altura)"""
    from scipy.ndimage import minimum_filter1d
    K=np.arange(0,85.,1.); C=V[F]; C=np.concatenate([C.reshape(-1,3),C.mean(1),(C[:,0]+C[:,1])/2,(C[:,1]+C[:,2])/2,(C[:,0]+C[:,2])/2]); ra=np.hypot((C[:,0]-f0)*s,C[:,1]); aa=np.degrees(np.arctan2(C[:,1],(C[:,0]-f0)*s)); na=(C[:,0]-f0)*s>.02; es=lambda x,g:gaussian_filter1d(np.r_[x[24:0:-1],x,x[-2:-26:-1]],g)[24:-24]; zm=np.full(len(K),np.nan)
    for i,k in enumerate(K):
        m=(abs(aa-k)<1.)&na&(C[:,2]<.40)
        if m.sum()>4: q=m&(ra>np.percentile(ra[m],98)-.09); zm[i]=np.percentile(C[q,2],1)
    ok=~np.isnan(zm); zm=np.interp(K,K[ok],zm[ok]); zb=es(minimum_filter1d(zm,9),6.); H=np.array([0,.012,.026,.040,.052]); R=[]
    for h in H:
        r=np.array([np.percentile(ra[q],96) if (q:=(abs(aa-k)<1.6)&na&(abs(C[:,2]-z-h)<.012)).sum()>3 else np.nan for k,z in zip(K,zb)]); ok=~np.isnan(r); r=np.interp(K,K[ok],r[ok]) if ok.sum()>9 else R[-1]*0+np.nan; R.append(r)
    R=np.array(R); R=np.where(np.isnan(R),np.nanmax(R,0),R); R=np.array([es(x,3.) for x in R]); R=np.maximum(R,R.max(0)-.030); R=np.r_[R[:1]-.030,R[:1]-.004,R]+.0025; R[-1]-=.004; H=np.r_[.004,0,H+np.r_[.004,0,0,0,0]]; an=np.radians(K); K_=(K,zb); return np.stack([np.c_[f0+s*r*np.cos(an),r*np.sin(an),zb+h] for r,h in zip(R,H)]),float((zm-zb).max()),K_
def lampada(V,F,tag,q,s,cap):
    """fundo, parede e lugares dos refletores da lente (tag q). s=1 olha para a frente"""
    f=F[tag==q]; u,i=np.unique(np.round(V[f].reshape(-1,3),5),axis=0,return_inverse=True); f=i.reshape(-1,3); f=f[(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,0]!=f[:,2])]; D,_,I_,o=mapa(u*1000,f,'frente' if s>0 else 'tras',2.); D=D*(1. if s>0 else 1.); M=~np.isnan(D); circ=[]; M=np.pad(M,2); D=np.pad(D,2,constant_values=np.nan); yy,xx=np.mgrid[:M.shape[0],:M.shape[1]]
    for lim in (.034,.026):
        d=edt(M)*.002; j=np.unravel_index(d.argmax(),d.shape); r=min(d[j]*.88,cap)
        if d[j]<lim: break
        if d[j]>cap*1.15:                                 # centro mais para dentro quando sobra espaco
            pass
        l=(o[0]+(j[1]-2+.5)*2.)/1000*(-1 if s>0 else 1); z=(o[1]-(j[0]-2+.5)*2.)/1000; w=np.hypot(yy-j[0],xx-j[1])*.002<r+.004; h=D[w&~np.isnan(D)]/1000; circ.append((l,z,r,h.min(),h.max())); M=M&~(np.hypot(yy-j[0],xx-j[1])*.002<r+.010)
    dep=max([b-a for *_,a,b in circ] or [0])+.062; dep=min(dep,.20); E,_=bordas(f); G=u+[-s*dep,-.018,0]; n=len(u); W=np.r_[f[:,::-1]+n]; par=[(a,b,b+n,a+n) for a,b in E]
    return u,f,G,W,par,[(l,z,r,(a-.008)*s,s) for l,z,r,a,b in circ]
def labio(V,F,zt,zb,x0=.325):
    """peca nova embaixo do para-choque: topo e fundo retos, contorno liso tirado do proprio para-choque na altura zt. grade (altura x angulo), so metade; o corpo e cortado em zt-.004 por quem chama"""
    K=np.arange(0,84.,1.); C=V[F]; C=np.concatenate([C.reshape(-1,3),C.mean(1),(C[:,0]+C[:,1])/2,(C[:,1]+C[:,2])/2,(C[:,0]+C[:,2])/2]); C=C[(C[:,0]>.12)&(abs(C[:,2]-zt-.008)<.014)&(C[:,1]>-.01)]; ra=np.hypot(C[:,0],C[:,1]); aa=np.degrees(np.arctan2(C[:,1],C[:,0]))
    r=np.array([np.percentile(ra[m],97) if (m:=abs(aa-k)<1.6).sum()>2 else np.nan for k in K]); ok=~np.isnan(r); r=np.interp(K,K[ok],r[ok]); r=gaussian_filter1d(np.r_[r[24:0:-1],r,2*r[-1]-r[-2:-26:-1]],2.2)[24:-24]
    k1=K[r*np.cos(np.radians(K))>x0].max(); an=np.linspace(0,k1,64); r=np.interp(an,K,r); an=np.radians(an); PR=[(zt+.003,-.016),(zt+.003,.0005),(zt-.001,.0035),(zt-.030,.0045),(zb+.022,.0035),(zb+.008,.000),(zb+.001,-.008),(zb,-.018),(zb,-.075)]
    return np.stack([np.c_[(r+o)*np.cos(an),(r+o)*np.sin(an),0*r+z] for z,o in PR])
def aplaina(V,F,k):
    """alisa um calombo: pontos marcados por k passam para a superficie dos vizinhos em volta (ajuste de segundo grau de f por l e z)"""
    i=np.where(k)[0]; c=V[i].mean(0); q=np.abs(V[:,1:]-c[1:]); R=np.ptp(V[i][:,1:],axis=0)/2; v=(q<R+.14).all(1)&~k&(abs(V[:,0]-np.median(V[i,0]))<.14); A=lambda P:np.c_[np.ones(len(P)),P[:,1]**2,P[:,2],P[:,2]**2]; w=np.ones(v.sum())
    for _ in range(12): s=np.linalg.lstsq(A(V[v])*w[:,None],V[v,0]*w,rcond=None)[0]; e=V[v,0]-A(V[v])@s; w=1/(1+(e/.004)**2)
    V=V.copy(); V[i,0]=A(V[i])@s; return V
