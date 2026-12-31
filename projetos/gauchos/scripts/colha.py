import sys;from PIL import Image
o=sys.argv[1];I=[Image.open(f).convert('RGB') for f in sys.argv[2:]];w=1000;I=[i.resize((w,i.height*w//i.width)) for i in I];n=2 if len(I)>2 else 1
R=[I[k:k+n] for k in range(0,len(I),n)];H=[max(i.height for i in r) for r in R];S=Image.new('RGB',(w*n,sum(H)));y=0
for r,h in zip(R,H):
    for k,i in enumerate(r):S.paste(i,(k*w,y))
    y+=h
S.save(o,quality=88)
