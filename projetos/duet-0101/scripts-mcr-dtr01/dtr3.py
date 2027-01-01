# DTR-01: fecha a traseira, recorta as cores na malha (sem numero nem logotipo). p2 -> p3
import sys;sys.path.insert(0,'/home/claude/s')
from pecas import *; from corta import *; import time
t0=time.time();W='/home/claude/w/dtr/';bpy.ops.wm.open_mainfile(filepath=W+'p2.blend');o=bpy.data.objects['carroceria']
mat('livery',(.33,.37,.41),.24,.35,1,1.);mat('preto',(.008,.008,.009),.28,0,1,.5);mat('vermelho',(.60,.010,.016),.26,0,1,1.);mat('escuro',(.016,.016,.017),.62)
# 1 painel de tras: do labio de cima ate o difusor, entre as placas (foto de tras)
T=[(0,.506),(.50,.506),(.56,.522),(.62,.556),(.68,.578),(.75,.597),(.80,.655),(.835,.735),(.852,.76)];xs=sorted({s*x for x,_ in T for s in(1,-1)});X=[a[0] for a in T];Z=[a[1] for a in T]
P=[(x,float(np.interp(abs(x),X,Z))) for x in xs]+[(.852,.300),(-.852,.300)];k=len(P)
V=[(x,y,z) for y in (1.962,1.977) for x,z in P];obj('painel_tras',V,[tuple(range(k)),tuple(range(2*k-1,k-1,-1))]+[(i,(i+1)%k,k+(i+1)%k,k+i) for i in range(k)],'escuro',False)
obj('emenda',[(x,y,z) for x in(-.85,.85) for y in(1.970,1.983) for z in(.402,.410)],[(0,1,3,2),(4,5,7,6),(0,1,5,4),(2,3,7,6),(0,2,6,4),(1,3,7,5)],'escuro',False)
torno('bocal',[(.016,-.02),(.016,.012),(.024,.012),(.026,.008),(.026,-.02)],(.10,1.977,.375),(0,1,0),'farol_corpo',24);torno('bocal_f',[(.0001,-.004),(.016,-.004)],(.10,1.977,.375),(0,1,0),'preto',24)
# 2 malha: reduz com a borda dos vidros presa, afina onde passa linha
def borda(o):
    b=bmesh.new();b.from_mesh(o.data);r=[v.index for v in b.verts if any(e.is_boundary for e in v.link_edges) or len({f.material_index for f in v.link_faces})>1];b.free();return r
def reduz_(o,n):
    o.vertex_groups.clear();g=o.vertex_groups.new(name='l');g.add(range(len(o.data.vertices)),1.,'REPLACE');g.add(borda(o),0.,'REPLACE');d=o.modifiers.new('d','DECIMATE');d.ratio=n/len(o.data.polygons);d.use_collapse_triangulate=True;d.vertex_group='l';d.vertex_group_factor=100.;bpy.context.view_layer.objects.active=o;bpy.ops.object.modifier_apply(modifier='d');o.vertex_groups.clear()
reduz_(o,300000)
b=bmesh.new();b.from_mesh(o.data)
for lim in (.05,.022):
    E_=[e for e in b.edges if not e.is_boundary and e.calc_length()>lim and (lambda c:c.z>.10 and c.y<2.0)((e.verts[0].co+e.verts[1].co)/2)];bmesh.ops.subdivide_edges(b,edges=E_,cuts=1);bmesh.ops.triangulate(b,faces=[f for f in b.faces if len(f.verts)>3])
