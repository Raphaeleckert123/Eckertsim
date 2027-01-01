import subprocess,sys,numpy as np
from scipy.io import wavfile
from concurrent.futures import ThreadPoolExecutor
RM=dict(mc40=7900,sigma=7900,mrx=7600,mrx_p3=7800,ajr=6900,sigma_v8=6800,vettore=7000,vettore_hayabusa=10700,aldee=8200,spyder=7000,minelli=7000,techspeed=7000,turismo14=6700,mbr2000=6900,tnbr=7300,gt40_p2=7200,mr18=7900)
B=[80,400,1000,2000,4000,8000,14000]
def med(c,fr=.88,th=1,mult=None):
    r=RM[c]*fr if fr<2 else fr; f=f'/tmp/b/{c}_{int(r)}_{th}.wav'; subprocess.run(['/tmp/b/mostra',c,f,str(r),str(th)],check=True)
    _,x=wavfile.read(f); x=x[24000:].astype(float).mean(1)/32768; w=np.hanning(len(x)); P=abs(np.fft.rfft(x*w))**2; q=np.fft.rfftfreq(len(x),1/48000)
    e=np.array([P[(q>=a)&(q<b)].sum() for a,b in zip(B,B[1:])]); s=(q>60)&(q<16000); t=P[s].sum()
    o=[10*np.log10(P[abs(q-k*r/120)<5].sum()/t+1e-9) for k in (1,2,3,4,6,8,12)]
    return c,r,20*np.log10(x.std()),10*np.log10(e/t+1e-9),(P*q)[s].sum()/t,100*P[(q>2000)&s].sum()/t,100*P[(q>1000)&s].sum()/t,o
if __name__=='__main__':
    cs=sys.argv[1:] or list(RM)
    for th in (1,0):
        print('carga',th,'| bandas 80-400-1k-2k-4k-8k-14k | centroide | >2k% | >1k% | ordens .5 1 1.5 2 3 4 6')
        with ThreadPoolExecutor(4) as ex: R=list(ex.map(lambda c:med(c,.88,th),cs))
        for c,r,l,e,ce,h,h1,o in R: print(f'{c:16s} {r:5.0f} {l:6.1f} |',' '.join(f'{v:5.0f}' for v in e),f'| {ce:5.0f} {h:4.0f} {h1:4.0f} |',' '.join(f'{v:4.0f}' for v in o))
        if th==1:
            E=np.array([np.clip(x[3],-45,0) for x in R]); 
            for i,c in enumerate(cs):
                d=np.sqrt(((E-E[i])**2).mean(1)); d[i]=99; print('   mais perto de',c,':',cs[d.argmin()],round(d.min(),1))
