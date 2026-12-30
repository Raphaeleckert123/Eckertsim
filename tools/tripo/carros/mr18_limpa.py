"""Metalmoro MR18, passos 1 e 2: nivela, poe em mm, fica com o lado direito (o da foto) e espelha, corta rodas e marca as cores. Uso: mr18_limpa.py <pasta com p.npy e f.npy do Tripo>"""
import numpy as np, sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import tintas as T
from scipy.optimize import least_squares
D = sys.argv[1].rstrip('/')+'/'; RAIO = 320.          # raio do slick de aro 18: estimado, e ele que da a escala
p = np.load(D+'p.npy').astype(float); F = np.load(D+'f.npy').astype(int); V = np.stack([p[:, 0], -p[:, 2], p[:, 1]], 1); V -= [0, (V[:, 1].max()+V[:, 1].min())/2, V[:, 2].min()]; V *= 4500
def nf(V, F): n = np.cross(V[F[:, 1]]-V[F[:, 0]], V[F[:, 2]]-V[F[:, 0]]); return n/np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]
def eixo(V, F, c):                                    # banda de rodagem: normal radial, na distancia certa do centro
    N = nf(V, F); m = V[F].mean(1); c = np.array(c, float)
    for tol in (.12, .06, .03):
        d = m[:, [0, 2]]-c[:2]; r = np.hypot(*d.T); k = (abs(r-c[2]) < tol*c[2]) & (abs(N[:, 1]) < .3) & ((N[:, [0, 2]]*d).sum(1)/r > .97) & (abs(m[:, 1]) > 560); q = m[k]
        c = least_squares(lambda w: np.hypot(q[:, 0]-w[0], q[:, 2]-w[1])-w[2], c, loss='soft_l1', f_scale=4).x
    return c, q[:, 1], k.sum()
for v in range(2):
    e = {}
    for s in (1, -1):
        k = V[F].mean(1)[:, 1]*s > 0
        for n, c in (('F', (1405, 337, 337)), ('R', (-1358, 337, 337))):
            if v: c = (e0[n][0], RAIO, RAIO)
            e[n, s] = eixo(V, F[k], c); print(n, s, e[n, s][0].round(1), np.percentile(abs(e[n, s][1]), [3, 97]).round(), e[n, s][2])
    f, r = [(e[n, 1][0]+e[n, -1][0])/2 for n in 'FR']
    if v == 0:                                        # arfagem pelos dois eixos, escala pelo pneu, origem no eixo dianteiro
        a = np.arctan2((f[1]-f[2])-(r[1]-r[2]), f[0]-r[0]); R = np.array([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]]); k = RAIO/((f[2]+r[2])/2)
        V = (V-[f[0], 0, f[1]])@R.T*k+[0, 0, RAIO]; e0 = {'F': (0,), 'R': (-(f[0]-r[0])*k,)}; print('arfagem', np.degrees(a).round(2), 'escala', k)
wb = f[0]-r[0]; V[:, 0] -= f[0]; print('entre-eixos', round(wb), 'caixa', V.min(0).round(), V.max(0).round())
V, F, _, _ = T.solda(V, F); V, F = T.plano(V, F, -V[:, 1])[:2]
m = V[F].mean(1); mata = np.zeros(len(F), bool)
for x, w, dentro in ((0, f, e['F', -1][1]), (-wb, r, e['R', -1][1])): mata |= (np.hypot(m[:, 0]-x, m[:, 2]-w[1]) < w[2]+7) & (-m[:, 1] > np.percentile(abs(dentro), 3)-30)
# o teto do para-lama encosta no pneu: fica o que ve o ceu para fora do eixo, e depois sobe para dar folga
import trimesh; ry = trimesh.ray.ray_pyembree.RayMeshIntersector(trimesh.Trimesh(V, F, process=False)); nn = nf(V, F)
for x, w in ((0, f), (-wb, r)):
    d = m-[x, 0, w[1]]; d[:, 1] = 0; q = np.linalg.norm(d, axis=1); d /= np.maximum(q, 1e-9)[:, None]; k = np.where(mata & (q > w[2]-16) & (q < w[2]+7) & (d[:, 2] > .15) & ((d*nn).sum(1) > .4))[0]; k = k[~ry.intersects_any(m[k]+d[k]*4, d[k])]; mata[k] = False; print('teto do para-lama', len(k))
F = F[~mata]; u, i = np.unique(F, return_inverse=True); V, F = V[u], i.reshape(-1, 3)
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
E = np.r_[F[:, :2], F[:, 1:]]; k = connected_components(coo_matrix((np.ones(len(E)), (E[:, 0], E[:, 1])), (len(V),)*2), False)[1]; n = np.bincount(k[F[:, 0]]); F = F[n[k[F[:, 0]]] > 400]; print('ilhas', sorted(n)[::-1][:8]); u, i = np.unique(F, return_inverse=True); V, F = V[u], i.reshape(-1, 3)
for x, w in ((0, f), (-wb, r)):
    a, b = V[:, 0]-x, V[:, 2]-w[1]; q = np.hypot(a, b); k = (V[:, 1] < -480) & (b > 0) & (q < w[2]+60); g_ = np.clip(b/(.45*w[2]), 0, 1)*np.clip((-V[:, 1]-480)/60, 0, 1); q2 = np.maximum(q, w[2]+16+(q-w[2]+16)*.6); t = 1+(np.where(k, q2, q)/np.maximum(q, 1e-9)-1)*g_; V[:, 0], V[:, 2] = x+a*t, w[1]+b*t
