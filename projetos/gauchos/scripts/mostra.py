from PIL import Image,ImageDraw,ImageFont
O='/mnt/project-files/eckertsim-gauchos/';ft=ImageFont.truetype('/usr/share/fonts/opentype/inter/InterDisplay-BoldItalic.otf',34)
def tx(i,y,t,x=16):ImageDraw.Draw(i).text((x,y),t,font=ft,fill='white',stroke_width=3,stroke_fill='black')
def pilha(L,nome,w=1400):
    L=[i.resize((w,i.height*w//i.width),3) for i in L];S=Image.new('RGB',(w,sum(i.height+10 for i in L)-10),'white');y=0
    for i in L:S.paste(i,(0,y));y+=i.height+10
    return S
def par(f):
    a=Image.open(f);h=(a.height-6)//2;return a.crop((0,0,a.width,h)),a.crop((0,h+6,a.width,2*h+6))
r,m=par('fin/D_0.jpg');tx(r,12,'foto real');tx(m,12,'modelo');W=Image.new('RGB',(r.width*2+10,r.height),'white');W.paste(r,(0,0));W.paste(m,(r.width+10,0));W=W.resize((1600,W.height*1600//W.width),3);W.save(O+'AJR conserto, para-lama e suspensão.jpg',quality=90)
L=[]
for n in(0,1):
    r,m=par(f'fin/A_{n}.jpg');r,m=[i.resize((1400,i.height*1400//i.width),3) for i in(r,m)];tx(r,10,'foto real');tx(m,10,'modelo, mesma câmera');L+=[r,m]
pilha(L,'').save(O+'AJR conserto, lado e frente.jpg',quality=88)
f=Image.open('base/ajr/n46_2026.jpg').convert('RGB').crop((475,550,725,705)).resize((1400,868),3);tx(f,10,'nº 46 real, Guaporé 2026')
P=[Image.open(f'fin/P_{i}.jpg').crop((40,90,960,630)) for i in(0,1)];pilha([f]+P,'').save(O+'AJR pintado, nº 46.jpg',quality=90)
