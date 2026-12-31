from PIL import Image,ImageDraw,ImageFont
import sys
O='/mnt/project-files/eckertsim-gauchos/';w=1400;P,nome=sys.argv[1],sys.argv[2]
a=[Image.open(f'{P}/A_{i}.jpg') for i in range(3)];a=[i.resize((w,i.height*w//i.width)) for i in (a[0],a[2],a[1])]
f=ImageFont.truetype('/usr/share/fonts/opentype/inter/InterDisplay-BoldItalic.otf',34)
for i in a:
    d=ImageDraw.Draw(i)
    for y,t in((10,'foto real'),(i.height//2+14,'modelo, mesma câmera')):d.text((16,y),t,font=f,fill='white',stroke_width=3,stroke_fill='black')
S=Image.new('RGB',(w,a[0].height+a[1].height+12),'white');S.paste(a[0],(0,0));S.paste(a[1],(0,a[0].height+12));S.save(O+nome+' cinza, lado e pista.jpg',quality=90);a[2].save(O+nome+' cinza, frente.jpg',quality=90)
c=[Image.open(f'{P}/C_{i}.jpg').resize((w,w*667//1000)) for i in (1,0)];S=Image.new('RGB',(w,c[0].height*2+12),'white');S.paste(c[0],(0,0));S.paste(c[1],(0,c[0].height+12));S.save(O+nome+' cinza, carro inteiro.jpg',quality=90)
