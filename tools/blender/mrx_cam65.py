"""Traseira medida no carro 65 (mesma carroceria do 28): camera das duas fotos de tras ('T' = de tras, 'Q' = tres quartos) resolvida com os pontos que as seis fotos do 28 ja deram.
Nas duas fotos o 65 sai 62 mm mais alto atras que o 28; em65() ja desconta. Pixels lidos em prints de 1415x849 (T) e 1565x534 (Q). Uso: em65('T', (u, v), 'f'|'l'|'z', mm) -> (f, l, z); python mrx_cam65.py refaz a conta (dados_mrx/cam65.npy)."""
import os, sys
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Q
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mrx_cam as K
ARQ65 = os.path.join(os.path.dirname(K.ARQ), "cam65.npy")
C0=np.array([-1300,0,400.]); O={'T':(707,424),'Q':(770,455)}
def proj(c,X,n): q=(np.asarray(X,float)-C0)@Q.from_rotvec(c[:3]).as_matrix().T+np.array([c[3],c[4],np.exp(c[5])]); return np.array(O[n])+np.exp(c[6])*q[...,:2]/q[...,2:3]
# nome: (chute, sigma ou None, {foto+lado:(u,v)})
P={'HOOP':((-1690,210,1011),(40,15,15),{'TC':(617,38),'QC':(775,20)}),
'SC':((-2133,711,661),(20,15,15),{'TL':(372,248),'TR':(998,240),'QR':(745,222)}),
'LV1':((95,732,592),(25,20,20),{'TL':(473,97),'TR':(884,97),'QR':(1412,146),'QL':(1137,80)}),
'LV7':((-162,732,592),(25,20,20),{'TL':(468,122),'TR':(888,121),'QR':(1300,162),'QL':(1053,90)}),
'LR1':((-2665,732,636),None,{'QR':(554,262),'QL':(499,154)}),
'LR7':((-2905,732,620),None,{'QR':(420,290),'QL':(392,170)}),
'LO':((-3200,755,488),None,{'TL':(222,494),'TR':(1163,480),'QR':(327,340),'QL':(338,198)}),
'LI':((-3200,620,488),None,{'TL':(305,493),'TR':(1085,482)}),
'CO':((-3205,850,430),(None,8,None),{'TL':(168,575),'TR':(1222,557),'QR':(250,390)}),
'DE':((-3260,600,420),None,{'TL':(283,583),'TR':(1103,568)}),
'DL':((-3300,590,390),None,{'TL':(295,612),'TR':(1090,597),'QL':(288,211)}),
'SB':((-3330,850,120),(None,8,None),{'TL':(185,735),'TR':(1208,711),'QR':(268,500)}),
'BAR':((-3250,430,170),None,{'TL':(402,690),'TR':(1002,672)}),
'HT':((-2600,210,650),None,{'TC':(617,313),'QC':(518,178)}),
'POST':((-3350,113,450),None,{'TL':(624,480),'TR':(808,480)}),
}
names=list(P)
def side(k): return {'L':1,'R':-1,'C':1}[k]
az={'T':180,'Q':-118}
def res(x,det=False):
    c={'T':x[:7],'Q':x[7:14]}; R=x[14]; X=x[15:].reshape(-1,3); o=[];nm=[]
    for i,n in enumerate(names):
        g,s,ob=P[n]
        for k,uv in ob.items():
            w=1
            e=(proj(c[k[0]],X[i]*np.array([1,side(k[1]),1]),k[0])-uv)*w; o+=list(e); nm+=[n+k]*2
        if s:
            for j in range(3):
                if s[j]: o.append((X[i][j]-g[j])/s[j]); nm.append(n+'pri')
        for j in range(3): o.append((X[i][j]-g[j])/400); nm.append('fraco')
    for ctr,b in ((np.array([0,-GF,250.]),(1345,1432,217,325)),(np.array([-2760,-GR,253.]),(463,605,366,502))):
        t=np.linspace(0,2*np.pi,48); q=proj(c['Q'],ctr+np.stack([R*np.cos(t),0*t,R*np.sin(t)],1),'Q')
        o+=[(a-b_)*.7 for a,b_ in zip((q[:,0].min(),q[:,0].max(),q[:,1].min(),q[:,1].max()),b)]; nm+=['aro']*4
    o.append((R-182)/8); nm.append('R')
    return (np.array(o),nm) if det else np.array(o)
P_,G_,_=K.separa(np.load(K.ARQ)); GF,GR=G_[0]*1.15,G_[1]*1.15
for n,f in (('LI',-3200),('DE',-3260),('BAR',-3280),('POST',-3360)): P[n]=((f,)+P[n][0][1:],(12,None,None),P[n][2])
def em65(n, p, e, v):
    x = np.load(ARQ65); c = x[:7] if n == 'T' else x[7:14]; M = Q.from_rotvec(c[:3]).as_matrix(); o = -M.T@np.r_[c[3:5], np.exp(c[5])]+C0; d = M.T@np.r_[(np.array(p)-O[n])/np.exp(c[6]), 1.]; k = 'flz'.index(e); v = v+(62 if e == 'z' else 0); return (o+d*(v-o[k])/d[k]-[0, 0, 62]).round()


if __name__ == '__main__':
    best=None
    for eT in (20,):
     for dT in (7000,):
      for eQ in (20,):
       for fT,fQ in ((2000,2200),):
        def ini(a,e,d,f): return np.r_[Q.from_matrix(K.olha(a,e,0)).as_rotvec(),0,0,np.log(d),np.log(f)]
        x0=np.r_[ini(180,eT,fT*3.4,fT),ini(-105,eQ,fQ*3.6,fQ),182,np.array([P[n][0] for n in names],float).ravel()]
        sc=np.r_[np.tile([.05,.05,.05,100,100,.1,.1],2),5,np.full(3*len(names),50)]
        q=least_squares(res,x0,loss='soft_l1',f_scale=5,x_scale=sc,max_nfev=600)
        print(eT,eQ,fT,round(q.cost,1))
        if best is None or q.cost<best.cost: best=q
    x=best.x; o,nm=res(x,True)
    for n in names: print(n,x[15:].reshape(-1,3)[names.index(n)].round(0),' '.join('%s:%.0f'%(b,a) for a,b in zip(o,nm) if b.startswith(n) and abs(a)>2))
    print('aro',x[14],[round(a) for a,b in zip(o,nm) if b=='aro'])
    for k,i in (('T',0),('Q',7)): M=Q.from_rotvec(x[i:i+3]).as_matrix(); print(k,'dist',np.exp(x[i+5]).round(),'foc',np.exp(x[i+6]).round(), 'pos',(-M.T@np.r_[x[i+3:i+5],np.exp(x[i+5])]+C0).round())
    np.save(ARQ65, x)
