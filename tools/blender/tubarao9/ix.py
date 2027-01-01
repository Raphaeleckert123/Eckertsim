"""MC Tubarao IX no Blender: gaiola de poucos pontos + Mirror, Subdivision, Solidify, Boolean e Bevel. Medidas: docs/tubarao9.md (fotos).
Eixos do Blender: X = esquerda do piloto, Y = tras, Z = cima; origem no chao sob o eixo dianteiro. uso: python ix.py saida.blend"""
import sys, os, math, numpy as np, bpy, bmesh
AQ=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,AQ)
from scipy.interpolate import PchipInterpolator as P
from mathutils import Vector, Matrix
WB=2.76; RP=.258; ARCO=.296
bpy.ops.wm.read_factory_settings(use_empty=True); COL=bpy.context.scene.collection
def mat(n,c=(.45,.45,.46),r=.33,m=0):
    k=bpy.data.materials.get(n)
    if k: return k
    k=bpy.data.materials.new(n); k.use_nodes=True; b=k.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=r; b.inputs['Metallic'].default_value=m; return k
LATA=lambda:mat('lataria'); ESC=lambda:mat('escuro',(.035,.035,.038),.6); CAR=lambda:mat('carbono',(.16,.16,.17),.4); BOR=lambda:mat('pneu',(.03,.03,.03),.75); MET=lambda:mat('metal',(.6,.6,.62),.25,.8); LENTE=lambda:mat('lente',(.8,.82,.85),.05); VID=lambda:mat('vidro',(.25,.27,.3),.05)
def obj(n,V,F,m,liso=True):
    me=bpy.data.meshes.new(n); me.from_pydata([tuple(map(float,v)) for v in V],[],F); me.validate(); o=bpy.data.objects.new(n,me); COL.objects.link(o); me.materials.append(m)
    bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free()
    if liso: me.shade_smooth()
    return o
