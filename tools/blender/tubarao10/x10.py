"""MC Tubarao X (V8) no Blender, a mao: gaiola de poucos pontos + Mirror, Subdivision, Solidify, Boolean e Bevel. Forma de 2015 (800 km de Pinhais / 12 Horas).
Medidas: ba.py (5 fotos resolvidas juntas). Eixos: X = esquerda do piloto, Y = tras, Z = cima; origem no chao sob o eixo dianteiro. uso: python x10.py saida.blend"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from base import *
I=lambda t:P([a for a,_ in t],[b for _,b in t])
ALU=lambda:mat('aluminio',(.50,.51,.53),.30,.9); PRATA=lambda:mat('rim_prata',(.62,.63,.65),.20,.95)
N=I([(-.77,.165),(-.6,.25),(-.4,.345),(-.2,.43),(0,.50),(.25,.565),(.5,.61),(.85,.645),(1.2,.66),(1.6,.67),(2.1,.665),(2.6,.65),(3.0,.63),(3.31,.615)])
WN=I([(-.77,.060),(-.6,.085),(-.4,.13),(-.2,.185),(0,.24),(.25,.30),(.5,.35),(.85,.42),(1.2,.46),(1.6,.46),(2.1,.40),(2.6,.33),(3.31,.28)])
V=I([(-.77,.082),(-.6,.130),(-.4,.215),(-.2,.315),(-.05,.392),(0,.412),(.10,.580),(.3,.590),(.6,.592),(1.0,.583),(1.5,.560),(1.9,.545),(2.3,.575),(2.7,.605),(3.31,.600)])
F_=I([(-.77,.083),(-.69,.095),(-.65,.135),(-.58,.265),(-.48,.435),(-.38,.560),(-.24,.645),(-.03,.685),(.25,.683),(.53,.652),(.95,.606),(1.3,.584),(1.6,.560),(1.85,.555),(2.05,.585),(2.25,.650),(2.44,.697),(2.68,.700),(2.91,.668),(3.08,.628),(3.31,.612)])
XI=I([(-.77,.64),(-.6,.635),(-.45,.585),(-.3,.535),(0,.500),(.15,.500),(.4,.49),(1,.54),(2,.55),(2.4,.51),(3.31,.50)])
W=I([(-.77,.885),(-.6,.905),(-.3,.918),(0,.922),(.35,.905),(.9,.900),(2.0,.905),(2.35,.935),(2.75,.955),(3.31,.930)])
B=I([(-.77,.05),(2.9,.055),(3.0,.10),(3.06,.150),(3.31,.215)])
Y=[-.765,-.73,-.69,-.65,-.58,-.50,-.42,-.33,-.22,-.10,0,.10,.20,.33,.50,.68,.88,1.1,1.35,1.6,1.8,1.95,2.08,2.2,2.33,2.5,2.7,2.88,3.02,3.14,3.25,3.31]
VV=[];ix={};FF=[]
for i,y in enumerate(Y):
    n,w,v_,f,xi,W_,b=[float(g(y)) for g in(N,WN,V,F_,XI,W,B)]; f=max(f,v_+.002); al=min(1,max(0,(f-v_)/.12))
    lat=float(np.interp(y,[-.77,-.6,-.35,.3,.8,2.0,2.4,3.31],[.03,.05,.085,.075,.05,.05,.06,.04]))      # quanto o topo fica para dentro do pe do para-lama
    q=[(0,n),(w*.55,n-.004),(w,n-.022 if y>-.6 else n-.012),(w+.022,max(v_+.004,min(n-.03,v_+(n-v_)*(.05 if -.15<y<.15 else .12 if y<.05 else .30)))),((w+xi)/2+.01,v_),(xi,v_),(xi+.030+.02*al,v_+(f-v_)*(.985 if y<.15 else .95)),((xi+W_)/2+.01,f),(W_-lat*.55,f-.004),(W_-.004,f-min(.05,(f-b)*.3)),(W_,b+(f-b)*.45),(W_-.004,b)]
    for j,(x,z) in enumerate(q): ix[i,j]=len(VV); VV.append((x,y,z))
n=len(Y); i0=Y.index(0)
for i in range(n-1):
    for j in range(11):
        if i==i0 and j in(3,4): continue      # boca do duto, entre a rampa e o conves
        FF.append((ix[i,j],ix[i+1,j],ix[i+1,j+1],ix[i,j+1]))
corpo=obj('carroceria',VV,FF,LATA()); me=corpo.data; a=me.attributes.new('crease_edge','FLOAT','EDGE'); inv={k:q for q,k in ix.items()}
for e in me.edges:
    (i,j),(k,l)=inv[e.vertices[0]],inv[e.vertices[1]]; y=(Y[i]+Y[k])/2; c=0
    if j==l: c={2:.96 if y<.6 else .5,3:.75 if y<0 else .2,5:.85 if y<.05 else .2,6:1. if y<.15 else (.6 if y>2.1 else .1),8:1. if y<.6 or y>2.05 else .80,9:.15}.get(j,0)
    elif i==k and i in(i0,i0+1) and min(j,l)>=3 and max(j,l)<=5: c=1
    a.data[e.index].value=float(c)
espelha(corpo); mod(corpo,'SUBSURF',levels=3,render_levels=3); mod(corpo,'SOLIDIFY',thickness=.006,offset=-1)
cs=[cil(f'roda{s}{int(y)}',*sorted((s*(.585 if y==0 else .590),s*1.02)),y,RP,ARCO) for s in(1,-1) for y in(0.,WB)]
ABERT=contorno([(-.36,.86),(.36,.86),(.42,1.0),(.42,1.50),(.36,1.60),(-.36,1.60),(-.42,1.50),(-.42,1.0)]); cs.append(prisma('cabine',ABERT,.3,1.2,LATA(),eixo=1,bev=0))
VENT=[(.365,.115),(.80,.115),(.72,.475),(.40,.505)]
for s in(1,-1):
    cs.append(prisma(f'furo{s}',arred([(s*.575,2.43),(s*.835,2.43),(s*.860,3.02),(s*.625,3.02)],.14),.50,.80,LATA(),eixo=1,bev=0))      # boca sobre a roda de tras
    cs.append(prisma(f'saida{s}',arred(VENT,.05),*((.80,1.0) if s>0 else (-1.0,-.80)),LATA(),bev=0))
    cs.append(prisma(f'toma{s}',arred([(s*.745,1.74),(s*.865,1.74),(s*.865,1.90),(s*.745,1.90)],.12),.47,.70,LATA(),eixo=1,bev=0))
    cs.append(prisma(f'naca{s}',contorno([(s*.175,-.60),(s*.235,-.60),(s*.215,-.50),(s*.195,-.50)]),.05,.30,LATA(),eixo=1,bev=0))
from mathutils.bvhtree import BVHTree
CASCA=BVHTree.FromObject(corpo,bpy.context.evaluated_depsgraph_get())
def cai(x,y): return CASCA.ray_cast(Vector((x,y,2)),Vector((0,0,-1)))[:2]
def lado(s,y,z): return CASCA.ray_cast(Vector((s*2,y,z)),Vector((-s,0,0)))[:2]
forro=corpo.copy(); forro.data=corpo.data.copy(); forro.name='forro'; COL.objects.link(forro); forro.data.materials.clear(); forro.data.materials.append(ESC()); forro.modifiers['SUBSURF'].levels=forro.modifiers['SUBSURF'].render_levels=2; mod(forro,'DISPLACE',strength=-.0095); forro.modifiers['DISPLACE'].mid_level=0; forro.modifiers.move(3,2); forro.modifiers['SOLIDIFY'].thickness=.002
corta(corpo,*cs); corta(forro,*[bpy.data.objects[c.name] for c in cs])
LIN=bpy.data.collections.new('linhas'); COL.children.link(LIN)
def linha(P_,eixo,a,b,w=.0024):
    P_=np.array(P_,float); d=np.gradient(P_,axis=0); n_=np.stack([-d[:,1],d[:,0]],1); n_/=np.linalg.norm(n_,axis=1)[:,None]; q=np.concatenate([P_+n_*w,(P_-n_*w)[::-1]]); o=prisma('corte_linha',[tuple(t) for t in q],a,b,LATA(),eixo=eixo,bev=0); COL.objects.unlink(o); LIN.objects.link(o); o.hide_render=True
for y in(.505,2.09): linha([(x,y) for x in np.linspace(-.86,.86,9)],1,.38,.9)
for s in(1,-1):
    f=(.86,1.0) if s>0 else (-1.0,-.86)
    linha([(2.09,.06),(2.09,.25),(2.09,.54)],0,*f); linha([(.84,.06),(.84,.3),(.84,.55)],0,*f); linha([(.84,.105),(1.5,.105),(2.09,.105)],0,*f)
    linha([(s*(float(WN(y))+.035),y) for y in np.linspace(.13,.84,12)],1,.3,.9); linha([(s*x,y) for x,y in((.44,2.12),(.42,2.5),(.43,3.0),(.44,3.29))],1,.3,.9)
m=mod(corpo,'BOOLEAN',operation='DIFFERENCE',solver='EXACT'); m.operand_type='COLLECTION'; m.collection=LIN
aplica(corpo); aplica(forro); print('casca',len(corpo.data.polygons),flush=True)
for o_ in [o_ for o_ in bpy.data.objects if o_.name.startswith('corte_')]: bpy.data.objects.remove(o_)
fx=[];rb=[]
for s in(1,-1):
    fx+=[cai(s*x,y) for x,y in((.20,.47),(.55,.47),(.78,.47),(.20,.54),(.55,.54),(.78,.54),(.55,2.06),(.80,2.06),(.55,2.12),(.80,2.12),(.47,2.45),(.465,2.8),(.465,3.2),(.40,2.45),(.40,2.8),(.40,3.2))]+[lado(s,y,z) for y in(.87,2.06) for z in(.16,.30,.44)]
    rb+=[lado(s,y,.083) for y in np.arange(.42,2.3,.11)]+[lado(s,3.285,z) for z in np.arange(.27,.56,.05)]
    for y,z in((.327,.559),(.669,.552),(1.962,.487),(2.21,.498)):      # fechos de alavanca, lugar medido
        c,n_=lado(s,y,z)
        if c: caixa(f'fecho{s}{y}',*sorted((c.x-s*.002,c.x+s*.006)),y-.008,y+.008,z-.028,z+.028,MET(),.003); caixa(f'fecho_base{s}{y}',*sorted((c.x-s*.002,c.x+s*.003)),y-.013,y+.013,z-.036,z+.036,FOS(),.002)
fx=[p for p in fx if p[0]]; rb=[p for p in rb if p[0]]
discos('fixadores',fx,[(.0115,0),(.0115,.0014),(.0095,.0020),(.0092,.0010)],ARO()); discos('fixadores_miolo',fx,[(.0088,.0009),(.0078,.0019),(.0070,.0019)],MET()); discos('rebites',rb,[(.0038,0),(.0034,.0012),(.0015,.0018)],MET(),8)
# ---- forros, saida de ar lateral com aletas inclinadas, dutos
for s in(1,-1):
    for y in(0.,WB):
        a=np.linspace(-.15,np.pi+.15,40); q=[(y+(ARCO-.002)*np.cos(t),RP+(ARCO-.002)*np.sin(t)) for t in a]; x0,x1=(.585,.900) if y==0 else (.590,.938); V_=[(s*x1,*p) for p in q]+[(s*x0,*p) for p in q]
        ff=[(i,i+1,i+41,i+40) for i in range(39) if y==0 or not(2.40<q[i][0]<3.05 and q[i][1]>.55)]+[tuple(range(40,80))]; obj(f'caixa{s}{int(y)}',V_,ff,ESC())
    V_=[(s*x_,y_,z_) for y_,x_ in((.34,.66),(.48,.72),(.62,.80),(.74,.86),(.83,.890)) for z_ in(.08,.22,.38,.53)]; o=obj(f'saida_ar{s}',V_,[(i*4+j,i*4+j+1,i*4+j+5,i*4+j+4) for i in range(4) for j in range(3)],FOS()); mod(o,'SUBSURF',levels=2,render_levels=2); mod(o,'SOLIDIFY',thickness=.004)
    for t in(.47,.585,.70):      # tres aletas
        prisma(f'aleta_lat{s}{t}',[(t-.055,.50),(t-.030,.50),(t+.062,.118),(t+.037,.118)],*sorted((s*.800,s*.897)),FOS(),bev=.003)
    tela(f'tela_toma{s}',Vector((s*.74,1.73,.50)),Vector((s*.13,0,0)),Vector((0,.18,0)),.012); caixa(f'f_toma{s}',*sorted((s*.73,s*.875)),1.72,1.92,.44,.45,ESC(),0)
    caixa(f'f_naca{s}',*sorted((s*.16,s*.25)),-.62,-.48,.085,.09,ESC(),0)
    # torre da tomada lateral (4 na foto)
    P_=[(1.885,.545,.058),(1.93,.67,.048),(1.975,.76,.026),(2.005,.800,.012)]; tr=[(2.115,.545,.050),(2.110,.67,.040),(2.095,.76,.022),(2.075,.800,.010)]; VV=[]
    for (ya,z,w0),(yb,_,w1) in zip(P_,tr): VV+=[(s*(.805-w0),ya,z),(s*(.805+w0),ya,z),(s*(.805+w1),yb,z),(s*(.805-w1),yb,z)]
    o=obj(f'torre{s}',VV,[(i*4+p,i*4+(p+1)%4,i*4+4+(p+1)%4,i*4+4+p) for i in range(3) for p in range(4)]+[(12,13,14,15),(0,3,2,1)],LATA()); mod(o,'BEVEL',width=.014,segments=4,limit_method='ANGLE',angle_limit=.5); o.data.shade_auto_smooth(angle=.6) if hasattr(o.data,'shade_auto_smooth') else None
    # ducto da frente: paredes internas e tela do radiador de freio
    x0,x1=float(WN(.05))+.03,float(XI(.05)); obj(f'duto{s}',[(s*x0,.0,.41),(s*x1,.0,.41),(s*x1,.45,.36),(s*x0,.45,.36)],[(0,1,2,3)],ESC()); caixa(f'f_duto{s}',*sorted((s*(x0-.03),s*(x1+.06))),.34,.35,.33,.57,ESC(),0); tela(f'tela_duto{s}',Vector((s*x0,.16,.40)),Vector((s*(x1-x0),0,0)),Vector((0,.0,.155)),.012)
# ---- lamina da frente (2015): barra central, degraus, pontas com parede
def barra(n,xs,pf,m,bev=.004): VV=[(x,y,z) for x in xs for y,z in pf]; k=len(pf); o=obj(n,VV,[(i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j) for i in range(len(xs)-1) for j in range(k)]+[tuple(range(k)),tuple(range((len(xs)-1)*k,len(xs)*k))],m,False); mod(o,'BEVEL',width=bev,segments=3,limit_method='ANGLE'); return o
barra('lamina',[-.62,0,.62],[(-.865,.040),(-.868,.056),(-.800,.118),(-.765,.122),(-.765,.040)],CAR()); caixa('assoalho_frente',-.90,.90,-.77,-.28,.036,.050,CAR(),.002)
for s in(1,-1):
    prisma(f'ponta{s}',[(s*.605,-.875),(s*.93,-.845),(s*.985,-.80),(s*.985,-.42),(s*.90,-.34),(s*.605,-.70)],.030,.046,CAR(),eixo=1,bev=.003)
    prisma(f'parede{s}',[(-.872,.036),(-.800,.150),(-.66,.155),(-.60,.036)],*sorted((s*.605,s*.617)),CAR(),bev=.003)
    prisma(f'parede_fora{s}',[(-.72,.040),(-.70,.155),(-.60,.225),(-.42,.235),(-.40,.040)],*sorted((s*.945,s*.953)),CAR(),bev=.003)
    for z in(.10,.19): caixa(f'esc_par{s}{z}',*sorted((s*.90,s*.946)),-.56,-.50,z,z+.006,CAR(),.001)
IN=[];LB=[]      # aleta curva do canto do para-lama
for x,y,o_ in((.70,-.668,.030),(.765,-.650,.050),(.825,-.605,.068),(.868,-.540,.080),(.892,-.465,.085),(.900,-.395,.080),(.902,-.330,.050)):
    c,n_=cai(x,y); 
    if not c: c=Vector((x,y,.15)); n_=Vector((0,-1,0))
    d=Vector((1.0*(x-.62)/.28,-.9*(1-(x-.62)/.34),0)).normalized(); IN.append((c.x-d.x*.01,c.y-d.y*.01,c.z-.015)); LB.append((c.x+d.x*o_,c.y+d.y*o_,c.z+.012))
for s in(1,-1):
    k=len(IN); o=obj(f'labio{s}',[(s*p[0],p[1],p[2]) for p in IN+LB],[(i,i+1,i+1+k,i+k) for i in range(k-1)],LATA()); mod(o,'SUBSURF',levels=2,render_levels=2); mod(o,'SOLIDIFY',thickness=.007,offset=0)
# ---- farois: lente no plano da testa, lampada redonda em cima e bloco quadrado de led embaixo
CANT=[(.585,-.430),(.800,-.430),(.840,-.585),(.685,-.637)]
def farol(s):
    def pt(u,v_): (ax,ay),(bx,by),(cx,cy),(dx,dy)=CANT; x=(ax*(1-u)+bx*u)*(1-v_)+(dx*(1-u)+cx*u)*v_; y=(ay*(1-u)+by*u)*(1-v_)+(dy*(1-u)+cy*u)*v_; c,n_=cai(s*x,y); return c,n_
    def pele(nm,h,m,f=1.,nu=24,nv=28):
        VV=[]
        for i in range(nv):
            for j in range(nu): u=.5+(j/(nu-1)-.5)*f; v_=.5+(i/(nv-1)-.5)*f; c,n_=pt(min(1,max(0,u)),min(1,max(0,v_))); e=min(j,nu-1-j,i,nv-1-i); VV.append(c+n_*(h if e>0 else min(h,.004)))
        return obj(f'{nm}{s}',VV,[(i*nu+j,i*nu+j+1,i*nu+nu+j+1,i*nu+nu+j) for i in range(nv-1) for j in range(nu-1)],m)
    pele('farol_fundo',.0035,ESC(),.93); pele('farol_moldura',.0012,MET(),1.0); pele('farol_lente',.016,LENTE(),.97)
    c,q=cai(s*.682,-.492); c=Vector(c); a=q.orthogonal().normalized(); b=q.cross(a); k=40; r=.054; rg=[(r,.010),(r*.92,.012),(r*.86,.004),(r*.35,-.001),(r*.30,.009),(.0001,.012)]
    obj(f'farol_refletor{s}',[c+q*h+(a*math.cos(t)+b*math.sin(t))*w for w,h in rg for t in np.linspace(0,2*np.pi,k,endpoint=False)],[(i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j) for i in range(len(rg)-1) for j in range(k)],PRA()); elips(f'lampada{s}',c+q*.008,(.014,.014,.014),LAM(),2)
    c,q=cai(s*.735,-.592); ex=Vector((1,0,0)); ex=(ex-q*ex.dot(q)).normalized(); ey=q.cross(ex); g=lambda u,v_,h:c+ex*u+ey*v_+q*h; w=.034
    obj(f'led_base{s}',[g(*p,.006) for p in((-w,-w),(w,-w),(w,w),(-w,w))]+[g(*p,-.006) for p in((-w,-w),(w,-w),(w,w),(-w,w))],[(0,1,2,3),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],PRA(),False)
    for i in range(3):
        for j in range(3): elips(f'led{s}{i}{j}',g((i-1)*.021,(j-1)*.021,.007),(.0078,.0078,.0035),LAM(),1)
farol(1); farol(-1)
pf_=[]      # parafusos da moldura da lente
for s in(1,-1):
    for i in range(4):
        (ax,ay),(bx,by)=CANT[i],CANT[(i+1)%4]
        for t in((.12,.5,.88) if i in(1,3) else (.5,)): x=ax+(bx-ax)*t; y=ay+(by-ay)*t; c,n_=cai(s*(x+(.722-x)*.03),y+(-.53-y)*.03); pf_.append((c+n_*.0165 if 0 else c+n_*.004,n_))
discos('parafusos_farol',pf_,[(.0045,0),(.0045,.003),(.0035,.004)],MET(),8)
# ---- corcovas: base larga atras da cabine e dois arcos com boca aberta
def loft(nm,S,m,k=17,pot=2.3,esp=.006,sub=2):      # S: (y, centro x, meia largura, z de baixo, z de cima)
    VV=[]
    for y,cx,w,b,t in S:
        for i in range(k): a=math.pi*i/(k-1); c_,s_=math.cos(a),math.sin(a); VV.append((cx+w*math.copysign(abs(c_)**(2/pot),c_),y,b+(t-b)*abs(s_)**(2/pot)))
    o=obj(nm,VV,[(i*k+j,i*k+j+1,i*k+k+j+1,i*k+k+j) for i in range(len(S)-1) for j in range(k-1)],m); mod(o,'SUBSURF',levels=sub,render_levels=sub); mod(o,'SOLIDIFY',thickness=esp,offset=-1); return o
loft('capo_motor',[(1.50,0,.475,.56,.800),(1.60,0,.475,.56,.842),(1.80,0,.455,.56,.838),(2.05,0,.410,.56,.800),(2.35,0,.350,.57,.745),(2.65,0,.275,.58,.695),(2.95,0,.190,.58,.655),(3.10,0,.150,.57,.630)],LATA(),25,2.9)
a=np.linspace(0,np.pi,31); obj('antepara',[(.468*math.copysign(abs(math.cos(t))**(2/2.9),math.cos(t)),1.60,.30+(.835-.30)*abs(math.sin(t))**(2/2.9)) for t in a],[tuple(range(31))],CAR())
for s in(1,-1):
    loft(f'corcova{s}',[(1.560,s*.172,.128,.70,1.020),(1.60,s*.172,.130,.70,1.040),(1.72,s*.170,.124,.70,1.045),(1.90,s*.165,.115,.70,1.005),(2.12,s*.155,.095,.70,.905),(2.35,s*.145,.075,.68,.800),(2.58,s*.135,.058,.64,.715),(2.76,s*.128,.040,.62,.672),(2.92,s*.122,.018,.61,.642)],LATA(),19,2.0)
    VV=[]      # ponta: crista afilada que nasce do arco
    for y,zb,zt,wb,wt in((1.562,1.000,1.012,.060,.050),(1.585,.995,1.060,.064,.030),(1.625,.995,1.112,.064,.015),(1.70,1.000,1.116,.062,.013),(1.80,.995,1.108,.056,.012),(1.90,.960,1.052,.048,.012),(2.02,.90,.962,.040,.014),(2.14,.86,.885,.030,.016)): VV+=[(s*.172+a_*w_,y,z_) for a_,w_,z_ in((-1,wb,zb),(-1,(wb+wt)/2*.8,zb+(zt-zb)*.55),(-1,wt,zt),(1,wt,zt),(1,(wb+wt)/2*.8,zb+(zt-zb)*.55),(1,wb,zb))]
    o=obj(f'ponta_corcova{s}',VV,[(i*6+j,i*6+(j+1)%6,i*6+6+(j+1)%6,i*6+6+j) for i in range(7) for j in range(6)]+[tuple(range(6)),tuple(range(42,48))],LATA()); mod(o,'SUBSURF',levels=2,render_levels=2)
    a=np.linspace(0,np.pi,19); obj(f'fundo_corcova{s}',[(s*.172+.128*math.cos(t),1.70,.72+.33*math.sin(t)) for t in a],[tuple(range(19))],ESC())
    for dy in(0,.095):      # bocais duplos na lateral do capo
        for nm,r,m,h in(('bocal',.040,MET(),.005),('bocal_miolo',.027,ESC(),.0065)):
            c=Vector((s*.452,1.72+dy,.690)); q=Vector((s*.96,0,.26)).normalized(); a_=q.orthogonal().normalized(); b_=q.cross(a_); k=28; rg=[(r,-.03),(r,h),(r*.86,h+.002),(.0001,h-.002)]; obj(f'{nm}{s}{dy}',[c+q*hh+(a_*math.cos(t)+b_*math.sin(t))*w for w,hh in rg for t in np.linspace(0,2*np.pi,k,endpoint=False)],[(i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j) for i in range(3) for j in range(k)],m)
# ---- cabine
zc=lambda y:float(N(y)); k=len(ABERT); V_=[(x,y,z) for z,f in((.60,1.0),(.34,.95),(.09,.90)) for x,y in [(a*f,1.25+(b-1.25)*f) for a,b in ABERT]]; obj('cuba',V_,[(i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j) for i in range(2) for j in range(k)]+[tuple(range(2*k,3*k))],ESC())
AB=[(x*1.012,y+(.005 if y>1.2 else -.005)) for x,y in ABERT]; tubo('borda',[tuple((cai(x,y)[0] or Vector((x,y,.64)))+Vector((0,0,.002))) for x,y in AB[::2]+AB[:1]],.007,BOR())
for s in(1,-1):      # bolhas na frente do piloto e do passageiro
    B_=[]
    for i in range(9):
        u=i/8; y=.52+.36*u
        for j in range(13): w=-1+j/6; x=s*.18+.145*w*(.55+.45*u); c=cai(x,y)[0]; B_.append((x,y,(c.z if c else .63)-.004+.082*math.sin(u*math.pi/2)**1.3*max(0,1-abs(w)**2.4)))
    o=obj(f'bolha{s}',B_,[(i*13+j,i*13+j+1,i*13+j+14,i*13+j+13) for i in range(8) for j in range(12)],LATA()); mod(o,'SUBSURF',levels=2,render_levels=2); mod(o,'SOLIDIFY',thickness=.005,offset=-1)
DX=.18; caixa('painel',DX-.17,DX+.17,.93,.95,.46,.62,CAR(),.01); vc=Vector((DX,1.02,.59)); R=Matrix.Rotation(math.radians(24),3,'X')
tubo('volante',[tuple(vc+R@Vector((.135*math.cos(t),0,.120*math.sin(t)))) for t in np.linspace(.35,2*np.pi,26)],.013,BOR()); tubo('coluna',[tuple(vc),(DX,.93,.55)],.016,ESC())
prisma('banco',[(1.22,.16),(1.44,.16),(1.57,.74),(1.50,.76),(1.38,.26),(1.20,.24)],DX-.21,DX+.21,BANCO(),bev=.02); prisma('tapa_passageiro',[(1.06,.545),(1.58,.545),(1.58,.56),(1.06,.56)],-.41,-.035,CAR(),bev=.003); caixa('divisoria',-.035,-.025,.95,1.58,.20,.60,CAR(),.003)
elips('capacete',(DX,1.335,.800),(.112,.140,.126),CAP()); elips('viseira',(DX,1.323,.806),(.1145,.142,.040),VID()); elips('tronco',(DX,1.42,.53),(.20,.13,.20),TEC())
for s in(1,-1): tubo(f'cinto{s}',[(DX+s*.075,1.51,.715),(DX+s*.082,1.38,.69),(DX+s*.075,1.295,.60),(DX+s*.05,1.28,.47)],.018,CINTA()); elips(f'luva{s}',(DX+s*.125,1.02,.60),(.035,.045,.05),mat('luva',(.012,.04,.26),.85),2); tubo(f'braco{s}',[(DX+s*.18,1.40,.61),(DX+s*.21,1.22,.50),(DX+s*.13,1.02,.60)],.042,TEC())
caixa('encosto',DX-.10,DX+.10,1.52,1.56,.70,.90,BANCO(),.02,seg=4)
# ---- barbatana (com o recorte de tras), asa, apoios
NO=[(3.18+.055*math.cos(t)-.010,.930+.052*math.sin(t)) for t in np.linspace(math.pi/2,math.pi*1.5,9)]      # recorte redondo
o=prisma('barbatana',[(1.66,.90),(1.72,1.060),(2.4,1.072),(3.400,1.082),(3.414,1.070),(3.388,.990)]+NO+[(3.262,.874),(3.268,.860),(3.215,.60),(2.90,.62),(2.3,.66),(1.70,.74)],-.004,.004,LATA(),bev=.002)
for nm,pf in(('asa',perfil(.300,.115,.075,5,3.535,.975)),('asa_gurney',[(3.828,.992),(3.833,.992),(3.836,1.022),(3.831,1.022)])): o=prisma(nm,pf,-.918,.918,CAR(),bev=0); o.data.shade_auto_smooth(angle=.7) if hasattr(o.data,'shade_auto_smooth') else None
prisma('placa_asa',arred([(3.505,.828),(3.86,.838),(3.865,1.050),(3.510,1.042)],.06),.918,.926,CAR(),bev=.002,par=True)
for s in(1,-1):
    o=prisma(f'suporte_asa{s}',[(3.02,.30),(3.30,.30),(3.50,.47),(3.66,.72),(3.75,.965),(3.72,1.000),(3.62,.975),(3.57,.96),(3.50,.74),(3.36,.56),(3.02,.44)],*sorted((s*.135,s*.143)),ALU(),bev=.002)
    c1=prisma(f'f1{s}',arred([(3.50,.60),(3.57,.66),(3.62,.80),(3.58,.80)],.1),-.3,.3,ALU(),bev=0); c2=prisma(f'f2{s}',arred([(3.30,.40),(3.42,.50),(3.48,.58),(3.38,.50)],.1),-.3,.3,ALU(),bev=0); corta(o,c1,c2); aplica(o)
for o_ in [o_ for o_ in bpy.data.objects if o_.name.startswith('corte_')]: bpy.data.objects.remove(o_)
for y,z in((3.60,.90),(3.35,.50)): tubo(f'travessa{z}',[(-.14,y,z),(.14,y,z)],.009,ALU())
# ---- traseira: fundo escuro, cambio, escapes, difusor, lanternas
caixa('fundo_tras',-.60,.60,2.96,2.97,.10,.57,ESC(),.002); caixa('cambio',-.13,.13,2.98,3.44,.19,.42,ALU(),.03,seg=4); elips('cambio_tampa',(0,3.44,.30),(.085,.03,.085),ALU())
for s in(1,-1):
    k=30; q=[(3.02,.038),(3.17,.040),(3.175,.036),(3.08,.034)]; obj(f'escape{s}',[(s*.33+r*math.cos(t),y,.40+r*math.sin(t)) for y,r in q for t in np.linspace(0,2*np.pi,k,endpoint=False)],[(i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j) for i in range(3) for j in range(k)],MET()); obj(f'escape_fundo{s}',[(s*.33+.034*math.cos(t),3.08,.40+.034*math.sin(t)) for t in np.linspace(0,2*np.pi,k,endpoint=False)],[tuple(range(k))],ESC())
    caixa(f'sinaleira_base{s}',*sorted((s*.70,s*.87)),3.285,3.300,.475,.565,CAR(),.005); caixa(f'sinaleira_lente{s}',*sorted((s*.707,s*.863)),3.297,3.311,.482,.558,mat('lanterna',(.42,.008,.010),.22),.006,seg=3)
    for i in range(5): caixa(f'sinaleira_gomo{s}{i}',*sorted((s*(.722+i*.030),s*(.722+i*.030+.003))),3.308,3.3135,.488,.552,ESC(),0)
    prisma(f'fecha_tras{s}',[(3.245,.24),(3.255,.24),(3.255,.58),(3.245,.58)],*sorted((s*.60,s*.90)),ESC(),bev=.001)
for s in(1,-1):      # bracos, mola e barra de tras, vistos pelo vao
    for a_,b_ in(((.13,3.06,.26),(.60,2.78,.20)),((.13,3.30,.26),(.60,2.84,.20)),((.13,3.06,.40),(.60,2.72,.45)),((.13,3.28,.40),(.60,2.80,.45))): tubo(f'braco_tras{s}{a_[1]}{a_[2]}',[(s*a_[0],a_[1],a_[2]),(s*b_[0],b_[1],b_[2])],.011,FOS())
    tubo(f'amort{s}',[(s*.10,3.12,.455),(s*.30,3.20,.47)],.024,MET()); tubo(f'mola{s}',[(s*(.14+.13*t),3.14+.05*t+.032*math.sin(t*40),.460+.01*t+.032*math.cos(t*40)) for t in np.linspace(0,1,48)],.0045,mat('b_yellow',(.8,.62,.03),.4))
tubo('barra_tras',[(-.58,3.24,.545),(.58,3.24,.545)],.014,ALU())
prisma('difusor',[(2.90,.050),(3.15,.10),(3.42,.20),(3.42,.208),(3.15,.108),(2.90,.058)],-.60,.60,CAR(),bev=.001)
for x in(0,.20,.40,.60): prisma(f'aleta{x}',[(2.95,.045),(3.22,.05),(3.40,.10),(3.43,.216),(3.15,.115),(2.95,.07)],x-.003,x+.003,CAR(),bev=.001,par=x>0)
caixa('assoalho',-.885,.885,-.28,2.95,.036,.050,CAR(),.002); prisma('soleira',[(.37,.036),(2.38,.036),(2.38,.066),(.37,.066)],.895,.925,ALU(),bev=.004,par=True)
for s in(1,-1):
    c=cai(s*.60,.74)[0]; tubo(f'haste{s}',[tuple(c-Vector((0,0,.01))),(s*.605,.745,c.z+.09),(s*.62,.75,c.z+.165)],.006,FOS()); z=c.z+.185; caixa(f'espelho{s}',*sorted((s*.548,s*.692)),.728,.778,z-.026,z+.026,FOS(),.012,seg=4); caixa(f'espelho_vidro{s}',*sorted((s*.555,s*.685)),.776,.781,z-.019,z+.019,mat('espelho',(.6,.62,.64),.03,1.),.006,seg=3)
# ---- rodas: aro 18 prateado de duas pecas, aba funda polida, 12 raios em Y
for s in(1,-1):
    for y,l,xf in((0.,.300,.905),(WB,.330,.948)):
        xc=s*(xf-l/2); g=lambda q:[(s*u,r) for u,r in q]; h=l/2; n_=f'{s}{int(y)}'; f0=h-(.055 if y==0 else .095)      # f0: face dos raios
        gira('pneu'+n_,g([(-h+.02,.232),(-h+.002,.252),(-h,.280),(-h+.010,.308),(-h+.035,.322),(0,.325),(h-.035,.322),(h-.010,.308),(h,.280),(h-.002,.252),(h-.02,.232)]),xc,y,BOR()); gira('aro'+n_,g([(h-.012,.236),(h-.004,.246),(h-.001,.243),(h-.006,.233),(h-.030,.224),(f0-.01,.219),(f0-.05,.212),(-h+.03,.215)]),xc,y,PRATA()); gira('cubo'+n_,g([(f0-.05,.062),(f0-.012,.060),(f0+.002,.050),(f0+.004,.034),(f0+.022,.032),(f0+.024,.022),(f0+.012,.020),(f0+.011,.0005)]),xc,y,MET()); gira('disco'+n_,g([(f0-.115,.190),(f0-.085,.190),(f0-.083,.095),(f0-.080,.0005)]),xc,y,DISCO()); caixa('pinca'+n_,*sorted((xc+s*(f0-.135),xc+s*(f0-.062))),y+.095,y+.180,RP-.075,RP+.075,PIN(),.010)
        pr=[(xc+s*(h-.018),y+.2285*math.cos(t),RP+.2285*math.sin(t)) for t in np.linspace(0,2*np.pi,24,endpoint=False)]; discos('parafusos'+n_,[(Vector(p),Vector((s,0,0))) for p in pr],[(.0042,0),(.0042,.003),(.0035,.004)],MET(),6)
        for i in range(12):
            t=i*math.pi/6; f=lambda r,t_,u:(xc+s*u,y+r*math.cos(t_),RP+r*math.sin(t_))
            for a_,lst in((0,[(.045,t,f0-.008),(.130,t,f0+.002)]),(1,[(.120,t,f0+.002),(.170,t+.060,f0),(.219,t+.105,f0-.010)]),(2,[(.120,t,f0+.002),(.170,t-.060,f0),(.219,t-.105,f0-.010)])):
                w=.0075 if a_ else .0095; VV=[]
                for r,t_,u in lst: VV+=[f(r,t_-w/r,u),f(r,t_+w/r,u),f(r,t_+w*.7/r,u-.026),f(r,t_-w*.7/r,u-.026)]
                k_=len(lst); o=obj(f'raio{n_}_{i}{a_}',VV,[(q*4+p,q*4+(p+1)%4,q*4+4+(p+1)%4,q*4+4+p) for q in range(k_-1) for p in range(4)]+[(0,1,2,3),tuple(range(k_*4-4,k_*4))],PRATA(),False)
if __name__=='__main__':
    bpy.ops.wm.save_as_mainfile(filepath=sys.argv[1] if len(sys.argv)>1 else 'x10.blend'); print('pecas',len(bpy.data.objects))
