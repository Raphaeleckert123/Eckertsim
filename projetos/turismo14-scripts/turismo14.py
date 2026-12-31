"""Turismo 1.4: carroceria limpa -> carro de corrida. Rebaixa, poe rodas 14, caixas de roda, gaiola de seis pontos, banco, painel e piloto iguais em todos.
Uso: turismo14.py <carro> <saida.glb>. Metros (f a frente do eixo dianteiro, l para a esquerda, z do chao)."""
import sys,os; FERR='/home/user/ferr/tools/tripo'; sys.path[:0]=[FERR,os.path.dirname(os.path.abspath(__file__))]
import math,numpy as np,bpy,comum as Q; from comum import *; from vista import mapa
from limpo import bil
import acaba as Z,pinta as PT
c=sys.argv[1]; saida=os.path.abspath(sys.argv[2])
# borda do para-lama (z,l) em mm: dianteira, traseira. LABIO manda onde a medida automatica pega sobra da roda
LABIO={'onix-hatch':((690,864),(693,864)),'corsa-2p':((612,785),(592,804))}
FRENTE={'onix-sedan':.62}.get(c,.63)
z_=np.load(c+'-corpo.npz'); V,F,Nc,tag=z_['V'].astype(float)/1000,z_['F'],z_['N'].astype(float),z_['tag']; WB=-z_['R'][1][0]/1000; RP=.289; LP=.185
KL={'onix-hatch':1.059,'onix-sedan':1.031}.get(c,1.)          # no bruto a roda passava da lataria e a largura saiu menor que a publicada
V[:,1]*=KL; Nc[...,1]/=KL; Nc/=np.maximum(np.linalg.norm(Nc,axis=-1,keepdims=True),1e-9)
ce=V[F].mean(1); fora={'corsa-2p':(ce[:,2]<.243)&(ce[:,1]>.27)&(ce[:,1]<.55)&(ce[:,0]<-WB-.24),'celta-2p':(ce[:,2]<.368)&(ce[:,1]>.41)&(ce[:,1]<.52)&(ce[:,0]<-WB-.24)}.get(c)
if fora is not None: F,Nc,tag=F[~fora],Nc[~fora],tag[~fora]
def labio(f0):
    k=(abs(V[:,0]-f0)<.06)&(V[:,1]>.56)&(V[:,2]<.9); lm=np.percentile(V[k&(V[:,2]>.5),1],99); return V[k&(V[:,1]>lm-.045),2].min(),lm
