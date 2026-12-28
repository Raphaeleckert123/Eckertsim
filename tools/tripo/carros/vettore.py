"""Metalmoro Vettore, passo 3: carroceria reduzida, vidros, rodas, cabine, gaiola e piloto. Uso: vettore.py <pasta de trabalho> <triangulos> <saida.glb>"""
import os,sys,numpy as np; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))); import comum as Q, math, tintas as T
from comum import *
D=sys.argv[1].rstrip('/')+'/'; alvo=int(sys.argv[2]); saida=os.path.abspath(sys.argv[3]); comeca(2.36,.44); S=.268
A=lambda n:os.path.join(os.path.dirname(os.path.abspath(__file__)),n)
from PIL import Image
def marca(V,cl,img,c,w,h,cor=0):                      # numero pintado nas duas portas, lido certo dos dois lados
    M=np.array(Image.open(img).convert('L'))<110; cl=cl.copy()
    for s in (1,-1):
        k=np.where((V[:,1]*s>740)&(abs(V[:,0]-c[0])<w/2)&(abs(V[:,2]-c[1])<h/2))[0]; x=((V[k,0]-c[0])*-s/w+.5)*M.shape[1]; y=(.5-(V[k,2]-c[1])/h)*M.shape[0]; cl[k[M[y.astype(int)%M.shape[0],x.astype(int)%M.shape[1]]]]=cor
    return cl
g=np.load(D+'g.npz'); V0,F0=g['P'],g['F']; cl=np.load(D+'cor.npz')['cl']; cl=marca(V0,cl,A('vettore_01.png'),(-1075,535),500,360)
V,F,cor=T.corta(V0,F0,cl,5,10)
m=I.mat; m('cinza',(.022,.022,.024),.5); m('livery',(.68,.655,.60),.28,0,1.); m('escuro',(.012,.012,.014),.55); m('snorkel',(.10,.105,.11),.35,.5); m('lanterna',(.42,.008,.010),.22); m('farol',(.16,.17,.19),.10,.6)
co=corpo(V,F,cor,['escuro','livery','snorkel','lanterna','farol'],alvo,plana=True)
placa('faixa_vettore',co,(-.655,0,1.052),.80,.072,A('vettore_faixa.png'),(-.64,0,-.768),(-.768,0,.64),.0015,60)
W=np.array([-340.,0,805]); passa=lambda lim:(lambda O,E:E>lim)
# para-brisa: raios da frente para tras, na inclinacao da normal
n=np.array([-.64,0,-.768]); up=np.array([-.768,0,.64]); o0=np.array([-340,-640,805])-n*300-up*60; c0=lambda O,E:(E>300+75)&(abs(O[...,1])<560)
vidro('vidro_frente',V0,F0,(o0,(0,1,0),up,128,56),n,10,c0,4)
for s,t in ((1,'L'),(-1,'R')): vidro('vidro_'+t,V0,F0,(np.array([-1560,s*1400,790]),(1,0,0),(0,0,1),110,36),(0,-s,0),10,lambda O,E:(E>1400-430)&(O[...,2]>835)&(O[...,2]<1100),3)
rodas(.305,.315,1.56,1.655,.218,.250,.222,('raios',10),.62)
for t,f,r in (('FL',0,.305),('FR',0,.305),('RL',-2.36,.315),('RR',-2.36,.315)): poco(t,f,r,.62,.86,.355,.15)
o=(-.800,S,.690); piloto(o,(-1.150,.445),(-1.262,.775),(-1.215,.945),(-.835,.470),(-.515,.330),cor='suit_az')
pedais(-.515,S,.265); alavanca(-.86,0,.455); tube('coluna_f',[(-.60,S,.655),(-.672,S,.665)],.045,'dark',28); chaves(-.655,-.185,.035,.655,.735)
# acabamento por dentro da faixa do para-brisa e gaiola
P=np.array([v.co[:] for v in bpy.data.objects['vidro_frente'].data.vertices]); fv,lv,hv=P[:,1]-I.A,-P[:,0],P[:,2]; X=lambda l,h:np.stack([1+0*l,h,h*h,l*l,l*l*h,l**4],1); cc=np.linalg.lstsq(X(lv,hv),fv,rcond=None)[0]; l=np.linspace(-.47,.47,48); B=[]
for h,e in ((1.05,.006),(1.024,.006),(1.024,.012),(1.05,.012)): h_=h+0*l; f_=X(l,h_)@cc; B+=[(a-e*.64,b,c-e*.77) for a,b,c in zip(f_,l,h_)]
obj('faixa_dentro',B,[(j*48+i,j*48+i+1,((j+1)%4)*48+i+1,((j+1)%4)*48+i) for j in range(4) for i in range(47)],'dark')
for s in (1,-1):
    tube('gaiola',[(-1.52,s*.50,.33),(-1.52,s*.515,.70),(-1.51,s*.505,.86),(-1.50,s*.40,1.035),(-1.50,0,1.05)],.019,'cinza',14); tube('gaiola',[(-1.50,s*.41,1.03),(-1.15,s*.415,1.072),(-.80,s*.43,1.060),(-.62,s*.485,.965),(-.50,s*.535,.80)],.017,'cinza',14)
tube('gaiola',[(-1.52,.50,.36),(-1.505,-.42,1.0)],.017,'cinza',12)
import json
for t in ('L','R'):
    c,n=json.load(open(A('vettore_espelhos.json')))[t]; espelho(t,c,n,.118,.066)
grava(saida)
