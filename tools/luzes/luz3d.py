"""Farol e lanterna com volume, no lugar da luz chapada: abre a lataria pelo contorno, poe caixa funda, cubas, lampadas, divisas e lente por cima.
Trabalha no quadro da peca: u para o lado, v para cima, w para fora da lataria (m). Medidas em mm so no contorno e nas posicoes."""
import numpy as np, shapely
from scipy.spatial import Delaunay
from shapely.geometry import Polygon, LineString

MAT = {  # nome: cor, metal, aspereza, alfa, verniz, brilho. Nomes que o jogo procura: lampada (centro do farol); lanterna e red_light acendem com o freio, por isso sao a caneca e a lampada, e a lente por cima so tinge: acesa, a luz aparece redonda e funda em vez de uma mancha
    'lente': ((.80, .84, .88), 0, .03, .12), 'lente_re': ((.80, .82, .84), 0, .05, .22), 'lanterna_lente': ((.62, .006, .010), 0, .05, .34), 'ambar': ((.90, .30, .012), 0, .05, .36),
    'refletor': ((.80, .81, .83), 1, .16), 'farol_fundo': ((.018, .019, .021), .1, .38), 'farol_cinza': ((.16, .165, .175), .7, .34), 'farol_mold': ((.010, .010, .011), 0, .45), 'lampada': ((.95, .95, .93), 0, .2, 1, 0, (.35, .35, .34)), 'bulbo': ((.80, .80, .78), 0, .12), 'bulbo_ambar': ((.95, .42, .05), 0, .15),
    'led_posicao': ((.95, .95, .93), 0, .2, 1, 0, (.35, .35, .34)), 'lanterna_fundo': ((.55, .022, .024), .8, .22), 'lanterna': ((.62, .024, .026), .75, .20), 'red_light': ((.85, .10, .08), .1, .2), 'refletor_ambar': ((.62, .25, .04), .6, .22), 'lente_fume': ((.05, .055, .06), 0, .03, .35)}


def macia(pts, n=10, cantos=()):
    """Catmull-Rom fechada pelos pontos (mm); cantos: indices que ficam vivos. Devolve poligono em m."""
    P = np.array(pts, float)/1000; N = len(P); out = []; cantos = {c % N for c in cantos}
    for i in range(N):
        a, b = P[i], P[(i+1) % N]; p0 = 2*a-b if i in cantos else P[i-1]; p3 = 2*b-a if (i+1) % N in cantos else P[(i+2) % N]; t = np.linspace(0, 1, n, endpoint=False)[:, None]; L = np.linalg.norm(b-a); m0 = (b-p0)*L/(np.linalg.norm(b-a)+np.linalg.norm(a-p0)+1e-12); m1 = (p3-a)*L/(np.linalg.norm(b-a)+np.linalg.norm(p3-b)+1e-12)
        out.append((2*t**3-3*t**2+1)*a+(t**3-2*t**2+t)*m0+(3*t**2-2*t**3)*b+(t**3-t**2)*m1)
    return Polygon(np.vstack(out)).buffer(0)


def ret(u0, v0, u1, v1, r=6): return shapely.box(u0/1000+r/1000, v0/1000+r/1000, u1/1000-r/1000, v1/1000-r/1000).buffer(r/1000, quad_segs=6)
def roda(u, v, r): return shapely.Point(u/1000, v/1000).buffer(r/1000, quad_segs=10)


def anel(p, passo=.004):
    c = np.array(p.exterior.coords)[:-1]; c = c if shapely.is_ccw(p.exterior) else c[::-1]; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.vstack([c, c[:1]]), axis=0), axis=1))]; n = max(12, int(L[-1]/passo)); t = np.linspace(0, L[-1], n, endpoint=False); q = np.vstack([c, c[:1]]); return np.stack([np.interp(t, L, q[:, k]) for k in (0, 1)], 1)


def fora(c): d = np.roll(c, -1, 0)-np.roll(c, 1, 0); n = np.c_[d[:, 1], -d[:, 0]]; return n/(np.linalg.norm(n, axis=1)[:, None]+1e-15)


