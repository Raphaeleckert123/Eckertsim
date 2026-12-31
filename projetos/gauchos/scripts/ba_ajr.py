from ba import *
g=np.load('/home/user/w/t_ajr/enc.npz');V=g['P'];F=g['F']
import sys;sys.path.insert(0,'/home/user/eck/tools/tripo')
from lataria import *
R=raios(V,F)
def sl(f,z):o,e,u,n=eixos(LADO);p=np.array([f,4000,z]);return R.intersects_location([p],[[0,-1,0]],multiple_hits=False)[0][0]
def sf(l,z):return R.intersects_location([[4000,l,z]],[[-1,0,0]],multiple_hits=False)[0][0]
I=dict(fw=[0,970,322],rw=[-2698,970,322])
for k,q in dict(j_ft=(-900,900),j_fb=(-790,715),jr_t=(-1440,900),jr_b=(-1530,715),cx_t=(-1760,430),cx_b=(-1760,250),pf_b=(-1160,70),ta_b=(-3530,75),cx7=(-1255,390)).items():I[k]=sl(*q)
for k,q in dict(wt=(5,925),wb=(5,690),h_t=(840,575),h_bi=(700,215),h_bo=(820,215),nz=(110,215)).items():I[k]=sf(*q)
I['ft']=np.array([0,850,722.]);I['sc']=np.array([-1000,170,1075.]);I['sc_t']=np.array([-1000,150,1140.])
I['ep_ft']=np.array([-3600,935,955.]);I['ep_rb']=np.array([-3900,935,365.]);I['ep_fb']=np.array([-3650,935,365.]);I['rf']=np.array([-3420,960,640.])
ob=[
 [('fw',1,441,457),('rw',1,893,458),('j_ft',1,597,352),('j_fb',1,577,385),('jr_t',1,684,357),('jr_b',1,672,386),('cx_t',1,740,437),('cx_b',1,740,462),('pf_b',1,635,497),('ta_b',1,1028,496),('sc',1,608,327),('sc_t',1,608,318),('ep_ft',1,1050,357),('ep_rb',1,1123,453),('ep_fb',1,1060,450),('rf',1,1008,408),('ep_ft',-1,980,335),('ep_fb',-1,984,412),('ft',1,441,392),('ft',-1,470,371)],
 [('sc',1,732,272),('sc',-1,654,272),('sc_t',1,728,250),('sc_t',-1,656,250),('wt',0,692,319),('wb',0,692,403),('h_t',1,1002,453),('h_t',-1,363,450),('h_bi',1,967,602),('h_bi',-1,416,604),('h_bo',1,1005,605),('h_bo',-1,364,600),('nz',1,735,600),('nz',-1,643,600),('ep_ft',1,917,312),('ep_ft',-1,469,312),('j_fb',1,828,388),('j_fb',-1,558,388),('j_ft',1,798,333),('j_ft',-1,588,333)],
 [('fw',1,727,466),('rw',1,946,445),('sc',1,667,317),('sc',-1,625,319),('wt',0,626,351),('wb',0,578,404),('h_t',1,679,431),('h_t',-1,385,428),('h_bi',1,608,500),('h_bo',1,634,502),('h_bo',-1,352,495),('nz',1,497,498),('nz',-1,463,500),('cx_t',1,856,436),('cx_b',1,856,464),('pf_b',1,803,510),('ta_b',1,1014,481),('ep_ft',1,1023,328),('ep_fb',1,1023,428),('ep_rb',1,1056,430),('rf',1,1006,390),('j_ft',1,693,352),('j_fb',1,700,393)]]
c0=[cam(90,6,9,1.4,(-1400,0,500)),cam(0,5,6,1.2,(-600,0,550)),cam(35,3,22,4.5,(-1300,0,450))]
best=None
for y in(28,38,50):
  for d in(12,25):
    c=[c0[0],c0[1],cam(y,3,d,d*.2,(-1300,0,450))];s=resolve(ob,I,c,np.array([697,432.]),{'fw':[(0,0,2),(2,306,3)],'rw':[(0,-2698,2),(2,321,3)],'h_bi':(0,826,8),'h_bo':(0,815,8),'h_t':(0,465,15)})
    if best is None or s[4]<best[4]:best=s
nm,X,C,Rz,co=best
print('custo',co);np.savez('t_ajr/ba.npz',C=C,X=X,I=np.array([I[k] for k in nm]),nm=nm)
for i,(c,rr) in enumerate(zip(C,Rz)):
    M=Rt.from_rotvec(c[:3]).as_matrix();e=-M.T@(c[3:6]*[1,1,10]);print('cam',i,'olho m',e.round(1),'f',c[6].round(2),'rms px',np.sqrt((rr**2).sum(1).mean()).round(1),'pior',max(zip(np.hypot(*rr.T).round(1),[o[0] for o in ob[i]])))
print('ponto   bruto(f,l,z)  foto  dif')
for k,x in zip(nm,X):print(k.ljust(6),np.round(I[k]).astype(int),np.round(x).astype(int),np.round(x-I[k]).astype(int))
