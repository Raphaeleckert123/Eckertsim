import sys
from PIL import Image
# cmp.py saida h  foto render x0,y0,x1,y1 ...
out,h,*r=sys.argv[1:];h=int(h);A=[]
for i in range(0,len(r),3):
    bb=tuple(map(int,r[i+2].split(',')));f=Image.open(r[i]).convert('RGB').crop(bb);g=Image.open(r[i+1]).convert('RGB');k=g.width/1100;g=g.crop([int(v*k) for v in bb]);w=int(f.width*h/f.height);A.append([x.resize((w,h),3) for x in (f,g)])
L=[];W=max(a.width for a,b in A)*2+8;S=Image.new('RGB',(W,len(A)*(h+8)-8),(40,42,46))
for i,(a,b) in enumerate(A): x=(W-a.width*2-8)//2;S.paste(a,(x,i*(h+8)));S.paste(b,(x+a.width+8,i*(h+8)))
S.save(out,quality=90)
