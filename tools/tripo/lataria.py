"""Limpeza da casca que o Tripo entrega para os carros de corrida gauchos (MR18, AJR, GT40 P2). Tudo em mm, eixos f (frente), l (esquerda), z.
Ordem de uso: abre -> encaixa -> metade -> tira_rodas -> assenta/janela -> espelha -> pinta -> salva. Cada <carro>_limpa.py so traz os contornos lidos nas fotos."""
import numpy as np, trimesh, shapely, tintas as T
from shapely.geometry import Polygon
from scipy.optimize import least_squares
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components


def normal(V, F): n = np.cross(V[F[:, 1]]-V[F[:, 0]], V[F[:, 2]]-V[F[:, 0]]); return n/np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]


def normal_ponto(V, F):
    n = np.cross(V[F[:, 1]]-V[F[:, 0]], V[F[:, 2]]-V[F[:, 0]]); N = np.zeros_like(V); [np.add.at(N, F[:, i], n) for i in range(3)]; return N/np.maximum(np.linalg.norm(N, axis=1), 1e-12)[:, None]


def usa(V, F): u, i = np.unique(F, return_inverse=True); return V[u], i.reshape(-1, 3)


def raios(V, F): return trimesh.ray.ray_pyembree.RayMeshIntersector(trimesh.Trimesh(V, F, process=False))


def abre(D, comp=4500):
    p = np.load(D+'p.npy').astype(float); F = np.load(D+'f.npy').astype(int); V = np.stack([p[:, 0], -p[:, 2], p[:, 1]], 1); V -= [0, (V[:, 1].max()+V[:, 1].min())/2, V[:, 2].min()]; return V*comp, F


def _eixo(V, F, c, lmin):
    N = normal(V, F); m = V[F].mean(1); c = np.array(c, float)
    for tol in (.12, .06, .03):                          # banda de rodagem: normal radial, na distancia certa do centro
        d = m[:, [0, 2]]-c[:2]; r = np.hypot(*d.T); k = (abs(r-c[2]) < tol*c[2]) & (abs(N[:, 1]) < .3) & ((N[:, [0, 2]]*d).sum(1)/np.maximum(r, 1) > .97) & (abs(m[:, 1]) > lmin); q = m[k]
        c = least_squares(lambda w: np.hypot(q[:, 0]-w[0], q[:, 2]-w[1])-w[2], c, loss='soft_l1', f_scale=4).x
    return c, np.percentile(abs(q[:, 1]), [3, 97]), k.sum()


def encaixa(V, F, chute, raio, lmin=560):
    """Arfagem pelos dois eixos e escala pelo raio medio do pneu (raio, mm). chute = {'F': (f, z, r), 'R': ...} na escala crua. Devolve V com a origem no chao sob o eixo dianteiro e as medidas."""
    for v in range(2):
        e = {}
        for s in (1, -1):
            k = V[F].mean(1)[:, 1]*s > 0
            for n in 'FR': e[n, s] = _eixo(V, F[k], chute[n], lmin); print(n, s, e[n, s][0].round(1), e[n, s][1].round(), e[n, s][2])
        f, r = [(e[n, 1][0]+e[n, -1][0])/2 for n in 'FR']
        if v == 0:
            a = np.arctan2((f[1]-f[2])-(r[1]-r[2]), f[0]-r[0]); R = np.array([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]]); k = raio/((f[2]+r[2])/2); V = (V-[f[0], 0, f[1]])@R.T*k+[0, 0, raio]; wb = (f[0]-r[0])*k; chute = {'F': (0, raio, raio), 'R': (-wb, raio, raio)}; lmin *= k; print('arfagem', np.degrees(a).round(2), 'escala', k.round(4))
    wb = f[0]-r[0]; V[:, 0] -= f[0]; print('entre-eixos', round(wb), 'caixa', V.min(0).round(), V.max(0).round()); return V, dict(wb=wb, rf=f[2], rr=r[2], zf=f[1], zr=r[1], bf={s: e['F', s][1] for s in (1, -1)}, br={s: e['R', s][1] for s in (1, -1)})


def metade(V, F, lado, meio=0.):
    """Fica com um lado do carro (1 esquerdo, -1 direito), sempre devolvido como o direito (l < 0)."""
    V = V-[0, meio, 0]
    if lado > 0: V = V*[1, -1, 1]; F = F[:, ::-1]
    V, F, _, _ = T.solda(V, F); return T.plano(V, F, -V[:, 1])[:2]


def rodas_de(M, lado): return [(0., M['rf'], M['zf'], M['bf'][lado]), (-M['wb'], M['rr'], M['zr'], M['br'][lado])]


