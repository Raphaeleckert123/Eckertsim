import os
import numpy as np
from cams import base,proj
D=np.load(os.path.dirname(os.path.abspath(__file__))+'/feixe.npz');C={'L':(369.5,207.5),'Q':(277,277),'F':(277,277)}
crop=dict(L=lambda x,y:np.array((130+x/3,80+y/3)),Q=lambda x,y:np.array((130+x/5,155+y/5)),F=lambda x,y:np.array((170+x/6,110+y/6)))
def ray(cam,x,y):
    p=D[cam];q=crop[cam](x,y);r,u,d=base(*p[4:7]);v=d+r*(q[0]-C[cam][0])/(p[0]*1000)-u*(q[1]-C[cam][1])/(p[0]*1000);return p[1:4],v
def em(cam,x,y,k,val): o,v=ray(cam,x,y);return (o+v*(val-o[k])/v[k]).round(3)
def tri(*obs):
    A=np.zeros((3,3));b=np.zeros(3)
    for cam,x,y in obs: o,v=ray(cam,x,y);v=v/np.linalg.norm(v);M=np.eye(3)-np.outer(v,v);A+=M;b+=M@o
    X=np.linalg.solve(A,b);e=[np.linalg.norm(np.cross(ray(c,x,y)[1]/np.linalg.norm(ray(c,x,y)[1]),X-ray(c,x,y)[0])) for c,x,y in obs];return X.round(3),np.round(e,3)
import sys;sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import minelli_cam as KK
R=np.load(os.path.dirname(os.path.abspath(__file__))+'/cam.npy')
def emr(x,y,k,val):      # crop v/r.png; devolve f a frente do eixo dianteiro, z do chao
    u=x/2,30+y/2;d=np.array([(u[0]-646)/(R[0]*1000),(u[1]-484)/(R[0]*1000),1.])@(KK.BASE@KK.rot(R[1:4])) if 0 else None
    M=(KK.rot(R[1:4]).T@KK.BASE.T).T if 0 else None
    A=KK.rot(R[1:4]).T@KK.BASE.T      # q=(X-c)@A
    d=np.linalg.solve(A.T,np.array([(u[0]-646)/(R[0]*1000),(u[1]-484)/(R[0]*1000),1.]))
    c=R[4:7]+[-2.49,0,.2665];return (c+d*(val-c[k])/d[k]).round(3)
def prr(X): q=KK.proj(R,np.asarray(X,float)+[2.49,0,-.2665]);return (q-[0,30])*2
