import numpy as np
from scipy.spatial.transform import Rotation as Rr
p=np.load('/home/claude/w/mcr/cam.npy');sy,sz=p[:2];print(sy,sz)
def pr(X,k=0):
    r=p[2+k*7:9+k*7];c=Rr.from_rotvec(r[:3]).as_matrix()@(np.array(X)*[1,sy,sz])+[r[3],r[4],np.exp(r[5])];return c[:2]/c[2]*np.exp(r[6])*1000+[550,425]
for n,y,t,b in (('diant',-.283,526,632),('tras',.286,534,644)):
    x=.215
    a=pr((x,y,.05));c=pr((x,y,.15));pz=np.linalg.norm(a-c)/(.1*sz); print(n,'px/un',pz,'pneu (un)',(b-t)/pz,'centro proj',pr((x,y,.06)),'chao z', 'un')
# se pneu=.57/.56 m -> escala
