# DTR-01, limpeza no Blender: tira antenas, abre farois, lanternas e vidros. entra m0 (metros), sai p2
import sys;sys.path.insert(0,'/home/claude/s')
from pecas import *
from corta import corta,dist,arr
W='/home/claude/w/dtr/';bpy.ops.wm.open_mainfile(filepath=W+'m0.blend');o=bpy.data.objects['carro']
o.data.materials.clear();mat('lataria',(.35,.35,.36),.35);mat('farol_corpo',(.014,.014,.015),.42);mat('farol_refletor',(.75,.76,.78),.12,.95);mat('lampada',(.9,.92,.95),.12);mat('glass',(.20,.24,.27),.03,0,.30);mat('red_light',(.55,.012,.012),.25);o.data.materials.append(bpy.data.materials['lataria'])
# 1 antenas e limpador soltos do Tripo
def conserta(o):
    b=bmesh.new();b.from_mesh(o.data)
    for k in range(8):
        r=[e for e in b.edges if len(e.link_faces)!=2];v={q for e in r for q in e.verts}|{q for q in b.verts if not q.is_manifold};print('conserta',k,len(r),len(v))
        if not v: break
        bmesh.ops.delete(b,geom=list(v),context='VERTS')
        for _ in range(3):
            e=[x for x in b.edges if x.is_boundary]
            if e: f=bmesh.ops.holes_fill(b,edges=e,sides=0)['faces'];bmesh.ops.triangulate(b,faces=f)
    b.normal_update();b.to_mesh(o.data);b.free()
conserta(o)
def cubo(x0,x1,y0,y1,z0,z1):
    return obj('corta_ant',[(x,y,z) for x in(x0,x1) for y in(y0,y1) for z in(z0,z1)],[(0,1,3,2),(4,5,7,6),(0,1,5,4),(2,3,7,6),(0,2,6,4),(1,3,7,5)],'farol_corpo',False)
booleana(o,cubo(-.222,-.178,.37,.47,.862,1.2));booleana(o,cubo(-.02,.02,-1.15,-1.10,.606,.8));booleana(o,cubo(.215,.285,.60,.72,.812,1.05))
for f in o.data.polygons: f.material_index=0
# limpador: fica rente ao vidro, sai com a superficie lisa
PB=[(-.33,.815),(0,.822),(.33,.815),(.375,.78),(.398,.70),(.402,.612),(.3,.608),(0,.608),(-.3,.608),(-.402,.612),(-.398,.70),(-.375,.78)]
B=bvh(o);S=ajusta(B,[(-.24,.635),(-.24,.79),(.24,.79),(.24,.635)],grau=4)
n=0
for v in o.data.vertices:
    x,y,z=v.co
    if abs(x)<.24 and .625<z<.805 and y<-.5:
        d=S(x,z)-y;k=min(1,(.24-abs(x))/.06,(z-.625)/.02,(.805-z)/.02)
        if abs(d)<.08: v.co.y+=d*(1 if d>.002 else k);n+=1
print('limpador',n)
# 2 farois: capa transparente, um farol redondo grande (foto de frente)
PL=[(.535,.465),(.545,.525),(.575,.572),(.64,.592),(.80,.592),(.868,.570),(.890,.52),(.890,.395),(.865,.373),(.70,.375),(.60,.412)]
for s in (1,-1):
    P=arred([(s*x,z) for x,z in PL],.08,7);B=bvh(o);S=ajusta(B,P,grau=4);assenta(o,P,S,.03);nicho(o,P,S,.13,-1);friso_luz('friso_%d'%s,P,S,-1,.003)
    lente('lente_%d'%s,P,S,recuo=.002)
    x,z=s*.735,.485;y=max(S(x+a,z+b) for a in(-.08,0,.08) for b in(-.08,0,.08));print('farol y',S(x,z),y);e=(0,-1,.03);c=(x,y+.020,z)
    torno('refletor_%d'%s,[(.008,-.055),(.030,-.050),(.052,-.034),(.068,-.012),(.074,.0),(.076,.006),(.084,.006),(.086,.0),(.086,-.05)],c,e,'farol_refletor',56)
    torno('bulbo_%d'%s,[(.0001,.006),(.009,.004),(.015,-.004),(.018,-.014),(.018,-.05)],(c[0],c[1]+.012,c[2]),e,'lampada',24)
    torno('aro_%d'%s,[(.077,.0065),(.079,.009),(.083,.009),(.085,.0065)],c,e,'lampada',56)
