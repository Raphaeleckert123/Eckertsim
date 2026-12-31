"""Pintura da Turismo 1.4: desenha a pintura em metros (f a frente do eixo dianteiro, l para a esquerda, z do chao) e grava uma imagem por carro.
Folha 4096x3136, 640 pontos por metro: lado esquerdo, lado direito, teto/capo, frente e traseira. A cor sai da posicao no carro, entao a emenda entre as vistas nao aparece.
Cores tiradas de fotos de carros reais da categoria; sem logotipos. Links das fotos em PASSAGEM.md."""
import os,math,numpy as np; from PIL import Image,ImageDraw,ImageFont; from scipy.ndimage import distance_transform_edt as edt,map_coordinates as mc,gaussian_filter as gf; from vista import mapa
S=640.; W,H=4096,3136; F0,LM=-3.70,.95                    # f minimo da folha, meia largura
AQ=os.path.dirname(os.path.abspath(__file__)); FN='/usr/share/fonts/opentype/inter/Inter-ExtraBoldItalic.otf'
ORG={'L':(0,0),'R':(0,960),'T':(0,1920),'F':(2950,0),'B':(2950,1300)}
def uv(P,n):
    """P (k,3) m, n (k,3): vista por face e ponto na folha (u,v de 0 a 1, v para cima)"""
    a=abs(n); k=np.where((a[:,1]>=a[:,0]*.9)&(a[:,1]>=a[:,2]*.9),np.where(n[:,1]>0,0,1),np.where(a[:,2]>=a[:,0],2,np.where(n[:,0]>0,3,4))); b=(k==2)&((P[:,2]<.58)|(n[:,2]<0)); k=np.where(b,np.where(P[:,0]>.30,3,np.where(P[:,0]<P[:,0].min()+.45,4,np.where(P[:,1]>0,0,1))),k); return k
def folha(P,k):
    f,l,z=P[...,0],P[...,1],P[...,2]; x=np.where(k<2,(f-F0)*S,np.where(k==2,(f-F0)*S,2950+z*S)); y=np.select([k==0,k==1,k==2,k==3,k==4],[960-z*S,1920-z*S,1920+(LM-l)*S,(LM-l)*S,1300+(LM-l)*S]); return np.stack([np.clip(x,1,W-1)/W,1-np.clip(y,1,H-1)/H],-1)
def cheio(D):
    m=np.isnan(D); i=edt(m,return_distances=False,return_indices=True); return D[tuple(i)]
def posicoes(V,F):
    """devolve por vista: (fatia da folha, f, l, z)"""
    Vm=V*1000; r={}
    def am(D,o,x,y): return mc(cheio(D),[(o[1]-y*1000)/5-.5,(x*1000-o[0])/5-.5],order=1,mode='nearest')/1000
    f=F0+(np.arange(2944)+.5)/S; z=(960-np.arange(960)-.5)/S; ff,zz=np.meshgrid(f,z); D,_,_,o=mapa(Vm,F,'lado',5.); l=am(D,o,ff,zz); r['L']=(ff,l,zz); r['R']=(ff,-l,zz)
    l=LM-(np.arange(1216)+.5)/S; ff,ll=np.meshgrid(f,l); D,_,_,o=mapa(Vm,F,'topo',5.); r['T']=(ff,ll,am(D,o,ff,abs(ll)))
    zz,ll=np.meshgrid((np.arange(1000)+.5)/S,l)
    for k,n,s in (('F','frente',-1),('B','tras',1)):
        D,_,_,o=mapa(Vm,F,n,5.); e=-1 if n=='frente' else 1
        import vista; e=vista.VS[n][0][1]; r[k]=(am(D,o,abs(ll)*e,zz)*(1 if s<0 else -1),ll,zz)
    return r
