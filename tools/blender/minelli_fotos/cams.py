import numpy as np
from scipy.optimize import least_squares
# camera: F(px/1000), pos(f,l,z), look yaw/pitch/roll ; f frente, l esq, z cima
def base(yaw,pit,rol):
    d=np.array([np.cos(yaw)*np.cos(pit),np.sin(yaw)*np.cos(pit),np.sin(pit)]);r=np.array([np.sin(yaw),-np.cos(yaw),0]);u=np.cross(r,d);c,s=np.cos(rol),np.sin(rol);return r*c+u*s,u*c-r*s,d
def proj(p,X,C):
    r,u,d=base(*p[4:7]);D=np.asarray(X,float)-p[1:4];w=D@d;return np.stack([C[0]+p[0]*1000*(D@r)/w,C[1]-p[0]*1000*(D@u)/w],-1)
t=np.linspace(0,2*np.pi,72)
def pneu(f,s,r,w):return np.concatenate([np.stack([f+r*np.cos(t),np.full(72,s*(.735+e*w/2)),r+r*np.sin(t)],1) for e in(-1,1)])
c3=lambda x,y:(130+x/3,80+y/3)
LAT=dict(C=(369.5,207.5),pn=[(pneu(0,-1,.2475,.19),c3(790,383)+c3(1095,703),(1,1,1,1)),(pneu(-2.49,-1,.2665,.22),c3(30,282)+c3(222,517),(1,1,1,1)),(pneu(0,1,.2475,.19),c3(1257,165)+c3(1492,335),(0,1,1,0))],
 pt=[((-1.52,0,.945),c3(590,35),.7),((.755,-.565,.046),c3(1470,690),.7),((.33,-.565,.205),c3(1236,545),.5),((.33,.565,.205),c3(1537,322),.5),((.755,.0,.165),c3(1612,440),.5)])
def solve(D,p0):
    def res(p):
        R=[]
        for P,b,w in D['pn']: q=proj(p,P,D['C']);R+=[(q[:,0].min()-b[0])*w[0],(q[:,1].min()-b[1])*w[1],(q[:,0].max()-b[2])*w[2],(q[:,1].max()-b[3])*w[3]]
        for X,b,w in D['pt']: R+=list((proj(p,X,D['C'])-b)*w)
        return np.array(R)
    s=least_squares(res,p0,x_scale=[.3,1,1,.5,.3,.2,.1],loss='soft_l1',f_scale=2);return s.x,res(s.x),s.cost
if __name__=='__main__':
    b=None
    for yaw in (1.8,2.1,2.4,1.5):
        for F in (.6,.9):
            pos=np.array([-.8,0,.3])-3.5*np.array([np.cos(yaw),np.sin(yaw),-.35]);s=solve(LAT,[F,*pos,yaw,-.35,0])
            if b is None or s[2]<b[2]:b=s
    print(b[0].round(3),b[2],b[1].round(1));np.save('camlat.npy',b[0])
