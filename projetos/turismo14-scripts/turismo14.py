"""Turismo 1.4: carroceria limpa -> carro de corrida. Rebaixa, poe rodas 14, caixas de roda, gaiola de seis pontos, banco, painel e piloto iguais em todos.
Uso: turismo14.py <carro> <saida.glb>. Metros (f a frente do eixo dianteiro, l para a esquerda, z do chao)."""
import sys,os; FERR='/home/user/ferr/tools/tripo'; sys.path[:0]=[FERR,os.path.dirname(os.path.abspath(__file__))]
import math,numpy as np,bpy,comum as Q; from comum import *; from vista import mapa
from limpo import bil
c=sys.argv[1]; saida=os.path.abspath(sys.argv[2])
# borda do para-lama (z,l) em mm: dianteira, traseira. LABIO manda onde a medida automatica pega sobra da roda
LABIO={'onix-hatch':((690,864),(693,864)),'corsa-2p':((612,785),(592,804))}
FRENTE={'onix-sedan':.62}.get(c,.63)
z_=np.load(c+'-corpo.npz'); V,F,Nc,tag=z_['V'].astype(float)/1000,z_['F'],z_['N'].astype(float),z_['tag']; WB=-z_['R'][1][0]/1000; RP=.289; LP=.185
KL={'onix-hatch':1.059,'onix-sedan':1.031}.get(c,1.)          # no bruto a roda passava da lataria e a largura saiu menor que a publicada
V[:,1]*=KL; Nc[...,1]/=KL; Nc/=np.maximum(np.linalg.norm(Nc,axis=-1,keepdims=True),1e-9)
def labio(f0):
    k=(abs(V[:,0]-f0)<.06)&(V[:,1]>.56)&(V[:,2]<.9); lm=np.percentile(V[k&(V[:,2]>.5),1],99); return V[k&(V[:,1]>lm-.045),2].min(),lm
lab=[tuple(x/1000 for x in p) for p in LABIO[c]] if c in LABIO else [labio(0),labio(-WB)]
folga=V[:,2].min(); desce=[min(z-(.545 if c=='celta-2p' else .565),folga-.070) for z,_ in lab]; inc=(desce[1]-desce[0])/WB
V[:,2]-=desce[0]-inc*V[:,0]; V[:,2]+=0
ce=V[F].mean(1); k=np.ones(len(F),bool)
for f0,(_,lm) in zip((0,-WB),lab): d_=np.hypot(ce[:,0]-f0,ce[:,2]-RP); k&=~((d_<.315)&(ce[:,1]<lm-.09)&(ce[:,1]>.30)); k&=~((tag==5)&(d_<.46)&(ce[:,2]<.30)&(ce[:,1]>.25)&(ce[:,1]<lm-.17)); tag[(tag==5)&(d_<.46)&(ce[:,1]>=lm-.17)]=0
k&=~((ce[:,2]<.25)&(ce[:,1]<.45)&(ce[:,0]>-WB-.35)&(ce[:,0]<.40)&(tag==0)&(abs(np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]])[:,2])<0))
F,Nc,tag=F[k],Nc[k],tag[k]
print(c,'desce mm',np.round(np.array(desce)*1000),'vao minimo mm',round(V[:,2].min()*1000),'altura',round(V[:,2].max()*1000))
# mapas de lado e de cima, sem o espelho
Vm=V*1000; ce=V[F].mean(1); esp=(ce[:,0]>-1.02)&(ce[:,0]<-.40)&(ce[:,2]>.70)
Ds,_,_,os_=mapa(Vm,F,'lado',5.); 
ref=lambda f:bil(np.nan_to_num(Ds,nan=0),os_,5.,f*1000,f*0+740)/1000
Fm=F[~(esp&(ce[:,1]>ref(ce[:,0])+.004))]; Ds,_,_,os_=mapa(Vm,Fm,'lado',5.); Dt,_,_,ot=mapa(Vm,Fm,'topo',5.); Ds=np.nan_to_num(Ds,nan=0); Dt=np.nan_to_num(Dt,nan=0)
def cabe(f,l,z,d): return (abs(l)<bil(Ds,os_,5.,np.array([f*1e3]),np.array([z*1e3]))[0]/1e3-d)&(z<bil(Dt,ot,5.,np.array([f*1e3]),np.array([max(abs(l),.03)*1e3]))[0]/1e3-d)
def raio(f,g,d=.050,c0=.78):
    a=math.radians(g); t=.12
    while t<1.2 and cabe(f,t*math.cos(a),c0+t*math.sin(a),d): t+=.004
    return (f,t*math.cos(a),c0+t*math.sin(a))