def tira_rodas(V, F, R, folga=16., fundo=30., resto=0.):
    """Tira roda e pneu fundidos e deixa o teto do para-lama, levantado ate folga do pneu. R = [(f, raio, z, banda)]. resto: apaga chapa solta sob a roda abaixo dessa altura."""
    for x, r, z, b in R: V, F = risca(V, F, np.maximum(np.hypot(V[:, 0]-x, V[:, 2]-z)-r-9, b[0]-fundo+V[:, 1]))
    m = V[F].mean(1); n = normal(V, F); mata = np.zeros(len(F), bool); teto = np.zeros(len(F), bool); ry = raios(V, F)
    for x, r, z, b in R:
        d = m-[x, 0, z]; d[:, 1] = 0; q = np.linalg.norm(d, axis=1); d /= np.maximum(q, 1e-9)[:, None]; k = (q < r+9) & (-m[:, 1] > b[0]-fundo); mata |= k
        c = np.where(k & (q > r-45) & (d[:, 2] > .12) & ((d*n).sum(1) > .3))[0]; c = c[~ry.intersects_any(m[c]+d[c]*4, d[c])]; teto[c] = True; print('teto do para-lama', len(c))
        if resto: mata |= (abs(m[:, 0]-x) < r*1.15) & (-m[:, 1] > b[0]-60) & (m[:, 2] < resto)
    F = F[~mata | teto]; V, F = usa(V, F); V, F = ilhas(V, F, 400)
    for x, r, z, b in R:
        a, h = V[:, 0]-x, V[:, 2]-z; q = np.hypot(a, h); k = (-V[:, 1] > b[0]-fundo-60) & (h > 0) & (q < r+folga); g = np.clip(h/(.35*r), 0, 1)*np.clip((-V[:, 1]-b[0]+fundo+60)/50, 0, 1); t = 1+(np.where(k, r+folga, q)/np.maximum(q, 1e-9)-1)*g; V[:, 0], V[:, 2] = x+a*t, z+h*t
    return V, F


def ilhas(V, F, minimo):
    E = np.r_[F[:, :2], F[:, 1:]]; k = connected_components(coo_matrix((np.ones(len(E)), (E[:, 0], E[:, 1])), (len(V),)*2), False)[1]; n = np.bincount(k[F[:, 0]], minlength=k.max()+1); print('ilhas', sorted(n)[::-1][:8]); return usa(V, F[n[k[F[:, 0]]] > minimo])


def apaga(V, F, *caixas):
    """caixas: (f0, f1, l0, l1, z0, z1) com |l|."""
    m = V[F].mean(1); k = np.zeros(len(F), bool)
    for a, b, c, d, e, f in caixas: k |= (m[:, 0] > a) & (m[:, 0] < b) & (abs(m[:, 1]) > c) & (abs(m[:, 1]) < d) & (m[:, 2] > e) & (m[:, 2] < f)
    return usa(V, F[~k])


LADO = ((0, 0, 0), (1, 0, 0), (0, 0, 1)); CIMA = ((0, 0, 0), (0, -1, 0), (1, 0, 0)); FRENTE = ((0, 0, 0), (0, 1, 0), (0, 0, 1)); TRAS = ((0, 0, 0), (0, -1, 0), (0, 0, 1))      # LADO: visto do lado direito; x = f, y = z.  CIMA: x = -l, y = f


def eixos(v): o, e, u = [np.asarray(x, float) for x in v]; e /= np.linalg.norm(e); u = u/np.linalg.norm(u); return o, e, u, np.cross(e, u)


def contorno(P, canto=0.): p = Polygon(P); return p.buffer(-canto).buffer(canto, 12) if canto else p


def sinal(p, x, y):
    """Distancia ate o contorno, negativa por dentro."""
    if not len(x): return np.zeros(0)
    q = shapely.points(x, y); d = shapely.distance(p.exterior, q); return np.where(shapely.contains(p, q), -d, d)


class Folha:
    """Polinomio profundidade(x, y) ajustado ao que se ve de uma vista. par: so potencias pares de x (peca simetrica)."""
    def __init__(s, x, y, d, grau, par=False, volta=20, escala=8.):
        s.c = (0. if par else x.mean(), y.mean(), max(abs(x-(0 if par else x.mean())).max(), 1), max(abs(y-y.mean()).max(), 1)); s.e = [(i, j) for i in range(0, grau+1, 2 if par else 1) for j in range(grau+1-i)]; w = np.ones(len(x)); A = s.base(x, y)
        for _ in range(volta): s.k = np.linalg.lstsq(A*w[:, None], d*w, rcond=None)[0]; r = d-A@s.k; w = 1/(1+(r/escala)**2)
        s.desvio = np.percentile(abs(r), [50, 90])
    def base(s, x, y): a, b = (x-s.c[0])/s.c[2], (y-s.c[1])/s.c[3]; return np.stack([a**i*b**j for i, j in s.e], 1)
    def __call__(s, x, y): return s.base(np.asarray(x, float), np.asarray(y, float))@s.k


