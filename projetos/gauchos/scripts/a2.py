import sys;sys.path.insert(0,'/home/user/eck/tools/tripo')
import bpy
from lataria import *
g=np.load('t_ajr/a1b.npz');V,F=g['V'],g['F'];C={}
v1=((0,0,0),(.87,.5,0),(0,0,1))
P=leva(V,F,LADO,[(455,150),(455,330),(620,330),(790,290),(830,235),(830,150)],v1)
V,F=derrete(V,F,v1,P,140,20,'aleta')
v2=((0,0,0),(.12,1,0),(-.6,0,.8))
f0=[(-700,214),(-688,330),(-690,440),(-722,520),(-790,572),(-850,586),(-893,560),(-902,480),(-890,360),(-862,250),(-845,212)]
P=leva(V,F,FRENTE,f0,v2);V,F=derrete(V,F,v2,Polygon(P).buffer(22).exterior.coords,60,15,'farol');fo=molde(V,F,v2,P,5,6,nome='farol');C['farol']=chapa(v2,fo,P,3.,22,9.)
V,F=derrete(V,F,CIMA,[(650,-345),(650,320),(955,320),(955,-345)],60,30,'grade F');V,F=derrete(V,F,CIMA,[(615,-3020),(615,-2465),(945,-2465),(945,-3020)],60,30,'grade R')
V,F=T.espelha(V,F)[:2]
np.savez('t_ajr/a2.npz',V=V,F=F,cl=np.ones(len(F),int),**{f'{n}_{x}':a for n,c in C.items() for x,a in zip('vfm',c)})
