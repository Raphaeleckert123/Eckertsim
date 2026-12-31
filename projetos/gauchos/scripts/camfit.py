import sys;sys.path.insert(0,'/home/user/eck/tools/tripo')
from lataria import *
from scipy.spatial.transform import Rotation as Rt
g=np.load('t_mr18/enc.npz');V,F=g['P'],g['F'];R=raios(V,F)
def sobre(v,x,y):
    o,e,u,n=eixos(v);p=o+x*e+y*u+n*4000;q=R.intersects_location([p],[-n],multiple_hits=False)[0];return q[0]
ip=((-640,0,780),(0,1,0),(-.6,0,.8));G={}
G['fw']=np.array([0,-845,318.]);G['rw']=np.array([-2552,-835,331.])
for k,(x,y) in dict(ws_ub=(-300,160),ws_lb=(-402,-95)).items():G[k]=sobre(ip,x,y)
for k,(x,y) in dict(jt=(-1000,908),jb=(-862,668),jrt=(-1450,900),jrb=(-1440,722)).items():G[k]=sobre(LADO,x,y)
for k,(x,y) in dict(h_it=(-585,440),h_ot=(-835,465),h_ob=(-800,285),h_ib=(-600,300)).items():G[k]=sobre(FRENTE,x,y)
G['ep_f']=np.array([-2990,-760,985.]);G['ep_r']=np.array([-3365,-760,1000.]);G['ep_b']=np.array([-3365,-760,545.])
G['nt']=sobre(FRENTE,-75,176);G['wt']=sobre(CIMA,195,-385)
for k in G:print(k,G[k].round())
E_=lambda k:G[k]*[1,-1,1]   # esquerda do carro
ph=[ # (nome, lado, px)
 [('fw',1,484,449),('rw',1,828,461),('ws_ub',-1,393,285),('ws_ub',1,522,305),('ws_lb',-1,347,355),('ws_lb',1,512,366),('jt',1,530,306),('jb',1,519,374),('jrt',1,603,310),('jrb',1,606,362),('h_ot',-1,117,364),('h_it',-1,157,380),('h_ib',-1,145,412),('h_ob',-1,104,405),('h_it',1,374,415),('h_ot',1,432,411),('h_ob',1,410,463),('h_ib',1,368,457),('ep_f',1,890,311),('ep_r',1,933,313),('ep_b',1,918,430),('ep_f',-1,598,267),('ep_r',-1,638,268),('nt',-1,206,428),('nt',1,243,437),('wt',-1,322,351),('wt',1,386,360)],
 [('fw',1,612,440),('rw',1,876,395),('ws_ub',-1,362,235),('ws_ub',1,553,242),('ws_lb',-1,328,331),('ws_lb',1,522,336),('jt',1,566,240),('h_ot',-1,85,388),('h_it',-1,153,405),('h_ib',-1,141,452),('h_ob',-1,82,447),('h_it',1,482,418),('h_ot',1,560,402),('h_ob',1,553,460),('h_ib',1,483,465),('ep_f',1,908,185),('ep_r',1,940,184),('ep_b',1,930,338)]]
def deform(P,s): sl,sz,kc,sf=s; P=P*[sf,sl,sz]; z0=650*sz; return np.array([P[0],P[1],P[2] if P[2]<z0 else z0+(P[2]-z0)*kc])
def proj(c,P): X=Rt.from_rotvec(c[:3]).apply(P-np.array([-1200,0,450]));d=1/c[5]+X[:,2]; return np.c_[c[3]*1000+c[4]*1000*0+0,][:0] if False else np.c_[c[6]*X[:,0]/(1+c[5]*X[:,2])+c[3]*1000,c[6]*X[:,1]/(1+c[5]*X[:,2])+c[4]*1000]
def res(p,livre=True,out=False):
    s=[p[0],p[1],p[2],1.];r=[]
    for i,q in enumerate(ph):
        P=np.array([deform(G[k] if l<0 else E_(k),s) for k,l,_,_ in q]);u=proj(p[3+7*i:10+7*i],P);r.append(u-np.array([(a,b) for *_,a,b in q]))
    return r if out else np.r_[np.concatenate(r).ravel(),(p[0]-1)*30,(p[2]-1)*10]
def ini(yaw,pit):   # camera: x direita, y baixo, z profundidade; carro f frente, l esquerda, z cima
    y,t=np.radians(yaw),np.radians(pit);d=-np.array([np.cos(t)*np.cos(y),np.cos(t)*np.sin(y),np.sin(t)]);r=np.cross(d,[0,0,1]);r/=np.linalg.norm(r);b=np.cross(d,r);return Rt.from_matrix(np.array([r,b,d])).as_rotvec()
best=None
for y1 in(35,50):
  for y2 in(20,35):
    p0=np.r_[1,1,1,ini(y1,6),.5,.4,3e-5,.22,ini(y2,8),.5,.37,3e-5,.25]
    o=least_squares(res,p0,loss='soft_l1',f_scale=5,x_scale=np.r_[.1,.1,.1,[.1,.1,.1,.1,.1,1e-5,.05]*2],max_nfev=600)
    if best is None or o.cost<best.cost:best=o
p=best.x;print('custo',best.cost,'largura',p[0].round(3),'altura',p[1].round(3),'cabine extra',p[2].round(3),'persp',p[8],p[15])
for q,r in zip(ph,res(p,out=True)):
    print('rms',np.sqrt((r**2).sum(1).mean()).round(1));print(' '.join(f'{k}{"E" if l>0 else "D"}:{a:.0f},{b:.0f}' for (k,l,*_),(a,b) in zip(q,r)))
np.save('t_mr18/cams.npy',p)