def mod(o,t,**k):
    m=o.modifiers.new(t,t)
    for a,b in k.items(): setattr(m,a,b)
    return m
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
# ---- linhas de forma: y (tras) -> x e z. Frente medida nas fotos; z (E) estimado entre pontos
def L(t): a=np.array(t,float); return P(a[:,0],a[:,1]),P(a[:,0],a[:,2])
C0=P([-.744,-.48,-.335,-.1,.2,.5,.66,.80,.95,1.25,1.5,1.75,2.1,2.5,2.98,3.30],[.186,.335,.400,.478,.532,.572,.590,.605,.615,.64,.70,.705,.685,.66,.60,.53])
C1=L([(-.744,.067,.172),(-.588,.113,.249),(-.334,.172,.352),(.025,.248,.451),(.335,.305,.512),(.60,.36,.552),(.80,.42,.578),(1.2,.44,.585),(1.5,.40,.640),(1.75,.335,.655),(2.1,.25,.635),(2.6,.17,.60),(3.0,.125,.545),(3.30,.10,.48)])
C2=L([(-.744,.130,.07),(-.60,.140,.11),(-.33,.200,.215),(-.305,.205,.338),(.025,.285,.428),(.335,.365,.466),(.6,.44,.492),(.8,.495,.505),(1.2,.515,.495),(1.5,.48,.49),(1.75,.42,.485),(2.1,.33,.478),(2.6,.25,.47),(3.0,.20,.455),(3.30,.17,.43)])
C3=L([(-.628,.567,.10),(-.49,.512,.145),(-.33,.497,.215),(-.305,.495,.338),(.0,.478,.430),(.335,.470,.470),(.6,.52,.490),(.8,.565,.497),(1.2,.585,.480),(1.5,.57,.470),(1.9,.50,.472),(2.3,.455,.472),(2.76,.440,.470),(3.0,.445,.455),(3.30,.46,.43)])
C4=L([(-.628,.612,.055),(-.585,.605,.150),(-.525,.585,.235),(-.445,.556,.365),(-.335,.538,.465),(-.185,.528,.545),(-.04,.530,.572),(.15,.538,.566),(.335,.548,.546),(.6,.580,.515),(.9,.62,.498),(1.2,.635,.482),(1.5,.625,.474),(1.9,.575,.488),(2.3,.53,.545),(2.6,.512,.600),(2.85,.506,.628),(3.10,.510,.632),(3.30,.52,.612)])
C6=L([(-.628,.712,.055),(-.585,.718,.150),(-.525,.740,.240),(-.445,.768,.365),(-.335,.790,.465),(-.185,.803,.545),(-.04,.806,.568),(.15,.804,.552),(.335,.797,.522),(.6,.790,.492),(.9,.788,.472),(1.2,.788,.460),(1.5,.788,.455),(1.9,.790,.474),(2.3,.797,.535),(2.6,.803,.585),(2.85,.805,.610),(3.10,.803,.612),(3.30,.798,.590)])
LARG=P([-.63,-.585,-.5,-.35,-.1,0,.35,.6,1.5,2.3,2.6,2.85,3.1,3.3],[.725,.745,.782,.812,.824,.825,.816,.812,.812,.815,.820,.822,.818,.808])
BAIXO=P([-.63,-.3,.3,1.5,2.5,2.95,3.05,3.3],[.05,.055,.055,.055,.055,.10,.27,.29])
Y=np.array([-.628,-.60,-.56,-.50,-.43,-.36,-.325,-.305,-.24,-.15,-.05,.06,.18,.33,.48,.62,.78,.95,1.2,1.45,1.6,1.75,1.95,2.15,2.35,2.55,2.72,2.88,3.04,3.18,3.30])
Yn=[-.744,-.69]
V=[];idx={};F=[];cr={}
def v(i,j,p): idx[i,j]=len(V); V.append(p)
TY=list(Yn)+list(Y)
for i,y in enumerate(TY):
    x1,z1=C1[0](y),C1[1](y); v(i,0,(0,y,C0(y))); v(i,1,(x1*.60,y,z1+(C0(y)-z1)*.72)); v(i,2,(x1,y,z1)); x2,z2=C2[0](y),C2[1](y); v(i,3,(x1+(x2-x1)*.55,y,z1+(z2-z1)*.62)); v(i,4,(x2,y,z2))
    if y>=-.63:
        x3,z3=C3[0](y),C3[1](y); x4,z4=C4[0](y),C4[1](y); z3=min(z3,z4); x6,z6=C6[0](y),C6[1](y); w=LARG(y); b=min(BAIXO(y),z6-.004); h=z6-b
        v(i,5,((x2+x3)/2,y,(z2+z3)/2+.006)); v(i,6,(x3,y,z3)); v(i,7,(x3+(x4-x3)*.6,y,z3+(z4-z3)*.45)); v(i,8,(x4,y,z4)); v(i,9,((x4+x6)/2,y,(z4+z6)/2+.007)); v(i,10,(x6,y,z6)); v(i,11,(w-.002,y,z6-min(.055,h*.25))); v(i,12,(w,y,b+h*.5)); v(i,13,(w-.004,y,b))
n=len(TY); ih=TY.index(-.325)
for i in range(n-1):
    for j in range(13):
        if (i,j+1) not in idx or (i,j) not in idx: continue
        if j in(4,5) and i<ih+1: continue      # entrada de ar aberta na frente do capo
        F.append((idx[i,j],idx[i+1,j],idx[i+1,j+1],idx[i,j+1]))
corpo=obj('carroceria',V,F,LATA()); me=corpo.data; a=me.attributes.new('crease_edge','FLOAT','EDGE'); inv={k:q for q,k in idx.items()}
for e in me.edges:
    (i,j),(k,l)=inv[e.vertices[0]],inv[e.vertices[1]]; y=(TY[i]+TY[k])/2; c=0
    if j==l:
        if j==2: c=.78 if y<.4 else max(0,.78-(y-.4)*2)
        if j==8: c=.82 if y<.1 else (.82-(y-.1)*1.3 if y<.7 else (0 if y<2 else min(.8,(y-2)*2)))
        if j==10: c=.85
        if j==4: c=.25 if y<2 else .1
        if j==6: c=.35
    if i==k and abs(TY[i]+.305)<.001 and min(j,l)>=4 and max(j,l)<=6: c=.9
    a.data[e.index].value=float(max(0,min(1,c)))
espelha(corpo); mod(corpo,'SUBSURF',levels=3,render_levels=3); mod(corpo,'SOLIDIFY',thickness=.006,offset=-1)
# ---- cortes
def cil(n,x0,x1,y,z,r,k=96):
    a=np.linspace(0,2*np.pi,k,endpoint=False); q=[(y+r*np.cos(t),z+r*np.sin(t)) for t in a]; return prisma(n,q,x0,x1,LATA(),bev=0)
