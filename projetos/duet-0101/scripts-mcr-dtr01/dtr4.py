# DTR-01: interior da cabine. Casca lisa por dentro, janelas recortadas na linha, borracha, painel, parede e gaiola. p3 -> p4
import sys;sys.path.insert(0,'/home/claude/s')
from pecas import *; from corta import *
from scipy.ndimage import median_filter,gaussian_filter
W='/home/claude/w/dtr/';bpy.ops.wm.open_mainfile(filepath=W+'p3.blend')
for n in ('forro','piso','lateral','lateral.001','parede','painel'):
    o=bpy.data.objects.get(n)
    if o: bpy.data.objects.remove(o)
mat('forro',(.022,.022,.024),.85);mat('gaiola',(.05,.05,.053),.45);mat('escuro',(.016,.016,.017),.8);mat('borracha',(.008,.008,.008),.7)
# casca: raio ate a lataria ou vidro, em volta do eixo da cabine
B=[bvh(bpy.data.objects[n]) for n in ('carroceria','vidro_parabrisa','vidro_janela_e','vidro_janela_d')]
ZC=.57;ys=np.linspace(-.90,.42,90);th=np.linspace(0,math.pi,97);R=np.full((len(ys),len(th)),np.nan)
for i,y in enumerate(ys):
    for j,t in enumerate(th):
        d=Vector((math.cos(t),0,math.sin(t)));h=[x for b in B if (x:=b.ray_cast(Vector((0,y,ZC))+d*.10,d))[0]]
        if h: R[i,j]=min(x[3] for x in h)+.10
R=np.where(np.isfinite(R),R,np.nanmedian(R,1,keepdims=True));R=(R+R[:,::-1])/2;R=median_filter(R,9);R=gaussian_filter(R,1.6)-.018
zt=np.interp(ys,[-.90,-.86,-.80],[.0,.02,1.]);V=[];nt=len(th)
for i,y in enumerate(ys):
    for j,t in enumerate(th): V.append((math.cos(t)*R[i,j],y,ZC+math.sin(t)*R[i,j]))
F=[];q=lambda i,j:i*nt+j
for i in range(len(ys)-1):
    for j in range(nt-1): F+=[(q(i,j),q(i+1,j),q(i+1,j+1)),(q(i,j),q(i+1,j+1),q(i,j+1))]
V=np.array(V);F=np.array(F)
PB=arred([(-.33,.815),(0,.822),(.33,.815),(.375,.78),(.398,.70),(.402,.560),(-.402,.560),(-.398,.70),(-.375,.78)],.03)
JL=arred([(-.345,.606),(-.335,.69),(-.285,.787),(.18,.787),(.248,.74),(.258,.67),(.235,.606)],.03)
def jan(V):
    v=np.full(len(V),-1.);k=V[:,1]<-.28;v[k]=dist(PB,V[k][:,[0,2]]);k=(abs(V[:,0])>.2)&(V[:,1]>-.5);v[k]=dist(JL,V[k][:,1:3]);return v
val=jan(V)-.009
for _ in range(1): V,F,val=corta(V,F,val)
c=V[F].mean(1);F=F[~(jan(c)>.009)];F=F[V[F].mean(1)[:,1]>-.89]
def nova(n,V,F,m,liso=True):
    u,i=np.unique(F,return_inverse=True);me=bpy.data.meshes.new(n);me.from_pydata(np.asarray(V)[u].tolist(),[],i.reshape(-1,3).tolist());x=bpy.data.objects.new(n,me);bpy.context.scene.collection.objects.link(x);me.materials.append(bpy.data.materials[m])
    if liso: me.shade_smooth();me.set_sharp_from_angle(angle=math.radians(40))
    return x
# virada para dentro
N=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);p=V[F].mean(1);dentro_=((N*(np.c_[np.zeros(len(p)),p[:,1],np.full(len(p),ZC)]-p)).sum(1)>0).mean();F=F if dentro_>.5 else F[:,::-1]
nova('forro',V,F,'forro')
# borracha: da borda do vidro para dentro, dos dois lados
for n in ('vidro_parabrisa','vidro_janela_e','vidro_janela_d'):
    b=bmesh.new();b.from_mesh(bpy.data.objects[n].data);b.normal_update();vs={};P=[];T=[]
    for e in b.edges:
        if not e.is_boundary: continue
        k=[]
        for v in e.verts:
            if v.index not in vs:
                c0=Vector((0,min(.3,max(-.6,v.co.y)),.66));d=(c0-v.co).normalized();vs[v.index]=len(P);P+=[v.co+(-d)*.002,v.co+d*.045]
            k.append(vs[v.index])
        a,c=k;T+=[(a,c,c+1),(a,c+1,a+1),(a,c+1,c),(a,a+1,c+1)]
    b.free();nova('borracha_'+n,np.array([tuple(p) for p in P]),np.array(T),'borracha',False)