class Tela:
    def __init__(s,pos): s.p=pos; s.c={k:np.zeros(v[0].shape+(3,),'f4') for k,v in pos.items()}
    def base(s,cor): [v.__setitem__(slice(None),cor) for v in s.c.values()]
    def _poe(s,cor,m,onde): 
        for k,v in s.c.items():
            f,l,z=s.p[k]; a=m(f,l,z,k)
            if onde is not None: a=a*onde(f,l,z)
            v+=(np.array(cor,'f4')-v)*np.clip(a,0,1)[...,None]
    def zona(s,cor,g): s._poe(cor,lambda f,l,z,k:g(f,l,z),None)
    def poli(s,cor,pts,eixo='fz',onde=None,vistas=None,suave=0):
        """eixo fz: desenho visto de lado; fl: visto de cima (l sem sinal); lz: visto de frente"""
        pts=np.array(pts,float); q=640*2; lo=pts.min(0)-.03; hi=pts.max(0)+.03; w,h=(np.ceil((hi-lo)*q)).astype(int); im=Image.new('L',(w,h)); ImageDraw.Draw(im).polygon([tuple(x) for x in ((pts-lo)*q)],fill=255); M=gf(np.asarray(im,'f4')/255,1.1+suave*q)
        def m(f,l,z,k):
            if vistas and k not in vistas: return 0*f
            a,b={'fz':(f,z),'fl':(f,abs(l)),'lz':(abs(l),z)}[eixo]; return mc(M,[(b-lo[1])*q-.5,(a-lo[0])*q-.5],order=1,mode='constant')
        s._poe(cor,m,onde)
    def faixa(s,cor,pts,larg,**k):
        P=np.array(pts,float); d=np.gradient(P,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]; n=np.c_[-d[:,1],d[:,0]]*larg/2; s.poli(cor,np.r_[P+n,(P-n)[::-1]],**k)
    def texto(s,cor,t,f,z,alt,borda=None,esp=.02,incl=0,vistas='LR',fonte=FN):
        ft=ImageFont.truetype(fonte,600); b=ft.getbbox(t); q=(b[3]-b[1])/alt; e=int(esp*q); im=Image.new('L',(b[2]-b[0]+4*e,b[3]-b[1]+4*e)); d=ImageDraw.Draw(im); d.text((2*e-b[0],2*e-b[1]),t,font=ft,fill=255); A=np.asarray(im,'f4')/255; i2=Image.new('L',im.size); ImageDraw.Draw(i2).text((2*e-b[0],2*e-b[1]),t,font=ft,fill=255,stroke_width=e); B=np.asarray(i2,'f4')/255; h,w=A.shape
        for M,c in ((B,borda),(A,cor)):
            if c is None: continue
            M=gf(M,q/S*.5)
            s._poe(c,lambda f_,l_,z_,k:0*f_ if k not in vistas else mc(M,[h/2-(z_-z)*q,w/2+(f_-f)*q*(-1 if k=='L' else 1)],order=1,mode='constant'),None)
    def imagem(s):
        I=np.zeros((H,W,3),'f4')
        for k,(x,y) in ORG.items(): v=s.c[k]; h,w=v.shape[:2]; h=min(h,H-y); w=min(w,W-x); I[y:y+h,x:x+w]=v[:h,:w]
        return Image.fromarray(np.clip(I,0,255).astype('u1'))
def mais(a,b,g=.004): return np.clip((a-b)/g+.5,0,1)          # borda macia
def placa_num(t,arq,cor=(16,16,18),fundo=(240,240,238),topo=(40,70,110)):
    im=Image.new('RGBA',(832,896),fundo+(255,)); d=ImageDraw.Draw(im); d.rectangle([0,0,832,150],fill=topo+(255,)); d.rectangle([0,770,832,896],fill=topo+(255,)); n='/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'; k=560
    while True:
        ft=ImageFont.truetype(n,k); b=ft.getbbox(t)
        if b[2]-b[0]<740 and b[3]-b[1]<540: break
        k-=8
    d.text((416-(b[0]+b[2])/2,460-(b[1]+b[3])/2),t,font=ft,fill=cor+(255,)); im.save(arq)