def contorno(pts,k=12):      # poligono arredondado (Chaikin)
    p=np.array(pts,float)
    for _ in range(3): q=np.roll(p,-1,0); p=np.stack([p*.75+q*.25,p*.25+q*.75],1).reshape(-1,2)
    return [tuple(t) for t in p]
cs=[cil(f'roda{s}{int(y)}',*sorted((s*(.562 if y==0 else .535),s*.95)),y,RP,ARCO) for s in(1,-1) for y in(0.,WB)]
ABERT=contorno([(-.37,.86),(.37,.86),(.40,1.0),(.40,1.44),(.34,1.53),(-.34,1.53),(-.40,1.44),(-.40,1.0)])
cs.append(prisma('cabine',ABERT,.3,1.0,LATA(),eixo=1,bev=0))
for s in(1,-1):
    q=contorno([(s*.545,2.26),(s*.775,2.26),(s*.775,2.58),(s*.545,2.58)]); cs.append(prisma(f'boca{s}',q,.46,.62,LATA(),eixo=1,bev=0))      # boca no alto do para-lama de tras
    for k in range(5): cs.append(prisma(f'guelra{s}{k}',[(s*.585,-.075+k*.045),(s*.75,-.075+k*.045),(s*.75,-.057+k*.045),(s*.585,-.057+k*.045)],.5,.7,LATA(),eixo=1,bev=0))
    cs.append(prisma(f'duto{s}',contorno([(2.17,.24),(2.31,.24),(2.33,.33),(2.27,.42),(2.19,.42),(2.14,.33)]),*((.78,.9) if s>0 else (-.9,-.78)),LATA(),bev=0))      # tomada na lateral
corta(corpo,*cs)
# ---- forros escuros
for s in(1,-1):
    for y in(0.,WB):
        a=np.linspace(-.18,np.pi+.18,40); q=[(y+(ARCO-.002)*np.cos(t),RP+(ARCO-.002)*np.sin(t)) for t in a]; V_=[(s*.805,*p) for p in q]+[(s*(.562 if y==0 else .532),*p) for p in q]; obj(f'caixa{s}{int(y)}',V_,[(i,i+1,i+41,i+40) for i in range(39)]+[tuple(range(40,80))],ESC())
    caixa(f'f_boca{s}',*sorted((s*.535,s*.79)),2.24,2.455,.44,.455,ESC(),0); caixa(f'f_duto{s}',*sorted((s*.74,s*.77)),2.1,2.36,.2,.45,ESC(),0); caixa(f'f_guelra{s}',*sorted((s*.57,s*.77)),-.1,.16,.535,.54,ESC(),0)
