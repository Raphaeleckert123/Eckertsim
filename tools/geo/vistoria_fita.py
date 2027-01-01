# Estica a foto aerea ao longo do eixo do jogo, com bordas, muros e brita do jogo por cima. Uso: fita.py pista [s0 s1 escala meia]
import sys,os,json,math,io,numpy as np,urllib.request
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw
sys.path.insert(0,'tools/geo'); from vistoria_pista import le
Image.MAX_IMAGE_PIXELS=None
G={'taruma':(-30.0486,-51.0190,19),'guapore':(-28.8465,-51.8525,18),'velopark':(None,None,19),'santacruz':(-29.8015,-52.4350,18)}
def base(p):
    la,lo,Z=G[p]
    if la is None:
        import re; t=open('tools/geo/velopark_tracado.py',encoding='utf-8').read(); m=re.search(r'LA0, LO0 = (-[\d.]+), (-[\d.]+)',t); la,lo=float(m[1]),float(m[2])
    return la,lo,Z
def foto(p,x,y):
    la0,lo0,Z=base(p); KX,KY=math.cos(math.radians(la0))*111320,110850.; n=256*2**Z
    u=((lo0+x/KX)+180)/360*n; v=(1-np.arcsinh(np.tan(np.radians(la0+y/KY)))/np.pi)/2*n; a,b,c,d=int(u.min()//256)-1,int(u.max()//256)+1,int(v.min()//256)-1,int(v.max()//256)+1; f=f'data/raw/mosaico_{p}.npy'
    if os.path.exists(f): a,c,M=np.load(f,allow_pickle=True)
    else:
        M=np.zeros(((d-c+1)*256,(b-a+1)*256,3),'u1'); tu=set(zip((u//256).astype(int).ravel(),(v//256).astype(int).ravel())); tu|={(i+1,j) for i,j in tu}|{(i,j+1) for i,j in tu}
        def g(q):
            for _ in range(3):
                try: return q,np.array(Image.open(io.BytesIO(urllib.request.urlopen(urllib.request.Request(f'https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{Z}/{q[1]}/{q[0]}',headers={'User-Agent':'track-research/1.0'}),timeout=20).read())).convert('RGB'))
                except Exception: pass
            return q,None
        with ThreadPoolExecutor(8) as ex:
            for q,i in ex.map(g,tu):
                if i is not None and 0<=q[0]-a<M.shape[1]//256 and 0<=q[1]-c<M.shape[0]//256: M[(q[1]-c)*256:(q[1]-c+1)*256,(q[0]-a)*256:(q[0]-a+1)*256]=i
        o=np.empty(3,object); o[0],o[1],o[2]=a,c,M; np.save(f,o,allow_pickle=True)
    U=u-a*256-.5; V=v-c*256-.5; i=np.clip(U.astype(int),0,M.shape[1]-2); j=np.clip(V.astype(int),0,M.shape[0]-2); fu=(U-i)[...,None]; fv=(V-j)[...,None]; M=M.astype('f4') if M.size<2e8 else M
    return np.clip(M[j,i]*(1-fu)*(1-fv)+M[j,i+1]*fu*(1-fv)+M[j+1,i]*(1-fu)*fv+M[j+1,i+1]*fu*fv,0,255).astype('u1')
def faz(p,s0=0,s1=None,esc=4,meia=32,fila=400,out=None,linhas=True):
    t=le(f'game/pistas/{p}/{p}.trk'); org=json.load(open(f'game/pistas/{p}/{p}_org.json')); c=t['c']; L=t['n']*t['ds']; s1=s1 or L; X,Y=c[:,0]+org[0],c[:,1]+org[1]
    d=lambda a:(np.roll(a,-1)-np.roll(a,1)); tx,ty=d(X),d(Y); h=np.hypot(tx,ty); nx,ny=-ty/h,tx/h; S=np.arange(0,s1-s0,1/esc)+s0; I=lambda a:np.interp(S%L,t['s'],a); lt=np.arange(meia,-meia,-1/esc)
    N=np.hypot(I(nx),I(ny)); PX=I(X)[None]+lt[:,None]*(I(nx)/N)[None]; PY=I(Y)[None]+lt[:,None]*(I(ny)/N)[None]
    # mosaico cobre a volta toda
    if not os.path.exists(f'data/raw/mosaico_{p}.npy'): w=np.arange(-60,61,15)[None]; foto(p,X[:,None]+nx[:,None]*w,Y[:,None]+ny[:,None]*w)
    F=foto(p,PX,PY); im=Image.fromarray(F); g=ImageDraw.Draw(im); yy=lambda v:(meia-v)*esc; R=[]
    if linhas:
        e,i,wd,we=I(c[:,2]),I(c[:,3]),I(t['l'][:,2]),I(t['l'][:,3]); xs=np.arange(len(S))
        for v,cor in((e,(255,255,0)),(i,(255,255,0)),(e-wd,(255,40,40)),(i+we,(0,220,255))): 
            q=[(a,b) for a,b in zip(xs,yy(v))]; [g.line(q[k:k+2],fill=cor) for k in range(0,len(q)-1) if abs(q[k][1]-q[k+1][1])<6*esc]
        for lado,ed,sg,cm in((0,e,-1,8),(1,i,1,9)):
            z=I(t['l'][:,cm-2]); [g.point((a,yy(ed[a]+sg*1.0)),fill=(255,0,255)) for a in xs if z[a]>.01]
        if t['k'] is not None:
            K=t['k'][(np.round(S/t['ds']).astype(int))%t['n']]; 
            for a in xs[::3]:
                b=t['lat'][K[a]==2]; [g.point((a,yy(v)),fill=(255,140,0)) for v in b if abs(v)<meia]
    W=int(fila*esc); H=im.height; nf=int(np.ceil(im.width/W)); o=Image.new('RGB',(W,nf*(H+14))); g=ImageDraw.Draw(o)
    for k in range(nf):
        o.paste(im.crop((k*W,0,min((k+1)*W,im.width),H)),(0,k*(H+14)+14)); [g.text((a*esc,k*(H+14)+1),f'{s0+k*fila+a:.0f}',fill=(255,255,255)) for a in range(0,int(fila),25)]
    out=out or f'build/shots/fita_{p}.jpg'; o.save(out,quality=88); print(p,L,o.size,out)
if __name__=='__main__':
    a=sys.argv; faz(a[1],*(float(v) for v in a[2:4]),**({'esc':float(a[4])} if len(a)>4 else {}),**({'meia':int(a[5])} if len(a)>5 else {}),**({'fila':float(a[3])-float(a[2])} if len(a)>4 else {}),**({'out':a[6]} if len(a)>6 else {}))
