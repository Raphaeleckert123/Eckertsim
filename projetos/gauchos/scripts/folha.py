import sys
from PIL import Image
out,cols,W=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);ims=[Image.open(f).convert('RGB') for f in sys.argv[4:]]
ims=[i.resize((W,int(i.height*W/i.width))) for i in ims];rows=[ims[k:k+cols] for k in range(0,len(ims),cols)];H=[max(i.height for i in r) for r in rows]
S=Image.new('RGB',(W*cols,sum(H)));y=0
for r,h in zip(rows,H):
    for j,i in enumerate(r):S.paste(i,(j*W,y))
    y+=h
S.save(out,quality=85)