def assenta(V, F, vista, P, grau=3, faixa=40., prof=60., par=False, canto=0., ref=None, nome='', escala=8.):
    """Troca a superficie dentro do contorno (e, sumindo, ate faixa mm fora) por uma folha lisa. Serve para restos, rebites, limpador, ondas. ref: contorno de onde ler a forma, se for outro."""
    o, e, u, n = eixos(vista); p = contorno(P, canto); x, y, d = (V-o)@e, (V-o)@u, (V-o)@n; a, b, c, g = p.buffer(faixa+1).bounds; k = np.where((x > a) & (x < c) & (y > b) & (y < g))[0]; s = sinal(p, x[k], y[k]); k, s = k[s < faixa], s[s < faixa]
    O = V[k]+n*(6000-d[k])[:, None]; R = raios(V, F); lo, ir, _ = R.intersects_location(O, np.broadcast_to(-n, O.shape), multiple_hits=False); ve = np.full(len(k), -1e9); ve[ir] = (lo-o)@n; v = abs(ve-d[k]) < 3
    if ref is not None: v &= shapely.contains(contorno(ref), shapely.points(x[k], y[k]))
    fo = Folha(x[k][v], y[k][v], d[k][v], grau, par, escala=escala); al = fo(x[k], y[k]); w = np.clip((faixa-s)/(faixa*.7), 0, 1); w = w*w*(3-2*w); m = abs(al-d[k]) < prof; V = V.copy(); V[k[m]] += n*((al-d[k])*w)[m][:, None]; c = np.zeros(len(V), bool); c[k[m & (w > .9)]] = True; F = F[~(c[F].all(1) & (normal(V, F)@n < .15))]; print('assenta', nome, len(k), 'desvio', fo.desvio.round(1)); return V, F, fo


def janela(V, F, vista, P, grau=4, faixa=45., prof=60., par=False, canto=35., aro=20., alt=2.5, nome='', escala=8.):
    """Vidro novo: assenta a lataria em volta, abre o buraco e devolve a chapa (V, F, 1 = aro escuro) apoiada na mesma folha."""
    import bpy; from mathutils.geometry import delaunay_2d_cdt
    V, F, fo = assenta(V, F, vista, P, grau, faixa, prof, par, canto, nome='vidro '+nome, escala=escala); o, e, u, n = eixos(vista); p = contorno(P, canto); x, y, d = (V-o)@e, (V-o)@u, (V-o)@n; s = np.full(len(V), 1e9); a, b, c, g = p.bounds; k = np.where((x > a) & (x < c) & (y > b) & (y < g))[0]; k = k[abs(d[k]-fo(x[k], y[k])) < prof]; s[k] = sinal(p, x[k], y[k]); V, F = usa(V, F[~(s[F] < -aro*.45).all(1)])
    f_, d_ = p.buffer(aro*.4), p.buffer(-aro*.6); r = lambda q, h: np.array([q.exterior.interpolate(t).coords[0] for t in np.arange(0, q.exterior.length, h)]); A, B = r(f_, 12), r(d_, 12); a, b, c, g = d_.bounds; X, Y = [w.ravel() for w in np.meshgrid(np.arange(a, c, 22), np.arange(b, g, 22))]; k = shapely.contains(d_.buffer(-10), shapely.points(X, Y)); pts = np.r_[A, B, np.c_[X, Y][k]]; na, nb = len(A), len(B)
    q, _, t, *_ = delaunay_2d_cdt([tuple(w) for w in pts], [(i, (i+1) % na) for i in range(na)]+[(na+i, na+(i+1) % nb) for i in range(nb)], [], 0, 1e-4); q = np.array([tuple(w) for w in q]); t = np.array(t); m = q[t].mean(1); k = shapely.contains(f_, shapely.points(m)); t, m = t[k], m[k]; D3 = o+q[:, :1]*e+q[:, 1:]*u+n*(fo(q[:, 0], q[:, 1])+alt)[:, None]; nn = normal(D3, t); t = np.where(((nn@n) < 0)[:, None], t[:, ::-1], t); return V, F, (D3, t, (~shapely.contains(d_, shapely.points(m))).astype(int))


