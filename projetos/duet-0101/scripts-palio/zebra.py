from rend import *
import ver3d as v
c=carro()
# faixas de reflexo: mostram ondulação na lataria
def zeb(n,w=1000,h=560):
    p,a,f=V[n]; M,K=ver3d.olha(p,a,f,w,h); g={}
    for (no,m),L in c.g.items(): g[(no,m)]=L
    return g,M,K,w,h
import types
src=open('/home/claude/eckertsim/tools/carros/ver3d.py').read().replace("k, cor_, alfa[m], Z","k, np.where((m==0)[:,None], (.5+.5*np.sign(np.sin(14*np.arcsin(np.clip(r[:,2],-1,1)))))[:,None]*np.ones(3), cor_), alfa[m], Z")
z=types.ModuleType('z'); exec(src,z.__dict__)
out=[]
for n in sys.argv[1].split(','):
    g,M,K,w,h=zeb(n); g={**{k:x for k,x in g.items() if k[1]=='livery'},**{k:x for k,x in g.items() if k[1]!='livery'}}; out.append(z.desenha(g,M,K,w,h,cinza))
Image.fromarray(np.vstack(out)).save('/root/w/z.jpg',quality=85)