def lado(f,z,d=.05): return bil(Ds,os_,5.,np.array([f*1e3]),np.array([z*1e3]))[0]/1e3-d
def teto(f,l=0.01,d=.05): return bil(Dt,ot,5.,np.array([f*1e3]),np.array([max(abs(l),.03)*1e3]))[0]/1e3-d
comeca(WB,FRENTE); m=I.mat
m('livery',(.74,.75,.77),.26,0,1.); m('friso',(.012,.012,.013),.18,0,.6); m('escuro',(.014,.014,.015),.60); m('farol',(.70,.73,.76),.08,.25,1.); m('lanterna',(.50,.010,.012),.16,0,1.); m('gaiola',(.62,.63,.65),.38); m('chapa',(.20,.205,.215),.62); m('banco',(.016,.016,.018),.72); m('cuba',(.030,.030,.033),.35,0,.5)
# carroceria
n=len(V); V2=np.r_[V,V*[1,-1,1]]; F2=np.r_[F,F[:,::-1]+n]; N2=np.r_[Nc,Nc[:,::-1]*[1,-1,1]]; t2=np.r_[tag,tag]
def malha_(nome,sel,mats,idx):
    f=F2[sel]; u,i=np.unique(f,return_inverse=True); P=V2[u]; me=bpy.data.meshes.new(nome); me.from_pydata(np.c_[-P[:,1],P[:,0]+I.A,P[:,2]].tolist(),[],i.reshape(-1,3).tolist()); [me.materials.append(I.MAT[x]) for x in mats]; me.polygons.foreach_set('material_index',idx.astype('i4')); me.shade_smooth(); X=N2[sel].reshape(-1,3); me.normals_split_custom_set(np.c_[-X[:,1],X[:,0],X[:,2]].tolist()); o=bpy.data.objects.new(nome,me); bpy.context.collection.objects.link(o); return o
s=t2!=6; malha_('carroceria',s,['livery','friso','glass','farol','lanterna','escuro'],t2[s])
for t,e in (('L',1),('R',-1)): s=(t2==6)&((V2[F2].mean(1)[:,1]*e)>0); malha_('mirror_glass_'+t,s,['metal'],t2[s]*0)
# rodas 14 pol (aro 0,178 m) com pneu 185/60 dentro do para-lama
tf,tr=[2*(l-.013-LP/2) for _,l in lab]; li=min(lab[0][1],lab[1][1])-.33
rodas(RP,RP,tf,tr,LP,LP,.186,('raios',8),li)
for t,f,l in (('FL',0,lab[0][1]),('FR',0,lab[0][1]),('RL',-WB,lab[1][1]),('RR',-WB,lab[1][1])): poco(t,f,RP,li,l-.035,.318,max(.10,max(np.percentile(V[(abs(V[:,0]-f-x)<.05)&(V[:,1]>l-.16)&(V[:,1]<l+.02),2],1) for x in (-.36,.36))))
# piloto e comandos
S=.345; ZF=float(np.percentile(V[(V[:,0]<-.5)&(V[:,0]>-WB+.45)&(V[:,1]>.6),2],.5))+.035; pb=V[np.unique(F[tag==2])]; pb=pb[(pb[:,0]>-1.15)&(pb[:,1]<.35)]; BZ=pb[:,2].min(); BF=pb[pb[:,2].argmin(),0]
x0=-.40*(WB-2.5)+min(0,(BF+.20))*.5; hf,hz=-1.36+x0,ZF+.265; hz=min(hz,.415); sf,sz=hf-.17,hz+.40; cf,cz=hf-.13,sz+.175; o=(hf+.455,S,hz+.300)
piloto(o,(hf,hz),(sf,sz),(cf,cz),(hf+.42,hz+.105),(-.56+x0*.5,ZF+.075),cor='suit_az',vol='spyder')
pedais(-.55+x0*.5,S,ZF+.06); alavanca(-.98+x0,.02,ZF+.05)
# banco concha
def banco():
    # (f, z, meia largura, lateral)
    P=np.array([(hf+.31,hz+.005,.215,.05),(hf+.20,hz-.055,.212,.13),(hf+.06,hz-.105,.208,.17),(hf-.08,hz-.110,.205,.19),(hf-.165,hz-.02,.200,.19),(hf-.205,hz+.12,.200,.16),(hf-.25,hz+.28,.222,.15),(sf-.140,sz+.02,.240,.19),(sf-.105,sz+.10,.225,.17),(cf-.170,cz-.02,.165,.20),(cf-.175,cz+.13,.140,.17)])
    t=np.r_[0,np.cumsum(np.hypot(*np.diff(P[:,:2],axis=0).T))]; q=np.linspace(0,t[-1],34); P=I.pchip(t,P,q); d=np.gradient(P[:,:2],axis=0); d/=np.linalg.norm(d,axis=1)[:,None]; nn=np.c_[-d[:,1],d[:,0]]; 
    if nn[2]@np.array([0,1.])<0: nn=-nn
    U=[(1.03,1.),(1.0,.75),(.985,.45),(.95,.18),(.84,.045),(.60,.0),(.30,-.004),(0,-.004)]; U=U+[(-a,b) for a,b in U[-2::-1]]; k=len(U); A=[]
    for e in (0.,-.014):
        for (f,z,w,s),b in zip(P,nn):
            for a,h in U: lat=(abs(a)>.9)*np.sign(a)*(-e); A.append((f+b[0]*(s*h+(e if abs(a)<.9 else 0)),S+a*w+lat,z+b[1]*(s*h+(e if abs(a)<.9 else 0))))
    m_=len(P); g=lambda e,i,j:e*m_*k+i*k+j; Fc=[(g(e,i,j),g(e,i,j+1),g(e,i+1,j+1),g(e,i+1,j)) for e in (0,1) for i in range(m_-1) for j in range(k-1)]; idx=[0]*((m_-1)*(k-1))+[1]*((m_-1)*(k-1))
    B=[(g(0,i,j),g(0,i+1,j),g(1,i+1,j),g(1,i,j)) for i in range(m_-1) for j in (0,k-1)]+[(g(0,i,j),g(0,i,j+1),g(1,i,j+1),g(1,i,j)) for i in (0,m_-1) for j in range(k-1)]
    obj('banco',A,Fc+B,['banco','cuba'],idx+[1]*len(B))
    for s in (1,-1): plate('trilho',[(hf+.24,ZF),(hf+.24,ZF+.05),(hf+.10,hz-.02),(hf-.02,hz-.02),(hf-.16,ZF+.05),(hf-.16,ZF)],'l',S+s*.232-.003,S+s*.232+.003,'metal',.002)
