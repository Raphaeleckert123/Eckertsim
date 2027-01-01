from sobre import *
import palio
def raio(c,M,K,x,y):
    R=M[:,:3]; C=-R.T@M[:,3]; d=R.T@np.array([(x-K[1])/K[0],(y-K[2])/K[0],1]); d/=np.linalg.norm(d); H=[]
    for (no,m),L in c.g.items():
        for i,(P,N,T) in enumerate(L):
            a=P[T[:,0]];e1=P[T[:,1]]-a;e2=P[T[:,2]]-a;h=np.cross(d,e2);f=(e1*h).sum(1);f=np.where(abs(f)<1e-15,1e-15,f);s=C-a;u=(s*h).sum(1)/f;q=np.cross(s,e1);v=(q@d)/f;t=(e2*q).sum(1)/f
            for k in np.where((u>=0)&(v>=0)&(u+v<=1)&(t>0))[0]: H.append((round(t[k],3),m,i,(C+d*t[k]).round(3).tolist(),N[T[k,0]].round(2).tolist()))
    return sorted(H)[:6]
if __name__=='__main__':
    c=carro()
    for n,x,y in (('55',480+int((1670-1495)*870/495),1550+int(165*870/495)),('40',int((590-495)*1000/495),1450+int((529-378)*1000/495))): print(n,x,y,*raio(c,cam(n),(K.F[0],966,1288),x,y),sep='\n')
