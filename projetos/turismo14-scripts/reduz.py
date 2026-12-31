import sys,json,subprocess,time,numpy as np
def cantos(V,F,N,ang=34.,perto=9.,junto=0.):
    _,w=np.unique(np.round(V,2),axis=0,return_inverse=True); w=w.ravel()[F]; fn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); A=np.linalg.norm(fn,axis=1); fu=fn/np.maximum(A,1e-12)[:,None]; vv=w.ravel(); fc=np.arange(F.size)//3; o=np.argsort(vv,kind='stable'); vs=vv[o]; ini=np.r_[0,np.where(np.diff(vs))[0]+1]; q=np.diff(np.r_[ini,len(vs)]); S=np.zeros((F.size,3)); L=np.cos(np.radians(ang)); gr=np.repeat(np.arange(len(ini)),q); p0=ini[gr]; n_=q[gr]
    for k in range(q.max()): ok=k<n_; i=o[ok]; j=o[p0[ok]+k]; d=(fu[fc[i]]*fu[fc[j]]).sum(1); S[i]+=np.where(d>L,1.,0.)[:,None]*fn[fc[j]]
    S/=np.maximum(np.linalg.norm(S,axis=1,keepdims=True),1e-12); H=N[F].reshape(-1,3); b=((S*H).sum(1)>np.cos(np.radians(perto)))|((junto>0)&((fu[fc]*H).sum(1)>np.cos(np.radians(junto)))); S[b]=H[b]; X=V[F].reshape(-1,3); z=abs(X[:,1])<.05; S[z,1]=0; S/=np.maximum(np.linalg.norm(S,axis=1,keepdims=True),1e-12); return S.reshape(-1,3,3)
if __name__=='__main__':
    c,alvo,peso=sys.argv[1],sys.argv[2],sys.argv[3]; z=np.load(c+'-cheio.npz'); V,F,tag,N,R=[z[k] for k in('V','F','tag','N','R')]; V=V.astype(float); t0=time.time()
    key=F.astype('i8')*8+tag[:,None]; u,i=np.unique(key,return_inverse=True); Vs,Ns,tv=V[u//8],N[u//8],u%8; Fs=i.reshape(-1,3).astype('u4'); a=f'/tmp/s-{c}'; Vs.astype('f4').tofile(a+'.p'); Ns.astype('f4').tofile(a+'.n'); Fs.tofile(a+'.i'); json.dump({},open(a+'.json','w'))
    print(subprocess.run(['node','simp.mjs',a,str(alvo),peso],capture_output=True,text=True)); Fo=np.fromfile(a+'.o','u4').reshape(-1,3).astype('i8'); to=tv[Fo[:,0]]
    u,i=np.unique(Fo,return_inverse=True); i=i.reshape(-1,3); np.savez(c+'-corpo.npz',V=Vs[u],N=cantos(Vs[u],i,Ns[u]),F=i,tag=to,R=R); print(c,'pronto',len(Fo),np.bincount(to,minlength=7),'t',round(time.time()-t0))
