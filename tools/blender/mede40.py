import sys,numpy as np; sys.path.insert(0,'build/tmp'); import cam40 as K
x=np.load('build/tmp/cam40.npy')
def raio(n,px):
    i=K.N.index(n); c=x[24+7*i:31+7*i]; cx,cy,_=K.F[n]; R=K.R(c[:3]); t=np.array([c[3],c[4],np.exp(c[5])]); o=-R.T@t+np.array([-1200,0,400]); d=R.T@np.array([(px[0]-cx)/np.exp(c[6]),(px[1]-cy)/np.exp(c[6]),1.]); return o,d
def em(n,px,eixo,v): o,d=raio(n,px); k='flz'.index(eixo); return o+d*(v-o[k])/d[k]
def tri(*pp):
    A=np.zeros((3,3)); b=np.zeros(3)
    for n,p in pp: o,d=raio(n,p); d=d/np.linalg.norm(d); M=np.eye(3)-np.outer(d,d); A+=M; b+=M@o
    X=np.linalg.solve(A,b); return X,[float(np.linalg.norm((np.eye(3)-np.outer(d/np.linalg.norm(d),d/np.linalg.norm(d)))@(X-o))) for o,d in (raio(n,p) for n,p in pp)]
if __name__=='__main__':
    L={'lado22':[('nariz centro',(893,398),0),('splitter centro',(897,468),0),('barbatana topo',(436,215),0),('barbatana base frente',(468,247),0),('parabrisa topo centro',(556,262),0),('parabrisa base centro',(640,308),0),('boca capo frente',(832,378),0),('boca capo tras',(752,335),0),('cauda canto dir',(155,302),-900),('cauda baixo dir',(178,366),-900),('soleira tras',(300,430),-930),('soleira frente',(495,459),-930),('soleira degrau',(497,430),-930),('para-lama diant crista',(660,345),-820),('farol tras',(797,405),-760),('para-lama tras crista',(255,300),-820),('entrada lateral',(340,355),-900),('fechamento alto tras',(285,383),-940),('fechamento alto frente',(545,408),-940),('porta tras baixo',(387,388),-930)],
     'tras22':[('barbatana topo',(574,211),0),('barbatana base frente',(604,247),0),('teto tras centro',(562,258),0),('grade frente centro',(520,265),0),('capo tras centro (borda cauda)',(235,360),0),('difusor canto dir',(262,650),-750),('difusor canto esq',(140,467),750),('lanterna dir',(384,488),-560),('cauda baixo dir',(455,556),-850),('teto lateral saida dir',(612,280),-330),('entrada alta dir',(620,320),-640),('soleira frente',(803,460),-930),('emenda capo',(270,307),600),('emenda capo dir',(545,425),-820),('ombro cauda dir',(405,455),-800)],
     'lado26':[('nariz',(1010,522),0),('splitter',(1027,572),0),('barbatana topo',(478,367),0),('barbatana frente',(527,397),0),('teto pico',(600,394),0),('cauda canto alto',(222,452),-880),('cauda canto baixo',(270,537),-880),('para-lama tras crista',(322,433),-820),('para-lama diant crista',(800,466),-820),('nariz alto lateral',(935,492),-600),('soleira',(390,570),-940),('soleira frente',(620,577),-940),('cava tras frente',(392,515),-940),('entrada lateral',(462,480),-920),('difusor tras baixo',(186,553),-700),('capo baixo base parabrisa',(757,458),-780)]}
    for n in L:
        print(n)
        for nm,p,l in L[n]: q=em(n,p,'l',l); print('  %-30s f %6.0f  z %5.0f  (l=%d)'%(nm,q[0],q[2],l))
    for nm,a,b in (('barbatana topo',(436,215),(574,211)),('barbatana base',(468,247),(604,247)),('asa dir alto tras',(72,258),(232,405)),('asa dir baixo',(76,287),(262,476)),('asa esq alto',(286,226),(47,268)),('soleira frente',(495,459),(803,460)),('fechamento alto frente',(527,404),(803,418))): X,e=tri(('lado22',a),('tras22',b)); print('tri',nm,X.round(),np.round(e))
