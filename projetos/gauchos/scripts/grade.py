# grade.py png eixoh h0 h1(mm nas bordas) v0 v1 saida : regua de 100 mm
import sys;from PIL import Image,ImageDraw,ImageFont
p,h0,h1,v0,v1,o=sys.argv[1],*map(float,sys.argv[2:6]),sys.argv[6];i=Image.open(p).convert('RGB');d=ImageDraw.Draw(i);W,H=i.size;f=ImageFont.load_default(13)
for k in range(-60,60):
    a=k*100;x=(a-h0)/(h1-h0)*W;y=(a-v0)/(v1-v0)*H;c=(255,0,0) if k%5==0 else (120,120,200)
    if 0<x<W:d.line([(x,0),(x,H)],fill=c);k%2==0 and d.text((x+1,2),str(a),fill=(0,0,0),font=f)
    if 0<y<H:d.line([(0,y),(W,y)],fill=c);k%2==0 and d.text((1,y),str(a),fill=(0,0,0),font=f)
i.save(o)
