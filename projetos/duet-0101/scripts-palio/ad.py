import sys; sys.path.insert(0,'/root/w')
from sobre import *
import importlib.util
from PIL import ImageDraw, ImageFont
def mod(f): sp=importlib.util.spec_from_file_location('m'+str(len(f)),f); m=importlib.util.module_from_spec(sp); sp.loader.exec_module(m); c=m.monta(); m.rodas(c); return c,m
A_,ma=mod('/tmp/palio_antes.py'); B_,mb=mod('/home/claude/eckertsim/tools/carros/palio.py')
R=[('Farol e frestas','55',(480,1550,1350,2000)),('Sinaleira','45',(500,1250,1300,1950)),('Tampa e para-choque','47',(0,1250,1700,2000)),('Roda e soleira','50',(400,1500,1250,2150))]
F=ImageFont.load_default(size=26); rows=[]
for t,n,cx in R:
    s=620/(cx[2]-cx[0]); f,g=sobre(A_,n,lambda m:ma.MAT[m][:4],cx,s,True); _,h=sobre(B_,n,lambda m:mb.MAT[m][:4],cx,s,True); im=Image.fromarray(np.hstack([f,g,h])); W=Image.new('RGB',(im.width,im.height+40),(25,27,30)); W.paste(im,(0,40)); d=ImageDraw.Draw(W)
    for i,q in enumerate((t+': foto','Antes','Depois')): d.text((12+i*620,5),q,fill=(240,240,240),font=F)
    rows.append(np.array(W)[:,:1856])
Image.fromarray(np.vstack([np.pad(r,((0,0),(0,1860-r.shape[1]),(0,0))) for r in rows])).save('ad.jpg',quality=90)
