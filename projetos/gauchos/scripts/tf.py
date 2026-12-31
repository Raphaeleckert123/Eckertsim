import sys;sys.path.insert(0,'/home/user/eck/tools/tripo')
from lataria import *
import os
g=np.load('t_mr18/enc.npz');V,F=metade(g['P'],g['F'],-1);V=lapida(V,F,5,22.,8)
from concurrent.futures import ProcessPoolExecutor
def f(a):
    n,c,v=a;X=faira(V,F,c,v);P,G=T.espelha(X,F)[:2];np.savez(f't_mr18/f{n}.npz',P=P,F=G,cl=np.ones(len(G),int))
if __name__=='__main__':
    with ProcessPoolExecutor(3) as e:list(e.map(f,[(0,70,26),(1,140,26),(2,140,45)]))
