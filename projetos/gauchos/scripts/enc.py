import sys;sys.path.insert(0,'/home/user/eck/tools/tripo')
from lataria import *
n=sys.argv[1]
if n=='ajr':
    V,F=abre('t_ajr/');V,M=encaixa(V,F,{'F':(1283,295,268),'R':(-1055,295,268)},320.,520)
else:
    V,F=abre('t_gt40-p2/');V,M=encaixa(V,F,{'F':(1127,295,285),'R':(-1395,295,285)},290.,560)
print(M);np.savez(f't_{n}/enc.npz',P=V,F=F,cl=np.ones(len(F),int))
