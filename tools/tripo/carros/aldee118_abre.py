"""Aldee 118, passo 1: original sem compressao (5 milhoes de triangulos) -> pontos soldados com a cor da textura (v.f32, i.u32, cor0.npy) e malha de 1,3 milhao (m.npz).
Uso: aldee118_abre.py <pasta com o.glb>; node reduz.mjs <pasta> 1300000; aldee118_abre.py <pasta> junta; depois nivela.py <pasta>"""
import numpy as np,struct,json,cv2,sys,time
if len(sys.argv)>2:
    d=sys.argv[1]; V=np.fromfile(d+'/v.f32','f4').reshape(-1,3); F=np.fromfile(d+'/r.u32','u4').reshape(-1,3).astype('i8'); u,i=np.unique(F,return_inverse=True); V=V[u]; F=i.reshape(-1,3); V=np.c_[-V[:,1],V[:,0],V[:,2]]; np.savez(d+'/m.npz',V=V,F=F,W=np.arange(len(V))); sys.exit()
d=sys.argv[1]; b=np.memmap(d+'/o.glb','u1'); n=struct.unpack('<I',bytes(b[12:16]))[0]; j=json.loads(bytes(b[20:20+n])); B=b[28+n:]
print(j['nodes'],j['materials'],[ (i.get('name'),i.get('mimeType')) for i in j['images']]); p=j['meshes'][0]['primitives']; print(len(p),p[0])
def ac(i):
    a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; o=v.get('byteOffset',0)+a.get('byteOffset',0); t={5126:'f4',5125:'u4',5123:'u2'}[a['componentType']]; c={'SCALAR':1,'VEC2':2,'VEC3':3}[a['type']]; s=v.get('byteStride') or np.dtype(t).itemsize*c
    return np.ndarray((a['count'],c),t,B,o,(s,np.dtype(t).itemsize)).copy()
p=p[0]; P=ac(p['attributes']['POSITION']); U=ac(p['attributes']['TEXCOORD_0']); F=ac(p['indices']).reshape(-1,3).astype('i8')
m=j['materials'][0]['pbrMetallicRoughness']['baseColorTexture']['index']; im=j['images'][j['textures'][m]['source']]; v=j['bufferViews'][im['bufferView']]; o=v.get('byteOffset',0); t=cv2.imdecode(np.array(B[o:o+v['byteLength']]),1)[...,::-1]; print(t.shape)
C=t[np.clip((U[:,1]*len(t)).astype(int),0,len(t)-1),np.clip((U[:,0]*t.shape[1]).astype(int),0,t.shape[1]-1)].astype('f4')
X=np.c_[P[:,0],-P[:,2],P[:,1]].astype('f8')          # z para cima
q=np.round((X-X.min(0))*2e5).astype('i8'); k=q[:,0]<<42|q[:,1]<<21|q[:,2]; _,a,w=np.unique(k,return_index=True,return_inverse=True); w=w.ravel(); nn=len(a); F=w[F]; F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2])]
c=np.stack([np.bincount(w,C[:,i],nn)/np.bincount(w) for i in range(3)],1).astype('f4'); V=X[a].astype('f4'); print('pontos',nn,'tri',len(F),V.min(0),V.max(0))
V.tofile(d+'/v.f32'); F.astype('u4').tofile(d+'/i.u32'); np.save(d+'/cor0.npy',c)
