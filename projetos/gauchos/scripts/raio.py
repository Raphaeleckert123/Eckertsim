import numpy as np
from scipy.spatial.transform import Rotation as Rt
class Foto:
    def __init__(s,arq,i):
        g=np.load(arq);c=g['C'][i];s.R=Rt.from_rotvec(c[:3]).as_matrix();s.o=-s.R.T@(c[3:6]*[1,1,10])*1000;s.f=c[6]*1000;s.pp=g['pp'][i] if 'pp' in g.files else np.array([697,432.])
    def d(s,x,y):v=s.R.T@np.array([(x-s.pp[0])/s.f,(y-s.pp[1])/s.f,1]);return v/np.linalg.norm(v)
    def plano(s,x,y,eixo,v):d=s.d(x,y);return s.o+d*(v-s.o[eixo])/d[eixo]
    def acerta(s,R,x,y):
        d=s.d(x,y);q=R.intersects_location([s.o],[d],multiple_hits=False)[0];return q[0] if len(q) else np.full(3,np.nan)
    def px(s,P):Q=(np.atleast_2d(P)/1000-s.o/1000)@s.R.T;return Q[:,:2]/Q[:,2:]*s.f+s.pp
