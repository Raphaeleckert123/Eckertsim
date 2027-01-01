import carro,eixo,numpy as np
P={k:carro.carro(v)[0] for k,v in eixo.X.items()}
a=np.array([P[i] for i,j in eixo.par]); b=np.array([P[j] for i,j in eixo.par])
def R(w): 
    x,y,z=w; return np.array([[1,-z,0],[z,1,-x],[0,x,1]])@np.eye(3)
p=np.zeros(3) # yaw, roll, dy
def res(p):
    M=np.linalg.qr(R((p[1],0,p[0])))[0]; M=M*np.sign(np.diag(M)); A=a@M.T+[0,p[2],0]; B=b@M.T+[0,p[2],0]; return (A-B*[1,-1,1])
w=np.ones(len(a))
for _ in range(30):
    r=res(p); J=np.stack([(res(p+d)-r)/1e-5 for d in np.eye(3)*1e-5],-1); n=np.linalg.norm(r,axis=1); w=1/(1+(n/.02)**2); JJ=np.einsum('n,nij,nik->jk',w,J,J); p=p-np.linalg.solve(JJ,np.einsum('n,nij,ni->j',w,J,r))
print('yaw,roll graus,dy',np.degrees(p[:2]),p[2]); 
for (i,_),q in zip(eixo.par,res(p)): print(i,(q*1000).round())
M=np.linalg.qr(R((p[1],0,p[0])))[0]; M=M*np.sign(np.diag(M)); np.savez('simet.npz',M=M,dy=p[2])
