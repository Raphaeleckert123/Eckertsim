import sys;sys.path.insert(0,'/home/user/eck/tools/tripo')
from lataria import *
g=np.load('t_ajr/enc.npz');V,F=g['P'],g['F'];wb=2698.
V,F=metade(V,F,1)
# pneu e roda do bruto: tudo dentro do cilindro sai; o arco da chapa fica
for x,r,l0 in((0,333,470),(-wb,331,560)): V,F=risca(V,F,np.maximum(np.hypot(V[:,0]-x,V[:,2]-322)-r,l0+V[:,1]))
m=V[F].mean(1);k=np.zeros(len(F),bool)
for x,r,l0 in((0,333,470),(-wb,331,560)):k|=(np.hypot(m[:,0]-x,m[:,2]-322)<r)&(-m[:,1]>l0)
V,F=usa(V,F[~k])
V,F=risca(V,F,np.maximum(V[:,2]-54,V[:,0]-420));m=V[F].mean(1);V,F=usa(V,F[~((m[:,2]<54)&(m[:,0]<420))])
V,F=apaga(V,F,(-2230,-1640,0,260,1003,1100),(-4200,-3575,900,1100,300,1100),(-4200,-3560,0,1100,700,1100),(-3900,-3330,0,330,648,1100))
V,F=ilhas(V,F,1500)
np.savez('t_ajr/a1b.npz',V=V,F=F);print(len(F))
