import numpy as np
def _p(x,y): x=np.asarray(x,float); y=np.asarray(y,float); return x,y.reshape(len(x),-1),y.shape[1:]
def CubicSpline(x,y):      # sem no nas pontas, como o scipy
    x,y,sh=_p(x,y); n=len(x); h=np.diff(x); d=np.diff(y,axis=0)/h[:,None]; A=np.zeros((n,n)); b=np.zeros_like(y)
    if n<4: raise ValueError('poucos pontos')
    for i in range(1,n-1): A[i,i-1]=h[i]; A[i,i]=2*(h[i-1]+h[i]); A[i,i+1]=h[i-1]; b[i]=3*(h[i]*d[i-1]+h[i-1]*d[i])
    D=x[2]-x[0]; A[0,0]=h[1]; A[0,1]=D; b[0]=((h[0]+2*D)*h[1]*d[0]+h[0]**2*d[1])/D
    D=x[-1]-x[-3]; A[-1,-1]=h[-2]; A[-1,-2]=D; b[-1]=(h[-1]**2*d[-2]+(2*D+h[-1])*h[-2]*d[-1])/D
    return _m(x,y,np.linalg.solve(A,b),sh)
def _m(x,y,m,sh):
    def f(q):
        q=np.asarray(q,float); s=q.shape; q=q.ravel(); i=np.clip(np.searchsorted(x,q,side='right')-1,0,len(x)-2); h=(x[i+1]-x[i])[:,None]; t=((q-x[i])[:,None])/h
        return ((2*t**3-3*t**2+1)*y[i]+(t**3-2*t**2+t)*h*m[i]+(3*t**2-2*t**3)*y[i+1]+(t**3-t**2)*h*m[i+1]).reshape(s+sh)
    return f
def PchipInterpolator(x,y):
    x,y,sh=_p(x,y); h=np.diff(x)[:,None]; d=np.diff(y,axis=0)/h; m=np.zeros_like(y)
    if len(x)==2: m[:]=d[0]; return _m(x,y,m,sh)
    a=2*h[1:]+h[:-1]; b=h[1:]+2*h[:-1]; ok=d[:-1]*d[1:]>0
    with np.errstate(all='ignore'): m[1:-1]=np.where(ok,(a+b)/(a/d[:-1]+b/d[1:]),0)
    def e(h0,h1,d0,d1): r=((2*h0+h1)*d0-h0*d1)/(h0+h1); r=np.where(np.sign(r)!=np.sign(d0),0,r); return np.where((np.sign(d0)!=np.sign(d1))&(abs(r)>3*abs(d0)),3*d0,r)
    m[0]=e(h[0],h[1],d[0],d[1]); m[-1]=e(h[-1],h[-2],d[-1],d[-2]); return _m(x,y,m,sh)