lab=[tuple(x/1000 for x in p) for p in LABIO[c]] if c in LABIO else [labio(0),labio(-WB)]
folga=V[:,2].min(); desce=[min(z-(.545 if c=='celta-2p' else .565),folga-.070) for z,_ in lab]; inc=(desce[1]-desce[0])/WB
V[:,2]-=desce[0]-inc*V[:,0]; V[:,2]+=0
ce=V[F].mean(1); k=np.ones(len(F),bool)
for f0,(_,lm) in zip((0,-WB),lab): d_=np.hypot(ce[:,0]-f0,ce[:,2]-RP); k&=~((d_<.315)&(ce[:,1]<lm-.09)&(ce[:,1]>.30)); k&=~((tag==5)&(d_<.46)&(ce[:,2]<.30)&(ce[:,1]>.25)&(ce[:,1]<lm-.17)); tag[(tag==5)&(d_<.46)&(ce[:,1]>=lm-.17)]=0
nzf=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); k&=~((ce[:,2]<.25)&(ce[:,1]<.55)&(ce[:,0]>-WB-.30)&(ce[:,0]<.36)&(tag==0)&(abs(nzf[:,2])>.5*np.linalg.norm(nzf,axis=1)))
F,Nc,tag=F[k],Nc[k],tag[k]
rw=z_['R'][:,1]/1000                                       # arco da roda: circulo limpo no lugar do corte serrilhado
for f0,r_,d in zip((0,-WB),rw,desce): p=np.hypot(V[:,0]-f0,V[:,2]-(r_-d))-(r_+.021); V,F,Nc,tag=Z.corta(V,F,Nc,tag,np.where((V[:,1]>.30)&(abs(V[:,0]-f0)<.6),p,1.))
SAIA=[]
LAB={'ka':(.203,.112),'onix-hatch':(.193,.105),'onix-sedan':(.203,.105)}.get(c)
if LAB: SAIA.append(Z.labio(V,F,*LAB)); V,F,Nc,tag=Z.corta(V,F,Nc,tag,np.where(V[:,0]>.315,V[:,2]-LAB[0]+.004,1.))
if c=='celta-2p': cm=V[F].mean(1); tag[(tag==5)&(cm[:,0]>.3)&(cm[:,2]<.215)]=0
if c=='corsa-2p': k_=(V[:,0]<-WB-.2)&(V[:,1]<.156)&(V[:,2]>.668)&(V[:,2]<.925); print('calombo',k_.sum()); V=Z.aplaina(V,F,k_)
NEB=[(l,z-desce[0],r) for l,z,r in {'etios':((.654,.356,.036),),'ka':((.690,.376,.040),)}.get(c,())]; NF=[]
for l,z,r in NEB:
    k=(np.hypot(V[:,1]-l,V[:,2]-z)<r)&(V[:,0]>.3); fx=np.percentile(V[k,0],60); NF.append(fx); V,F,Nc,tag=Z.corta(V,F,Nc,tag,np.where((V[:,0]>fx-.05)&(V[:,0]>.3),np.hypot(V[:,1]-l,V[:,2]-z)-r,1.))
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
m('livery',(.74,.75,.77),.26,0,1.); m('friso',(.012,.012,.013),.18,0,.6); m('escuro',(.014,.014,.015),.60); m('lente',(.80,.84,.88),.03,0,0,.14); m('lanterna',(.62,.006,.010),.05,0,0,.66); m('farol_fundo',(.035,.037,.041),.40,.3); m('lanterna_fundo',(.30,.012,.014),.35,.2); m('refletor',(.80,.81,.83),.30,1.); m('lampada',(.95,.95,.93),.2,0,0,1,.35); m('gaiola',(.62,.63,.65),.38); m('chapa',(.20,.205,.215),.62); m('banco',(.016,.016,.018),.72); m('cuba',(.030,.030,.033),.35,0,.5)
# carroceria
n=len(V); V2=np.r_[V,V*[1,-1,1]]; F2=np.r_[F,F[:,::-1]+n]; N2=np.r_[Nc,Nc[:,::-1]*[1,-1,1]]; t2=np.r_[tag,tag]
def poe_uv(me,T,n):
    k=PT.uv(T.mean(1),n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-12)); me.uv_layers.new(name='UVMap').data.foreach_set('uv',PT.folha(T,k[:,None]).reshape(-1).astype('f4'))
Vp,Fp=V,F
for g_ in SAIA: i_=np.arange(g_.shape[0]*g_.shape[1]).reshape(g_.shape[:2])+len(Vp); q_=np.stack([i_[:-1,:-1],i_[:-1,1:],i_[1:,1:],i_[1:,:-1]],-1).reshape(-1,4); Vp=np.r_[Vp,g_.reshape(-1,3)]; Fp=np.r_[Fp,q_[:,:3],q_[:,[0,2,3]]]
PASTA=PT.faz(c,Vp,Fp); IMG=bpy.data.images.load(PASTA+'/pintura.png'); t_=I.MAT['livery'].node_tree; x_=t_.nodes.new('ShaderNodeTexImage'); x_.image=IMG; t_.links.new(x_.outputs[0],t_.nodes['Principled BSDF'].inputs['Base Color'])
def malha_(nome,sel,mats,idx):
    Va,f,Na,idx=Z.tapa(V2,F2[sel],N2[sel],idx); u,i=np.unique(f,return_inverse=True); P=Va[u]; me=bpy.data.meshes.new(nome); me.from_pydata(np.c_[-P[:,1],P[:,0]+I.A,P[:,2]].tolist(),[],i.reshape(-1,3).tolist()); [me.materials.append(I.MAT[x]) for x in mats]; me.polygons.foreach_set('material_index',idx.astype('i4')); me.shade_smooth(); X=Na.reshape(-1,3); me.normals_split_custom_set(np.c_[-X[:,1],X[:,0],X[:,2]].tolist()); T_=Va[f]; poe_uv(me,T_,np.cross(T_[:,1]-T_[:,0],T_[:,2]-T_[:,0])); o=bpy.data.objects.new(nome,me); bpy.context.collection.objects.link(o); return o
s=t2!=6; malha_('carroceria',s,['livery','friso','glass','lente','lanterna','escuro'],t2[s])
for t,e in (('L',1),('R',-1)): s=(t2==6)&((V2[F2].mean(1)[:,1]*e)>0); malha_('mirror_glass_'+t,s,['metal'],t2[s]*0)
for g_ in SAIA:
    n1,n2=g_.shape[:2]; G2=np.concatenate([g_[:,:0:-1]*[1,-1,1],g_],1); w_=G2.shape[1]; obj('saia',[tuple(p) for p in G2.reshape(-1,3)],[(i*w_+j,i*w_+j+1,(i+1)*w_+j+1,(i+1)*w_+j) for i in range(n1-1) for j in range(w_-1)],'livery')
