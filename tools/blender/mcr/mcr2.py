import sys;sys.path.insert(0,'/home/claude/s')
from pecas import *
W='/home/claude/w/mcr/';bpy.ops.wm.open_mainfile(filepath=W+'p0.blend');o=bpy.data.objects['carro']
o.data.materials.clear();mat('lataria',(.35,.35,.36),.35);mat('farol_corpo',(.014,.014,.015),.42);mat('farol_refletor',(.75,.76,.78),.12,.95);mat('lampada',(.9,.92,.95),.12);mat('glass',(.20,.24,.27),.03,0,.30);o.data.materials.append(bpy.data.materials['lataria'])
# 1 espelho do para-lama direito: nao existe no carro
apaga(o,lambda c:(c.x+.623)**2+(c.y+.729)**2<.14**2 and c.z>.5125)
# 2 farois
PL=[(.650,.443),(.838,.443),(.846,.390),(.826,.300),(.772,.200),(.722,.152),(.672,.150),(.654,.172)]
B=bvh(o)
for s in (1,-1):
    P=arred([(s*x,z) for x,z in PL],.014);S=ajusta(B,P);assenta(o,P,S);nicho(o,P,S,.115,-1);friso_luz('friso_%d'%s,P,S,-1)
    lente('lente_%d'%s,P,S,recuo=.002)
    x,z=s*.728,.245;y=S(x,z);e=(0,-1,.05)
    torno('refletor_%d'%s,[(.008,-.034),(.022,-.030),(.038,-.017),(.047,.002),(.051,.014),(.055,.014),(.055,-.04)],(x,y+.042,z),e,'farol_refletor');torno('bulbo_%d'%s,[(.0001,.004),(.006,.002),(.010,-.006),(.010,-.034)],(x,y+.042,z),e,'lampada',20)
    for dx in (-.040,.030): torno('pisca_%d'%s,[(.005,-.014),(.012,-.011),(.019,0),(.022,.006),(.024,.006),(.024,-.02)],(s*(.745+dx),S(s*(.745+dx),.385)+.045,.385),e,'farol_refletor',24);torno('led_%d'%s,[(.0001,.0),(.005,-.003),(.006,-.014)],(s*(.745+dx),S(s*(.745+dx),.385)+.045,.385),e,'lampada',14)
# lanternas: nicho, duas lentes redondas vermelhas com refletor e capa
mat('red_light',(.55,.012,.012),.25);mat('lente_vermelha',(.45,.01,.01),.05,0,.35)
for s in (1,-1):
    P=arred([(s*.612,.395),(s*.612,.468),(s*.782,.468),(s*.782,.395)],.015);b2=bvh(o);S=ajusta(b2,P,(0,-1,0),2,4);nicho(o,P,S,.05,1)
    for dx in (-.041,.041):
        x,z=s*.697+dx,.4315;y=S(x,z)-.030;torno('lanterna_r',[(.006,-.012),(.018,-.008),(.028,.004),(.031,.010),(.033,.010),(.033,-.02)],(x,y,z),(0,1,0),'farol_refletor',32);torno('lanterna_l',[(.0001,.016),(.012,.0145),(.024,.010),(.0285,.006)],(x,y,z),(0,1,0),'red_light',32)
# 3 lamina de baixo, de para-lama a para-lama (fotos de frente e de lado)
perf=[(-1.985,.040),(-1.90,.058),(-1.80,.088),(-1.735,.116),(-1.737,.122),(-1.80,.100),(-1.90,.070),(-1.984,.050),(-1.990,.045)];k=len(perf);obj('lamina',[(x,y,z) for x in (-.655,.655) for y,z in perf],[(i,(i+1)%k,k+(i+1)%k,k+i) for i in range(k)]+[tuple(range(k)),tuple(range(k,2*k))],'lataria')
obj('assoalho_f',[(x,y,z) for z in (.030,.040) for x,y in ((-.655,-1.92),(.655,-1.92),(.655,-1.45),(-.655,-1.45))],[(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],'farol_corpo')
for n in ('carro',): o.data.shade_smooth();o.data.set_sharp_from_angle(angle=math.radians(38))
bpy.ops.wm.save_as_mainfile(filepath=W+'p2.blend')
