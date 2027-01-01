# Vistoria numerica de uma .trk: lista o que um carro sentiria ou veria de errado, por s
import sys,struct,numpy as np
def le(p):
    b=open(p,'rb').read(); n,m=struct.unpack_from('<2i',b,4); ds,o0,do=struct.unpack_from('<3f',b,12); x=struct.unpack_from('<8f',b,48); o=80
    c=np.frombuffer(b,'<f4',4*n,o).reshape(n,4).astype(float); o+=16*n; z=np.frombuffer(b,'<f4',n*m,o).reshape(n,m).astype(float); o+=4*n*m
    l=np.frombuffer(b,'<f4',12*n,o).reshape(n,12).astype(float); o+=48*n; k=np.frombuffer(b,'u1',n*m,o).reshape(n,m) if x[5]>0 else None
    return dict(n=n,m=m,ds=ds,o0=o0,do=do,x=x,c=c,z=z,l=l,k=k,lat=o0+do*np.arange(m),s=np.arange(n)*ds)
def suave(a,w):
    w=max(1,int(w)); k=np.hanning(w+2)[1:-1]; k/=k.sum(); h=len(k)//2; return np.convolve(np.r_[a[-h:],a,a[:len(k)-1-h]],k,'valid')
def faixas(s,ok,val,junta=12):
    i=np.flatnonzero(ok); R=[]
    for q in i:
        if R and s[q]-s[R[-1][1]]<=junta: R[-1][1]=q
        else: R.append([q,q])
    return [(s[a],s[b],val[a:b+1][np.argmax(abs(val[a:b+1]))]) for a,b in R]
if __name__=='__main__':
    for P in sys.argv[1:]:
        t=le(f'game/pistas/{P}/{P}.trk'); c,z,l,s,ds,lat,n=t['c'],t['z'],t['l'],t['s'],t['ds'],t['lat'],t['n']; print(f"\n##### {P}: {n*ds:.0f} m, passo {ds:.2f}, faixa {lat[0]:.0f}..{lat[-1]:.0f} a cada {t['do']:.2f}, cab {[round(v,2) for v in t['x']]}")
        X,Y=c[:,0],c[:,1]; ext,inn=c[:,2],c[:,3]; d=lambda a:(np.roll(a,-1)-np.roll(a,1))/(2*ds); tx,ty=d(X),d(Y); h=np.unwrap(np.arctan2(ty,tx)); dh=(np.roll(h,-1)-np.roll(h,1)); dh=(dh+np.pi)%(2*np.pi)-np.pi; k=dh/(2*ds); ks=suave(k,10/ds)
        L=lambda q:np.array([np.interp(q[i],lat,z[i]) for i in range(n)])
        zc=L(np.zeros(n)); ze=L(ext+.3); zd=L(inn-.3); W=inn-ext; inc=(zd-ze)/(W-.6)*100
        gr=suave(d(zc),6/ds)*100; az=suave(d(d(zc)),6/ds)
        def diz(nome,ok,v,f='{:.2f}',mx=14):
            F=faixas(s,ok,v); F=sorted(sorted(F,key=lambda q:-abs(q[2]))[:mx]); print(f'-- {nome} ({len(faixas(s,ok,v))}):',' '.join(f"{a:.0f}-{b:.0f}[{f.format(w)}]" for a,b,w in F) or 'nada')
        print(f"largura {W.min():.1f}..{W.max():.1f} media {W.mean():.1f} | aclive {gr.min():.1f}..{gr.max():.1f}% | desnivel {zc.max()-zc.min():.1f} | inclinacao {inc.min():.1f}..{inc.max():.1f}% | emenda z {zc[0]-zc[-1]:.3f} larg {W[0]-W[-1]:.2f}")
        v=np.minimum(66,np.sqrt(13/np.maximum(abs(suave(ks,30/ds)),1e-4))); ga=az*v*v/9.81
        diz('largura muda rapido (m por 10 m)',abs(np.roll(W,-int(10/ds))-W)>1.6,np.roll(W,-int(10/ds))-W)
        diz('lombada/vala a velocidade (g)',abs(ga)>.30,ga); diz('inclinacao contra a curva (%)',(abs(ks)>1/250)&(inc*np.sign(ks)>.8),inc)
        di=suave(d(inc),6/ds)*10; diz('inclinacao gira rapido (%/10m)',abs(di)>1.6,di)
        # curvatura que serpenteia: sinal troca em trecho curto
        sg=np.sign(np.where(abs(ks)>1/900,ks,0)); nz=[i for i in range(n) if sg[i]]; tr=[i for a,i in zip(nz,nz[1:]) if sg[a]!=sg[i]]; print('-- trocas de curvatura:',len(tr),[int(s[i]) for i in tr])
        dk=abs(np.roll(ks,-int(6/ds))-ks); diz('curvatura pula (1/m em 6 m)',dk>.018,dk,'{:.3f}')
        for nome,ed,sn,cm,cz,cl in(('D',ext,-1,2,6,8),('E',inn,1,3,7,9)):
            w=l[:,cm]; diz(f'muro {nome} a menos de 1 m da borda',w<1.,w); diz(f'muro {nome} salta (m em 1 passo)',abs(np.roll(w,-1)-w)>1.2,np.roll(w,-1)-w,mx=20)
            hz=l[:,cz]; diz(f'zebra {nome} alta (m)',hz>.09,hz); diz(f'zebra {nome} nasce de repente',abs(np.roll(hz,-1)-hz)>.03,np.roll(hz,-1)-hz,'{:.3f}')
            for q,nq in((1.0,'1 m fora'),(4.,'4 m fora')):
                dz=L(ed+sn*q)-L(ed-sn*.1)-0*hz; diz(f'chao {nome} {nq} vs borda (m)',(abs(dz)>(.16 if q<2 else .7))&(w>q+.3),dz)
            zz=L(ed+sn*np.minimum(w-.3,3)); g2=abs(np.roll(zz,-1)-zz); diz(f'degrau ao longo, 3 m fora {nome}',g2>.25,g2)
        # asfalto com classe errada dentro da pista
        if t['k'] is not None:
            r=np.zeros(n)
            for i in range(n): q=(lat>ext[i]+.4)&(lat<inn[i]-.4); r[i]=(t['k'][i][q]!=1).sum()
            diz('nao-asfalto dentro da pista (celulas)',r>0,r,'{:.0f}')
            print('classes', {int(a):int(b) for a,b in zip(*np.unique(t['k'],return_counts=True))})
