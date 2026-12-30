"""Aldee Spyder, passo 3: carroceria reduzida, rodas, cabine, piloto e luzes. Uso: aldee_spyder.py <pasta de trabalho> <triangulos> <saida.glb>"""
import os,sys,numpy as np,cv2; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))); import comum as Q, math, tintas as T
from comum import *
D=sys.argv[1].rstrip('/')+'/'; alvo=int(sys.argv[2]); saida=os.path.abspath(sys.argv[3]); comeca(2.35,.42); S=.215
g=np.load(D+'g.npz'); V,F,i0,_=T.solda(g['P'],g['F']); c=np.load(D+'cls2.npz'); from scipy.spatial import cKDTree
d,i=cKDTree(c['X']).query(V,k=8,workers=-1); cl=np.stack([(c['cls'][i]==a).sum(1) for a in range(7)],1).argmax(1); 
# abafador lateral: eixo reto e sem calombo; guarda eixo e raio para as cintas
n=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); N=np.stack([sum(np.bincount(F[:,i],n[:,j],len(V)) for i in range(3)) for j in range(3)],1); N/=np.maximum(np.linalg.norm(N,axis=1),1e-12)[:,None]; k=cl==3; f_=V[k,0]; a,b=[V[k][m].mean(0) for m in (f_>np.percentile(f_,88),f_<np.percentile(f_,12))]; CANO=T.tubo(V,N,k,a,b,30.); V1,F1=V.copy(),F[~k[F].any(1)]
V,F,cor=T.corta(V,F,cl,7)
m=I.mat; m('livery',(.40,.003,.004),.30,0,1.); m('escuro',(.014,.014,.015),.62); m('escape',(.018,.030,.12),.24,.55); m('lanterna',(.10,.002,.003),.35); m('haste',(.05,.05,.052),.45,.4)
co=corpo(V,F,cor,['escuro','livery','metal','escape','lampada','lanterna','haste'],alvo); placa('placa',co,(.190,.002,.55),.196,.150,os.path.join(os.path.dirname(os.path.abspath(__file__)),'aldee_spyder_placa.png'))
rodas(.265,.283,1.49,1.52,.190,.230,.178,'furos')
o=(-.815,S,.650); piloto(o,(-1.215,.365),(-1.345,.715),(-1.350,.905),(-.830,.430),(-.575,.300),apoio=(-1.500,.80))
pedais(-.590,S,.27); alavanca(-.93,-.005,.47); chaves(-.682,-.175,.045,.630,.715); C.extras([('radio',-.664,-.262,.690),('fusiveis',-.662,-.262,.605),('freio',-.665,.375,.690),('luzes',-.661,-.065,.748),('extintor',-.90,-.24,chao(V1,F1,-.90,-.24))])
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
import trimesh; RY=trimesh.ray.ray_pyembree.RayMeshIntersector(trimesh.Trimesh(V1,F1,process=False)); m('friso',(.010,.010,.011),.45); m('inox2',(.42,.41,.39),.30,.9)
def bate(O,D):
    lo,ir,_=RY.intersects_location([O],[D],multiple_hits=False); return lo[0] if len(lo) else None
# defletor de acrilico apoiado na corcova do painel: segue a chapa, sobe para tras, com borracha embaixo, friso em cima e quatro fixacoes
l=np.linspace(-.415,.415,61); fb=-.545-.090*(abs(l)/.415)**2.4; zb=[]
for a_,c_ in zip(fb,l): h_=bate((a_*1000,c_*1000,1100.),(0,0,-1.)); zb.append(h_[2]/1000 if h_ is not None else .7)
from scipy.ndimage import gaussian_filter1d; zb=gaussian_filter1d(np.array(zb),2)-.003; h=.105*np.clip((.425-abs(l))/.13,.10,1)**.6; g_=np.linspace(0,1,8); K=len(l); W=[(fb[i]-h[i]*(.95*u-.25*u*u),l[i]*(1+.02*u),zb[i]+h[i]*(.62*u+.38*u*u)*.86) for u in g_ for i in range(K)]; obj('vidro_frente',W,[(j*K+i,j*K+i+1,j*K+K+1+i,j*K+K+i) for j in range(7) for i in range(K-1)],'glass')
tube('friso_b',[(W[i][0]+.002,W[i][1],W[i][2]+.003) for i in range(K)],.0065,'friso',10); tube('friso_c',W[-K:],.0035,'friso',8)
for i in (8,22,38,52): p=W[2*K+i]; tube('fixa',[(p[0]+.006,p[1],p[2]+.006),(p[0]-.006,p[1],p[2]-.006)],.008,'inox2',14)
# cintas e suportes do abafador
a,b,q=CANO; L_=np.linalg.norm(b-a); x=(b-a)/L_; e1=np.cross(x,[0,0,1.]); e1/=np.linalg.norm(e1); e2=np.cross(x,e1); w=np.linspace(0,2*np.pi,40,endpoint=False)
for t in (.24,.66):
    c_=a+(b-a)*t; r=np.interp(t,q[:,0],q[:,1]); An=[c_+x*d_+(np.cos(w)[:,None]*e1+np.sin(w)[:,None]*e2)*(r+h_) for d_,h_ in ((-12,-3),(-12,3.5),(12,3.5),(12,-3))]; obj('cinta',[tuple(p/1000) for A_ in An for p in A_],[(i*40+j,i*40+(j+1)%40,(i+1)*40+(j+1)%40,(i+1)*40+j) for i in range(3) for j in range(40)],'inox2')
    for D_ in ((0,-.34,-.94),(0,.34,-.94)):
        D_=np.array(D_); lo=bate(c_+D_*(r-3),D_); print('suporte',t,c_.round(),None if lo is None else lo.round(),r.round()); fim=c_+D_*(r+80) if lo is None else lo+D_*10; tube('suporte',[tuple((c_+D_*(r-3))/1000),tuple(fim/1000)],.007,'inox2',12)
# apoio de cabeca do santantonio e pontas da asa
for s_ in (1,-1):
    tube('esteio',[(-1.585,s_*.125,1.085),(-1.440,s_*.215,1.045)],.009,'preto',12); tube('esteio',[(-1.585,s_*.150,.930),(-1.440,s_*.255,.905)],.009,'preto',12)
    plate('ponta_asa',[(-3.112,.852),(-3.100,.846),(-2.760,.862),(-2.744,.880),(-2.744,.990),(-2.760,1.006),(-3.100,.992),(-3.112,.980)],'l',*sorted((s_*.936,s_*.968)),'livery',.003)
grava(saida)
