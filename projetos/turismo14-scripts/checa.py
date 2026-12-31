"""Ficha de cada carro e confere.py; as duas provas de visibilidade usam mapa de profundidade no lugar do embreex"""
import sys,json,numpy as np,re; sys.path.insert(0,'/home/user/ferr/tools/tripo'); import malha as K,confere
R={'polo':(4057,2565,1751,1468,'fichacompleta.com.br polo-1-6-2018'),'ka':(3886,2491,1695,1525,'fichacompleta.com.br ka-sel-1-5-2016'),'etios':(3884,2460,1695,1510,'autoo.com.br etios 2018'),'onix-hatch':(4163,2551,1730,1475,'autoo.com.br onix 2020'),'onix-sedan':(4474,2600,1730,1474,'auto-data.net onix ii plus'),'celta-2p':(3748,2443,1608,1429,'fichacompleta.com.br celta-super-1-4-2005'),'corsa-2p':(3741,2443,1608,1420,'carsized.com opel corsa 1997 3-door')}
c=sys.argv[1]; L,wb,la,al,org=R[c]; t=open(f'b-{c}.txt').read(); d=[float(x) for x in re.search(r'desce mm \[([^\]]*)\]',t)[1].split()]; de=sum(d)/2
z=np.load(c+'-corpo.npz')['V']; bico=float(z[:,0].max()); fim=float(z[:,0].min())
f={'saida':c,'frente':'auto','entre_eixos':wb,'frente_peso':.62 if c=='onix-sedan' else .63,'olho':[-1450,345,960],'furo':60,'rebaixado_mm':[round(x) for x in d],'regua':[
 {'nome':'diametro do pneu','eixo':'pneu','valor':578,'tol':.02,'origem':'185/60-14, regulamento Turismo 1.4 da CBA 2025'},
 {'nome':'ponta do bico','eixo':'f','pega':'max','caixa':{'z':[80,800],'l':[-700,700]},'valor':round(bico),'tol':.03,'origem':org+'; balanco dividido pela foto de perfil'},
 {'nome':'fim da traseira','eixo':'f','pega':'min','caixa':{'z':[80,1200],'l':[-700,700]},'valor':round(bico-L),'tol':.01,'origem':org+' (comprimento)'},
 {'nome':'altura do teto','eixo':'z','pega':'max','caixa':{'f':[-2000,-1000],'l':[-200,200]},'valor':round(al-de),'tol':.04,'origem':org+f', menos {de:.0f} mm de suspensao'},
 {'nome':'meia largura','eixo':'l','pega':'max','caixa':{'z':[250,560],'f':[-wb-200,300]},'valor':la//2,'tol':.03,'origem':org}]}
json.dump(f,open(c+'.json','w'),indent=1,ensure_ascii=False)
from vista import ras
def vista(V,F,T,olho,n,eps=1.):
    """mesma pergunta da malha.vista (quantas direcoes escapam pela frente e por tras), respondida por mapa de profundidade em vez do embreex"""
    P=V[F]; ce=P.mean(1); N=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-12); fr,tr=np.zeros(len(F),int),np.zeros(len(F),int); G=F[T].astype('i4'); px=1.6
    for d in K.esfera(n):
        e=np.cross([0,0,1.],d) if abs(d[2])<.95 else np.cross([1.,0,0],d); e/=np.linalg.norm(e); u=np.cross(d,e); X=np.c_[V@e,V@u,V@d]; lo=X.min(0)-4; X[:,:2]=(X[:,:2]-lo[:2])/px; w,h=(X[:,:2].max(0)+4).astype(int); Z=ras(X,G,w,h)[0]; s=np.sign(N@d); s[s==0]=1; q=ce+N*(s*eps)[:,None]; i=((q@e-lo[0])/px).astype(int); j=((q@u-lo[1])/px).astype(int); I=ras(X,G,w,h)[1][j,i]; livre=(I<0)|(Z[j,i]<=q@d+2.5); fr+=livre&(s>0); tr+=livre&(s<0)
    o=np.array(olho,float); d=o-ce; s=np.sign((N*d).sum(1)); s[s==0]=1
    for ax in range(3):
        for sg in (1,-1):                               # seis faces de um cubo em volta do olho
            a=np.zeros(3); a[ax]=sg; e=np.eye(3)[(ax+1)%3]; u=np.eye(3)[(ax+2)%3]; Y=V-o; z=Y@a; W=1400; g=G[(z[G]>20).all(1)]; zz=np.maximum(z,1e-3); X=np.c_[(Y@e/zz+1)*W/2,(Y@u/zz+1)*W/2,1e4/zz]; Z,I=ras(X,g.astype('i4'),W,W); C=ce-o; zc=C@a; m=(zc>20)&(abs(C@e)<zc*.999)&(abs(C@u)<zc*.999); i=((C[m]@e/zc[m]+1)*W/2).astype(int); j=((C[m]@u/zc[m]+1)*W/2).astype(int); prof=np.where(I[j,i]<0,1e9,1e4/np.maximum(Z[j,i],1e-6)); v=np.zeros(len(F),bool); v[np.where(m)[0]]=zc[m]<=prof+4; fr+=(v&(s>0))*4; tr+=(v&(s<0))*4
    return fr,tr
_v=vista
def vista(V,F,T,olho,n,eps=1.):
    fr,tr=_v(V,F,T,olho,n,eps); np.savez('/tmp/vis-'+c+'.npz',V=V,F=F,fr=fr,tr=tr); return fr,tr
K.vista=vista
for ok,i,x in confere.confere(c+'-limpo.glb',K.le_ficha(c+'.json')):
    if i in('sem miolo escondido','normais para fora'): print(c,{True:'passa',False:'FALHA',None:'AVISO'}[ok],'|',i,'|',x); continue
    if ok is not True: print(c,{False:'FALHA',None:'AVISO'}[ok],'|',i,'|',x)
print(c,'fim')
