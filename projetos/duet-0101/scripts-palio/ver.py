import sys
from PIL import Image,ImageDraw
# ver.py nome x0 y0 x1 y1 saida_larg
n,x0,y0,x1,y1,w=sys.argv[1],*map(int,sys.argv[2:7])
im=Image.open(f'f/{n}.png').crop((x0,y0,x1,y1)); s=w/(x1-x0); im=im.resize((w,int((y1-y0)*s)),3)
d=ImageDraw.Draw(im); st=100 if s<1.6 else 50
for X in range((x0//st+1)*st,x1,st):
    d.line([((X-x0)*s,0),((X-x0)*s,im.size[1])],fill=(255,255,0) if X%500==0 else (0,255,255),width=1); d.text(((X-x0)*s+2,1),str(X),fill=(255,0,0))
for Y in range((y0//st+1)*st,y1,st):
    d.line([(0,(Y-y0)*s),(im.size[0],(Y-y0)*s)],fill=(255,255,0) if Y%500==0 else (0,255,255),width=1); d.text((2,(Y-y0)*s+1),str(Y),fill=(255,0,0))
im.save(f'v_{n}.jpg',quality=85)