def bacia(f_,l,z,R_,s,fundo=.040):
    pr=[(1.05,0.),(1.0,0.),(.94,-.012),(.76,-.026),(.50,-.037),(.22,-.043),(.0,-.044)]; k_=28; v=[(f_+s*d*R_/.06,l+a*R_*math.cos(t),z+a*R_*math.sin(t)) for a,d in pr for t in np.linspace(0,2*math.pi,k_,endpoint=False)]; obj('refletor',v,[(i*k_+j,i*k_+(j+1)%k_,(i+1)*k_+(j+1)%k_,(i+1)*k_+j) for i in range(len(pr)-1) for j in range(k_)],'refletor')
    tube('lampada',[(f_-s*fundo*R_/.06,l,z),(f_-s*.022*R_/.06,l,z),(f_-s*.014*R_/.06,l,z)],[R_*.17,R_*.17,R_*.06],'lampada',12)
for (l,z,r),fx in zip(NEB,NF):                         # farois de neblina
    for e in (1,-1): bacia(fx-.010,e*l,z,r*.97,1,.085); q=[2*math.pi*j/28 for j in range(28)]; tube('aro_neblina',[(fx+.001,e*l+r*math.cos(t),z+r*math.sin(t)) for t in q+q[:1]],.0045,'escuro',8); obj('lente_neblina',[(fx-.001,e*l+r*.99*math.cos(t),z+r*.99*math.sin(t)) for t in q],[tuple(range(28))],'lente',smooth=False)
# farois e lanternas: fundo atras da lente, refletor e lampada
for q,s_,mat_,cap in ((3,1,'farol_fundo',.068),(4,-1,'lanterna_fundo',.050)):
    u,f,G_,W_,par,ci=Z.lampada(V,F,tag,q,s_,cap); n_=len(u)
    for e in (1,-1):
        g=lambda P:[(a,e*b,z) for a,b,z in P]; obj('caixa_luz',g(np.r_[u,G_]),[tuple(x) for x in W_]+par,mat_)
        for l,z,R_,f_,s in ci:
            bacia(f_,e*l,z,R_,s)
    print('luz',q,'refletores por lado',len(ci))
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
zs=BZ-.05; zq=np.linspace(ZF-.01,zs,9); lq=[max(.20,min(lado(-.40,float(z),.03),lado(-.44,float(z),.03))) for z in zq]; obj('corta_fogo',[(-.40,l,z) for l,z in zip(lq,zq)]+[(-.40,-l,z) for l,z in zip(lq,zq)],[(i,i+1,10+i,9+i) for i in range(8)],'chapa',smooth=False)
plate('tanque',[(-WB+.12,ZT),(-WB+.12,ZT+.20),(-WB-.24,ZT+.20),(-WB-.24,ZT)],'l',-.28,.28,'aluminio',.012)
# assoalho de baixo: fecha a vista do vao do motor e da mala
for fa,fb in ((-.40,V[:,0].max()-.10),(-WB+.36,V[:,0].min()+.10)):
    s_=1 if fb>fa else -1; q=np.linspace(fa,fb,26); cen=.36 if s_>0 else .36; pp=V[(V[:,0]*s_>(fb-.05*s_)*s_-.12)&(V[:,1]<.35)&(V[:,2]<.45)]; zb_=float(np.percentile(pp[:,2],3))+.018 if len(pp) else ZF; f0=0. if s_>0 else -WB; la=[]
    for f in q:
        h=[x for x in (lado(f,zb_+.03,.05),lado(f,zb_+.07,.05),lado(f,zb_+.12,.05)) if x>.05]; w_=min(h) if h else .30; la.append(min(w_,li) if abs(f-f0)<.37 else w_)
    zz=np.interp(q*s_,[fa*s_,fa*s_+.12],[ZF-.012,zb_]); n_=len(q); obj('fundo_carro',[(f,w,z) for f,w,z in zip(q,la,zz)]+[(f,-w,z) for f,w,z in zip(q,la,zz)],[(i,i+1,n_+i+1,n_+i) for i in range(n_-1)],'escuro',smooth=False)
