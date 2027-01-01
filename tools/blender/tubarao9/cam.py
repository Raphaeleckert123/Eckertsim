# resolve a camera de cada foto pelos pontos lidos nela (x esq, y tras, z cima) e salva cams.json
import json,numpy as np; from scipy.optimize import least_squares; from scipy.spatial.transform import Rotation as Q
d=json.load(open('/home/claude/eckertsim/data/tubarao9/cameras.json'))['P']; G=lambda k,s=1:(s*d[k][0],d[k][2],d[k][1])
HI={'fin':'fin','finf':'finf'}
fotos={'0256':dict(off=(115,415),e=350/960,y0=868,yaw=-.45,p=[(G('H',-1),(100,1163)),(G('H'),(552,1180)),(G('eTF',-1),(418,952)),(G('eBF',-1),(418,998)),(G('eTF'),(912,968)),(G('eBF'),(912,1018)),(G('hoop'),(567,898)),(G('WF'),(655,1190)),(G('WR'),(868,1165)),(G('mi',-1),(185,1045)),(G('fin'),(678,922))]),
'0267':dict(off=(810,260),e=315/960,y0=350,yaw=.45,p=[(G('H',-1),(345,727)),(G('H'),(850,700)),(G('eTF',-1),(45,455)),(G('eBF',-1),(45,515)),(G('eTF'),(607,430)),(G('eBF'),(607,480)),(G('hoop'),(505,382)),(G('WF',-1),(268,755)),(G('WR',-1),(92,675)),(G('mi'),(772,548)),(G('fin'),(315,396)),(G('finf'),(435,430))]),
'3662':dict(off=(440,215),e=.5,y0=0,yaw=1.2,p=[(G('WF',-1),(718,270)),(G('WR',-1),(190,250)),(G('fin'),(105,92)),(G('finf'),(402,100)),(G('pTR',-1),(78,198)),(G('pTF',-1),(125,198)),(G('pBF',-1),(125,245)),(G('pBR',-1),(78,245)),((0,-.825,.045),(937,283))])}
R={}
for k,f in fotos.items():
    X=np.array([a for a,_ in f['p']]); U=np.array([((u)*f['e']+f['off'][0],(w-f['y0'])*f['e']+f['off'][1]) for _,(u,w) in f['p']])-[671,449]; best=None
    for yaw in (-1.3,-1,-.6,-.3,0,.3,.6,1,1.3):
        fr=np.array([np.sin(yaw),np.cos(yaw),-.12]); fr/=np.linalg.norm(fr); rt=np.cross(fr,[0,0,1]); rt/=np.linalg.norm(rt); up=np.cross(rt,fr); r0=Q.from_matrix(np.stack([rt,up,-fr])).as_rotvec()
        def res(p): w=Q.from_rotvec(p[:3]).apply(X-[0,1.4,.4])+[p[3],p[4],-np.exp(p[5])]; F=np.exp(p[6]); return np.r_[(np.stack([-F*w[:,0]/w[:,2],F*w[:,1]/w[:,2]],1)-U).ravel(),(p[6]-np.log(4500))*3]
        x=least_squares(res,np.r_[r0,0,0,np.log(25),np.log(3000)],loss='soft_l1',f_scale=2,max_nfev=300)
        if best is None or x.cost<best.cost: best=x
    p=best.x; e=np.linalg.norm(res(p)[:-1].reshape(-1,2),axis=1); print(k,'erro px',e.round(1),'dist',np.exp(p[5]).round(1),'f',np.exp(p[6]).round())
    M=np.eye(4); q=Q.from_rotvec(p[:3]).as_matrix(); M[:3,:3]=q; M[:3,3]=np.array([p[3],p[4],-np.exp(p[5])])-q@np.array([0,1.4,.4]); R[k]=dict(M=np.linalg.inv(M).tolist(),f=float(np.exp(p[6])))
json.dump(R,open('cams.json','w'))