banco()
# gaiola: tubo de 40 mm, arco central, dois arcos laterais ate o pe da coluna A, dois apoios atras: seis pontos no chao
R40=.020; FB=hf-.36; tub=lambda P,r=R40,k=14: tube('gaiola',P,r,'gaiola',k)
def macio(P,v=3):
    P=np.array(P,float)
    for _ in range(v): a=P[:-1]*.75+P[1:]*.25; b=P[:-1]*.25+P[1:]*.75; P=np.r_[P[:1],np.stack([a,b],1).reshape(-1,3),P[-1:]]
    return [tuple(p) for p in P]

def arco(f,d=.052):
    g=np.linspace(-38,86,40); q=np.array([math.hypot(p[1],p[2]-.78) for p in (raio(f,x,d) for x in g)]); w=np.ones(40)
    for _ in range(8): cc=np.polyfit(g/90,q,6,w=w); e=q-np.polyval(cc,g/90); w=np.where(e<-.004,1.,.35)/(1+(e/.03)**2)
    return lambda x:(f,(np.polyval(cc,x/90)-.004)*math.cos(math.radians(x)),.78+(np.polyval(cc,x/90)-.004)*math.sin(math.radians(x)))
AR=arco(FB); meio=[AR(g) for g in np.linspace(-34,82,16)]; pe=(FB,min(meio[0][1],lado(FB,ZF+.12,.075)),ZF); E=[pe]+meio; tub(macio(E+[(f,-l,z) for f,l,z in E[::-1]],2))
GT=50; topoB=AR(GT); gl=V[np.unique(F[tag==2])]; gl=gl[(gl[:,0]>-1.20)]; Pm={}
fn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); fn/=np.maximum(np.linalg.norm(fn,axis=1),1e-12)[:,None]; wv=np.unique(F[(tag==2)&(fn[:,0]>.40)&(abs(fn[:,1])<.55)&(ce[:,0]>-1.25)]); wv=V[wv]; zt=wv[:,2].max(); FT=wv[wv[:,2]>zt-.03,0].min()
col=[]
for z in np.linspace(zt-.09,BZ+.04,6): b=wv[abs(wv[:,2]-z)<.02]; p=b[b[:,1].argmax()]; col.append((p[0]-.055,min(p[1]-.005,lado(p[0]-.055,z-.01,.05)),z-.02))
zz=np.array([p[2] for p in col]); cf_,cl_=np.polyfit(zz,[p[0] for p in col],1),np.polyfit(zz,[p[1] for p in col],1); col=[(float(np.polyval(cf_,z)),float(np.polyval(cl_,z)),float(z)) for z in zz]; F0=-.445; base=[(min(col[-1][0]-.02,-.38),lado(-.46,BZ-.12,.075),BZ-.10),(F0,lado(-.50,.45,.085),.50),(F0,lado(-.50,ZF+.12,.085),ZF)]
tf_=np.linspace(FB,FT-.10,6); Tq=np.array([raio(f,GT,.052) for f in tf_]); Tq[0]=topoB; Tl,Tz=np.polyfit(tf_,Tq[:,1],2),np.polyfit(tf_,Tq[:,2],2); trilha=[(float(f),float(np.polyval(Tl,f)),float(np.polyval(Tz,f))) for f in tf_]; topoB=trilha[0]
for s in (1,-1):
    e=lambda P:[(f,s*l,z) for f,l,z in P]; tub(macio(e(trilha+col+base),2)); tr_=(-WB+.20,min(.50,li),.44); tub(e([topoB,tr_])); 
    a,b=(FB,lado(FB,.80,.075),.80),(F0,lado(-.50,.36,.085),.33); a2,b2=(FB,lado(FB,.30,.075),.33),(-.452,lado(-.50,.75,.085),min(.74,BZ-.16)); tub(e([a,b]),.019); tub(e([a2,b2]),.019)
    plate('pe',[(FB-.07,s*(pe[1]-.07)),(FB+.07,s*(pe[1]-.07)),(FB+.07,s*(pe[1]+.05)),(FB-.07,s*(pe[1]+.05))],'z',ZF,ZF+.006,'gaiola',.001); q=base[-1]; plate('pe',[(q[0]-.07,s*(q[1]-.07)),(q[0]+.07,s*(q[1]-.07)),(q[0]+.07,s*(q[1]+.05)),(q[0]-.07,s*(q[1]+.05))],'z',ZF,ZF+.006,'gaiola',.001)
