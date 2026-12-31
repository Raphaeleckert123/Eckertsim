from ba import *
import sys;sys.path.insert(0,'/home/user/eck/tools/tripo')
from lataria import *
g=np.load('/home/user/w/t_gt40-p2/enc.npz');V=g['P'];F=g['F'];np.savez('/home/user/w/t_gt40-p2/v0.npz',V=V,F=F);R=raios(V,F)
sl=lambda f,z:R.intersects_location([[f,4000,z]],[[0,-1,0]],multiple_hits=False)[0][0]
I=dict(fw=[0,870,297],rw=[-2305,870,297])
for k,q in dict(j_fb=(-760,600),j_ft=(-912,825),j_rt=(-1335,830),j_rb=(-1318,600),pt_t=(-735,428),pt_b=(-735,115),hf_t=(-1700,325),hf_b=(-1700,225),dp_tr=(570,330),dp_tf=(680,335),dp_br=(600,100),dp_bf=(830,100)).items():I[k]=sl(*q)
I['ws_t']=np.array([-890,385,870.]);I['ws_b']=np.array([-600,430,600.]);I['ep_ft']=np.array([-2736,870,925.]);I['ep_rt']=np.array([-3034,870,937.]);I['ep_rb']=np.array([-3043,870,445.]);I['ts']=np.array([-3060,905,432.]);I['sp_i']=np.array([1000,530,90.]);I['sp_o']=np.array([960,905,50.]);I['lip']=np.array([925,0,330.])
B=lambda x,y:(1030-(1478-x)/2.178,212-(373-y)/2.178)
ob=[
 [('fw',1,568,478),('rw',1,1010,437),('ws_t',1,694,338),('ws_b',1,673,383),('j_fb',1,692,391),('j_ft',1,711,342),('j_rt',1,793,343),('j_rb',1,789,378),('pt_t',1,731,437),('pt_b',1,731,511),('hf_t',1,881,444),('hf_b',1,882,468),('dp_tr',1,424,478),('dp_tf',1,384,482),('dp_br',1,404,565),('dp_bf',1,339,567),('ep_ft',1,1079,319),('ep_rt',1,1116,318),('ep_rb',1,1114,403),('sp_o',1,293,572)],
 [('ep_ft',1,1360,390),('ep_ft',-1,119,382),('sp_i',1,1190,1065),('sp_i',-1,334,1065),('sp_o',1,1475,1110),('sp_o',-1,60,1105),('lip',0,760,908)],
 [('ep_rt',1,*B(365,330)),('ep_ft',1,*B(290,350)),('ep_rb',1,*B(372,885)),('ep_rt',-1,*B(1478,373)),('ep_rb',-1,*B(1462,680)),('ep_ft',-1,*B(1302,382)),('rw',1,*B(212,815)),('ts',1,*B(385,935)),('ts',-1,*B(1468,702))],
 [('fw',-1,574,542),('rw',-1,427,472),('ep_rt',-1,396,383),('ep_rb',-1,403,441),('ep_rt',1,593,361),('ep_ft',1,608,362),('ws_t',-1,583,403),('ws_t',1,692,394),('ws_b',-1,598,447),('ws_b',1,714,431),('j_rt',-1,554,401),('j_rb',-1,546,440),('sp_i',-1,763,628),('sp_i',1,950,567),('sp_o',-1,686,667),('sp_o',1,1001,558),('dp_tr',-1,622,561),('dp_tf',-1,634,570),('dp_bf',-1,684,666)]]
pp=np.array([(697,432),(768,768),(697,432),(697,432.)])
best=None
for y in(60,75):
  for yb in(155,165):
    c=[cam(y,5,6,.9,(-1100,0,400)),cam(0,3,25,16,(0,0,400)),cam(yb,15,4,.7,(-2600,0,400)),cam(-35,18,8,1.0,(-900,0,400))];s=resolve(ob,I,c,pp,{'fw':[(0,0,2),(2,299,5)],'rw':[(0,-2305,2),(2,301,5)]});print(y,yb,s[4])
    if best is None or s[4]<best[4]:best=s
nm,X,C,Rz,co=best;np.savez('/home/user/w/t_gt40-p2/ba.npz',C=C,X=X,I=np.array([I[k] for k in nm]),nm=nm,pp=pp)
for i,(c,rr) in enumerate(zip(C,Rz)):
    M=Rt.from_rotvec(c[:3]).as_matrix();e=-M.T@(c[3:6]*[1,1,10]);print('cam',i,'olho m',e.round(1),'f',c[6].round(2),'rms px',np.sqrt((rr**2).sum(1).mean()).round(1),sorted(zip(np.hypot(*rr.T).round(1).tolist(),[o[0] for o in ob[i]]))[-3:])
for k,x in zip(nm,X):print(k.ljust(6),np.round(I[k]).astype(int),np.round(x).astype(int),np.round(x-I[k]).astype(int))