class Luz:
    def __init__(s, g, no, o, N, lado, contorno, U=None, folga=.14):
        """o, N: centro e normal da peca no lado esquerdo (+x); lado -1 espelha. contorno: poligono em m no quadro (u, v)."""
        e = np.array([lado, 1, 1.]); N = np.array(N, float); N /= np.linalg.norm(N); U = np.cross((0, 1, 0), N) if U is None else np.array(U, float); U = U-N*(U@N); U /= np.linalg.norm(U); U *= np.sign(U[0]) or 1; V = np.cross(N, U); V *= np.sign(V[1])
        s.g, s.no, s.o, s.B, s.c, s.e = g, no, np.array(o)*e, np.stack([U*e, V*e, N*e]), contorno, e; s.pc = [(q, g.le(q)) for q in g.pecas(lambda n, m: True) if q[0] in no]; x0, y0, x1, y1 = contorno.bounds; s.T = []; s.meta = []
        for q, d in s.pc:
            L = s.loc(d['a']['POSITION']); t = L[d['f']]; k = np.where((t[..., 0].max(1) > x0-.05) & (t[..., 0].min(1) < x1+.05) & (t[..., 1].max(1) > y0-.05) & (t[..., 1].min(1) < y1+.05) & (abs(t[..., 2]).min(1) < folga))[0]; s.T.append(t[k]); s.meta += [(q, d, k)]
        s.casca = np.concatenate(s.T); n = np.cross(s.casca[:, 1]-s.casca[:, 0], s.casca[:, 2]-s.casca[:, 0]); s.cn = n/(np.linalg.norm(n, axis=1)[:, None]+1e-15); s.sai = {}
    def loc(s, P): return (P-s.o)@s.B.T
    def mun(s, L): return L@s.B+s.o
    def raio(s, c, teto=.06):
        """Altura da lataria em cada ponto (u, v), olhando de fora."""
        t = s.casca; a, b, d = t[:, 0, :2], t[:, 1, :2], t[:, 2, :2]; k = (abs(s.cn[:, 2]) > .12); a, b, d, w = a[k], b[k], d[k], t[k][:, :, 2]; D = (b[:, 1]-d[:, 1])*(a[:, 0]-d[:, 0])+(d[:, 0]-b[:, 0])*(a[:, 1]-d[:, 1])+1e-18; h = np.full(len(c), np.nan)
        for i, p in enumerate(c):
            l0 = ((b[:, 1]-d[:, 1])*(p[0]-d[:, 0])+(d[:, 0]-b[:, 0])*(p[1]-d[:, 1]))/D; l1 = ((d[:, 1]-a[:, 1])*(p[0]-d[:, 0])+(a[:, 0]-d[:, 0])*(p[1]-d[:, 1]))/D; m = (l0 > -1e-6) & (l1 > -1e-6) & (l0+l1 < 1+1e-6)
            if m.any(): z = l0[m]*w[m, 0]+l1[m]*w[m, 1]+(1-l0[m]-l1[m])*w[m, 2]; z = z[z < teto]; h[i] = z.max() if len(z) else np.nan
        return h
    def plana(s): s.h = lambda Q: np.zeros(len(np.atleast_2d(Q))); s.hn = lambda Q: np.tile([0., 0, 1], (len(Q), 1)); return s
    def forma(s, de=.004, ate=.016, liso=2e-4, dentro=False):
        """Folha lisa que continua a lataria em volta por cima do buraco (placa fina)."""
        Q = np.vstack([anel(s.c.buffer(d), .010) for d in ((de, (de+ate)/2, ate) if not dentro else (-.004, 0, .004))]); h = s.raio(Q); k = ~np.isnan(h); Q, h = Q[k], h[k]
        for _ in range(3):
            n = len(Q); K = s.tps(Q, Q)+np.eye(n)*liso; A = np.c_[np.ones(n), Q]; w = np.linalg.solve(np.block([[K, A], [A.T, np.zeros((3, 3))]]), np.r_[h, 0, 0, 0]); s.q, s.w = Q, w; r = abs(s.h(Q)-h); k = r < max(.0025, np.percentile(r, 90))
            if k.all(): break
            Q, h = Q[k], h[k]
        b = s.raio(anel(s.c)); return float(np.nanmax(abs(s.h(anel(s.c))-b)))
    @staticmethod
    def tps(A, B): d = ((A[:, None]-B[None])**2).sum(2); return .5*d*np.log(d+1e-14)
    def h(s, Q): Q = np.atleast_2d(Q); return s.tps(Q, s.q)@s.w[:-3]+np.c_[np.ones(len(Q)), Q]@s.w[-3:]
    def hn(s, Q): e = 1e-3; n = np.c_[-(s.h(Q+[e, 0])-s.h(Q-[e, 0]))/(2*e), -(s.h(Q+[0, e])-s.h(Q-[0, e]))/(2*e), np.ones(len(Q))]; return n/np.linalg.norm(n, axis=1)[:, None]
    # ---- lataria
    def corta(s, fundo=.03, alto=.03, pol=None, de=None):
        """Abre o buraco: tira a lataria dentro do contorno, com corte exato na linha."""
        pol = s.c if pol is None else pol; shapely.prepare(pol); import mapbox_earcut as me
        for (q, d, k), t in zip(s.meta, s.T):
            if de and s.g.nome(q[3]) not in de: continue
            a = shapely.polygons(t[..., :2]); w = t[..., 2].mean(1)-s.h(t[..., :2].mean(1)); pega = (w > -fundo) & (w < alto) & shapely.intersects(pol, a) & (shapely.area(a) > 1e-12)
            if not pega.any(): continue
            d['sujo'] = True; tira = k[pega]; todo = shapely.contains(pol, a) & pega; Fn, novos = [], {x: [] for x in d['a']}; n0 = len(d['a']['POSITION'])
            for i in np.where(pega & ~todo)[0]:
                f = d['f'][k[i]]; r = a[i].difference(pol)
                for x in getattr(r, 'geoms', [r]):
                    if x.geom_type != 'Polygon' or x.area < 1e-11: continue
                    v = np.array(x.exterior.coords)[:-1]; aneis = [len(v)]
                    for y in x.interiors: y = np.array(y.coords)[:-1]; v = np.vstack([v, y]); aneis.append(len(v))
                    T = me.triangulate_float64(v, np.array(aneis, np.uint32)).reshape(-1, 3).astype(int); p = t[i][:, :2]; M = np.linalg.inv(np.c_[p, np.ones(3)].T); l = (M@np.c_[v, np.ones(len(v))].T).T; c = p[1]-p[0]; z = p[2]-p[0]; sg = np.sign(c[0]*z[1]-c[1]*z[0]); u = v[T]; c, z = u[:, 1]-u[:, 0], u[:, 2]-u[:, 0]; T[np.sign(c[:, 0]*z[:, 1]-c[:, 1]*z[:, 0]) != sg] = T[np.sign(c[:, 0]*z[:, 1]-c[:, 1]*z[:, 0]) != sg][:, ::-1]
                    Fn.append(T+n0); n0 += len(v); [novos[y].append(l@d['a'][y][f]) for y in novos]
            m = np.ones(len(d['f']), bool); m[tira] = False; d['f'] = np.vstack([d['f'][m]]+Fn); d['a'] = {y: np.vstack([d['a'][y]]+novos[y]) for y in novos}
    def troca(s, de, para, margem=.02):
        """Sobras da luz antiga em volta do contorno viram lataria. de: nomes; para: nome do material que ja existe no carro."""
        m = next(i for i, x in enumerate(s.g.j['materials']) if x['name'].split('.')[0] == para); reg = s.c.buffer(margem)
        for q, d in [(q, s.g.le(q)) for q in s.g.pecas(lambda n, x: x in de) if q[0] in s.no]:
            L = s.loc(d['a']['POSITION'])[d['f']].mean(1); k = shapely.contains_xy(reg, L[:, 0], L[:, 1]) & (abs(L[:, 2]) < .12)
            if k.any(): s.g.nova(q[0], m, d['a']['POSITION'], d['a']['NORMAL'], d['f'][k]); n = s.g.mem[q[1], len(s.g.j['meshes'][q[1]]['primitives'])-1]; n['a'] = {x: y.copy() for x, y in d['a'].items()}; d['f'] = d['f'][~k]; d['sujo'] = True
    # ---- pecas novas
    def poe(s, mat, L, N, F):
        L, N, F = np.asarray(L, float), np.asarray(N, float), np.asarray(F, int).reshape(-1, 3); g = np.cross(L[F[:, 1]]-L[F[:, 0]], L[F[:, 2]]-L[F[:, 0]]); k = np.linalg.norm(g, axis=1) > 1e-12; F, g = F[k], g[k]; v = (g*N[F].sum(1)).sum(1) < 0; F = F.copy(); F[v] = F[v][:, ::-1]
        if np.linalg.det(s.B) < 0: F = F[:, ::-1]
        s.sai.setdefault(mat, []).append((s.mun(L), N@s.B, F))
    def faixa(s, mat, linhas, normais, fecha=True):
        P = np.array(linhas); a, m = P.shape[:2]; j = np.arange(m if fecha else m-1); k = (j+1) % m; s.poe(mat, P.reshape(-1, 3), np.array(normais).reshape(-1, 3), np.vstack([np.vstack([np.c_[i*m+j, i*m+k, (i+1)*m+k], np.c_[i*m+j, (i+1)*m+k, (i+1)*m+j]]) for i in range(a-1)]))
    def chapa(s, mat, pol, off, bojo=0., passo=.012):
        """Folha paralela a lataria, off m para fora; bojo: quanto o meio sobe."""
        for p in getattr(pol, 'geoms', [pol]):
            if p.is_empty: continue
            an = [anel(p, .005)]+[anel(Polygon(i), .004) for i in p.interiors]; x0, y0, x1, y1 = p.bounds; X, Y = [a.ravel() for a in np.meshgrid(np.arange(x0, x1, passo), np.arange(y0, y1, passo))]; k = shapely.contains_xy(p.buffer(-.004), X, Y); Q = np.vstack(an+[np.c_[X, Y][k]]); F = Delaunay(Q).simplices; F = F[shapely.contains_xy(p.buffer(1e-5), *Q[F].mean(1).T)]
            b = bojo*np.clip(shapely.distance(p.exterior, shapely.points(Q))/.03, 0, 1)**.6 if bojo else 0; s.poe(mat, np.c_[Q, s.h(Q)+off+b], s.hn(Q), F)
    def parede(s, mat, pol, de, ate, aperta=.0, dentro=True):
        c = anel(pol, .006); n = fora(c); c2 = c-n*aperta; z = np.zeros((len(c), 1)); g = -1 if dentro else 1; s.faixa(mat, [np.c_[c, s.h(c)+de], np.c_[c2, s.h(c)+ate]], [np.c_[n*g, z]]*2)
    def moldura(s, mat, pol=None, r=.0035, desce=.008, casca=True, off=0.):
        """Borracha redonda em volta, pousada na lataria de verdade: esconde o corte."""
        pol = s.c if pol is None else pol; c = anel(pol, .005); n = fora(c); H = s.h(c)
        if casca: b = s.raio(c+n*r*.5); b = np.where(np.isnan(b) | (abs(b-H) > .012), H, b); b = np.median([np.roll(b, i) for i in range(-3, 4)], 0); H = np.mean([np.roll(b, i) for i in range(-2, 3)], 0)
        H = H+off; z = np.zeros(len(c)); l = [np.c_[c+n*r, H-.004]]; m = [np.c_[n, z]]
        for t in np.linspace(0, np.pi, 6): l.append(np.c_[c+n*r*np.cos(t), H+r*.75*np.sin(t)]); m.append(np.c_[n*np.cos(t), z+np.sin(t)])
        l.append(np.c_[c-n*r, H-desce]); m.append(np.c_[-n, z]); s.faixa(mat, l, m)
    def escamas(s, mat, pol, off, passo=.009, alto=.0025, passo_v=None):
        """Fundo facetado: piramides baixas que quebram o reflexo."""
        x0, y0, x1, y1 = pol.bounds; pv = passo_v or passo; P, N, F = [], [], []
        for x in np.arange(x0, x1, passo):
            for y in np.arange(y0, y1, pv):
                r = shapely.box(x, y, x+passo, y+pv).intersection(pol)
                if r.is_empty or r.geom_type != 'Polygon' or r.area < passo*pv*.12: continue
                c = np.array(r.exterior.coords)[:-1]; m = c.mean(0); q = np.vstack([np.c_[c, s.h(c)+off], np.c_[m[None], s.h(m[None])+off+alto]])
                for i in range(len(c)): t = q[[i, (i+1) % len(c), len(c)]]; n = np.cross(t[1]-t[0], t[2]-t[0]); n = n/(np.linalg.norm(n)+1e-15); n = n if n[2] > 0 else -n; k = len(P); P += list(t); N += [n]*3; F.append((k, k+1, k+2))
        s.poe(mat, P, N, F)
    def gira(s, mat, perfil, C, A, n=28):
        """Solido de revolucao em volta de A (no quadro da peca): perfil = [(ao longo de A, raio)], normal para a esquerda do perfil."""
        A = np.array(A, float); A /= np.linalg.norm(A); x = np.cross(A, (0, 1, 0) if abs(A[1]) < .9 else (1, 0, 0)); x /= np.linalg.norm(x); y = np.cross(A, x); t = np.linspace(0, 2*np.pi, n, endpoint=False); D = np.cos(t)[:, None]*x+np.sin(t)[:, None]*y; p = np.array(perfil, float)/1000; d = np.gradient(p, axis=0); m = np.c_[-d[:, 1], d[:, 0]]; m /= np.linalg.norm(m, axis=1)[:, None]+1e-15
        s.faixa(mat, [np.array(C)+A*a+D*r for a, r in p], [A*b[0]+D*b[1] for b in m])
    def eixo(s, d): return np.array(d, float)*s.e@s.B.T                 # direcao do carro (x para fora, y para cima, z para tras) -> quadro
    def cuba(s, u, v, r, off, A, foco=.55, ref='refletor', lamp='lampada', aro='refletor', corpo='farol_fundo', n=28, bulbo=.30, manga=18):
        """Caneca com refletor em parabola, lampada no foco, aro e corpo. off: altura da boca (m, negativo = para dentro). r em mm."""
        A = np.array(A, float); A /= np.linalg.norm(A); q = np.array([[u, v]])/1000; B = np.array([u/1000, v/1000, s.h(q)[0]+off]); f = foco*r; t = np.linspace(.0, 1, 7); pr = (r*r)/(4*f)
        s.gira(ref, [(-pr+(r*x)**2/(4*f), max(r*x, .01)) for x in t][::-1], B, A, n); s.gira(aro, [(0, r), (1.2, r+.6), (1.2, r+1.8), (0, r+2.6)][::-1], B, A, n); s.gira(corpo, [(0, r+2.6), (-manga, r+2.6)][::-1], B, A, n)
        b = r*bulbo; z = -pr+f*.55; s.gira(lamp, [(z+b*1.15*np.sin(x), max(b*np.cos(x), .01)) for x in np.linspace(-.25, np.pi/2, 6)][::-1], B, A, max(12, n//2)); s.gira('refletor', [(-pr, b*.75), (z, b*.9)][::-1], B, A, max(12, n//2))
    def led(s, u, v, r, off, A, mat='lampada', n=12):
        A = np.array(A, float); q = np.array([[u, v]])/1000; s.gira(mat, [(r*.7*np.sin(x), max(r*np.cos(x), .01)) for x in np.linspace(0, np.pi/2, 4)][::-1], [u/1000, v/1000, s.h(q)[0]+off], A, n)
    def redonda(s, r, leds=0, prof=20, aro=5, frente=0.):
        """Lanterna redonda de para-choque: carcaca, caneca vermelha, lampada e lente com aneis de prisma."""
        C = [0, 0, frente]; A = [0, 0, 1.]; f = r*r/(4*prof)/r; s.gira('farol_mold', [(-prof, r+aro), (-1, r+aro), (1.2, r+aro*.75), (2, r+aro*.35), (1.2, r), (-3, r-.5)], C, A, 40); s.cuba(0, 0, r-1, frente-.003, A, f, 'lanterna', 'red_light', 'lanterna_fundo', 'farol_mold', 36, .24, prof)
        s.gira('lanterna_fundo', [(-prof*.75, r*.50), (-4, r*.50), (-3, r*.47), (-prof*.75, r*.47)], C, A, 32); x = np.r_[.01, r*.15, np.arange(r*.28, r*.94, 1.6), r*.96, r-.3]; z = 1+6*(1-(x/r)**2)+.9*np.cos(2*np.pi*(x-r*.28)/6.4)*(x > r*.27)*(x < r*.95); s.gira('lanterna_lente', list(zip(z, x))[::-1], C, A, 40)
        for i in range(leds): a = 2*np.pi*i/leds; s.led(r*.66*np.cos(a), r*.66*np.sin(a), 4.2, frente-.003-(prof*(1-.66**2))/1000+.002, A, 'red_light', 8)
    def fecha(s):
        t = 0
        for m, l in s.sai.items():
            k = np.cumsum([0]+[len(a) for a, _, _ in l]); F = np.vstack([f+k[i] for i, (_, _, f) in enumerate(l)]); t += len(F); s.g.nova(s.no[0], s.g.material(m, *MAT[m]), np.vstack([a for a, _, _ in l]), np.vstack([b for _, b, _ in l]), F)
        return t
