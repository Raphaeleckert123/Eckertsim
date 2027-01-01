import sys
from PIL import Image,ImageDraw
o,c=sys.argv[1],int(sys.argv[2]); I=[(Image.open(p).convert('RGB'),p) for p in sys.argv[3:]]; w,h=I[0][0].size; S=Image.new('RGB',(w*c,h*((len(I)+c-1)//c)))
for k,(im,p) in enumerate(I): S.paste(im.resize((w,h)),(k%c*w,k//c*h)); ImageDraw.Draw(S).text((k%c*w+5,k//c*h+4),p.split('/')[-1],fill=(255,255,0))
S.save(o,quality=88)