def espelha_chapa(c): V, F, m = c; return V*[1, -1, 1], F[:, ::-1], m


def risca(V, F, s, *extra):
    """Parte os triangulos na linha s = 0 (um numero por ponto), sem tirar nada: a borda de uma cor ou de um corte fica exata. extra: colunas por face que acompanham."""
    s = s.copy(); s[abs(s) < .25] = .25; S = s[F] > 0; k = S.sum(1); m = np.where((k > 0) & (k < 3))[0]
    if not len(m): return (V, F, *extra)
    f = F[m]; q = S[m]; um = q.sum(1) == 1; so = np.where(um[:, None], q, ~q).argmax(1); f = np.take_along_axis(f, (so[:, None]+[0, 1, 2]) % 3, 1); E = np.concatenate([f[:, [0, 1]], f[:, [0, 2]]]); u, inv, _ = T.arestas(np.sort(E, 1)); t = (s[u[:, 0]]/(s[u[:, 0]]-s[u[:, 1]]))[:, None]; n = len(V); V = np.r_[V, V[u[:, 0]]*(1-t)+V[u[:, 1]]*t]; a, b = n+inv[:len(m)], n+inv[len(m):]
    keep = np.ones(len(F), bool); keep[m] = False; return (V, np.r_[F[keep], np.c_[f[:, 0], a, b], np.c_[a, f[:, 1], f[:, 2]], np.c_[a, f[:, 2], b]], *[np.r_[x[keep], x[m], x[m], x[m]] for x in extra])


def pinta(V, F, regras, fundo=30., fino=14.):
    """Pinta por contorno. regras, na ordem: (vista, cor, contorno[, cores que pode trocar[, minimo de N.n]]) ou (funcao de V que da negativo por dentro, cor[, cores]). A malha e partida na linha de cada contorno. O que se diz de um lado vale para o outro. Devolve V, F, cor por face."""
    L = []
    for r in regras:
        if callable(r[0]): L.append((r[0], r[1], None, None, r[2] if len(r) > 2 else None, 0)); continue
        o, e, u, n = eixos(r[0])
        for g in (1, -1):
            G = np.array([1, g, 1]); p = Polygon(r[2]).buffer(0); L.append((lambda V, G=G, p=p, o=o, e=e, u=u: _perto(p, (V*G-o)@e, (V*G-o)@u), r[1], n*G, (p, o, e*G, u*G), r[3] if len(r) > 3 else None, r[4] if len(r) > 4 else -.1))
            if abs(np.array(r[2])[:, 0].sum()) < 1 and abs(n[1]) < 1e-9: break                  # contorno ja simetrico
    for s, _, n, *_ in L:
        def quais(m): return abs(s(m)) < 25
        if n is not None: V, F = T.refina(V, F, quais, fino, voltas=4)
        V, F = risca(V, F, s(V))
    m = V[F].mean(1); N = normal(V, F); cf = np.ones(len(F), int); R = raios(V, F)
    for s, cor, n, w, so, lim in L:
        k = s(m) < 0
        if so is not None: k &= np.isin(cf, so)
        if n is not None:
            k &= N@n > lim; i = np.where(k)[0]; O = m[i]+n*6000; lo, ir, _ = R.intersects_location(O, np.broadcast_to(-n, O.shape), multiple_hits=False); d = np.full(len(i), 1e9); d[ir] = (O[ir]-lo)@n; k[i[abs(d-6000) > fundo]] = False
        cf[k] = cor
    return V, F, cf


def _perto(p, x, y):
    """Distancia ao contorno perto dele; longe, so o sinal."""
    a, b, c, d = p.bounds; s = np.full(len(x), 99.); k = np.where((x > a-40) & (x < c+40) & (y > b-40) & (y < d+40))[0]; s[k] = sinal(p, x[k], y[k]); return s


def faixa(P, larg):
    """Contorno de uma listra de largura larg ao longo da linha P."""
    from shapely.geometry import LineString
    return list(LineString(P).buffer(larg/2, cap_style=2, join_style=2).exterior.coords)


def salva(D, V, F, cl, M, chapas):
    V, F = usa(V, F); np.savez(D+'g.npz', P=V, F=F, cl=cl, wb=M['wb'], rod=[M['rf'], M['rr']], band=[M['bf'][M['lado']], M['br'][M['lado']]], **{f'{n}_{x}': a for n, c in chapas.items() for x, a in zip('vfm', c)}); print('inteiro', len(F), 'cores', np.bincount(cl))