V, F = T.espelha(V, F)[:2]; N = np.zeros_like(V); n = nf(V, F); [np.add.at(N, F[:, i], n) for i in range(3)]; N /= np.maximum(np.linalg.norm(N, axis=1), 1e-9)[:, None]
# 0 escuro, 1 pintura, 2 vidro, 3 branco, 4 vermelho, 5 farol
f_, l, h = V.T; al = abs(l); cl = np.ones(len(V), int); g = lambda x, a, b: (x > a) & (x < b)
def liso(k, x, y, eixo, grau):                         # troca limpador, rebites e ondas do vidro por uma superficie suave
    i = np.where(k)[0]; X = np.stack([x[i]**p*y[i]**q for p in range(grau+1) for q in range(grau+1-p)], 1); w = np.ones(len(i)); d = V[i, eixo].copy()
    for _ in range(15): c = np.linalg.lstsq(X*w[:, None], d*w, rcond=None)[0]; r_ = d-X@c; w = 1/(1+(r_/3)**2)
    print('vidro', len(i), 'desvio', np.percentile(abs(r_), [50, 95]).round(1)); V[i, eixo] -= np.where(abs(r_) < 60, r_, 0)
pil = lambda z: -905+(930-z)*.47                       # coluna da frente
fora = ((V-[-1000, 0, 650])*N).sum(1) > 0
i = np.where((f_ > -400) & (f_ < -130) & (al < 240) & (h > 540) & fora)[0]; X = np.stack([(f_[i]/200)**p*(l[i]/200)**(2*q) for p in range(4) for q in range(3)], 1); w = np.ones(len(i)); d = V[i, 2].copy()      # some o motor do limpador na base do vidro
for _ in range(25): c = np.linalg.lstsq(X*w[:, None], d*w, rcond=None)[0]; r_ = d-X@c; w = 1/(1+(r_/2)**2)*np.where(r_ > 0, .3, 1)
print('limpador', len(i), np.percentile(r_, [5, 50, 95]).round(1)); V[i, 2] -= np.clip(r_, 0, None)*np.clip((240-al[i])/40, 0, 1); h = V[:, 2]
pb = (h > 662+28*(al/420)**4) & (h < 905) & (f_ > pil(h)+12) & (f_ < -330) & (al < 500) & fora; liso(pb, l/400, (h-780)/130, 0, 5); cl[pb] = 2
jan = [(-1450, 722), (-1469, 915), (-985, 915), (-865, 655), (-1312, 640)]; lat = ((V-[0, 0, 0])*N*[0, 1, 0]).sum(1) > 0; fj = ((V-[-1150, 0, 650])*N).sum(1) > 0; jl = T.dentro(jan, f_, h) & (al > 250) & (al < 560) & fj; liso(jl & (l > 0), (f_+1160)/300, (h-780)/130, 1, 4); liso(jl & (l < 0), (f_+1160)/300, (h-780)/130, 1, 4); cl[jl] = 2
cunha = (al < np.interp(f_, [-420, 560], [195, 68])) & g(f_, -345, 600) & (N[:, 2] > .15) & (h > 200) & (cl == 1); cl[cunha] = 3
chama = [(-2246, 634), (-1760, 842), (-1690, 850), (-1585, 655), (-1720, 640)]; cl[T.dentro(chama, f_, h) & (al < 640) & (abs(N[:, 1]) > .25) & lat & (cl == 1)] = 4
far = [(600, 300), (585, 440), (620, 505), (835, 465), (800, 285)]; cl[T.dentro(far, al, h) & (N[:, 0] > .25) & (f_ > 100)] = 5
cl[(h < 75) | ((h > 800) & (f_ < -2500))] = 0
cl[(f_ < -2900) & (al > 700) & g(h, 545, 800)] = 0; cl[(f_ < -3130) & (al > 700) & g(h, 545, 760)] = 4
for x, w in ((0, f), (-wb, r)): cl[(np.hypot(f_-x, h-w[1]) < w[2]+45) & (N[:, 0]*(f_-x)+N[:, 2]*(h-w[1]) < 0) & (al > 480)] = 0   # caixa de roda por dentro
np.savez(D+'g.npz', P=V, F=F, cl=cl, wb=wb, rod=[f[2], r[2]], band=[np.percentile(abs(e[n, -1][1]), [3, 97]) for n in 'FR']); print('inteiro', len(F), 'cores', np.bincount(cl))