def para_num(t,arq,cor=(255,255,255),vazado=True):
    k=900
    while True:
        ft=ImageFont.truetype(FN,k); b=ft.getbbox(t)
        if b[2]-b[0]<1180 and b[3]-b[1]<720: break
        k-=10
    m=Image.new('L',(1280,800)); o=(640-(b[0]+b[2])/2,400-(b[1]+b[3])/2); d=ImageDraw.Draw(m); d.text(o,t,font=ft,fill=255,stroke_width=34)
    if vazado: d.text(o,t,font=ft,fill=0)
    im=Image.new('RGBA',(1280,800),cor+(0,)); im.putalpha(m); im.save(arq)
CARRO={}
def carro(nome,**k):
    def g(fn): CARRO[nome]=(fn,k); return fn
    return g
esp=lambda cor,zm=.875:(lambda t:t.zona(cor,lambda f,l,z:(abs(l)>.80)*(z>zm)*(f>-1.05)*(f<-.35)*1.))
@carro('polo',num='117',faixa=(14,14,16),vidro=(150,235,235))
def _(t): t.base((203,220,22))
@carro('onix-hatch',num='55',faixa=(238,238,240),vidro=(255,255,255))
def _(t):
    br,az,mar,vm=(236,238,241),(24,48,196),(14,14,40),(226,32,34); t.base(br)
    t.poli(az,[(.60,.665),(.25,.735),(-.20,.775),(-.80,.735),(-1.95,.70),(-2.12,.84),(-2.15,.90),(-.60,.86),(-.50,.92),(-.48,1.05),(.60,1.05)],onde=lambda f,l,z:mais(abs(l),.52-.06*np.clip(f/.6,0,1)))
    vz=np.array([(-1.42,.0),(-1.70,.25),(-2.19,.72),(-2.29,.95),(-2.42,1.27),(-2.52,1.5)]); vz=np.r_[[vz[0]*(1-u)+vz[1]*u for u in (0,.5)],[vz[1]*(1-u)+vz[2]*u for u in (0,.33,.66,.9)],vz[2:3]*.5+vz[3:4]*.5,vz[3:]]
    t.poli(mar,[(-1.55,.05),(-1.95,.50),(-2.30,.50),(-2.30,.05)],onde=lambda f,l,z:mais(abs(l),.5))
    t.faixa(az,vz,.40); t.faixa(mar,vz,.28); t.faixa(vm,vz,.115)
    t.texto((150,152,160),'55',-.97,.47,.32,borda=(12,12,16),esp=.014); esp((14,14,16))(t)
@carro('onix-sedan',num='12',faixa=(235,235,238),vidro=(255,255,255))
def _(t):
    br,cz,vm,pt=(238,240,243),(150,164,184),(222,26,32),(13,13,16); t.base(pt)
    def z(d,c): t.poli(c,[(1.2,.715-d),(.45,.715-d),(.05,.70-d),(-.20,.63-d),(-.36,.50-d*.9),(-.60+d*.6,.265-d),(-2.17-d*.6,.265-d),(-2.36-d,.53),(-2.62-d,.87),(-2.86-d,1.1),(-3.02-d,1.6),(1.2,1.6)])
    z(.085,vm); z(.0,cz); z(-.045,br); esp(pt)(t)
@carro('etios',num='02',faixa=(238,238,240),vidro=(255,255,255))
def _(t):
    lj,vd,pt,br=(243,116,18),(44,205,38),(16,16,18),(240,241,242); t.base(vd)
    sob=[(-3.5,1.03),(-2.32,.89),(-1.44,.755),(-.30,.52)]; inf=[(-.30,.09),(-1.40,.30),(-2.20,.515),(-3.5,.88)]
    t.poli(pt,[(a,b+.017) for a,b in sob]+[]+[(a,b-.017) for a,b in inf]); t.poli(lj,sob+[]+inf)
    fr=[(-.62,1.10),(-.38,.93),(-.16,.80),(.0,.69),(.08,.55),(.08,.05),(1.2,.05),(1.2,1.1)]; t.poli(pt,fr,onde=None); t.poli(lj,[(a+.025 if a<1 else a,b) for a,b in fr])
    t.zona(vd,lambda f,l,z:mais(f,.45)*mais(.205,z)); t.zona(br,lambda f,l,z:mais(z,1.325-.03*np.clip(-f-2.2,0,1))*mais(f,-3.0)*mais(-.55,f)); esp(vd)(t)
