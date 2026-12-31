import sys; from PIL import Image
for c in sys.argv[1:]:
    a,b=Image.open(f's-{c}-lado.png'),Image.open(f's-{c}-ft.png'); S=Image.new('RGB',(max(a.width,b.width),a.height+b.height)); S.paste(a,(0,0)); S.paste(b,(0,a.height)); print(c,S.size,a.height); S.save(f'z-{c}.png')
