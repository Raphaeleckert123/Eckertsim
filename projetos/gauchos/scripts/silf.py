from px import *
g=np.load(sys.argv[1]);V=g['V'];Fr=Foto('t_ajr/ba.npz',1);L=Foto('t_ajr/ba.npz',0)
P=V[(V[:,0]<-300)&(V[:,0]>-1700)&(V[:,1]>0)&(V[:,1]<560)&(V[:,2]>560)];q=px(Fr,P)
for x,y in [(733,285),(757,295),(775,305),(790,320),(803,335),(815,352),(826,370),(834,385),(841,400)]:
    k=np.where(abs(q[:,1]-y)<1.5)[0];j=k[q[k,0].argmax()];print('frente y',y,'foto x',x,'modelo',q[j,0].round(1),'em',P[j].round(),'dl mm',round((x-q[j,0])/Fr.f*(Fr.o[0]-P[j,0])))
P=V[(abs(V[:,1])<200)&(V[:,0]<250)&(V[:,0]>-3000)&(V[:,2]>400)];q=px(L,P)
for x,y in [(503.3,370.8),(511,365),(520,360),(537,351.7),(553,344),(570,337.5),(587,332),(603,328.3),(609,320.8),(637,315.3),(680,319),(715,327)]:
    k=np.where(abs(q[:,0]-x)<1.5)[0];j=k[q[k,1].argmin()];print('lado x',x,'foto y',y,'modelo',q[j,1].round(1),'em',P[j].round(),'dz mm',round((q[j,1]-y)/L.f*L.o[1]))
