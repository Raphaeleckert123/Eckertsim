# tira esticada: foto aerea ao longo de uma reta ajustada (ou do eixo), bordas e linhas do jogo. uso: pista s0 s1 l0 l1 px/m_s px/m_l saida [eixo]
import sys,json,struct,numpy as np; sys.path[:0]=['tools/geo','build/tmp']; from patrocinios import trk; from PIL import Image,ImageDraw
from vistoria_fita import foto
def linhas(f):
    b=open(f,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+n]); B=b[28+n:]; r=[]
    def ac(i): a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; c={'SCALAR':1,'VEC3':3}[a['type']]; return np.frombuffer(B,{5126:'<f4',5125:'<u4',5123:'<u2'}[a['componentType']],a['count']*c,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,c)
    for m in j['meshes']:
        for q in m['primitives']:
            nm=j['materials'][q['material']]['name']
            if 'line' in nm or 'linha' in nm or 'zebra' in nm or 'kerb' in nm: v=ac(q['attributes']['POSITION']); T=v[ac(q['indices']).ravel().astype(int)].reshape(-1,3,3); r.append((nm,np.stack([T[...,0],-T[...,2]],-1)))
    return r
def faz(p,s0,s1,l0,l1,ex,ey,out,modo='reta'):
    g=f'game/pistas/{p}/'; ds,_,_,Lx,Z,A=trk(g+p+'.trk'); O=np.array(json.load(open(g+p+'_org.json'))[:2]); P=Lx[:,:2]+O; N=len(P); t=np.roll(P,-1,0)-np.roll(P,1,0); t/=np.hypot(*t.T)[:,None]; NN=np.c_[-t[:,1],t[:,0]]; S=np.arange(s0,s1); ix=(S/ds).astype(int)%N; Q=P[ix]
    W,H=int((s1-s0)*ex),int((l1-l0)*ey); X,Y=np.meshgrid(np.arange(W)/ex,l1-np.arange(H)/ey)
    c=Q.mean(0); u=np.linalg.svd(Q-c)[2][0]; u*=np.sign(u@(Q[-1]-Q[0])); n=np.array([-u[1],u[0]])
    if modo=='reta': x0=(Q[0]-c)@u; f=lambda q:((q-c)@u-x0,(q-c)@n); px=c[0]+u[0]*(X+x0)+n[0]*Y; py=c[1]+u[1]*(X+x0)+n[1]*Y
    else:
        i=np.clip(X.astype(int),0,len(Q)-2); w=(X-i)[...,None]; nn=NN[ix]; q=Q[i]*(1-w)+Q[i+1]*w+(nn[i]*(1-w)+nn[i+1]*w)*Y[...,None]; px,py=q[...,0],q[...,1]
        from scipy.spatial import cKDTree; K=cKDTree(Q)
        def f(q): d,k=K.query(q); return k+((q-Q[k])*t[ix][k]).sum(-1),((q-Q[k])*nn[k]).sum(-1)
    if p=='velopark': F=np.asarray(Image.open('data/raw/velopark/foto.png').convert('RGB')); im=F[np.clip(((480-py)*5).astype(int),0,F.shape[0]-1),np.clip(((px+160)*5).astype(int),0,F.shape[1]-1)]
    else: im=foto(p,px,py)
    A1=Image.fromarray(np.asarray(im).astype('uint8')); A2=A1.copy(); d=ImageDraw.Draw(A2)
    for nm,T in linhas(g+p+'.glb'):
        T=T+O; k=(np.hypot(*(T.mean(1)-c).T)<(s1-s0)*.75+40); T=T[k]
        if not len(T): continue
        a,b=f(T.reshape(-1,2)); a=a.reshape(-1,3)*ex; b=(l1-b.reshape(-1,3))*ey; cor=(255,0,255) if 'am' in nm else (255,60,60) if 'line' in nm or 'linha' in nm else (0,200,255)
        for x,y in zip(a,b):
            if x.max()-x.min()<60 and -5<x.mean()<W+5 and -5<y.mean()<H+5 and x.min()>-20: d.polygon(list(zip(x,y)),fill=cor,outline=cor)
    for e in (2,3): a,b=f(Q+NN[ix]*Lx[ix,e:e+1]); d.line(list(zip(a*ex,(l1-b)*ey)),fill=(255,255,0))
    o=Image.new('RGB',(W,2*H+6)); o.paste(A1,(0,0)); o.paste(A2,(0,H+6)); d=ImageDraw.Draw(o)
    for s in range(int(s0),int(s1),20): x=f(P[int(s/ds)%N][None])[0][0]*ex; d.line((x,H,x,H+5),fill=(0,255,0)); d.text((x+1,H-11),str(int(s%(N*ds))),fill=(0,255,0))
    o.save(out)
if __name__=='__main__': a=sys.argv; faz(a[1],*map(float,a[2:8]),a[8],*(a[9:10]))
