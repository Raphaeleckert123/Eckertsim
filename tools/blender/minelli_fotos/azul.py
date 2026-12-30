import numpy as np
# camera de frente: olha para -f. px reais da foto 554x554; f a frente do eixo dianteiro
O=[]
for x0,x1,yt,yb,f,ro,r,w,s in ((78,148,247,352,0,1.47,.2475,.2,-1),(408,477,248,357,0,1.47,.2475,.2,1),(177,210,168,229,-2.49,1.47,.2665,.228,-1),(346,380,169,230,-2.49,1.47,.2665,.228,1)):
    O.append((x0,x1,yt,yb,f,r,w,s))
def proj(p,X):
    F,cf,cl,cz,pit,yaw,rol=p;d=X-np.array([cf,cl,cz]);cy,sy=np.cos(yaw),np.sin(yaw)
    fw=np.array([-cy,sy,0]);rt=np.array([sy,cy,0]);up=np.array([0,0,1.]);fw2=fw*np.cos(pit)-up*np.sin(pit);up2=up*np.cos(pit)+fw*np.sin(pit)
    a,b,c=d@rt,d@up2,d@fw2;x=F*1000*a/c;y=-F*1000*b/c;cr,sr=np.cos(rol),np.sin(rol);return np.stack([277+cr*x-sr*y,277+sr*x+cr*y],-1)
t=np.linspace(0,2*np.pi,60)
def res(p):
    R=[]
    for x0,x1,yt,yb,f,r,w,s in O:      # na imagem de frente a esquerda do carro (l>0) fica a direita
        P=np.concatenate([np.stack([f+r*np.cos(t),np.full(60,s*(.735+e*w/2)),r+r*np.sin(t)],1) for e in(-1,1)]);q=proj(p,P);R+=[q[:,0].min()-x0,q[:,0].max()-x1,q[:,1].min()-yt,(q[:,1].max()-yb)*.5]
    return np.array(R)
p=np.array([.6,2.6,0,1.3,.3,0,0]);l=.01;r=res(p)
for _ in range(300):
    J=np.stack([(res(p+np.eye(7)[i]*1e-6)-r)/1e-6 for i in range(7)],1);H=J.T@J;q=p-np.linalg.solve(H+l*np.diag(np.diag(H)+1e-9),J.T@r);n=res(q)
    if n@n<r@r: p,r,l=q,n,l*.4
    else: l*=4
print(p.round(3),r.round(1))
def raio(x,y):
    F,cf,cl,cz,pit,yaw,rol=p;x,y=x-277,y-277;cr,sr=np.cos(rol),np.sin(rol);x,y=cr*x+sr*y,-sr*x+cr*y;cy,sy=np.cos(yaw),np.sin(yaw);fw=np.array([-cy,sy,0]);rt=np.array([sy,cy,0]);up=np.array([0,0,1.]);return rt*x/(F*1000)+(up*np.cos(pit)+fw*np.sin(pit))*(-y/(F*1000))+fw*np.cos(pit)-up*np.sin(pit)
def em(x,y,k,v): d=raio(x,y);c=p[1:4];return (c+d*(v-c[k])/d[k]).round(3)
print('placas base z .05',em(112,430,2,.05),em(440,432,2,.05),'topo tras z .2',em(130,338,2,.2),em(416,338,2,.2),'z .15',em(130,338,2,.15))
for z in (.08,.12,.16): print('asa LE',z,em(180,412,2,z),'TE',em(180,379,2,z),'bico fundo',em(240,402,2,z),em(312,402,2,z))
for f in (.75,.65): print('ponta topo f',f,em(277,385,0,f),em(243,385,0,f),em(310,385,0,f))
print('bico y300 em f .35',em(245,300,0,.35),em(308,300,0,.35),'y260 f 0',em(248,255,0,0.),em(312,255,0,0.),'y215 f -.5',em(246,215,0,-.5),em(320,215,0,-.5));print('pod',em(188,240,0,-1.1),em(373,240,0,-1.1),'santa',em(279,126,0,-1.52))
