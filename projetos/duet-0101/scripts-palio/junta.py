import sys; from PIL import Image
L=[Image.open(f).convert('RGB').resize((960,522)) for f in sys.argv[2:]]; W=Image.new('RGB',(1920,522*((len(L)+1)//2)))
for k,i in enumerate(L): W.paste(i,(k%2*960,k//2*522))
W.save(sys.argv[1],quality=90)
