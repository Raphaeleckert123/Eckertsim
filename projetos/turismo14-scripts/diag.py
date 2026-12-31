import numpy as np,sys; sys.path[:0]=['/home/user/ferr/tools/tripo','.']; import malha as K,json
c=sys.argv[1]; wb=json.load(open(c+'.json'))['entre_eixos']/1000; A=wb*(1-json.load(open(c+'.json'))['frente_peso'])
z=np.load(f'/tmp/vis-{c}.npz'); V,F,fr,tr=[z[k] for k in('V','F','fr','tr')]; P=V[F]; ar=np.linalg.norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]),axis=1)/2; vis=(fr+tr)>0
g=K.Glb(c+'-limpo.glb'); nos=dict((n,i) for i,n in g.nos()); M={n:g.malha(i,A) for n,i in nos.items()}; nm=[m['name'] for m in g.j['materials']]; corpo=[n for n in M if not n.startswith(('wheel_','steering_rim'))]; lab=np.concatenate([np.array([n+'/'+nm[k] for k in M[n][2]],dtype=object) for n in corpo if len(M[n][1])]+[np.full(len(M['wheel_'+r][1]),'roda',dtype=object) for r in K.RODAS]); NN=np.concatenate([M[n][4][M[n][1]].sum(1) for n in corpo if len(M[n][1])]+[M['wheel_'+r][4][M['wheel_'+r][1]].sum(1) for r in K.RODAS]); gg=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); s=(gg*NN).sum(1)>0; ruim=vis&(np.where(s,fr,tr)<np.where(s,tr,fr))
for l in np.unique(lab.astype(str)):
    k=lab==l; q=ruim&k
    if ar[q].sum()/ar[vis].sum()>.004:
        C=P[q].mean(1); w=ar[q]; h=np.histogramdd(C//[300,300,300],bins=1) and None; key,inv=np.unique((C//[300,300,300]).astype(int),axis=0,return_inverse=True); t=np.bincount(inv.ravel(),w); o=t.argsort()[::-1][:4]; print(c,l,round(100*w.sum()/ar[vis].sum(),2),'%',[((key[i]*300+150).tolist(),round(100*t[i]/ar[vis].sum(),2)) for i in o])
v,f,k,u,nn=M['cabine']; U=np.unique(np.round(v,2),axis=0,return_inverse=True)[1].ravel()[f]; X=np.zeros((U.max()+1,3)); X[U.ravel()]=v[f.ravel()]; a,b=K.farelo(X,U); print([X[b==q].mean(0).round().tolist() for q in np.where(a)[0]])
for nome,sel in (('corta',(lab=='cabine/chapa')&(abs(P[...,0]+400).max(1)<3)),('poco',(lab=='cabine/dark')&(abs(P[...,0]).max(1)<340)&(P[...,1].min(1)>300)&(P[...,1].max(1)-P[...,1].min(1)>100))):
    i=np.where(sel)[0][:5]; print(nome,[(P[k].mean(0).round().tolist(),(gg[k]/np.linalg.norm(gg[k])).round(2).tolist(),bool(s[k]),int(fr[k]),int(tr[k])) for k in i])