# canais da frente: bandeja e fundo escuro
yy=np.linspace(-.80,-.04,24); pz=P([-.80,-.69,-.49,-.36,-.25,-.04],[.060,.083,.150,.208,.25,.285]); xs_=np.linspace(0,.60,14); obj('bandeja',[(x,y,pz(y)) for y in yy for x in xs_],[(i*14+j,i*14+j+1,i*14+j+15,i*14+j+14) for i in range(23) for j in range(13)],LATA()); espelha(bpy.data.objects['bandeja'])
caixa('f_canal',.05,.57,-.06,-.04,.2,.40,ESC(),0,True)
caixa('tampa_bico',-.07,.07,-.742,-.735,.06,.168,ESC(),.004)
# lamina da frente em degraus e labios
lx=np.array([0,.125,.165,.515,.565,.70,.77,.815,.845]); lz=np.array([.036,.036,.060,.060,.036,.036,.036,.036,.036]); lf=np.array([-.825,-.825,-.815,-.81,-.82,-.81,-.785,-.74,-.68]); k=len(lx)
VV=[(x,f,z) for x,f,z in zip(lx,lf,lz)]+[(x,-.30,.05 if 0 else z) for x,z in zip(lx,lz)]; o=obj('lamina',VV,[(i,i+1,i+1+k,i+k) for i in range(k-1)],CAR()); espelha(o); mod(o,'SOLIDIFY',thickness=.012,offset=0); mod(o,'BEVEL',width=.004,segments=3,limit_method='ANGLE')
LB=np.array([(.585,-.612,.200),(.600,-.640,.150),(.640,-.668,.118),(.700,-.668,.116),(.752,-.642,.135),(.790,-.585,.195),(.822,-.515,.275),(.846,-.445,.350),(.856,-.375,.425)]); IN=np.array([(.590,-.555,.205),(.600,-.580,.155),(.640,-.600,.118),(.700,-.600,.116),(.728,-.590,.135),(.750,-.535,.195),(.778,-.470,.275),(.800,-.405,.350),(.814,-.335,.425)])
k=len(LB); o=obj('labio',list(IN)+list(LB),[(i,i+1,i+1+k,i+k) for i in range(k-1)],LATA()); espelha(o); mod(o,'SUBSURF',levels=2,render_levels=2); mod(o,'SOLIDIFY',thickness=.008,offset=0)
# ---- farol: caixa, refletor, lampada e lente, no plano da testa
def farol(s):
    def pt(u,y): xi,zi,xo,zo=C4[0](y),C4[1](y),C6[0](y),C6[1](y); return Vector((s*(xi+(xo-xi)*u),y,zi+(zo-zi)*u+.012*(1-(2*u-1)**2)))
    ys=np.linspace(-.585,-.405,10); us=np.linspace(.13,.87,8)
    def nor(u,y): a=pt(u+.01,y)-pt(u,y); b=pt(u,y+.004)-pt(u,y); q=a.cross(b).normalized(); return q if q.z>0 else -q
    def pele(nm,h,m,f=1.):
        g=[(u,y) for y in np.interp(np.linspace(0,1,10),[0,1],[ys[0]*f+(1-f)*(-.495),ys[-1]*f+(1-f)*(-.495)]) for u in .5+(us-.5)*f]; return obj(f'{nm}{s}',[pt(*q)+nor(*q)*h for q in g],[(i*8+j,i*8+j+1,i*8+j+9,i*8+j+8) for i in range(9) for j in range(7)],m)
    pele('farol_fundo',.0025,ESC(),1.04); pele('farol_lente',.007,LENTE()).hide_render=True
    for u,y,r in((.5,-.455,.052),(.5,-.545,.026)):
        c=pt(u,y); q=nor(u,y); a=q.orthogonal().normalized(); b=q.cross(a); k=36
        rg=[(r,.010),(r*.92,.012),(r*.86,.004),(r*.35,-.001),(r*.30,.009),(.0001,.012)]; VV=[c+q*h+(a*math.cos(t)+b*math.sin(t))*w for w,h in rg for t in np.linspace(0,2*np.pi,k,endpoint=False)]
        obj(f'farol_refletor{s}{r}',VV,[(i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j) for i in range(len(rg)-1) for j in range(k)],MET())
farol(1); farol(-1)
# ---- cabine: cuba, borda, bolha do piloto, painel, banco, volante, piloto
V_=[(x,y,z) for z,f in((.52,1.0),(.30,.94),(.09,.90)) for x,y in [(a*f,1.2+(b-1.2)*f) for a,b in ABERT]]; k=len(ABERT); bd=[(x,y) for x,y in ABERT if y>1.0]; i0=max(range(len(bd)),key=lambda i:math.hypot(bd[i][0]-bd[i-1][0],bd[i][1]-bd[i-1][1])); bd=bd[i0:]+bd[:i0]; q=[min(1,(y-1.0)/.22) for x,y in bd]; o=obj('borda',[(x*1.02,y,.47) for x,y in bd]+[(x*.985,y,.50+.145*(t*t*(3-2*t))) for (x,y),t in zip(bd,q)],[(i,i+1,i+1+len(bd),i+len(bd)) for i in range(len(bd)-1)],CAR()); mod(o,'SOLIDIFY',thickness=.010,offset=0); mod(o,'BEVEL',width=.003,segments=2,limit_method='ANGLE'); obj('cuba',V_,[(i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j) for i in range(2) for j in range(k)]+[tuple(range(2*k,3*k))],ESC())
B=[]      # bolha: calota na frente do piloto
for i in range(9):
    u=i/8; y=.52+.38*u
    for j in range(11):
        w=-1+j/5; x=.17+.235*w*(.72+.28*u); z0=float(np.interp(abs(x),[0,C1[0](y)*.6,C1[0](y)],[C0(y),C1[1](y)+(C0(y)-C1[1](y))*.72,C1[1](y)])); B.append((x,y,z0-.004+.088*math.sin(u*math.pi/2)**1.4*max(0,1-abs(w)**2.6)))