# painel reto de corrida
fd=min(-.60,o[0]+.27); wd=min(lado(-.45,zs-.06,.075),lado(-.60,zs-.06,.075)); plate('painel',[(-.40,zs),(fd+.05,zs-.008),(fd+.005,zs-.035),(fd,zs-.06),(fd+.02,zs-.19),(fd+.08,zs-.215),(-.40,zs-.215)],'l',-wd,wd,'dark',.010)
tube('coluna_f',[(fd+.02,S,min(zs-.10,o[2]+.10)),(o[0]+.11,S,o[2]+.045)],.040,'dark',24); chaves(fd-.004,-.30,.02,zs-.165,zs-.085)
C.extras([('radio',fd,-.42,zs-.12),('extintor',-1.02+x0,-.36,ZF)])
# escapamento simples, um lado so
if c in ('corsa-2p','celta-2p'): zz_=float(np.percentile(V[(V[:,0]<-WB-.40)&(abs(V[:,1]-.42)<.05),2],1)); fe=V[:,0].min(); tube('escape',[(-WB-.20,-.42,zz_-.012),(fe+.02,-.42,zz_-.012)],.026,'metal',20); tube('escape_f',[(fe+.03,-.42,zz_-.012),(fe+.021,-.42,zz_-.012)],.022,'dark',20)
# lugar dos numeros: cada um tem material e imagem proprios; trocar a imagem troca o numero (regulamento 2026: 30 cm branco no para-brisa, 22 cm nas laterais traseiras)
AQ=os.path.dirname(os.path.abspath(__file__)); co=bpy.data.objects['carroceria']
def numero(nome,mat_,c_,w,h,eixo,cima,alt,alvo=None,n=16):
    o_=placa(nome,alvo or co,c_,w,h,os.path.join(PASTA,mat_+'.png'),eixo,cima,alt,n); me=o_.data; me.materials.clear()
    if mat_ not in I.MAT:
        I.mat(mat_,(1,1,1),.35); t=I.MAT[mat_].node_tree; x=t.nodes.new('ShaderNodeTexImage'); x.image=bpy.data.images.load(os.path.join(PASTA,mat_+'.png')); q=t.nodes.new('ShaderNodeMath'); q.operation='ROUND'; p=t.nodes['Principled BSDF']; t.links.new(x.outputs['Color'],p.inputs['Base Color']); (t.links.new(x.outputs['Alpha'],q.inputs[0]),t.links.new(q.outputs[0],p.inputs['Alpha'])) if mat_=='numero_parabrisa' else None
    me.materials.append(I.MAT[mat_]); print(nome,'faces',len(me.polygons)); return o_
gp=wv[abs(wv[:,1])<.55]; n_=np.linalg.svd(gp-gp.mean(0),full_matrices=False)[2][2]; n_*=np.sign(n_[2]); n_[1]=0; n_/=np.linalg.norm(n_); up=np.array([-n_[2],0,n_[0]]); up*=np.sign(up[2]); zc_=BZ+.36*(zt-BZ); fc_=float(np.median(gp[(abs(gp[:,2]-zc_)<.03)&(abs(gp[:,1]-.30)<.08),0])) if ((abs(gp[:,2]-zc_)<.03)&(abs(gp[:,1]-.30)<.08)).any() else float(np.interp(zc_,[BZ,zt],[BF,FT]))
numero('adesivo_parabrisa','numero_parabrisa',(fc_,-.30,zc_),.50,.3125,-n_,up,.002)
zf_=zt-.058; ff_=float(np.interp(zf_,[BZ,zt],[BF,FT])); 
fg=F2[(t2==2)]; g_=V2[fg]; m_=np.cross(g_[:,1]-g_[:,0],g_[:,2]-g_[:,0]); m_/=np.maximum(np.linalg.norm(m_,axis=1,keepdims=True),1e-12); fg=fg[(m_[:,0]>.30)&(m_[:,2]>.3)&(g_.mean(1)[:,0]>-1.6)]; tm=bpy.data.meshes.new('tmp'); tm.from_pydata(np.c_[-V2[:,1],V2[:,0]+I.A,V2[:,2]].tolist(),[],fg.tolist()); to=bpy.data.objects.new('tmp',tm); bpy.context.collection.objects.link(to)
numero('adesivo_faixa','faixa_parabrisa',(ff_,0,zf_),1.44,.150,-n_,up,.003,to,120); bpy.data.objects.remove(to)
fl_,zl_={'polo':(-1.02,1.155),'ka':(-1.02,1.155),'etios':(-1.10,1.150),'onix-hatch':(-1.00,1.155),'onix-sedan':(-1.05,1.145),'celta-2p':(-1.10,1.085),'corsa-2p':(-1.13,1.095)}[c]; fl_-=I.A
fl_+=.0
for s in (1,-1): numero('adesivo_lado_'+('L' if s>0 else 'R'),'numero_lado',(fl_,s*lado(fl_,zl_,0),zl_),.255,.275,(0,-s,0),(0,0,1),.002)
# pecas de cabine: chapas com mais pontos (as chaves ficam presas nelas) e furos miudos fechados
import bmesh
for o_ in list(bpy.data.objects):                       # chapa solta ganha 7 mm de espessura: tem frente dos dois lados
    if not o_.name.startswith(('caixa_luz','poco_','corta_fogo','degrau','fundo_carro','saia')): continue
    o_.modifiers.clear(); md=o_.modifiers.new('s','SOLIDIFY'); md.thickness=.007; md.offset=0; me=bpy.data.meshes.new_from_object(o_.evaluated_get(bpy.context.evaluated_depsgraph_get())); o_.modifiers.clear(); o_.data=me; b=bmesh.new(); b.from_mesh(me); bmesh.ops.recalc_face_normals(b,faces=b.faces); b.to_mesh(me); b.free(); md=o_.modifiers.new('e','EDGE_SPLIT'); md.split_angle=math.radians(38)
