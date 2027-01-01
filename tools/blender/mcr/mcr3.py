import sys;sys.path.insert(0,'/home/claude/s')
from pecas import *; from corta import *; import time
t0=time.time();W='/home/claude/w/mcr/';bpy.ops.wm.open_mainfile(filepath=W+'p2.blend');o=bpy.data.objects['carro']
# asa: plano 40 mm mais baixo e menos inclinado, como nas fotos; os suportes acompanham
for v in o.data.vertices:
    x,y,z=v.co
    if y>1.50 and z>.55 and abs(x)<.858:
        k=min(1,(z-.55)/.33)*min(1,max(0,(y-1.50)/.1));v.co.z-=.040*k+(.36*max(0,y-1.865) if z>.86 else 0)
# cor bruta do Tripo so como mapa do que e preto (nada dela fica no carro)
import mathutils
with bpy.data.libraries.load(W+'p0.blend') as (a,b): b.objects=['carro']
q=b.objects[0];im=next(i for i in bpy.data.images if 'basecolor' in i.name);w,h=im.size;px=np.empty(w*h*im.channels,'f4');im.pixels.foreach_get(px);px=px.reshape(h,w,-1)[:,:,:3]
uv=np.empty(len(q.data.loops)*2,'f4');q.data.uv_layers[0].data.foreach_get('uv',uv);uv=uv.reshape(-1,2);li=np.empty(len(q.data.loops),'i4');q.data.loops.foreach_get('vertex_index',li);C=np.zeros((len(q.data.vertices),3));n=np.zeros(len(C));c=px[np.clip((uv[:,1]*h).astype(int),0,h-1),np.clip((uv[:,0]*w).astype(int),0,w-1)];np.add.at(C,li,c);np.add.at(n,li,1);C/=np.maximum(n,1)[:,None]
V0,_,_=arr(q);bpy.data.objects.remove(q)
alta=o.copy();alta.data=o.data.copy();alta.name='alta';bpy.context.scene.collection.objects.link(alta);alta.data.shade_smooth();alta.data.set_sharp_from_angle(angle=math.radians(38))
d=o.modifiers.new('d','DECIMATE');d.ratio=230000/len(o.data.polygons);bpy.context.view_layer.objects.active=o;bpy.ops.object.modifier_apply(modifier='d')
b=bmesh.new();b.from_mesh(o.data)
for lim in (.05,.024,.013):           # triangulo grande em chapa lisa deixa a linha da pintura serrilhada
    E_=[e for e in b.edges if e.calc_length()>lim and (lambda c:c.y<1.65 and c.z>.24 and abs(c.x)<.97 and (c.z>.44 or c.y<-.9))((e.verts[0].co+e.verts[1].co)/2)];bmesh.ops.subdivide_edges(b,edges=E_,cuts=1);bmesh.ops.triangulate(b,faces=[f for f in b.faces if len(f.verts)>3])
b.to_mesh(o.data);b.free();V,F,M=arr(o);print('tri',len(F),time.time()-t0)
from scipy.spatial import cKDTree
dd,ii=cKDTree(V0).query(V,k=6);cv=C[ii].mean(1);preto=(.33-cv.max(1))-1.1*np.maximum(0,cv[:,2]-cv[:,0]-.06)      # >0: preto; azul tem azul sobrando
E=np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]);from scipy.sparse import coo_matrix
def espalha(v,F,k=3):
    E=np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]);n=len(v);A=coo_matrix((np.ones(2*len(E)),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),shape=(n,n)).tocsr();s=np.asarray(A.sum(1)).ravel()
    for _ in range(k): v=.5*v+.5*(A@v)/np.maximum(s,1)
    return v