o=obj('bolha',B,[(i*11+j,i*11+j+1,i*11+j+12,i*11+j+11) for i in range(8) for j in range(10)],LATA()); mod(o,'SUBSURF',levels=2,render_levels=2); mod(o,'SOLIDIFY',thickness=.005,offset=-1)
caixa('painel',-.02,.36,.93,.95,.42,.56,CAR(),.01)
a=np.linspace(0,2*np.pi,49)[:-1]; vc=Vector((.17,1.00,.55)); R=Matrix.Rotation(math.radians(-24),3,'X')
tubo('volante',[tuple(vc+R@Vector((.135*math.cos(t),0,.125*math.sin(t)))) for t in np.linspace(.35,2*np.pi+.0,26)],.013,BOR())
tubo('coluna',[tuple(vc),(.17,.93,.50)],.016,ESC())
prisma('banco',[(1.20,.16),(1.42,.16),(1.56,.72),(1.49,.74),(1.36,.26),(1.18,.24)],-.05,.39,ESC(),bev=.02); prisma('tapa_passageiro',[(.98,.50),(1.48,.50),(1.48,.515),(.98,.515)],-.39,-.07,CAR(),bev=.003)
def elips(n,c,r,m,k=3):
    bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=k+1,radius=1); me=bpy.data.meshes.new(n); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new(n,me); COL.objects.link(o); o.location=c; o.scale=r; me.materials.append(m); me.shade_smooth(); return o
elips('capacete',(.17,1.25,.745),(.110,.138,.122),LATA()); elips('viseira',(.17,1.244,.752),(.106,.138,.046),VID()); elips('tronco',(.17,1.34,.49),(.20,.13,.19),CAR())
for s in(1,-1): tubo(f'braco{s}',[(.17+s*.18,1.32,.57),(.17+s*.22,1.18,.47),(.17+s*.13,1.00,.56)],.042,CAR())
# ---- santoantonios, escoras
def arco(n,x,w,z,y,r,b=.50): tubo(n,[(x-w,y,b),(x-w,y,z-.20),(x-w*.96,y,z-.07),(x-w*.55,y,z),(x,y,z),(x+w*.55,y,z),(x+w*.96,y,z-.07),(x+w,y,z-.20),(x+w,y,b)],r,MET())
arco('santoantonio',.17,.100,1.08-.024,1.58,.024); arco('santoantonio2',.17,.075,.93,1.70,.017,.60)
for x in(.08,.26): tubo(f'escora{x}',[(x,1.58,.97),(x*.9,2.02,.66)],.016,MET())
caixa('encosto',.085,.255,1.46,1.50,.66,.84,ESC(),.02,seg=4)
# ---- barbatana, asa, traseira
alt=lambda y:float(C0(y))
prisma('barbatana',[(1.70,alt(1.70)-.02),(1.80,.90),(1.84,.955),(1.90,.981),(3.50,.971),(3.56,.955),(3.56,.86),(3.38,.74),(3.24,.56),(3.24,alt(3.24)-.03)]+[(y,alt(y)-.03) for y in(2.9,2.5,2.1)],-.004,.004,LATA(),bev=.002)
def perfil(c,e,arq,inc,y0,z0,n=22):
    t=(1-np.cos(np.linspace(0,np.pi,n)))/2; h=5*e*(.2969*np.sqrt(t)-.126*t-.3516*t**2+.2843*t**3-.1036*t**4); cm=-4*arq*t*(1-t); q=np.concatenate([np.stack([t,cm+h],1),np.stack([t,cm-h],1)[::-1][1:-1]])*c; a=math.radians(inc); return [(y0+p*math.cos(a)-s*math.sin(a),z0+p*math.sin(a)+s*math.cos(a)) for p,s in q]
