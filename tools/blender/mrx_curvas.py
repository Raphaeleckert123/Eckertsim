"""Linhas do carro (ombro, arco de roda, bico...) como curvas 3D: uma spline que passa por cima das polilinhas lidas em varias fotos ao mesmo tempo, sem precisar casar ponto com ponto.
Mostra o erro numa foto deixada de fora e o do metodo de uma foto so (MC40). Uso: MRX_FOTOS=pasta python mrx_curvas.py borda|olho [curva1,curva2]; a saida alimenta as tabelas de mrx.py"""
import os,sys,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import surf,mrx_cam as K
from scipy.optimize import least_squares
from mrx_curvas_dados import D,I
from PIL import Image
from scipy.ndimage import map_coordinates,gaussian_filter
R=os.path.join(os.environ.get('MRX_FOTOS','.'),''); ARQ=K.FOTO; IMG={n:np.stack([gaussian_filter(c,.8) for c in np.asarray(Image.open(R+f).convert('RGB'),float).transpose(2,0,1)]) for n,f in ARQ.items()}
def encaixa(n,Q,m=3.):
    """Leva cada ponto lido a olho para a borda de cor mais forte, na normal da curva."""
    t=np.gradient(Q,axis=0); t/=np.linalg.norm(t,axis=1,keepdims=True); N=np.c_[-t[:,1],t[:,0]]; s=np.arange(-m-1,m+1.01,.25); out=Q.copy()
    for i,(q,nn) in enumerate(zip(Q,N)):
        P=q+s[:,None]*nn; C=np.stack([map_coordinates(c,[P[:,1],P[:,0]],order=1,mode='nearest') for c in IMG[n]]); g=np.abs(np.gradient(C,axis=1)).sum(0)*np.exp(-(s/m)**2); out[i]=q+s[g.argmax()]*nn
    d=np.linalg.norm(out-Q,axis=1); return out,d
def avalia(C,m=160): t=surf.chord(np.asarray(C)[:,None],.6); return surf.spl(t,C,np.linspace(0,t[-1],m))
SG={'L':1,'R':-1}
def dist(n,s,X,Q,cam):
    c=cam[K.N.index(n)][:7]; cur=[X*np.array([1,SG[s],1])] if s!='B' else [X[::-1]*np.array([1,-1,1]),X]; X=np.concatenate(cur); q=K.proj(c,X,K.F[n][0]); a,b=q[:-1],q[1:]; ab=b-a; L=(ab**2).sum(1)+1e-9
    w=Q[:,None]-a[None]; u=np.clip((w*ab).sum(2)/L,0,1); d=w-u[...,None]*ab; dd=(d**2).sum(2); j=dd.argmin(1); i=np.arange(len(Q)); sg=np.sign(w[i,j,0]*ab[j,1]-w[i,j,1]*ab[j,0]); return np.sqrt(dd[i,j])*sg
def ajusta(k,obs,cam,lam=.0045):
    C0=np.array(I[k],float)
    def f(p):
        C=p.reshape(-1,3); X=avalia(C); o=[dist(n,s,X,Q,cam) for n,s,Q in obs]; o.append(((C-C0)/np.array([400,30 if k!='faixa' and k!='aba' and k!='nariz' else 120,400 if k!='lamina' else 6])).ravel()); 
        if len(C)>2: o.append((np.diff(C-C0,2,axis=0)*lam).ravel())
        if k=='lamina': o.append([(C[0,1])/2])
        return np.concatenate(o)
    r=least_squares(f,C0.ravel(),loss='soft_l1',f_scale=3,max_nfev=60,x_scale=50); return r.x.reshape(-1,3)
def esc(n,cam): c=cam[K.N.index(n)]; return np.exp(c[6]-c[5])   # px por unidade
def unico(k,v,cam,l0):
    '''Metodo do MC40: cada ponto sai de UMA foto (a de lado), com a distancia lateral suposta; as outras fotos so conferem.'''
    n,s,Q=[o for o in v if o[0]=='lado'][0]; c=cam[K.N.index('lado')]; M=K.rod(c[:3]); t=np.array([c[3],c[4],np.exp(c[5])]); o=-M.T@t+K.C0; X=[]
    for q in Q: d=M.T@np.array([(q[0]-K.F['lado'][0][0])/np.exp(c[6]),(q[1]-K.F['lado'][0][1])/np.exp(c[6]),1.]); X.append(o+d*(l0-o[1])/d[1])
    return np.array(X)
if __name__=='__main__':
    cam=K.separa(np.load(K.ARQ))[2]; S=1.15; ks=sys.argv[2].split(',') if len(sys.argv)>2 else list(D); D={k:D[k] for k in ks}
    for k in ('ombro','ombrot','arcof','arcot','nariz','faixa'):
        if k not in D: continue
        l0=dict(ombro=755,ombrot=730,arcof=760,arcot=750,nariz=100,faixa=450)[k]; X=unico(k,D[k],cam,l0); f0,f1=X[:,0].min(),X[:,0].max(); h=[]
        for n,s,Q in D[k]:
            if n!='lado': h.append(np.abs(dist(n,s,X,Q,cam))/esc(n,cam)*S)
        h=np.concatenate(h); print('  MC40 (uma foto)',k,'nas outras fotos: med %.1f p90 %.1f'%(np.median(h),np.percentile(h,90)))
    res={}; tot={'olho':[],'borda':[]}; fora={'olho':[],'borda':[]}
    for k,v in D.items():
        for modo in ('olho','borda'):
            obs=[(n,s,encaixa(n,Q)[0] if modo=='borda' else Q) for n,s,Q in v]; C=ajusta(k,obs,cam); X=avalia(C)
            e=np.concatenate([np.abs(dist(n,s,X,Q,cam))/esc(n,cam)*S for n,s,Q in obs]); tot[modo].append(e); h=[]
            fs=sorted({n for n,_,_ in obs})
            if len(fs)>2 and modo==(sys.argv[1] if len(sys.argv)>1 else 'borda'):
                for nf in fs:
                    C2=ajusta(k,[o for o in obs if o[0]!=nf],cam); X2=avalia(C2); h.append(np.concatenate([np.abs(dist(n,s,X2,Q,cam))/esc(n,cam)*S for n,s,Q in obs if n==nf]))
                fora[modo].append(np.concatenate(h))
            print(k,modo,'erro mm med %.1f p90 %.1f'%(np.median(e),np.percentile(e,90)),' foto de fora %.1f p90 %.1f'%(np.median(np.concatenate(h)),np.percentile(np.concatenate(h),90)) if h else '',flush=True)
            if modo=='borda': res[k]=C
    for m in tot: print(m,'mediana %.1f rms %.1f'%(np.median(np.concatenate(tot[m])),np.sqrt((np.concatenate(tot[m])**2).mean())), 'fora %.1f'%np.median(np.concatenate(fora[m])) if fora[m] else '')
    np.savez('curvas_%s.npz'%ks[0],**res)
    for k,C in res.items(): X=avalia(C,9); print(k,' '.join('(%d,%d,%d)'%(a*S,b*S,(z+219)*S) for a,b,z in X))
