# modelo desenhado por cima da foto, pela câmera dela; placas apagadas
from rend import *; import carro as K
PL={'45':[(1300,1745),(1480,1520),(1500,1600),(1320,1790)],'46':None,'47':[(650,1850),(1110,1780),(1115,1880),(670,1950)],'48':[(355,1790),(720,1940),(715,2010),(355,1850)],'55':[(1265,1830),(1555,1655),(1560,1720),(1265,1940)]}
def foto(n):
    im=Image.open(f'/root/w/f/{n}.png').convert('RGB')
    if PL.get(n):
        from PIL import ImageDraw; p=PL[n]; c=im.getpixel(p[0]); ImageDraw.Draw(im).polygon(p,fill=(45,50,60))
    return np.array(im)
def cam(n): M=K.CAM[n]; k=np.linalg.norm(M[0,:3]); return M/k
def sobre(c,n,cf=cor,caixa=None,s=.5,so=False):
    x0,y0,x1,y1=caixa; w,h=int((x1-x0)*s),int((y1-y0)*s); f=np.array(Image.fromarray(foto(n)).crop(caixa).resize((w,h),3)); g=ver3d.desenha(c.g,cam(n),(K.F[0]*s,(966-x0)*s,(1288-y0)*s),w,h,cf,fundo=None if so else f.astype(float)); return f,g
CX={'42':(0,600,1700,1950),'44':(0,500,1650,2150),'55':(150,600,1750,2250),'45':(0,500,1700,2150),'40':(0,600,1500,1950),'50':(0,550,1932,2150),'54':(0,600,1500,2150),'48':(0,500,1800,2150),'53':(0,560,1800,2000),'41':(0,600,1550,2000)}
if __name__=='__main__':
    c=carro(); ns=sys.argv[1].split(','); L=[]
    for n in ns:
        cx=CX[n]; s=620/(cx[2]-cx[0]); f,g=sobre(c,n,cor,cx,s); L.append(np.hstack([f,g]))
    h=max(a.shape[0] for a in L); L=[np.pad(a,((0,h-a.shape[0]),(0,0),(0,0))) for a in L]; rows=[np.hstack(L[i:i+2]) for i in range(0,len(L),2)]; w=max(r.shape[1] for r in rows); Image.fromarray(np.vstack([np.pad(r,((0,0),(0,w-r.shape[1]),(0,0))) for r in rows])).save('/root/w/s.jpg',quality=88)
