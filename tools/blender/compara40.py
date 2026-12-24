# modelo projetado sobre as fotos: compara40.py modelo.npz saida.jpg A(m do eixo dianteiro em y)
import sys,numpy as np; sys.path.insert(0,'build/tmp'); import cam40 as K
from PIL import Image,ImageDraw
D='C:/Users/Raphael/.claude/projects/P--doghfight-project/a9bd00fe-377a-4e7e-98de-331dae28c075/tool-results/mcp-Claude_Browser-blob-'
IM={'lado22':D+'1798135387943-we70ii.jpg','tras22':D+'1798135387943-jc3pb1.jpg','lado26':D+'1798135407156-ilqjvb.jpg','frente26':D+'1798135407156-2jd5s1.jpg'}
REC={'lado22':(50,200,920,530),'tras22':(30,190,960,670),'lado26':(120,350,1060,610),'frente26':(90,300,890,680)}
d=np.load(sys.argv[1]); V,T,C=d['V'],d['T'],d['C']; A=float(sys.argv[3]); P=np.c_[(V[:,1]-A),-V[:,0],V[:,2]]*1000   # f, l, z
cor={'livery':(235,235,240),'paint':(200,200,205),'glass':(90,130,170),'rubber':(60,60,60),'rim':(110,110,115),'carbon':(80,80,85),'accent':(200,60,60)}
x=np.load('build/tmp/cam40.npy'); out=[]
for i,n in enumerate(K.N):
    c=x[24+7*i:31+7*i]; cx,cy,_=K.F[n]; w=(P-np.array([-1200,0,400]))@K.R(c[:3]).T+np.array([c[3],c[4],np.exp(c[5])]); q=np.array([cx,cy])+np.exp(c[6])*w[:,:2]/w[:,2:3]; z=((P-np.array([-1200,0,400]))@K.R(c[:3]).T)[:,2]; t=P[T]; nn=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); nn/=np.linalg.norm(nn,axis=1,keepdims=True)+1e-9
    ft=Image.open(IM[n]).convert('RGB'); x0,y0,x1,y1=REC[n]; k=2; im=Image.new('RGB',((x1-x0)*k,(y1-y0)*k),(150,170,150)); g=ImageDraw.Draw(im); Q=(q-np.array([x0,y0]))*k; o=np.argsort(-z[T].mean(1)); s=.45+.55*np.abs(nn@np.array([.3,-.4,.87]))
    for j in o: g.polygon([tuple(Q[a]) for a in T[j]],fill=tuple(int(e*s[j]) for e in cor.get(C[j],(50,50,55))))
    f=ft.crop((x0,y0,x1,y1)).resize(im.size,3); m=np.abs(np.asarray(im).astype(int)-np.array([150,170,150])).sum(2)>0; e=m^np.roll(m,2,0)|m^np.roll(m,2,1); h=np.asarray(f).copy(); h[e]=(0,255,60); w_=920
    for a in(Image.fromarray(h),im): out.append(a.resize((w_,int(a.size[1]*w_/a.size[0]))))
H=[max(out[2*i].size[1],0) for i in range(4)]; S=Image.new('RGB',(1840,sum(H))); y=0
for i in range(4): S.paste(out[2*i],(0,y)); S.paste(out[2*i+1],(920,y)); y+=H[i]
S.save(sys.argv[2],quality=90)
