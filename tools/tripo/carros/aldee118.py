"""Aldee 118, passo 3: carroceria reduzida, vidros, rodas e piloto. Uso: aldee118.py <pasta de trabalho> <triangulos> <saida.glb>"""
import os,sys,numpy as np; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))); import comum as Q, math, tintas as T
from comum import *
D=sys.argv[1].rstrip('/')+'/'; alvo=int(sys.argv[2]); saida=os.path.abspath(sys.argv[3]); comeca(2.35,.42); S=.335
A=lambda n:D+n
g=np.load(D+'g2_.npz'); V0,F0=g['P'],g['F']; cl=np.load(D+'cor.npz')['cl']; V,F,cor=T.corta(V0,F0,cl,10,8,22)
m=I.mat; m('livery',(.006,.015,.075),.24,0,1.); m('escuro',(.013,.013,.015),.55); m('verde',(.012,.42,.020),.35); m('branco',(.72,.72,.70),.35); m('lanterna',(.42,.008,.010),.22); m('pisca',(.75,.20,.010),.25); m('farol',(.30,.32,.34),.10,.5); m('escape',(.27,.25,.23),.42,.35); m('cinza',(.16,.17,.16),.45,.2); m('banco',(.045,.045,.05),.8)
co=corpo(V,F,cor,['escuro','livery','verde','branco','lanterna','pisca','farol','escape','cinza','banco'],alvo,plana=True)
up=np.array([-.896,0,.444]); no=np.array([.444,0,.896]); o0=np.array([-400,-700,765])+no*300-up*60
def fora(O,E): p=O-no*300; f,l=p[...,0],abs(p[...,1]); return (E>318)&(f<-376-(l/660)**2.8*218)&(l<648+(f+620)*.35)&(l<648)&(p[...,2]<1076)
vidro('vidro_frente',V0,F0,(o0,(0,1,0),up,140,84),-no,10,fora,4,4)
def lado(O,E): f,h=O[...,0],O[...,2]; g=np.minimum.reduce([1047-h,h-734,f+1531,(790+(-877-f)*1.012-h)*.70,-868-f]); return (E>1400-752+(h-728)*.56+45)&(g>-6)
e=np.array([1,-1,1.])
for t,A_,B_ in (('R',V0,F0),('L',V0,F0)): ob=vidro('vidro_'+t,A_,B_,(np.array([-1570,-1400,715]),(1,0,0),(0,0,1),76,36),(0,1,0),10,lado,3); vs=ob.data.vertices; q=[v.co.x for v in vs]; (t=='L') and ([setattr(v.co,'x',-x) for v,x in zip(vs,q)],ob.data.flip_normals())
rodas(.276,.286,1.476,1.534,.225,.245,.170,('raios',8),.58)
for t,f,r in (('FL',0,.276),('FR',0,.276),('RL',-2.35,.286),('RR',-2.35,.286)): poco(t,f,r,.565,.80,.325,.15)
o=(-.845,S,.635); piloto(o,(-1.215,.345),(-1.375,.725),(-1.345,.905),(-.870,.450),(-.560,.300),cor='suit_az')
pedais(-.545,S,.235); tube('coluna_f',[(-.70,S,.600),(-.730,S,.606)],.045,'dark',28)
for t,s in (('L',1),('R',-1)): espelho(t,(-.905,s*.880,.768),(-.87,-.49*s,0),.135,.085)
grava(saida)