preto=espalha(preto,F,3)
x,y,z=V.T;ax=abs(x)
# fora das zonas onde o preto e de verdade, o mapa nao vale
zona=((dist([(-.02,-.60),(.39,-.60),(.46,-.3),(.43,.05),(.03,.05),(-.035,-.3)],V[:,:2])>-.01)&(z>.05)&(z<.60))|((x>.02)&(x<.40)&(y>.05)&(y<.24)&(z>.77))|((z>.90)&(y<.45))|(z>.80)&(y>1.5)|((ax>.55)&(ax<.90)&(y>.95)&(y<1.45)&(z>.5))|((ax<.60)&(y<-.95)&(y>-1.60)&(z<.27))|((z<.36)&(y>1.3)&(ax<.64))|((ax>.6)&(ax<.9)&(y>.3)&(y<.9)&(z>.15)&(z<.45))|((x>.0)&(y>.9)&(y<1.1)&(z>.6))|(y>1.45)&(z>.5)&(ax<.3)
preto=np.where(zona,preto,-.2)
H=[(-1.24,.285),(-1.02,.335),(-.85,.385),(-.6,.465),(-.3,.535),(0,.565),(.3,.555),(.6,.47),(.9,.35),(1.2,.25),(1.6,.17),(1.9,.13)]
def capo(V): a=np.array(H);return np.interp(V[:,1],a[:,0],a[:,1])-abs(V[:,0])           # >0 dentro da corcova da cabine
lin=np.linspace(-1.2,1.6,57);hh=capo(V);zb=np.array([np.median(V[(abs(V[:,1]-a)<.03)&(abs(hh)<.012)&(V[:,2]>.42)&(V[:,2]<.72)][:,2]) if ((abs(V[:,1]-a)<.03)&(abs(hh)<.012)&(V[:,2]>.42)&(V[:,2]<.72)).any() else np.nan for a in lin]);g_=np.isfinite(zb);zb=np.interp(lin,lin[g_],zb[g_]);zb=np.polyval(np.polyfit(lin,zb,4),lin);print('base',zb[::8].round(3))
def sobe(V): h=capo(V);return np.where(h>0,np.hypot(np.maximum(h,0),np.maximum(0,V[:,2]-np.interp(V[:,1],lin,zb))),h)
def bico(V): a=np.array([(-2.05,.012),(-1.90,.040),(-1.70,.085),(-1.45,.170),(-1.25,.27),(-1.05,.36),(-.9,.60)]);return np.interp(V[:,1],a[:,0],a[:,1])-abs(V[:,0])   # >0 azul
PP=[(.583,-2.2),(1.2,-2.2),(1.2,-.655),(.90,-.665),(.80,-.80),(.66,-1.04),(.583,-1.10)]
def para(V): return dist(PP,np.stack([abs(V[:,0]),V[:,1]],1))
LOB=[(.016,-1.20),(.262,-1.185),(.345,-.90),(.25,-.845),(.016,-.845)]
def lobo(V): return dist(LOB,np.stack([abs(V[:,0]),V[:,1]],1))
def faixa(V): return np.minimum(V[:,2]-.462,.520-V[:,2])
campos=[(preto,None),(None,para),(None,lambda V:V[:,1]+1.24),(None,capo),(None,bico),(None,lobo),(None,lambda V:lobo(V)+.016),(None,lambda V:V[:,1]+1.0),(None,faixa),(None,lambda V:.9665-abs(V[:,0])),(None,lambda V:abs(V[:,0])-.866),(None,lambda V:V[:,1]-.92),(None,lambda V:V[:,1]-1.5),(None,lambda V:abs(V[:,0])-.850),(None,lambda V:V[:,1]+1.28),(None,lambda V:V[:,2]-.40)]
RET=[((.655,.872,-1.408,-1.165),1),((-.470,-.190,-.512,-.082),0)]
def ret(V,r): a,s=r;u=abs(V[:,0]) if s else V[:,0];return np.minimum.reduce([u-a[0],a[1]-u,V[:,1]-a[2],a[3]-V[:,1]])
ARC=[(-1.185,.285,.315),(1.188,.285,.318)]
def arco(V,a): return a[2]-np.hypot(V[:,1]-a[0],V[:,2]-a[1])
COC=[(-.02,-.60),(.39,-.60),(.46,-.3),(.43,.05),(.03,.05),(-.035,-.3)]
def coc(V): return dist(COC,V[:,:2])
campos+=[(None,coc),(None,lambda V:V[:,2]-.49),(None,lambda V:V[:,2]-.022),(None,lambda V:V[:,2]-.17)]
campos+=[(None,lambda V,r=r:ret(V,r)) for r in RET]+[(None,lambda V,a=a:arco(V,a)) for a in ARC]
for a in (.012,.034,.044,.062,.074,.096): campos.append((None,lambda V,a=a:sobe(V)-a))
nich=M>0;print('nicho faces',nich.sum());Fn=F[nich];Vn=V;F=F[~nich]
K=preto
for v,f in campos:
    val=K if f is None else f(V);n=len(V);V2,F2,_=corta(V,F,val)
    # o mapa do preto acompanha: ponto novo herda a media de quem esta perto
    if len(V2)>n: K=np.r_[K,np.zeros(len(V2)-n)] if f is None else np.r_[K,np.where(True,K[cKDTree(V).query(V2[n:],k=2)[1]].mean(1),0)]
    V,F=V2,F2
