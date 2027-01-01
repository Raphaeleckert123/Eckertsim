import sys; sys.path.insert(0,'/home/claude/eckertsim/tools/carros')
import numpy as np, time
from PIL import Image
import palio, ver3d
CIN=dict(vid=((.10,.11,.12),0,.12,1),pre=((.16,.16,.17),0,.6,1))
def cinza(m):
    if m in('livery',): return ((.52,.52,.52),0,.35,1)
    if m.startswith('vidro') or m=='borda_vidro': return ((.07,.075,.08),0,.1,1)
    if m in('lente','lente_risco'): return ((.6,.6,.6),0,.15,.25)
    if m in('refletor','lampada','farol_fundo'): return ((.55,.55,.55),0,.3,1)
    if m in('lanterna','ambar','lente_re'): return ({'lanterna':(.33,)*3,'ambar':(.45,)*3,'lente_re':(.62,)*3}[m],0,.2,1)
    return ((.13,.13,.135),0,.6,1)
def cor(m): v=palio.MAT[m]; return v[:4]
def carro():
    t=time.time(); c=palio.monta(); palio.rodas(c); print('triangulos',c.conta(),round(time.time()-t,1),'s'); return c
V={'lado':((-1.1,9,.85),(-1.1,0,.72),1900),'frente34':((4.3,3.6,1.5),(-.9,0,.62),1500),'tras34':((-6.6,3.7,1.6),(-1.5,0,.66),1500),'frente':((8,0,.9),(0,0,.72),2200),'tras':((-11,0,1.0),(-2,0,.72),2200),'cima':((-1.1,.01,10),(-1.1,0,0),2200)}
def vista(c,n,cf=cinza,w=1000,h=620):
    p,a,f=V[n]; M,K=ver3d.olha(p,a,f*w/1000,w,h); return ver3d.desenha(c.g,M,K,w,h,cf)
if __name__=='__main__':
    c=carro(); ns=sys.argv[1].split(',') ; cf=cor if len(sys.argv)>2 else cinza
    im=[vista(c,n,cf,900,520) for n in ns]; k=2; W=Image.new('RGB',(900*k,520*((len(im)+1)//k)),'white')
    for i,a in enumerate(im): W.paste(Image.fromarray(a),(i%k*900,i//k*520))
    W.save('/root/w/r.jpg',quality=88)
