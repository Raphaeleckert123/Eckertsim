import sys;sys.path.insert(0,'/home/user/eck/tools/tripo')
import bpy
from lataria import *
from scipy.interpolate import RBFInterpolator
from shapely.geometry import LineString,Point
g=np.load('t_ajr/a2.npz');V,F=g['V'],g['F']
ip=((0,0,0),(0,1,0),(-.602,0,.799))
pb=[(0,598),(120,605),(205,648),(268,715),(318,785),(352,855),(388,925),(410,970),(402,1030),(378,1068),(345,1130),(325,1165),(255,1182),(190,1130),(115,1075),(0,1048)];pb=pb+[(-a,b) for a,b in pb[-2:0:-1]]
V,F=derrete(V,F,ip,LineString(pb+pb[:1]).buffer(24),60,nome='para-brisa')
jl=[(-1405,704),(-1100,702),(-870,700),(-768,708),(-760,740),(-790,800),(-835,870),(-880,925),(-960,935),(-1200,915),(-1440,875),(-1468,830),(-1455,760)]
for L in(LADO,((0,0,0),(-1,0,0),(0,0,1))):
    s=1 if L is LADO else -1
    V,F=derrete(V,F,L,LineString([(s*a,b) for a,b in jl+jl[:1]]).buffer(26),60,nome='janela')
    V,F=derrete(V,F,L,Polygon([(s*a,b) for a,b in((-960,985),(-960,1022),(-880,1022),(-880,985))]),60,nome='pino')
    for a,b in((-612,600),(-1745,935)):
        V,F=derrete(V,F,L,Point(s*a,b).buffer(28 if b<900 else 85),40,nome='pino lado')
for x,y in((112,-500),(-112,-500)):pass
for l in(112,-112):V,F=derrete(V,F,ip,Point(l,-125).buffer(26),40,nome='pino bico')
# medida das fotos
b=np.load('t_ajr/ba.npz');nm=list(b['nm']);I=dict(zip(nm,b['I']));X=dict(zip(nm,b['X']))
usa_=['sc','sc_t','j_ft','j_fb','jr_t','cx_t','cx_b','h_t','h_bi','h_bo','nz','rf','ta_b','wb']
A=[I[k] for k in usa_]+[(-1160,819,70),(0,950,322),(0,950,60),(-2698,950,322),(-2698,950,60),(-1500,0,60),(-3400,0,60),(500,0,60),(1080,0,130),(0,600,60),(-2698,0,700),(-3280,0,860)]
Bb=[X[k] for k in usa_]+[(-1128,800,60),(0,930,322),(0,930,60),(-2698,922,322),(-2698,922,60),(-1500,0,60),(-3400,0,60),(560,0,60),(1240,0,130),(0,590,60),(-2698,0,700),(-3280,0,860)]
A,Bb=np.array(A,float),np.array(Bb,float)
def dobra(P,A=A,B=Bb,s=60.):
    M=np.array([1,-1,1]);a=np.r_[A,A*M];b=np.r_[B,B*M];z=abs(A[:,1])<1;a=np.r_[A,(A*M)[~z]];b=np.r_[B,(B*M)[~z]];return P+RBFInterpolator(a/1000,b-a,kernel='thin_plate_spline',smoothing=.02,degree=1)(P/1000)
W=dobra(V);W=(W+(dobra(V*[1,-1,1])*[1,-1,1]))/2
print('residuo',np.abs(dobra(A)-Bb).max(1).round())

# segunda passada: largura dos para-lamas e da capota, lidas na foto de frente
A2=np.array([(0,600,720),(0,600,450),(300,612,450),(700,640,300),(0,905,690),(0,945,500),(0,935,200),(-900,860,300),(-2698,640,740),(-2698,640,600),(-2698,860,720),(-2698,915,560),(-2698,925,300),(-3250,900,600),(-3250,640,640),(-2200,840,520),(-1000,400,700),(-1000,340,850),(-1300,400,720),(-1000,200,1060),(-600,330,700),(0,300,500),(0,0,600),(-1000,0,1160),(-2000,0,900),(-1700,820,350),(-500,440,560),(600,150,400),(900,900,100),(-3400,900,200),(-2200,300,800),(-1000,440,560)],float)
D2=np.array([(0,55,0),(0,45,0),(0,35,0),(0,12,0),(0,30,0),(0,8,0),(0,0,0),(0,0,0),(0,58,0),(0,45,0),(0,60,0),(0,15,0),(0,0,0),(0,20,0),(0,40,0),(0,10,0),(0,34,0),(0,20,0),(0,30,0),(0,5,-8),(0,22,0),(0,0,0),(0,0,0),(0,0,-8),(0,0,0),(0,0,0),(0,10,0),(0,0,0),(0,0,0),(0,0,0),(0,0,0),(0,10,0)],float)
W2=dobra(W,A2,A2+D2);W=(W2+dobra(W*[1,-1,1],A2,A2+D2)*[1,-1,1])/2
# arco da roda dianteira do tamanho do da foto
for fx,ra,dr in((0,362,26),(-2705,346,8)):
    d=W[:,[0,2]]-[fx,322];r=np.hypot(*d.T);w=np.exp(-((r-ra)/48)**2)*(abs(W[:,1])>560)*np.clip((abs(W[:,1])-560)/60,0,1);W[:,[0,2]]-=d/np.maximum(r,1)[:,None]*(dr*w)[:,None]
np.savez('t_ajr/a3.npz',V=W,F=F)
