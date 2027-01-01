import re,sys,subprocess,numpy as np
sys.path.insert(0,'/tmp'); import mede
from concurrent.futures import ThreadPoolExecutor
T=dict(sigma=(-2,-5,-15,-27,-36,-48),mrx=(-7,-4,-4,-13,-26,-40),mrx_p3=(-9,-7,-5,-6,-16,-30),ajr=(-1.5,-7,-11,-15,-24,-37),sigma_v8=(-1,-8,-18,-30,-42,-54),vettore=(-2.5,-4,-17,-32,-44,-55),aldee=(-4,-7,-7,-7,-18,-31),spyder=(-1.2,-7,-15,-22,-30,-42),minelli=(-4,-3,-9,-20,-33,-44),techspeed=(-2,-12,-5,-21,-34,-46),turismo14=(-10,-1.5,-8,-22,-38,-50),mbr2000=(-.6,-10,-24,-38,-50,-60),tnbr=(-4,-9,-9,-5.5,-18,-33))
N={'mrx':'mrx_turbo','mrx_p3':'mrx'}; ns={};src=open('/tmp/fichas.py').read();exec(src,ns)
cs=sys.argv[1:] or list(T)
def one(c):
    a=[10**(np.array(mede.med(c,fr,1)[3])/10) for fr in (.72,.88,.97)]; return 10*np.log10(np.mean(a,0))
with ThreadPoolExecutor(4) as ex: M=list(ex.map(one,cs))
F=[60,120,250,500,1000,2000,3500,6000,10000]; bc=np.log([200,630,1400,2800,5600,10500])
p='/home/user/sim/native/src/som/motores/fichas_gases.h'; h=open(p).read()
for c,m in zip(cs,M):
    d=np.array(T[c])-m; print(c,np.round(m,1),'falta',np.round(d,1)); tag=ns['C'][N.get(c,c)][0]
    def sub(txt):
        g=re.search(r'(case %s:.*?f = \{s, [.\d]+, \{)([^}]*)(\}\};)'%tag,txt,re.S); eq=np.array([float(v) for v in g[2].split(',')]); eq=eq+.85*np.interp(np.log(F),bc,d); eq-=eq.max()-4; eq=np.clip(eq,-26,6)
        return txt[:g.start(2)]+', '.join(str(int(round(v))) for v in eq)+txt[g.end(2):]
    src=sub(src); h=sub(h)
open('/tmp/fichas.py','w').write(src); open(p,'w').write(h)
