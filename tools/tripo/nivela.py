"""Nivela pelos 4 centros de roda e poe em mm (f, l, z). base.py dir  (centros em rodas.json: [f,l,z,raio] FL FR RL RR; wb)"""
import numpy as np,json,sys
d=sys.argv[1]; z=np.load(d+'/m.npz'); V=z['V'].astype(float); R=json.load(open(d+'/rodas.json')); C=np.array(R['c']); r=C[:,3]; n=np.array([0,0,1.])
for _ in range(9):
    P=C[:,:3]-r[:,None]*n; A=np.c_[P[:,0],P[:,1],np.ones(4)]; s=np.linalg.lstsq(A,P[:,2],rcond=None)[0]; n=np.array([-s[0],-s[1],1]); n/=np.linalg.norm(n)
eix=(P[0]+P[1]-P[2]-P[3])/2; f=eix-n*(eix@n); f/=np.linalg.norm(f); l=np.cross(n,f); M=np.stack([f,l,n]); o=(P[0]+P[1])/2; o=o-n*(n@o-n@P.mean(0)); k=R['wb']/((P[0]+P[1]-P[2]-P[3])/2@f)
T=lambda X:(X-o)@M.T*k
W=T(V); Q=T(C[:,:3]); print('escala',k,'graus arf',np.degrees(np.arcsin(-n[0])),'rol',np.degrees(np.arcsin(-n[1]))); print('centros',np.round(Q),np.round(r*k)); print('caixa',np.round(W.min(0)),np.round(W.max(0)))
np.savez(d+'/b.npz',V=W,F=z['F'],W=z['W'],C=np.c_[Q,r*k],M=M,o=o,k=k)
