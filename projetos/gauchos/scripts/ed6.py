p='/home/user/eck/tools/tripo/varrida.py';s=open(p).read()
s+='''

def tapa(V, F, caixa):
    """Fecha com leque os furos da casca cujo contorno cabe inteiro na caixa (f0, f1, |l|0, |l|1, z0, z1)."""
    from collections import defaultdict
    U, inv = np.unique(np.round(V, 2), axis=0, return_inverse=True); inv = inv.ravel(); G = inv[F]; E = np.r_[G[:, :2], G[:, 1:], G[:, [2, 0]]]; ch = {}
    for a, b in E.tolist(): ch[(a, b)] = 1
    pr = defaultdict(list); [pr[b].append(a) for a, b in ch if (b, a) not in ch]; novo, nv, usado = [], [], set(); k0 = len(V); f0, f1, l0, l1, z0, z1 = caixa
    for p0 in list(pr):
        if p0 in usado: continue
        L, p = [p0], p0
        while pr[p]:
            q = pr[p][0]; 
            if q == p0 or q in usado or len(L) > 4000: break
            L.append(q); usado.add(q); p = q
        P = U[L]; a = abs(P[:, 1])
        if len(L) > 2 and pr[p] and pr[p][0] == p0 and P[:, 0].min() > f0 and P[:, 0].max() < f1 and a.min() > l0 and a.max() < l1 and P[:, 2].min() > z0 and P[:, 2].max() < z1:
            c = P.mean(0); n = k0+len(nv); nv += [*P, c]; m = len(L); novo += [(n+i, n+(i+1) % m, n+m) for i in range(m)]; print('tapa furo de', m, 'pontos em', c.round())
    return (np.r_[V, nv], np.r_[F, novo]) if novo else (V, F)
'''
open(p,'w').write(s)
p='/home/user/eck/tools/tripo/carros/ajr_limpa.py';s=open(p).read()
def r(a,b):
    global s
    assert a in s,a[:70];s=s.replace(a,b)
r("for q, a, b, r in (('luz do numero'","V, F = derrete(V, F, L, [(s*a, b) for a, b in ((790, 140), (790, 222), (990, 222), (990, 140))], 60, 12, 'coto do bico'); \n    for q, a, b, r in (('luz do numero'")
r("mx = lambda *a: np.maximum.reduce(a); bico =","""qx = np.linspace(FA, FB, 60); O = np.c_[qx, np.full(60, 540.), zt(qx)-10]; q, ir, _ = R.intersects_location(O, np.broadcast_to([0, -1., 0], O.shape), multiple_hits=False); d = np.interp(qx, qx[ir], q[:, 1])-L_(qx, zt(qx)-10)
from scipy.ndimage import median_filter, gaussian_filter1d; d = gaussian_filter1d(median_filter(d, 9), 2.); print('quina do bico', d.round()[::6]); L0_ = L_; L_ = lambda f, z: L0_(f, z)+np.interp(f, qx, d)*np.clip((z-ZB)/(zt(f)-9-ZB), 0, 1)**2.5
mx = lambda *a: np.maximum.reduce(a); bico =""")
r("np.savez(D+'forma.npz', V=V, F=F)","V, F = tapa(V, F, (-3000, -2350, 480, 760, 420, 760)); np.savez(D+'forma.npz', V=V, F=F)")
open(p,'w').write(s)
p='/home/user/eck/tools/tripo/carros/ajr.py';s=open(p).read()
r(".0012+.004*(1-(l/.066)**2)",".0012+.013*(1-(l/.066)**2)")
open(p,'w').write(s)
