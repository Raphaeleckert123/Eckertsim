import numpy as np
b=np.load('ba.npz'); X=dict(zip(b['marcos'],b['X'])); esp=b['esp']
par=[('cuboLF','cuboRF'),('portaFB','portaFBd'),('portaRB','portaRBd'),('portaCint','portaCintd'),('portaRT','portaRTd'),('vidPRT','vidPRTd'),('vidPRB','vidPRBd'),('frisoF','frisoFd'),('frisoR','frisoRd'),('macaF','macaFd'),('macaR','macaRd'),('chave','chaved'),('spoL','spoR'),('tetoL','tetoR'),('parachL','parachR'),('cantoL','cantoR'),('tampaBL','tampaBR'),('lantTL','lantTR')]
d=np.array([X[a]-X[c] for a,c in par]); m=np.array([(X[a]+X[c])/2 for a,c in par])
n=(d/np.linalg.norm(d,axis=1)[:,None]).mean(0); n/=np.linalg.norm(n)
for _ in range(20):
    w=1/(1+(np.linalg.norm(np.cross(d/np.linalg.norm(d,axis=1)[:,None],n),axis=1)/.02)**2); n=((d/np.linalg.norm(d,axis=1)[:,None])*w[:,None]).sum(0); n/=np.linalg.norm(n)
off=np.median(m@n); print('desvio do plano',((m@n)-off).round(3)); print('ang',[round(float(np.degrees(np.arccos(np.clip(q@n/np.linalg.norm(q),-1,1)))),1) for q in d])
# chão: RANSAC com normal perpendicular a n aprox
rng=np.random.default_rng(0); best=(0,)
for _ in range(4000):
    p=esp[rng.choice(len(esp),3,False)]; q=np.cross(p[1]-p[0],p[2]-p[0]); l=np.linalg.norm(q)
    if l<1e-6: continue
    q/=l; 
    if abs(q@n)>.15 or abs(q[1])<.5: continue
    k=(abs((esp-p[0])@q)<.03).sum()
    if k>best[0]: best=(k,q,p[0])
i=abs((esp-best[2])@best[1])<.04; c=esp[i].mean(0); g=np.linalg.svd(esp[i]-c)[2][2]; 
if (X['luzTeto']-c)@g<0: g=-g
print('chao',i.sum(),'inclin lateral',np.degrees(np.arcsin(g@n)))
up=g-(g@n)*n; up/=np.linalg.norm(up); fw=np.cross(n,up)  # n=esquerda
if (X['cuboLF']-X['cuboLR'])@fw<0: fw=-fw
s=2.361/np.linalg.norm(((X['cuboLF']-X['cuboLR'])@fw,(X['cuboLF']-X['cuboLR'])@up))
# origem: eixo dianteiro, chao sob ele
o=X['cuboLF']-((X['cuboLF']@n)-off)*n; h=(X['cuboLF']-c)@g/ (g@up); o=o-h*up
A=np.array([fw,n,up])*s
def T(p): return (np.atleast_2d(p)-o)@A.T
print('escala',s)
# nivela pelas rodas: gira no plano fw/up para cubos à mesma altura
a=T(X['cuboLR'])[0]; f=T(X['cuboLF'])[0]; t=np.arctan2(f[2]-a[2],f[0]-a[0]); print('arfagem do chao/rodas (graus)',np.degrees(t)); 
if __name__=='__main__':
    for k,v in X.items(): print(k,T(v)[0].round(3))
    print('chao sob LR',T(c+0*g)[0])
np.savez('eixo.npz',A=A,o=o)