# paredes de baixo, piso e parede de tras, acompanhando a casca
g=[(float(y),float(min(.425,R[i,0]-.004))) for i,y in enumerate(ys) if y>-.62][::4]+[(.42,float(min(.425,R[-1,0]-.004)))]
for s in (1,-1):
    V2=[(s*x,y,z) for y,x in g for z in (.062,ZC+.012)];n=len(g);T=[]
    for i in range(n-1): a=2*i;T+=[(a,a+2,a+3),(a,a+3,a+1),(a,a+3,a+2),(a,a+1,a+3)]
    nova('lateral_%d'%s,V2,np.array(T),'forro',False)
V2=[(0,.418,.40)]+[(math.cos(t)*R[-1,j],.418,ZC+math.sin(t)*R[-1,j]) for j,t in enumerate(th)]+[(-.42,.418,.062),(.42,.418,.062)];k=len(V2)-1;T=[(0,1+i,1+(i+1)%k) for i in range(k)];nova('parede',V2,np.array(T+[(a,c,b_) for a,b_,c in T]),'forro',False)
def caixa(n,x0,x1,y0,y1,z0,z1,m): return obj(n,[(x,y,z) for x in(x0,x1) for y in(y0,y1) for z in(z0,z1)],[(0,1,3,2),(4,5,7,6),(0,1,5,4),(2,3,7,6),(0,2,6,4),(1,3,7,5)],m,False)
caixa('piso',-.43,.43,-1.0,.42,.052,.062,'forro')
# painel: aba curva de lado a lado, mais baixa nas pontas
pf=[(-.90,.575),(-.80,.598),(-.70,.604),(-.685,.600),(-.662,.588),(-.650,.560),(-.653,.52),(-.675,.47),(-.72,.44)];V2=[];X=np.linspace(-1,1,41)
for u in X:
    for y,z in pf:
        w=float(np.interp(y,ys,R[:,0]))-.002;V2.append((u*min(w,.45),y+.05*u*u*(y>-.75),z-.030*abs(u)**3))
k=len(pf);T=[]
for i in range(len(X)-1):
    for j in range(k-1): a=i*k+j;T+=[(a,a+1,a+k+1),(a,a+k+1,a+k)]
T=np.array(T);V2=np.array(V2);N=np.cross(V2[T[:,1]]-V2[T[:,0]],V2[T[:,2]]-V2[T[:,0]]);T=T if N[:,2].sum()>0 else T[:,::-1];nova('painel',V2,T,'escuro')
# gaiola
def tubo(n,P,r=.019,k=14):
    P=[Vector(p) for p in P];V=[];u=None
    for i,p in enumerate(P):
        d=(P[min(i+1,len(P)-1)]-P[max(i-1,0)]).normalized();u=(d.orthogonal() if u is None else u-d*u.dot(d)).normalized();w=d.cross(u);V+=[p+(u*math.cos(2*math.pi*a/k)+w*math.sin(2*math.pi*a/k))*r for a in range(k)]
    return obj(n,V,[(i*k+a,i*k+(a+1)%k,(i+1)*k+(a+1)%k,(i+1)*k+a) for i in range(len(P)-1) for a in range(k)],'gaiola')
def ponto(y,t,f=.030): i=np.interp(y,ys,range(len(ys)));r=float(np.interp(t,th,[np.interp(i,range(len(ys)),R[:,j]) for j in range(nt)]))-f;return (math.cos(t)*r,y,ZC+math.sin(t)*r)
yh=.33;A=[ponto(yh,t) for t in np.linspace(0,math.pi,40)];tubo('gaiola_arco',[(A[0][0],yh,.07)]+A+[(A[-1][0],yh,.07)])
bp=bvh(bpy.data.objects['vidro_parabrisa'])
for s in (1,-1):
    C=[]
    for z in np.linspace(.60,.80,9):
        xw=float(np.interp(z,[.61,.70,.78,.815],[.400,.396,.373,.33]))-.01;h=bp.ray_cast(Vector((s*xw,-3,z)),Vector((0,1,0)))[0];yw=h.y if h else -.6;yj=float(np.interp(z,[.606,.69,.787],[-.345,-.335,-.285]));y=.45*yw+.55*yj
        t=math.atan2(z-ZC,.38);C.append(ponto(y,t) )
    C=np.array(C);C=np.array([np.polyval(np.polyfit(np.linspace(0,1,9),C[:,k_],2),np.linspace(0,1,9)) for k_ in range(3)]).T;C[:,0]*=s
    e=ponto(yh,1.02);f=C[-1];cam=[tuple(p) for p in C]+[tuple(np.array(f)+(np.array([s*e[0],e[1],e[2]])-f)*u+np.array([0,0,.018])*math.sin(math.pi*u)) for u in np.linspace(.15,1,8)]
    b0=C[0];tubo('gaiola_lado_%d'%s,[(s*min(.41,abs(b0[0])),b0[1]-.02,.30)]+cam)
bpy.ops.wm.save_as_mainfile(filepath=W+'p4.blend');print('pronto')
