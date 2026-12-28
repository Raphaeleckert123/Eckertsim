"""Aldee Spyder, passo 3: carroceria reduzida, rodas, cabine, piloto e luzes. Uso: aldee_spyder.py <pasta de trabalho> <triangulos> <saida.glb>"""
import os,sys,numpy as np,cv2; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))); import comum as Q, math, tintas as T
from comum import *
D=sys.argv[1].rstrip('/')+'/'; alvo=int(sys.argv[2]); saida=os.path.abspath(sys.argv[3]); comeca(2.35,.42); S=.215
g=np.load(D+'g.npz'); V,F,i0,_=T.solda(g['P'],g['F']); c=np.load(D+'cls2.npz'); from scipy.spatial import cKDTree
d,i=cKDTree(c['X']).query(V,k=8,workers=-1); cl=np.stack([(c['cls'][i]==a).sum(1) for a in range(7)],1).argmax(1); V,F,cor=T.corta(V,F,cl,7)
m=I.mat; m('livery',(.52,.004,.006),.30,0,1.); m('escuro',(.014,.014,.015),.62); m('escape',(.018,.030,.12),.24,.55); m('lanterna',(.10,.002,.003),.35); m('haste',(.05,.05,.052),.45,.4)
co=corpo(V,F,cor,['escuro','livery','metal','escape','lampada','lanterna','haste'],alvo); placa('placa',co,(.190,.002,.55),.196,.150,os.path.join(os.path.dirname(os.path.abspath(__file__)),'aldee_spyder_placa.png'))
rodas(.265,.283,1.49,1.52,.190,.230,.178,'furos')
o=(-.815,S,.650); piloto(o,(-1.215,.365),(-1.345,.715),(-1.350,.905),(-.830,.430),(-.575,.300),apoio=(-1.500,.80))
pedais(-.590,S,.27); alavanca(-.93,-.005,.47); chaves(-.682,-.175,.045,.630,.715)
tube('coluna_f',[(-.655,S,.606),(-.690,S,.612)],.045,'dark',28)
for l0,z0,s in ((.249,.467,1),(-.238,.474,1)):            # farois novos por cima da lente enrugada
    f0=.468; V,Fz=[],[]
    def an(prof,m,k=40): v=[(f,l0+r*math.cos(a),z0+r*math.sin(a)) for r,f in prof for a in np.linspace(0,2*math.pi,k,endpoint=False)]; return obj('farol',v,[(i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j) for i in range(len(prof)-1) for j in range(k)]+[tuple(range(k*(len(prof)-1),k*len(prof)))],m)
    an([(.061,f0-.060),(.062,f0+.010),(.058,f0+.018),(.052,f0+.018),(.050,f0+.008)],'preto'); an([(.0505,f0+.004),(.050,f0+.0095)],'cromo')
    for i in range(9):
        r,a=(0,0) if i==0 else (.033,2*math.pi*i/8); p=(f0+.009,l0+r*math.cos(a),z0+r*math.sin(a)); tube('led',[p,(p[0]+.005,p[1],p[2])],[.0125,.0105],'lampada',18)
for s in (1,-1):
    for l in (.545,.715): tube('lant',[(-2.810,s*l,.553),(-2.838,s*l,.553),(-2.846,s*l,.553)],[.050,.050,.044],'red_light',36); tube('lant_a',[(-2.812,s*l,.553),(-2.836,s*l,.553)],.056,'dark',36)
espelho('L',(-.7215,.556,.738),(-.883,-.462,.082),.088,.082); espelho('R',(-.7155,-.582,.748),(-.892,.448,.065),.088,.082)
# defletor baixo de acrilico na borda do painel
l=np.linspace(-.37,.37,40); zb=np.interp(abs(l),[0,.30,.35,.40],[.785,.781,.768,.735]); fb=-.640-.0*l; h=.062*np.clip((.385-abs(l))/.10,.15,1)**.5; V=[(fb[i]-u*h[i]*.55,l[i],zb[i]+u*h[i]) for u in np.linspace(0,1,5) for i in range(40)]; obj('vidro_frente',V,[(j*40+i,j*40+i+1,j*40+41+i,j*40+40+i) for j in range(4) for i in range(39)],'glass')
grava(saida)
