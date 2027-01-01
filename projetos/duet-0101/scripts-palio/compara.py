from sobre import *
c=carro(); CX={'42':(0,600,1700,1900),'55':(330,640,1750,2200),'45':(60,500,1660,2150),'50':(0,540,1932,2120)}
W=900; rows=[]
for n,cx in CX.items():
    s=W/(cx[2]-cx[0]); f,g=sobre(c,n,cinza,cx,s,True); rows.append(np.hstack([f,np.full((f.shape[0],12,3),255,np.uint8),g]))
g=np.vstack([np.vstack([r,np.full((12,r.shape[1],3),255,np.uint8)]) for r in rows]); Image.fromarray(g).save('/root/w/cmp.jpg',quality=86); print(g.shape)