print('cortado',len(F),time.time()-t0)
c=V[F].mean(1);N=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);N/=np.maximum(np.linalg.norm(N,axis=1),1e-12)[:,None];k=K[F].mean(1);x,y,z=c.T;ax=abs(x)
NM=['livery','branco','preto','vermelho','dourado','marrom','escuro','farol_corpo'];L=np.zeros(len(F),int)
top=N[(c[:,2]>.5)&(abs(c[:,0])<.5)&(c[:,1]>.5)&(c[:,1]<.9),2];print('normal para cima?',top.mean().round(2));N=N if top.mean()>0 else -N
L[(bico(c)<0)&(y<-1.0)&(ax<.583)]=1;L[para(c)>0]=1;L[(y<-1.62)&(z<.27)]=1
L[(faixa(c)>0)&(ax>.84)&(y<.92)&(abs(N[:,0])>.45)]=1
h=capo(c);q_=sobe(c);d=(h>0)&(y>-1.24)&(y<1.5)&(z>.50);L[d]=1
for a,b_,m in ((.012,.034,3),(.044,.062,4),(.074,.096,0)): L[d&(q_>a)&(q_<b_)&(y>-.92)&(y<1.45)]=m
l=lobo(c);L[d&(y<-.845)&(l<-.016)]=0;L[d&(l<=0)&(l>-.016)]=1;L[d&(l>0)]=np.where(y[d&(l>0)]<-1.0,5,3)
L[(y>1.55)&(z>.68)&(ax<.850)]=2;L[(y>1.55)&(z>.68)&(ax>=.850)]=1                     # asa preta, placas brancas
L[z<.022]=6;L[(y>1.25)&(z<.40)&(ax<.66)]=6;L[(y>1.30)&(z<.17)]=6                       # fundo, cambio, difusor
for a in ARC: L[(arco(c,a)>0)&(ax<.95)&(ax>.57)]=6;L[(np.hypot(y-a[0],z-a[1])<.40)&(ax<.84)&(ax>.52)&(z<.56)&((N[:,1]*(y-a[0])+N[:,2]*(z-a[1]))<.1)&(N[:,0]*np.sign(x)>-.3)]=6
sx=N[:,0]*np.sign(x)
fl=(y>-1.28)&(y<-.96)&(ax<.56)&(sx>.15)&(z>.13);L[fl]=0
L[(y>-1.28)&(y<-.96)&(ax<.70)&(z<.40)&~fl&(N[:,2]<.35)]=6
L[(h>.06)&(z<.49)&(y>-.85)&(y<.5)]=6;L[(coc(c)>0)&(z<.66)&(z>.05)]=6
for r in RET: L[(ret(c,r)>0)&(z>.44)]=2
L[(np.hypot(ax-.62,y+.73)<.13)&(x>0)&(z>.555)]=2;L[(np.hypot(x+.21,y+.80)<.13)&(z>.645)]=2;L[(abs(x-.185)<.024)&(z>.655)&(y>-.92)&(y<-.76)]=2;L[(x>-.05)&(x<.46)&(y>-.15)&(y<.24)&(z<.88)&(N[:,1]<-.3)]=6;L[(z>.755)&(y>-.92)&(y<-.5)&(x>.1)&(x<.3)]=2
L[(k>0)&~((ax>.85)&(y>1.55)&(z>.6))]=2;L[(z>.90)&(y>-.9)&(y<.5)]=2;L[(z>.80)&(y>-.95)&(y<.13)]=2;L[(x>-.08)&(x<.46)&(y>-.62)&(y<.05)&(z<.47)]=6
me=bpy.data.meshes.new('carroceria');U=np.concatenate([F,Fn]);T=np.r_[L,np.full(len(Fn),7)];me.from_pydata(V.tolist(),[],U.tolist())
mat('livery',(.003,.013,.062),.20,0,1,1.);mat('branco',(.78,.78,.77),.26,0,1,1.);mat('preto',(.012,.012,.013),.38);mat('vermelho',(.62,.012,.018),.26,0,1,1.);mat('dourado',(.42,.24,.045),.28,0,1,1.);mat('marrom',(.085,.030,.018),.25,0,1,1.);mat('escuro',(.016,.016,.017),.72)
[me.materials.append(bpy.data.materials[n]) for n in NM];me.polygons.foreach_set('material_index',T.astype('i4'));me.update()
b=bmesh.new();b.from_mesh(me);bmesh.ops.remove_doubles(b,verts=b.verts,dist=5e-5);bmesh.ops.dissolve_degenerate(b,edges=b.edges,dist=1e-5);
lin_=[v.index for v in b.verts if len({f.material_index for f in v.link_faces})>1];b.to_mesh(me);b.free();o.data=me;o.vertex_groups.clear();vg=o.vertex_groups.new(name='linha');vg.add(range(len(me.vertices)),1.,'REPLACE');vg.add(lin_,0.,'REPLACE');d=o.modifiers.new('d','DECIMATE');d.ratio=430000/len(me.polygons);d.use_collapse_triangulate=True;d.vertex_group='linha';d.vertex_group_factor=100.;bpy.context.view_layer.objects.active=o;bpy.ops.object.modifier_apply(modifier='d');me=o.data;o.vertex_groups.clear();T=np.array([f.material_index for f in me.polygons]);me.shade_smooth();me.set_sharp_from_angle(angle=math.radians(38));o.data=me;o.name='carroceria'
bpy.data.objects.remove(alta)
for n in ('lamina',): bpy.data.objects[n].data.materials.clear();bpy.data.objects[n].data.materials.append(bpy.data.materials['branco'])
bpy.ops.wm.save_as_mainfile(filepath=W+'p3.blend');print('pronto',len(me.polygons),np.bincount(T,minlength=8),time.time()-t0)
