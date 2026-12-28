"""mapa.py dir : posicao 3D (mm) de cada texel -> pos.npy (2048,2048,3), nan onde vazio; e tex.png"""
import numpy as np,sys,struct,json
d=sys.argv[1]; b=open(d+'/d.glb','rb').read(); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+n]); B=b[28+n:]
def ac(i):
    a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; o=v.get('byteOffset',0)+a.get('byteOffset',0); t={5126:'f4',5125:'u4',5123:'u2'}[a['componentType']]; c={'SCALAR':1,'VEC2':2,'VEC3':3}[a['type']]; s=v.get('byteStride') or np.dtype(t).itemsize*c
    return np.ndarray((a['count'],c),t,B,o,(s,np.dtype(t).itemsize)).copy()
p=j['meshes'][0]['primitives'][0]; P=ac(p['attributes']['POSITION']); U=ac(p['attributes']['TEXCOORD_0']); F=ac(p['indices']).reshape(-1,3); im=j['images'][0]; v=j['bufferViews'][im['bufferView']]; open(d+'/tex.jpg','wb').write(B[v.get('byteOffset',0):v.get('byteOffset',0)+v['byteLength']])
print('nos',j['nodes'],im.get('mimeType'),len(P))
z=np.load(d+'/b.npz'); X=np.c_[P[:,0],-P[:,2],P[:,1]]; 
W=(X-z['o'])@z['M'].T*z['k']; print('confere',abs(np.sort(W[:,0])[::9999]-np.sort(z['V'][:,0])[::9999]).max() if len(W)==len(z['V']) else 'n difere')
N=2048; pos=np.full((N*N,3),np.nan,'f4'); rng=np.random.default_rng(0)
T=U[F]*N; A=abs((T[:,1,0]-T[:,0,0])*(T[:,2,1]-T[:,0,1])-(T[:,1,1]-T[:,0,1])*(T[:,2,0]-T[:,0,0]))/2; m=np.clip(np.ceil(A*5),4,4000).astype(int); i=np.repeat(np.arange(len(F)),m); r=rng.random((len(i),2)); k=r.sum(1)>1; r[k]=1-r[k]; w=np.c_[1-r.sum(1),r]
uv=(T[i]*w[...,None]).sum(1).astype(int)%N; pos[uv[:,1]*N+uv[:,0]]=(W[F[i]]*w[...,None]).sum(1); pos=pos.reshape(N,N,3); print('cheio',np.isfinite(pos[...,0]).mean()); np.save(d+'/pos.npy',pos); np.savez(d+'/uv.npz',P=W,U=U,F=F)
