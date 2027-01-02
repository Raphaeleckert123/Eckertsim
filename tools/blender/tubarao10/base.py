"""Ferramentas de modelagem dos Tubaroes (as mesmas do IX)."""

import sys, os, math, numpy as np, bpy, bmesh
AQ=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,AQ)
from scipy.interpolate import PchipInterpolator as P
from mathutils import Vector, Matrix
WB=2.75; RP=.325; ARCO=.338
bpy.ops.wm.read_factory_settings(use_empty=True); COL=bpy.context.scene.collection
def mat(n,c=(.45,.45,.46),r=.33,m=0):
    k=bpy.data.materials.get(n)
    if k: return k
    k=bpy.data.materials.new(n); k.use_nodes=True; b=k.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=r; b.inputs['Metallic'].default_value=m; return k
def carbono():      # trama so para a foto; no jogo o material 'carbon' tem a dele
    k=bpy.data.materials.get('carbon')
    if k: return k
    k=mat('carbon',(.03,.03,.033),.38); t=k.node_tree; c=t.nodes.new('ShaderNodeTexChecker'); g=t.nodes.new('ShaderNodeTexCoord'); m=t.nodes.new('ShaderNodeMapping'); m.inputs['Location'].default_value=(.0031,.0037,.0029); c.inputs['Scale'].default_value=110; c.inputs['Color1'].default_value=(.012,.012,.014,1); c.inputs['Color2'].default_value=(.060,.060,.066,1)
    t.links.new(g.outputs['Object'],m.inputs['Vector']); t.links.new(m.outputs['Vector'],c.inputs['Vector']); t.links.new(c.outputs['Color'],t.nodes['Principled BSDF'].inputs['Base Color']); return k
def clara(n):
    k=mat(n,(.5,.53,.56),.03); k.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value=.22; return k
def transp(n,c,r=.03):
    k=mat(n,c,r); k.node_tree.nodes['Principled BSDF'].inputs['Transmission Weight'].default_value=1; return k
LATA=lambda:mat('livery',(.36,.36,.37),.26); ESC=lambda:mat('dark',(.010,.010,.011),.8); CAR=carbono; BOR=lambda:mat('rubber',(.02,.02,.02),.82); MET=lambda:mat('metal',(.45,.46,.48),.32,.9); LENTE=lambda:clara('farol_capa'); VID=lambda:mat('visor',(.01,.01,.02),.06,.2)
ARO=lambda:mat('rim',(.022,.022,.024),.42,.3); PRA=lambda:mat('farol_refletor',(.8,.81,.83),.08,1.); LAM=lambda:mat('lampada',(.9,.92,.95),.12); FOS=lambda:mat('preto',(.014,.014,.015),.6); TEC=lambda:mat('suit_az',(.02,.08,.36),.85); CINTA=lambda:mat('cinta',(.45,.012,.02),.8); CAP=lambda:mat('white',(.8,.8,.8),.25); BANCO=lambda:mat('camurca',(.022,.022,.024),.95); TELA=lambda:mat('mesh',(.05,.05,.052),.5,.5); DISCO=lambda:mat('disc',(.2,.2,.21),.42,.8); PIN=lambda:mat('caliper',(.45,.02,.02),.4)
def obj(n,V,F,m,liso=True):
    me=bpy.data.meshes.new(n); me.from_pydata([tuple(map(float,v)) for v in V],[],F); me.validate(); o=bpy.data.objects.new(n,me); COL.objects.link(o); me.materials.append(m)
    bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free()
    if liso: me.shade_smooth()
    return o
def mod(o,t,**k):
    m=o.modifiers.new(t,t)
    for a,b in k.items(): setattr(m,a,b)
    return m
def elips(n,c,r,m,k=3):
    bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=k+1,radius=1); me=bpy.data.meshes.new(n); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new(n,me); COL.objects.link(o); o.location=c; o.scale=r; me.materials.append(m); me.shade_smooth(); return o
def espelha(o): m=mod(o,'MIRROR'); m.use_clip=True; m.merge_threshold=.002; return o
def aplica(o):
    dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data=me; return o
def caixa(n,x0,x1,y0,y1,z0,z1,m,bev=.003,par=False,seg=2):
    V=[(x,y,z) for x in(x0,x1) for y in(y0,y1) for z in(z0,z1)]; o=obj(n,V,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],m,False)
    if bev: mod(o,'BEVEL',width=bev,segments=seg)
    return espelha(o) if par else o