for nm,pf in(('asa',perfil(.25,.12,.07,6,3.385,.775)),('asa_flap',perfil(.095,.11,.06,30,3.615,.822))): o=prisma(nm,pf,-.784,.784,CAR(),bev=0); o.data.shade_auto_smooth(angle=.7) if hasattr(o.data,'shade_auto_smooth') else None
prisma('placa_asa',[(3.345,.705),(3.69,.69),(3.715,.72),(3.715,.865),(3.36,.865),(3.345,.85)],.784,.792,CAR(),bev=.002,par=True)
prisma('suporte_asa',[(3.02,.44),(3.14,.44),(3.30,.60),(3.47,.752),(3.56,.765),(3.50,.775),(3.40,.765),(3.20,.63)],.205,.215,CAR(),bev=.002,par=True)
prisma('fecho_tras',[(3.262,.30),(3.275,.30),(3.275,.60),(3.262,.60)],.49,.80,ESC(),bev=.002,par=True); caixa('fundo_tras',-.49,.49,3.10,3.12,.10,.44,ESC(),.002)
prisma('difusor',[(2.90,.055),(3.20,.10),(3.52,.20),(3.52,.208),(3.20,.108),(2.90,.063)],-.60,.60,CAR(),bev=.001)
for x in(.0,.20,.40,.60): prisma(f'aleta{x}',[(2.95,.05),(3.30,.05),(3.50,.11),(3.53,.215),(3.20,.115),(2.95,.07)],x-.003,x+.003,CAR(),bev=.001,par=x>0)
caixa('cambio',-.13,.13,3.10,3.50,.20,.40,ESC(),.03,seg=4)
for s in(1,-1): tubo(f'escape{s}',[(s*.24,3.05,.33),(s*.24,3.36,.33)],.035,MET()) if s>0 else None
for s in(1,-1): caixa(f'sinaleira_base{s}',*sorted((s*.60,s*.74)),3.272,3.290,.49,.56,CAR(),.006); caixa(f'sinaleira_lente{s}',*sorted((s*.607,s*.733)),3.288,3.300,.497,.553,mat('lanterna',(.45,.02,.02),.15),.006,seg=3)
# ---- assoalho, soleira, espelhos, frisos de painel
caixa('assoalho',-.80,.80,-.30,2.95,.040,.055,CAR(),.002); prisma('soleira',[(.36,.045),(2.44,.045),(2.44,.085),(.36,.085)],.808,.826,CAR(),bev=.004,par=True)
for s in(1,-1):
    tubo(f'haste{s}',[(s*.665,.50,.50),(s*.668,.50,.60),(s*.668,.505,.635)],.007,CAR()); o=elips(f'espelho{s}',(s*.668,.50,.648),(.078,.034,.030),LATA()); caixa(f'espelho_vidro{s}',*sorted((s*.605,s*.731)),.528,.533,.628,.668,VID(),.006,seg=3)
# ---- rodas (pneu, aro de 10 raios em Y simples, cubo)
def gira(n,pf,x,y,m,k=72):
    a=np.linspace(0,2*np.pi,k,endpoint=False); VV=[(x+u,y+r*np.cos(t),RP+r*np.sin(t)) for u,r in pf for t in a]; return obj(n,VV,[(i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j) for i in range(len(pf)-1) for j in range(k)],m)
for s in(1,-1):
    for y,l in((0.,.24),(WB,.27)):
        xc=s*(.812-l/2); g=lambda q:[(s*u,r) for u,r in q]; h=l/2
        gira(f'pneu{s}{int(y)}',g([(-h+.02,.168),(-h+.002,.19),(-h,.215),(-h+.008,.243),(-h+.03,.256),(0,.258),(h-.03,.256),(h-.008,.243),(h,.215),(h-.002,.19),(h-.02,.168)]),xc,y,BOR()); gira(f'aro{s}{int(y)}',g([(h-.016,.170),(h-.010,.166),(h-.018,.158),(h-.05,.150),(h-.12,.146),(-h+.03,.150)]),xc,y,MET()); gira(f'cubo{s}{int(y)}',g([(h-.075,.045),(h-.045,.040),(h-.030,.028),(h-.026,.0005)]),xc,y,MET()); gira(f'disco{s}{int(y)}',g([(h-.16,.130),(h-.13,.130),(h-.128,.0005)]),xc,y,ESC())
        for i in range(10):
            for d in(-.11,.11):
                t=i*math.pi/5; a0,a1=t,t+d; f=lambda r,t_,u:(xc+s*u,y+r*math.cos(t_),RP+r*math.sin(t_)); w=.010; VV=[]
                for r,t_,u in((.035,a0,h-.050),(.095,t+d*.35,h-.036),(.156,a1,h-.030)): VV+=[f(r,t_-w/r,u),f(r,t_+w/r,u),f(r,t_+w/r,u-.022),f(r,t_-w/r,u-.022)]
                obj(f'raio{s}{int(y)}{i}{d}',VV,[(q*4+p,q*4+(p+1)%4,q*4+4+(p+1)%4,q*4+4+p) for q in range(2) for p in range(4)],MET(),False)
if __name__=='__main__':
    import vista; vista.cena(int(os.environ.get('AM','10')))
    bpy.ops.wm.save_as_mainfile(filepath=sys.argv[1] if len(sys.argv)>1 else 'ix.blend')
    for q in os.environ.get('V','f34,t34,lado,frente').split(','): vista.foto(q,f'{AQ}/n_{q}.png',800,440)