for o_ in [x for x in bpy.data.objects if x.type=='MESH' and len(x.data.vertices)<4000 and not x.name.startswith(('carroceria','adesivo','wheel','luva','ante','manga','helmet','steering'))]:      # botoes e chaves entram ate a face do painel, para nada ficar no ar
    b=bmesh.new(); b.from_mesh(o_.data); b.verts.ensure_lookup_table(); visto=set()
    for v0 in b.verts:
        if v0.index in visto: continue
        g_=[v0]; visto.add(v0.index)
        for v in g_:
            for e in v.link_edges:
                w=e.other_vert(v)
                if w.index not in visto: visto.add(w.index); g_.append(w)
        X_=np.array([v.co for v in g_]); d_=np.linalg.norm(np.ptp(X_,0)); f_=X_[:,1]-I.A
        if d_<.0405 and fd-.10<f_.min() and f_.max()<fd+.02 and X_[:,2].min()>zs-.26:
            alvo_=max(fd+.004,f_.min()+.046); me_=(f_.min()+f_.max())/2
            for v in g_:
                if v.co.y-I.A>me_: v.co.y=alvo_+I.A
    b.to_mesh(o_.data); b.free()
for o_ in [x for x in bpy.data.objects if x.type=='MESH' and x.name!='carroceria' and not x.name.startswith(('mirror_glass','adesivo','wheel_display'))]:
    if o_.modifiers and (o_.name.startswith(('chaves_placa','painel','radio','luva','ante','manga'))): me=bpy.data.meshes.new_from_object(o_.evaluated_get(bpy.context.evaluated_depsgraph_get())); o_.modifiers.clear(); o_.data=me
    b=bmesh.new(); b.from_mesh(o_.data)
    if o_.name.startswith(('luva','ante','manga')): bmesh.ops.remove_doubles(b,verts=b.verts,dist=2e-5)
    if o_.name.startswith(('chaves_placa','painel')): bmesh.ops.triangulate(b,faces=b.faces); [(bmesh.ops.subdivide_edges(b,edges=[e for e in b.edges if e.calc_length()>(.028 if o_.name.startswith('chaves') else .040)],cuts=1),bmesh.ops.triangulate(b,faces=b.faces)) for _ in range(5 if o_.name.startswith('chaves') else 4)]
    es=[e for e in b.edges if e.is_boundary]; vis=set()
    for e0 in es:
        if e0 in vis: continue
        g_=[e0]; vis.add(e0); i=0
        while i<len(g_):
            for v in g_[i].verts:
                for e in v.link_edges:
                    if e.is_boundary and e not in vis: vis.add(e); g_.append(e)
            i+=1
        if sum(e.calc_length() for e in g_)<.062: bmesh.ops.holes_fill(b,edges=g_,sides=0)
    b.to_mesh(o_.data); b.free()
for o_ in [x for x in bpy.data.objects if x.name.startswith('saia')]:
    me=o_.data; b=bmesh.new(); b.from_mesh(me); bmesh.ops.triangulate(b,faces=b.faces); b.to_mesh(me); b.free(); P_=np.array([v.co for v in me.vertices]); P_=np.c_[P_[:,1]-I.A,-P_[:,0],P_[:,2]]; T_=P_[np.array([l.vertex_index for l in me.loops]).reshape(-1,3)]; [me.uv_layers.remove(u) for u in list(me.uv_layers)]; poe_uv(me,T_,np.cross(T_[:,1]-T_[:,0],T_[:,2]-T_[:,0]))
grava(saida); print('tri',sum(len(x.data.polygons) and sum(len(p.vertices)-2 for p in x.data.polygons) for x in bpy.data.objects if x.type=='MESH'))
if len(sys.argv)>3: bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(sys.argv[3]))