t0=trilha[-1]; W=[(t0[0],l,min(teto(t0[0],abs(l)+.004,.052),teto(t0[0],.02,.052))) for l in np.linspace(t0[1],-t0[1],9)]; W[0]=t0; W[-1]=(t0[0],-t0[1],t0[2]); tub(W)
zb=.80; tub([(FB,lado(FB,zb,.075),zb),(FB,-lado(FB,zb,.075),zb)]); tub([(FB,-lado(FB,ZF+.15,.075),ZF+.10),topoB]); zd=min(.76,BZ-.13); tub([(-.452,lado(-.50,zd,.085),zd),(-.452,-lado(-.50,zd,.085),zd)],.019)
tr_=(-WB+.20,min(.50,li),.44); tub([topoB,(tr_[0],-tr_[1],tr_[2])],.019)
# assoalho, parede corta-fogo, degrau e porta-malas
fr=np.linspace(-.40,-WB+.36,10); L=[lado(f,ZF+.03,.03) for f in fr]; plate('assoalho',[(f,l) for f,l in zip(fr,L)]+[(f,-l) for f,l in zip(fr[::-1],L[::-1])],'z',ZF-.012,ZF,'chapa',0)
FT_=V[:,0].min()+.16; ZT=.40; plate('porta_malas',[(-WB+.36,li),(FT_,li),(FT_,-li),(-WB+.36,-li)],'z',ZT-.01,ZT,'chapa',0); w=L[-1]; obj('degrau',[(-WB+.36,-w,ZF-.01),(-WB+.36,w,ZF-.01),(-WB+.36,w,ZT+.10),(-WB+.36,-w,ZT+.10)],[(0,1,2,3)],'chapa',smooth=False)
zs=BZ-.05; g=[raio(-.40,a,.02,.55) for a in (-50,-30,-10,5,18)]; g=[(f,l,min(max(z,ZF-.01),zs)) for f,l,z in g]; g.append((-.40,g[-1][1],zs)); Pf=[(-.40,g[0][1],ZF-.01)]+g; obj('corta_fogo',[tuple(p) for p in Pf]+[(f,-l,z) for f,l,z in Pf[::-1]],[tuple(range(2*len(Pf)))],'chapa',smooth=False)
plate('tanque',[(-WB+.12,ZT),(-WB+.12,ZT+.20),(-WB-.24,ZT+.20),(-WB-.24,ZT)],'l',-.28,.28,'aluminio',.012)
# painel reto de corrida
fd=min(-.60,o[0]+.27); wd=min(lado(-.45,zs-.06,.075),lado(-.60,zs-.06,.075)); plate('painel',[(-.40,zs),(fd+.05,zs-.008),(fd+.005,zs-.035),(fd,zs-.06),(fd+.02,zs-.19),(fd+.08,zs-.215),(-.40,zs-.215)],'l',-wd,wd,'dark',.010)
tube('coluna_f',[(fd+.02,S,min(zs-.10,o[2]+.10)),(o[0]+.11,S,o[2]+.045)],.040,'dark',24); chaves(fd-.004,-.30,.02,zs-.165,zs-.085)
C.extras([('radio',fd,-.42,zs-.12),('extintor',-1.02+x0,-.36,ZF)])
grava(saida); print('tri',sum(len(x.data.polygons) and sum(len(p.vertices)-2 for p in x.data.polygons) for x in bpy.data.objects if x.type=='MESH'))
if len(sys.argv)>3: bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(sys.argv[3]))
