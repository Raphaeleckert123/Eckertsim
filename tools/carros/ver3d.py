"""Desenho rápido em C para conferir a forma, inclusive pela câmera real de cada foto."""
import ctypes, os, subprocess, tempfile
import numpy as np
SRC = r'''
#include <math.h>
#include <float.h>
/* P: x,y em pixels e z = 1/profundidade, interpolado linear na tela */
void ras(const float*P,const int*F,long nf,int w,int h,float*Z,int*I,float*U,float*V){
 for(long i=0;i<(long)w*h;i++){Z[i]=0;I[i]=-1;}
 for(long t=0;t<nf;t++){const float*a=P+3*F[3*t],*b=P+3*F[3*t+1],*c=P+3*F[3*t+2]; if(a[2]<=0||b[2]<=0||c[2]<=0)continue;
  float x0=fminf(a[0],fminf(b[0],c[0])),x1=fmaxf(a[0],fmaxf(b[0],c[0])),y0=fminf(a[1],fminf(b[1],c[1])),y1=fmaxf(a[1],fmaxf(b[1],c[1])); if(x1<0||y1<0||x0>w||y0>h)continue;
  int i0=(int)ceilf(x0-.5f),i1=(int)floorf(x1-.5f),j0=(int)ceilf(y0-.5f),j1=(int)floorf(y1-.5f); if(i0<0)i0=0;if(j0<0)j0=0;if(i1>=w)i1=w-1;if(j1>=h)j1=h-1;
  double d=(double)(b[0]-a[0])*(c[1]-a[1])-(double)(c[0]-a[0])*(b[1]-a[1]); if(fabs(d)<1e-12)continue;
  for(int j=j0;j<=j1;j++)for(int i=i0;i<=i1;i++){double x=i+.5-a[0],y=j+.5-a[1];double u=(x*(c[1]-a[1])-y*(c[0]-a[0]))/d,v=(y*(b[0]-a[0])-x*(b[1]-a[1]))/d; if(u<-1e-6||v<-1e-6||u+v>1+1e-6)continue;
   float z=a[2]+u*(b[2]-a[2])+v*(c[2]-a[2]); long k=(long)j*w+i; if(z>Z[k]){Z[k]=z;I[k]=t; float wb=u*b[2]/z,wc=v*c[2]/z; U[k]=wb;V[k]=wc;}}}}
'''
d = tempfile.mkdtemp(); open(d + '/r.c', 'w').write(SRC); subprocess.check_call(['cc', '-O3', '-shared', '-fPIC', '-o', d + '/r.so', d + '/r.c', '-lm']); LIB = ctypes.CDLL(d + '/r.so')
def ptr(a): return a.ctypes.data_as(ctypes.c_void_p)
def olha(pos, alvo, f, w, h):
    z = np.array(alvo, float) - pos; z /= np.linalg.norm(z); x = np.cross(z, (0, 0, 1.)); x /= np.linalg.norm(x); y = np.cross(z, x); R = np.array([x, y, z]); return np.c_[R, -R @ np.array(pos, float)], (f, w / 2, h / 2)
def desenha(g, M, K, w, h, cor, fundo=None, ss=2, cinza=False):
    """g = {(no, mat): [(P, N, T)]}; M 3x4 (x direita, y baixo, z frente); cor(mat) -> (rgb, metal, aspereza, alfa)."""
    Ps, Ns, Ts, Ms = [], [], [], []; mats = []; o = 0
    for (no, m), L in g.items():
        c = cor(m)
        if c is None: continue
        mats.append(c)
        for P, N, T in L: Ps.append(P); Ns.append(N); Ts.append(T + o); Ms.append(np.full(len(T), len(mats) - 1)); o += len(P)
    P, N, T, Mi = np.vstack(Ps), np.vstack(Ns), np.vstack(Ts).astype(np.int32), np.concatenate(Ms); C = -np.linalg.inv(M[:, :3]) @ M[:, 3]; f, cx, cy = K
    c = P @ M[:, :3].T + M[:, 3]; z = c[:, 2]; q = np.c_[(c[:, 0] / z * f + cx) * ss, (c[:, 1] / z * f + cy) * ss, np.where(z > .05, 1 / np.maximum(z, 1e-6), 0)].astype(np.float32); W, H = w * ss, h * ss
    img = np.zeros((H, W, 3)) + (.93 if fundo is None else 0); A = np.zeros((H, W)) if fundo is not None else None
    cores = np.array([m[0] for m in mats], float); met = np.array([m[1] for m in mats]); asp = np.array([m[2] for m in mats]); alfa = np.array([m[3] for m in mats])
    def passa(sel):
        F = np.ascontiguousarray(T[sel]); Z = np.zeros(H * W, np.float32); I = np.zeros(H * W, np.int32); U = np.zeros(H * W, np.float32); V = np.zeros(H * W, np.float32); LIB.ras(ptr(q), ptr(F), ctypes.c_long(len(F)), W, H, ptr(Z), ptr(I), ptr(U), ptr(V)); k = np.where(I >= 0)[0]; t = F[I[k]]; u, v = U[k][:, None], V[k][:, None]
        n = N[t[:, 0]] * (1 - u - v) + N[t[:, 1]] * u + N[t[:, 2]] * v; p = P[t[:, 0]] * (1 - u - v) + P[t[:, 1]] * u + P[t[:, 2]] * v; n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12; e = C - p; e /= np.linalg.norm(e, axis=1)[:, None]; s = (n * e).sum(1); n = n * np.where(s < 0, -1, 1)[:, None]; s = np.abs(s)
        m = Mi[sel][I[k]]; r = 2 * s[:, None] * n - e; ceu = lambda d, a: np.clip(.5 + d[:, 2] * (.9 - .5 * a), .12, 1.05) * (1 + .25 * np.clip(1 - np.abs(d[:, 2] - .55) / (.06 + a * .3), 0, 1)) - .28 * np.clip(.5 - d[:, 2] / (.1 + .4 * a), 0, 1) * (d[:, 2] < .05 + .2 * a)
        L = np.array([.35, .45, .82]); L = L / np.linalg.norm(L); dif = .38 + .30 * n[:, 2] + .42 * np.clip(n @ L, 0, 1); fr = .04 + .96 * (1 - s) ** 5; a = asp[m]; spec = ceu(r, a)
        b = cores[m]; cor_ = b * (dif * (1 - .75 * met[m]))[:, None] + (b * met[m][:, None] + (fr * (1 - a) * (1 - met[m]))[:, None]) * spec[:, None]; return k, cor_, alfa[m], Z
    op = alfa[Mi] >= .99; k, c1, _, Z0 = passa(op); im = img.reshape(-1, 3); im[k] = c1
    if A is not None: A.reshape(-1)[k] = 1
    if (~op).any():
        k, c2, al, Z1 = passa(~op); v = Z1[k] > Z0[k] * 1.0001; im[k[v]] = im[k[v]] * (1 - al[v][:, None]) + c2[v] * np.maximum(al[v], .25)[:, None]
        if A is not None: A.reshape(-1)[k[v]] = 1
    f2 = lambda a: a.reshape(h, ss, w, ss, -1).mean((1, 3)); img = np.clip(f2(img), 0, 1) ** (1 / 2.2)
    if fundo is None: return (img * 255).astype(np.uint8)
    a = f2(A); return ((1 - a) * fundo + a * img / np.maximum(a, 1e-3) ** .45 * 255).clip(0, 255).astype(np.uint8)