# 3 lanternas: 3 fileiras de 4 leds com refletor (foto de tras)
for s in (1,-1):
    P=arred([(s*.700,.195),(s*.700,.296),(s*.830,.296),(s*.830,.195)],.008);B=bvh(o);S=ajusta(B,P,(0,-1,0),1,4);assenta(o,P,S,.03,.02)
    Q=arred([(s*.708,.204),(s*.708,.288),(s*.822,.288),(s*.822,.204)],.006);nicho(o,Q,S,.014,1)
    for i in range(4):
        for j in range(3):
            x,z=s*(.765+(i-1.5)*.027),.246+(j-1)*.026;y=S(x,z)
            torno('lanterna_r',[(.003,-.010),(.0075,-.007),(.0105,-.001),(.0115,-.001),(.0115,-.013)],(x,y,z),(0,1,0),'farol_refletor',16);torno('lanterna_l',[(.0001,.0015),(.005,.001),(.0085,-.0015),(.0098,-.003)],(x,y,z),(0,1,0),'red_light',16)
# 4 vidros: para-brisa e janelas recortados na linha
V,F,M=arr(o);L=F[M==0];R=[(F[M==k],k) for k in range(1,len(o.data.materials))];cont=[]
JL=arred([(-.345,.606),(-.335,.69),(-.285,.787),(.18,.787),(.248,.74),(.258,.67),(.235,.606)],.03)
g=[]
for nome,P,ij,ms in (('parabrisa',arred(PB,.03),(0,2),lambda V:(V[:,1]<-.28)&(V[:,1]>-1.05)&(V[:,2]>.55)&(abs(V[:,0])<.47)),('janela_e',JL,(1,2),lambda V:(V[:,0]>.2)&(V[:,2]>.55)&(abs(V[:,1])<.5)),('janela_d',JL,(1,2),lambda V:(V[:,0]<-.2)&(V[:,2]>.55)&(abs(V[:,1])<.5))):
    k=ms(V);val=np.full(len(V),-1.);val[k]=dist(P,V[k][:,ij]);V,L,val=corta(V,L,val);t=(val[L]>-1e-9).all(1)&(val[L].max(1)>0);g.append((nome,L[t]));L=L[~t];print(nome,t.sum())
def nova(n,V,Fs,ms):
    F=np.concatenate(Fs);u,i=np.unique(F,return_inverse=True);me=bpy.data.meshes.new(n);me.from_pydata(V[u],[],i.reshape(-1,3));x=bpy.data.objects.new(n,me);bpy.context.scene.collection.objects.link(x)
    for m in ms: me.materials.append(m)
    me.polygons.foreach_set('material_index',np.concatenate([np.full(len(f),k,'i4') for k,f in enumerate(Fs)]));me.shade_smooth();me.set_sharp_from_angle(angle=math.radians(38));return x
ms=list(o.data.materials);nova('carroceria',V,[L]+[f for f,_ in R],ms)
for n_,f in g: nova('vidro_'+n_,V,[f],[bpy.data.materials['glass']])
bpy.data.objects.remove(o)
# 5 cabine escura por dentro
def caixa(n,x0,x1,y0,y1,z0,z1,m='farol_corpo'): return obj(n,[(x,y,z) for x in(x0,x1) for y in(y0,y1) for z in(z0,z1)],[(0,1,3,2),(4,5,7,6),(0,1,5,4),(2,3,7,6),(0,2,6,4),(1,3,7,5)],m,False)
caixa('piso',-.43,.43,-.80,.42,.055,.065)
for s in (1,-1): caixa('lateral',*sorted((s*.41,s*.42)),-.40,.42,.06,.58)
caixa('parede',-.37,.37,.40,.42,.06,.70);caixa('painel',-.33,.33,-.80,-.55,.47,.58)
bpy.ops.wm.save_as_mainfile(filepath=W+'p2.blend')