@carro('ka',num='01',faixa=(236,238,242),vidro=(255,255,255),cheio=1)
def _(t):
    br,az,vm=(238,240,243),(36,58,168),(196,26,40); t.base(br); lat=lambda f,l,z:mais(abs(l),.60)
    q=lambda P:[(-.34+(f+.34)*1.42 if f<-.34 else f,z) for f,z in P]
    t.poli(az,q([(-.10,.90),(-.12,.66),(-.36,.46),(-.62,.42),(-1.62,1.02),(-1.3,1.0)]),onde=lat)
    t.poli(vm,q([(-.33,.42),(-.36,.10),(-.62,.10),(-1.98,.93),(-1.70,.99),(-.62,.42)]),onde=lat); t.faixa(br,q([(-.36,.27),(-.60,.27),(-1.9,1.04)]),.022,onde=lat)
    t.faixa(vm,q([(-.86,.10),(-2.02,.80)]),.045,onde=lat); t.poli(az,q([(-1.12,.05),(-2.30,.80),(-2.9,.80),(-2.9,.05)]),onde=lat)
    t.zona((14,16,34),lambda f,l,z:mais(z,1.0)*mais(1.40,z)*mais(abs(l),.47)*mais(f,-2.52))
@carro('celta-2p',num='29',faixa=(238,238,240),vidro=(255,255,255))
def _(t):
    ci,lj,pt=(146,170,196),(240,92,24),(24,30,48); t.base(ci)
    t.zona(lj,lambda f,l,z:mais(z,1.27-.05*np.clip(-f-1.6,0,1))*mais(f,-3.0)); t.zona(lj,lambda f,l,z:mais(z,.95)*mais(abs(l),.47)*mais(f,-2.62-.0*z)*mais(-.62,f))
    ov=lambda e:[(-1.12-e,0),(-1.12-e,.37-e),(-1.24-e,.47-e),(-2.30+e,.45-e),(-2.42+e,.36-e),(-2.42+e,0)]
    t.poli(pt,ov(-.02),eixo='fl',onde=lambda f,l,z:mais(z,1.15)); t.poli(ci,ov(0),eixo='fl',onde=lambda f,l,z:mais(z,1.15))
    vz=[(-.36,.12),(-.70,.28),(-1.40,.46),(-2.10,.70),(-2.62,.93),(-2.9,1.06)]; t.faixa(lj,vz,.085); t.faixa((240,240,242),[(a,b-.055) for a,b in vz],.02)
    t.texto((242,242,244),'29',-.92,.60,.24,borda=lj,esp=.018); esp(pt,.79)(t)
@carro('corsa-2p',num='125',faixa=(236,238,242),vidro=(255,255,255),cheio=1)
def _(t):
    br,pt,lj,am=(239,240,241),(17,17,19),(236,78,40),(246,190,70); t.base(br); t.zona(pt,lambda f,l,z:mais(f,.34)*mais(.545,z)); esp(pt,.79)(t)
    for a,b,c in ((0,.17,lj),(.035,.055,am),(.115,.135,am)): t.zona(c,lambda f,l,z,a=a,b=b:mais(z,.70)*mais(1.05,z)*mais(f+.33*abs(l)**2.2,-.10+a)*mais(-.10+b,f+.33*abs(l)**2.2)*mais(.60,abs(l)))
def faz(c,V,F,num=None):
    fn,k=CARRO[c]; d=os.path.join(AQ,'num',c); os.makedirs(d,exist_ok=True); t=Tela(posicoes(V,F)); fn(t); t.imagem().save(d+'/pintura.png'); n=num or k['num']; para_num(n,d+'/numero_parabrisa.png',k['vidro'],not k.get('cheio')); placa_num(n,d+'/numero_lado.png'); Image.new('RGB',(64,16),k['faixa']).save(d+'/faixa_parabrisa.png'); return d
