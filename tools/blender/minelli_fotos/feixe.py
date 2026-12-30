import os
import numpy as np,io,sys
from px import prr,KK,R as RR0
from scipy.optimize import least_squares
from cams import *
o=sys.stdout;sys.stdout=io.StringIO();import azul as Z;sys.stdout=o
c=dict(L=lambda x,y:np.array((130+x/3,80+y/3)),Q=lambda x,y:np.array((130+x/5,155+y/5)),R=lambda x,y:np.array((170+x/6,110+y/6)),r=lambda x,y:np.array((x,y),float))
# nome: (chute f,l,z), sim, obs[(camera, crop, x,y, sinal de l, peso)]   direita do carro: l<0
S={
'tot_f':((.35,-.125,.37),1,[('Q','Q',1068,697,1,1),('Q','Q',1265,668,-1,1),('F','R',452,1165,1,1),('F','R',812,1163,-1,1),('L','L',1385,355,1,1),('L','L',1437,318,-1,1)]),
'tot_t':((.28,-.125,.39),1,[('Q','Q',1045,662,1,1),('Q','Q',1250,632,-1,1),('F','R',462,1100,1,1),('F','R',815,1097,-1,1),('L','L',1355,335,1,1),('L','L',1425,300,-1,1)]),
'fx_f':((-.13,-.08,.5),1,[('Q','Q',940,460,1,1),('Q','Q',1068,452,-1,1),('F','R',540,765,1,1),('F','R',760,773,-1,1),('L','L',1185,238,1,1),('L','L',1220,213,-1,1)]),
'fx_t':((-.19,-.08,.52),1,[('Q','Q',920,437,1,1),('Q','Q',1047,430,-1,1),('F','R',540,722,1,1),('F','R',760,712,-1,1),('L','L',1155,232,1,1),('L','L',1190,209,-1,1)]),
'push':((-.09,-.17,.42),1,[('Q','Q',808,520,1,1),('L','L',1068,300,1,1),('F','R',450,858,1,.7),('F','R',862,865,-1,.7)]),
'hoop':((-1.52,0,.945),0,[('Q','Q',560,35,1,1),('L','L',590,37,1,1),('F','R',650,95,1,1)]),
'wbf':((.755,-.565,.046),1,[('Q','Q',785,1225,1,1),('Q','Q',1805,1010,-1,.7),('L','L',1470,690,1,1),('F','r',112,430,1,1),('F','r',440,432,-1,1)]),
'wtt':((.33,-.565,.2),1,[('Q','Q',650,905,1,1),('Q','Q',1560,712,-1,.5),('L','L',1238,545,1,1),('L','L',1537,322,-1,.7),('F','r',130,338,1,1),('F','r',416,338,-1,1)]),
'rw':((-2.95,-.455,.79),1,[('Q','Q',150,93,1,.6),('Q','Q',530,90,-1,.6),('L','L',105,155,1,.6),('L','L',345,95,-1,.6),('F','R',400,165,1,.6),('F','R',910,170,-1,.6)]),
'tip':((.75,-.11,.14),1,[('Q','Q',1215,965,1,.6),('Q','Q',1405,930,-1,.6),('F','r',242,387,1,.6),('F','r',309,387,-1,.6),('L','L',1585,472,1,.6),('L','L',1615,430,-1,.6)]),
'boca':((-.83,-.19,.65),1,[('Q','Q',690,310,1,.4),('Q','Q',880,300,-1,.4),('F','R',475,485,1,.4),('F','R',850,485,-1,.4),('L','L',890,200,1,.3),('L','L',920,170,-1,.3)]),
}
S['jseam']=((-.67,-.25,.33),1,[('Q','Q',590,535,1,.5),('L','L',835,380,1,.5),('F','R',395,850,1,.5)]);pass
c['v']=lambda x,y:np.array((x,y),float)/2
C={'V':0,'L':(369.5,207.5),'Q':(277,277),'F':(277,277)}
z=Z.p
def pn(P,b,p,CC): q=proj(p,P,CC);return [q[:,0].min()-b[0],q[:,1].min()-b[1],q[:,0].max()-b[2],q[:,1].max()-b[3]]
K=list(S)
def un(v): return dict(L=v[:7],Q=v[7:14],F=v[14:21]),v[21:].reshape(-1,3)
def res(v,det=False):
    RP=v[-13:];v=v[:-13];k,P=un(v);R=list(KK.res(RP)[::3]*.7)+[(RP[7]-2.49)*200];D={}
    for (n,X) in zip(K,P):
        X=X.copy();X[1]*=S[n][1]
        for cam,cr,x,y,s,w in S[n][2]: e=(KK.proj(RP,np.array([X*[1,s,1]])+[2.49,0,-.2665])[0]-[0,30]-c[cr](x,y))*1. if cam=='V' else proj(k[cam],[X*[1,s,1]],C[cam])[0]-c[cr](x,y);R+=list(e*w);D.setdefault(n,[]).append((cam,e.round(1).tolist()))
        R+=[0 if S[n][1] else 0]
    for P0,b,w in LAT['pn']: R+=list(np.array(pn(P0,b,k['L'],C['L']))*w*np.array(.6))
    for x0,x1,yt,yb,f,r,w,s in Z.O: R+=list(np.array(pn(pneu(f,s,r,w),(x0,yt,x1,yb),k['F'],C['F']))*[1,1,1,.4])
    return D if det else np.array(R)
p0=[*np.load('camlat.npy')];yF=np.pi
F0=[z[0],z[1],z[2],z[3],np.pi-z[5]*0,-z[4],0]
b=None
for d in (3.5,):
  for yw in (np.pi-.45,):
    q=np.array([-.1,0,.3])-d*np.array([np.cos(yw),np.sin(yw),-.33])
    v0=np.r_[p0,[d*.27/1.1*.8,*q,yw,-.32,0],F0,np.ravel([S[n][0] for n in K]),RR0]
    s=least_squares(res,v0,loss='soft_l1',f_scale=1.5,x_scale=np.r_[np.tile([.3,1,1,.5,.3,.2,.1],3),np.full(3*len(K),.1),np.full(13,.1)],max_nfev=400)
    print(d,yw,s.cost)
    if b is None or s.cost<b.cost:b=s
k,P=un(b.x[:-13]);print('V',b.x[-13:].round(3),abs(KK.res(b.x[-13:])).mean())
for n in k:print(n,k[n].round(3))
for n,X in zip(K,P):print(n,X.round(3),res(b.x,1)[n])
np.savez('feixe.npz',P=P,K=K,V=b.x[-13:],**k)
