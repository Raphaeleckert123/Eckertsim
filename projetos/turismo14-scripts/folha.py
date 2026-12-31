"""folha para desenhar contornos: vistas do meio carro limpo, com regua"""
import sys,numpy as np; from vista import *; from PIL import Image,ImageDraw
c=sys.argv[1]; z=np.load(c+'-m1.npz'); V,F=z['V'].astype(float),z['F']
def regua(D,N,n,o,px,passo=100):
    im=Image.fromarray(sombra(D,N,n)).convert('RGB'); d=ImageDraw.Draw(im); W,H=im.size
    for x in range(int(np.ceil(o[0]/passo))*passo,int(o[0]+W*px),passo): p=(x-o[0])/px; d.line([(p,0),(p,H)],fill=(120,90,90) if x%500 else (220,60,60)); d.text((p+2,1),str(x),fill=(255,120,0))
    for y in range(int(o[1]//passo)*passo,int(o[1]-H*px),-passo): p=(o[1]-y)/px; d.line([(0,p),(W,p)],fill=(90,90,130) if y%500 else (60,60,230)); d.text((2,p),str(y),fill=(0,120,255))
    return im
D,N,I,o=mapa(V,F,'lado',2.,cx=(V[:,0].min()-20,V[:,0].max()+20,180,V[:,2].max()+20)); regua(D,N,'lado',o,2.).save(f's-{c}-lado.png')
a=[regua(*(lambda r:(r[0],r[1]))(mapa(V,F,n,1.25,cx=cx)),n,(cx[0],cx[3]),1.25) for n,cx in (('frente',(-1000,10,130,1560)),('tras',(-10,1000,130,1560)))]
S=Image.new('RGB',(a[0].width+a[1].width,a[0].height)); S.paste(a[0],(0,0)); S.paste(a[1],(a[0].width,0)); S.save(f's-{c}-ft.png')
