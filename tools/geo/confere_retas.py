import sys,json,numpy as np; sys.path.insert(0,'tools/geo'); from patrocinios import trk
for p in('guapore','taruma','santacruz','velopark'):
    ds,_,_,Lx,Z,A=trk(f'game/pistas/{p}/{p}.trk'); P=Lx[:,:2]; N=len(P); t=np.roll(P,-1,0)-np.roll(P,1,0); t/=np.hypot(*t.T)[:,None]; NN=np.c_[-t[:,1],t[:,0]]; k=int(12/ds); a=np.unwrap(np.arctan2(t[:,1],t[:,0])); tot=a[-1]-a[0]
    d=(np.roll(a,-k)-np.roll(a,k)+np.pi)%(2*np.pi)-np.pi; c=np.convolve(np.r_[d[-k:],d,d[:k]],np.ones(2*k+1)/(2*k+1),'valid')/(2*k*ds)
    on=abs(c)<1/900.; i0=int(np.flatnonzero(~on)[0]); s=None; print(p,'L',round(N*ds),'ds',round(ds,2))
    for j in range(i0,i0+N+1):
        o=on[j%N]
        if o and s is None: s=j
        if not o and s is not None:
            if (j-s)*ds>140:
                ix=np.arange(s,j)%N; 
                def dev(Q): u=Q[-1]-Q[0]; u/=np.hypot(*u); c0=Q.mean(0); _,_,V=np.linalg.svd(Q-c0); n=V[1]; n=n*np.sign((n*NN[ix[0]]).sum()); return (Q-c0)@n
                E=P[ix]+NN[ix]*Lx[ix,3:4]; D=P[ix]+NN[ix]*Lx[ix,2:3]; q=np.linspace(0,len(ix)-1,13).astype(int)
                print('  reta s %d a %d (%d m)'%(ix[0]*ds,ix[-1]*ds,(j-s)*ds)); [print('     ',n_,' '.join('%5.2f'%v for v in dev(Q)[q])) for n_,Q in(('eixo',P[ix]),('esq ',E),('dir ',D))]; print('      larg',' '.join('%5.1f'%v for v in (Lx[ix,3]-Lx[ix,2])[q]))
            s=None
