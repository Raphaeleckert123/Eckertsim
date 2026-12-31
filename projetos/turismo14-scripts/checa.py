"""Ficha de cada carro e confere.py sem as duas provas que precisam do embreex (area escondida e lado das normais)"""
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
K.vista=lambda V,F,T,o,n:(np.ones(len(F)),np.ones(len(F)))
for ok,i,x in confere.confere(c+'-limpo.glb',K.le_ficha(c+'.json')):
    if i in('sem miolo escondido','normais para fora'): continue
    if ok is not True: print(c,{False:'FALHA',None:'AVISO'}[ok],'|',i,'|',x)
print(c,'fim')