def prisma(n,pol,a,b,m,eixo=0,bev=.003,par=False):      # poligono (y,z) ou (x,y) esticado
    f=(lambda p,t:(t,p[0],p[1])) if eixo==0 else (lambda p,t:(p[0],p[1],t)); k=len(pol); V=[f(p,a) for p in pol]+[f(p,b) for p in pol]
    o=obj(n,V,[tuple(range(k)),tuple(range(2*k-1,k-1,-1))]+[(i,(i+1)%k,(i+1)%k+k,i+k) for i in range(k)],m,False)
    if bev: mod(o,'BEVEL',width=bev,segments=2,limit_method='ANGLE',angle_limit=.6)
    return espelha(o) if par else o
def tubo(n,pts,r,m,par=False,fecha=False):
    c=bpy.data.curves.new(n,'CURVE'); c.dimensions='3D'; c.bevel_depth=r; c.bevel_resolution=5; c.resolution_u=10; s=c.splines.new('NURBS' if len(pts)>2 else 'POLY'); s.points.add(len(pts)-1)
    for q,p in zip(s.points,pts): q.co=(*p,1)
    if len(pts)>2: s.order_u=3; s.use_endpoint_u=True
    o=bpy.data.objects.new(n,c); COL.objects.link(o); c.materials.append(m); aplica(o) if False else None
    dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o); o=bpy.data.objects.new(n,me); COL.objects.link(o); me.shade_smooth(); return espelha(o) if par else o
def corta(alvo,*cs):
    for c in cs: m=mod(alvo,'BOOLEAN',operation='DIFFERENCE',solver='EXACT',object=c); c.hide_render=True; c.name='corte_'+c.name
def cil(n,x0,x1,y,z,r,k=96):
    a=np.linspace(0,2*np.pi,k,endpoint=False); q=[(y+r*np.cos(t),z+r*np.sin(t)) for t in a]; return prisma(n,q,x0,x1,LATA(),bev=0)
def arred(pts,q=.16):
    p=np.array(pts,float); o=[]
    for i in range(len(p)): a,b,c=p[i-1],p[i],p[(i+1)%len(p)]; o+=[b+(a-b)*q,b+(c-b)*q]
    return contorno(o)
def contorno(pts,k=12):      # poligono arredondado (Chaikin)
    p=np.array(pts,float)
    for _ in range(3): q=np.roll(p,-1,0); p=np.stack([p*.75+q*.25,p*.25+q*.75],1).reshape(-1,2)
    return [tuple(t) for t in p]
def discos(nm,pts,rg,m,k=14):
    VV=[];FF=[]
    for c,n_ in pts:
        a=n_.orthogonal().normalized(); b=n_.cross(a); i0=len(VV); R_=len(rg)
        for w,h in rg: VV+=[c+n_*h+(a*math.cos(t)+b*math.sin(t))*w for t in np.linspace(0,2*np.pi,k,endpoint=False)]
        FF+=[(i0+i*k+j,i0+i*k+(j+1)%k,i0+(i+1)*k+(j+1)%k,i0+(i+1)*k+j) for i in range(R_-1) for j in range(k)]+[tuple(i0+(R_-1)*k+j for j in range(k))]
    return obj(nm,VV,FF,m)
def tela(n,o0,u,v,p=.014):      # tela de arame
    a,b=max(2,int(u.length/p)),max(2,int(v.length/p)); o=obj(n,[o0+u*(i/a)+v*(j/b) for i in range(a+1) for j in range(b+1)],[(i*(b+1)+j,(i+1)*(b+1)+j,(i+1)*(b+1)+j+1,i*(b+1)+j+1) for i in range(a) for j in range(b)],TELA(),False); mod(o,'WIREFRAME',thickness=.0022,use_even_offset=False); return o
def perfil(c,e,arq,inc,y0,z0,n=22):
    t=(1-np.cos(np.linspace(0,np.pi,n)))/2; h=5*e*(.2969*np.sqrt(t)-.126*t-.3516*t**2+.2843*t**3-.1036*t**4); cm=-4*arq*t*(1-t); q=np.concatenate([np.stack([t,cm+h],1),np.stack([t,cm-h],1)[::-1][1:-1]])*c; a=math.radians(inc); return [(y0+p*math.cos(a)-s*math.sin(a),z0+p*math.sin(a)+s*math.cos(a)) for p,s in q]
def gira(n,pf,x,y,m,k=72):
    a=np.linspace(0,2*np.pi,k,endpoint=False); VV=[(x+u,y+r*np.cos(t),RP+r*np.sin(t)) for u,r in pf for t in a]; return obj(n,VV,[(i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j) for i in range(len(pf)-1) for j in range(k)],m)