b.to_mesh(o.data);b.free();V,F,M=arr(o);Fn=F[M>0];F=F[M==0];print('tri',len(F),time.time()-t0)
# 3 linhas
Y=lambda V:V[:,1]
def vbico(V): a=np.array([(-2.1,.145),(-1.95,.160),(-1.6,.212),(-1.2,.275),(-.90,.325),(-.7,.35)]);return np.interp(V[:,1],a[:,0],a[:,1])-abs(V[:,0])   # >0 dentro do V
diag=lambda V:(V[:,1]-.81)*.597-(V[:,2]-.42)*.802
FR=[(-2.2,1.2),(-.90,.90),(-.90,.62),(-.66,.505),(-.50,.345),(-.33,.10),(-.33,-.1),(-2.2,-.1)]
fend=lambda V:dist(FR,V[:,1:3])
cab=lambda V:V[:,2]-(.545-.125*(V[:,1]+.37))
baixo=lambda V:V[:,2]-(.255+.524*(V[:,1]-1.62))          # >0 acima da ponta prata de tras
ARC=[(-1.185,.300,.318),(1.330,.290,.318)]
arco=lambda V,a:a[2]-np.hypot(V[:,1]-a[0],V[:,2]-a[1])
FS=[(-1.625,-1.590),(-1.573,-1.538),(-1.521,-1.506)]
ponta=lambda V:V[:,1]+1.975
cam=[vbico,lambda V:vbico(V)+.022,ponta,lambda V:V[:,1]+1.997]+[lambda V,a=a:V[:,1]-a for p in FS for a in p]+[lambda V,a=a:diag(V)-a for a in(0,.036,.052,.088)]+[lambda V:V[:,1]+.37,fend,cab,lambda V:V[:,2]-.135,baixo,lambda V:baixo(V)-.022,lambda V:V[:,1]-1.62,lambda V:abs(V[:,0])-.845,lambda V:abs(V[:,0])-.50,lambda V:abs(V[:,0])-.16,lambda V:V[:,2]-.885,lambda V:V[:,1]+.10]+[lambda V,a=a:arco(V,a) for a in ARC]
for f in cam: V,F,_=corta(V,F,f(V))
print('cortado',len(F),time.time()-t0)
c=V[F].mean(1);N=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);N/=np.maximum(np.linalg.norm(N,axis=1),1e-12)[:,None];x,y,z=c.T;ax=abs(x)
t=(z>.5)&(ax<.4)&(y>.6)&(y<1.2);N=N if N[t,2].mean()>0 else -N;sx=N[:,0]*np.sign(x)
NM=['livery','preto','vermelho','escuro','farol_corpo'];L=np.zeros(len(F),int)
# frente preta, V prata com friso vermelho
fr=(y<-.90)|((fend(c)>0)&(ax>.50));L[fr]=1
v=vbico(c);cima=(y<-.62)&(y>-1.997)&(z>.25)&(N[:,2]>.05)&(z<cab(c)*0+.66)&(ax<.5)
L[cima&(v>-.022)]=2;L[cima&(v>0)&(y>-1.975)]=0
for a,b_ in FS: L[(y>a)&(y<b_)&(ax>.52)&(N[:,2]>.35)&(z>.5)]=2
# cabine: frente preta, porta prata
L[(y<-.37)&(y>-.93)&(cab(c)>0)&(ax<.50)&(z>.58)&~(cima&(v>-.022)&(z<.60)&(N[:,2]>.75))]=1;L[(z>.885)&(ax<.16)&(y<-.10)]=1
# paralama de tras e barbatana: faixas na diagonal, atras preto
d=diag(c);tr=((ax>.50)&(y>.3))|((ax<.03)&(z>.80)&(y>.9)&(abs(N[:,0])>.6))
L[tr&(d>.088)]=1;L[tr&(((d>0)&(d<.036))|((d>.052)&(d<.088)))]=2;L[tr&(d>.036)&(d<.052)]=0
L[(ax>.5)&(y>.3)&(y<1.02)&(z<.47)&((ax<.865)|(sx<.45))&(L!=0)]=3
e=(ax>.845)&(y>1.62);L[e&(baixo(c)<.022)]=2;L[e&(baixo(c)<0)]=0
# asa, fundo, caixas de roda, traseira
L[(y>1.50)&(z>.74)&(ax<.90)&~((ax<.03)&(y<1.68))]=1;L[z<.135]=3;L[N[:,2]<-.75]=3
L[(y>1.55)&(ax<.845)&(z<.74)&~((ax>.50)&(y<1.64))]=3
for a in ARC: L[(arco(c,a)>0)&(ax<.93)&(ax>.45)]=3;L[(np.hypot(y-a[0],z-a[1])<.40)&(ax<.93)&(ax>.45)&((N[:,1]*(y-a[0])+N[:,2]*(z-a[1]))<-.1)&(sx<.3)]=3
L[(y<-1.2)&(z<.27)&(ax<.62)]=3                            # boca da frente
# espelhos prata
L[(y>-.80)&(y<-.50)&(ax>.50)&(ax<.93)&(z>.60)&(fend(c)<.02)]=0
U=np.concatenate([F,Fn]);Tm=np.r_[L,np.full(len(Fn),4)];me=bpy.data.meshes.new('carroceria');me.from_pydata(V.tolist(),[],U.tolist());[me.materials.append(bpy.data.materials[n]) for n in NM];me.polygons.foreach_set('material_index',Tm.astype('i4'));me.update()
b=bmesh.new();b.from_mesh(me);bmesh.ops.remove_doubles(b,verts=b.verts,dist=5e-5);bmesh.ops.dissolve_degenerate(b,edges=b.edges,dist=1e-5);b.to_mesh(me);b.free();o.data=me
reduz_(o,430000);me=o.data;me.shade_smooth();me.set_sharp_from_angle(angle=math.radians(38))
# forro preto por dentro da cabine, para nao ver o ceu pelo vidro
V,F,_=arr(o);c=V[F].mean(1);g=(c[:,2]>.52)&(c[:,2]<.90)&(abs(c[:,0])<.50)&(c[:,1]>-.95)&(c[:,1]<.60);N=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);vn=np.zeros_like(V);[np.add.at(vn,F[:,i],N) for i in range(3)];vn/=np.maximum(np.linalg.norm(vn,axis=1),1e-12)[:,None];sg=1 if (N[g][:,2]>0).mean()>.5 else -1
u,i=np.unique(F[g],return_inverse=True);m2=bpy.data.meshes.new('forro');m2.from_pydata((V[u]-sg*vn[u]*.008).tolist(),[],i.reshape(-1,3)[:,::-1].tolist());m2.materials.append(bpy.data.materials['escuro']);f=bpy.data.objects.new('forro',m2);bpy.context.scene.collection.objects.link(f);dm=f.modifiers.new('d','DECIMATE');dm.ratio=min(1,15000/len(m2.polygons));bpy.context.view_layer.objects.active=f;bpy.ops.object.modifier_apply(modifier='d');f.data.shade_smooth()
T=np.array([p.material_index for p in me.polygons]);bpy.ops.wm.save_as_mainfile(filepath=W+'p3.blend');print('pronto',len(me.polygons),np.bincount(T),len(f.data.polygons),time.time()-t0)
