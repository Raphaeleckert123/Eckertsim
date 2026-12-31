"""Metalmoro JLM AJR, passo 3: junta a lataria limpa com vidros, farois, rodas, asa, espelhos, aletas, cabine e piloto. Uso: ajr.py <pasta de trabalho> <triangulos> <saida.glb>
As pecas a mao estao na escala das fotos (entre-eixos 2698) e vao para a do carro com E."""
import os, sys, math, numpy as np; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import tintas as T
from comum import *; import trimesh
D = sys.argv[1].rstrip('/')+'/'; g = np.load(D+'g.npz'); wb = float(g['wb'])/1000; E = wb/2.698; comeca(wb, .44); S = -.17; m = I.mat; CINZA = os.environ.get('CINZA')
m('livery', (.30, .31, .33) if CINZA else (.012, .012, .014), .28, .1, 1.); m('escuro', (.014, .014, .016), .40); m('laranja', (.30, .31, .33) if CINZA else (.80, .13, .010), .28, 0, 1.); m('branco', (.72, .72, .72), .25, 0, 1.); m('farol', (.16, .17, .19), .10, .6); m('lanterna', (.42, .008, .010), .22); m('cinza', (.022, .022, .024), .5); m('friso', (.010, .010, .011), .45); m('rim_prata', (.40, .40, .42), .30, .8); m('glass', (.045, .055, .065), .03, 0, 0, .50); m('dark', (.020, .020, .022), .55); m('farol_capa', (.30, .34, .38), .03, 0, 0, .16); m('metal_asa', (.42, .43, .45), .34, .7)
V, F, cor = g['P'], g['F'], g['cl']; co = corpo(V, F, cor, ['escuro', 'livery', 'laranja', 'carbon'], int(sys.argv[2])); chapas(g); R = trimesh.ray.ray_pyembree.RayMeshIntersector(trimesh.Trimesh(V, F, process=False))
def raio(o, d, k=0): q = R.intersects_location([np.array(o, float)*1000], [np.array(d, float)], multiple_hits=False)[0]; return q[0]/1000 if len(q) else np.full(3, np.nan)
def topo(f, l): return raio((f, l, 3), (0, 0, -1))[2]
for q in 'ed':                                           # dois farois redondos e a fileira de leds, onde a foto de frente mostra
    farol(g, 'farol_'+q, [(.794*E, .385*E), (.782*E, .271*E)], .050, .046, .62); X = g['farol_'+q+'_v']/1000; s = 1 if q == 'e' else -1
    for l, z in ((.779, .469), (.805, .488), (.831, .507), (.858, .522)): p = X[np.argmin((abs(X[:, 1])-l*E)**2+(X[:, 2]-z*E)**2)]; tube('led', [tuple(p+[-.045, 0, 0]), tuple(p+[-.018, 0, 0])], [.012, .017], 'cromo', 20); tube('led', [tuple(p+[-.020, 0, 0]), tuple(p+[-.014, 0, 0])], .013, 'lampada', 20)
# forro da cabine
c = V[F].mean(1); n = np.cross(V[F[:, 1]]-V[F[:, 0]], V[F[:, 2]]-V[F[:, 0]]); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]; k = (c[:, 0] > -1800) & (c[:, 0] < 60) & (abs(c[:, 1]) < 520) & (c[:, 2] > 560) & (((c-[-1000, 0, 560])*n).sum(1) > 0)
vn = np.zeros_like(V); [np.add.at(vn, F[k][:, j], n[k]) for j in range(3)]; vn /= np.maximum(np.linalg.norm(vn, axis=1), 1e-9)[:, None]; u, i = np.unique(F[k], return_inverse=True); fo = obj('forro', [tuple(p) for p in (V[u]-vn[u]*14)/1000], [tuple(t[::-1]) for t in i.reshape(-1, 3).tolist()], 'dark'); reduz(fo, .25)
# rodas e caixas
b = g['band']/1000; rf, rr = g['rod']/1000; wf, wr = b[0][1]-b[0][0], b[1][1]-b[1][0]; tf, tr = b[0].sum(), b[1].sum(); print('pneus', rf, rr, 'bitolas', tf, tr, 'larguras', wf, wr); rodas(rf, rr, tf, tr, wf, wr, .2435, ('y', 10, 1.75), .44)
for t, f, r, q in (('FL', 0, rf, b[0]), ('FR', 0, rf, b[0])): s = 1 if t[1] == 'L' else -1; tube('cubo_eixo', [(f, s*.47, r), (f, s*(q[0]+.03), r)], [.11, .15], 'dark', 24)
for t, f, r, q in (('RL', -wb, rr, b[1]), ('RR', -wb, rr, b[1])): poco(t, f, r, q[0]+.07, q[1]-.06, r+.014, .10)
antes = {o.name for o in bpy.data.objects}
# grades dos para-lamas: fundo preto e laminas
def grade(f0, f1, l0, l1, n):
    for s in (1, -1):
        fs, ls = np.linspace(f0, f1, 40), np.linspace(l0, l1, 14); z = np.array([[topo(f*E, s*l*E)/E for l in ls] for f in fs]); z = np.array([np.interp(ls, ls[~np.isnan(r)], r[~np.isnan(r)]) for r in z]); topo_ = lambda f, l: float(np.interp(f, fs, [np.interp(l, ls, r) for r in z])); W = [(f, s*l, z[i, j]+.0015) for i, f in enumerate(fs) for j, l in enumerate(ls)]; t = [(i*14+j, i*14+j+1, i*14+15+j, i*14+14+j) for i in range(39) for j in range(13)]; obj('grade_f', W, t if s < 0 else [x[::-1] for x in t], 'dark')
        for a in np.linspace(f0+.012, f1-.030, n):
            P, Q = [], []
            for l in np.linspace(l0+.004, l1-.004, 12): z0, z1 = topo_(a, l), topo_(a+.026, l); P.append((a, s*l, z0+.017)); Q.append((a+.026, s*l, z1+.003))
            k = 12; W = P+Q+[(x, y, h-.0035) for x, y, h in P+Q]; t = [(i, i+1, k+i+1, k+i) for i in range(k-1)]+[(2*k+i, 3*k+i, 3*k+i+1, 2*k+i+1) for i in range(k-1)]+[(i, 2*k+i, 2*k+i+1, i+1) for i in range(k-1)]+[(k+i, k+i+1, 3*k+i+1, 3*k+i) for i in range(k-1)]+[(0, k, 3*k, 2*k), (k-1, 3*k-1, 4*k-1, 2*k-1)]; obj('lamina', W, t if s > 0 else [x[::-1] for x in t], 'escuro', smooth=False)
grade(-.215, .225, .700, .900, 11); grade(-2.93, -2.55, .690, .900, 9)
# barbatana, asa de dois elementos pendurada por dois bracos, placas com aberturas
plate('barbatana', K.rnd([(-1.50, 1.02), (-1.56, 1.105), (-1.818, 1.053), (-2.304, 1.010), (-3.064, .935), (-3.490, .893), (-3.545, .762), (-3.640, .600), (-3.30, .580), (-2.60, .700), (-1.90, .900)], [.01, .02, .05, .1, .1, .02, .1, .02, .02, .02, .02], 6), 'l', -.029, .029, 'livery', .006)
aerofolio('asa', (-3.655, .838), (-3.935, .835), .986, .040, 'escuro', .05); aerofolio('flape', (-3.915, .872), (-4.075, .940), .986, .020, 'escuro', .05)
for s in (1, -1):
    r = sorted((s*.986, s*.996)); plate('placa_asa', K.rnd([(-3.600, .940), (-3.990, .940), (-4.055, .900), (-4.105, .360), (-4.075, .338), (-3.735, .345), (-3.700, .375)], [.03, .04, .04, .03, .03, .03, .03], 6), 'l', *r, 'escuro', .002)
    for f in (-3.79, -3.885, -3.98): tube('rasgo', [(f+.032, s*.999, .655), (f-.020, s*1.013, .665), (f-.036, s*.999, .655)], .008, 'escuro', 10)
    for f in (-3.79, -3.885, -3.98): plate('friso_placa', [(f-.003, .37), (f+.003, .37), (f+.003, .645), (f-.003, .645)], 'l', *sorted((s*.995, s*.9975)), 'cinza', .0005)
    plate('braco_asa', K.rnd([(-3.500, .570), (-3.660, .570), (-3.735, .800), (-3.780, .905), (-3.830, .945), (-3.960, .945), (-4.020, .925), (-4.010, .895), (-3.900, .872), (-3.790, .848), (-3.720, .842), (-3.715, .872), (-3.760, .935), (-3.810, .985), (-3.880, 1.000), (-3.975, .985), (-4.040, .945), (-4.030, .985), (-3.900, 1.030), (-3.780, 1.018), (-3.690, .950), (-3.610, .800)], .012, 4) if False else K.rnd([(-3.500, .570), (-3.650, .570), (-3.720, .790), (-3.745, .900), (-3.790, .945), (-3.870, .957), (-3.985, .950), (-3.985, .915), (-4.010, .915), (-4.010, .985), (-3.900, 1.003), (-3.770, .990), (-3.690, .935), (-3.625, .800)], [.01, .01, .05, .04, .03, .03, .01, .005, .005, .02, .05, .05, .06, .05], 6), 'l', *sorted((s*.126, s*.138)), 'metal_asa', .002)
    plate('presilha', [(-3.985, .915), (-4.010, .915), (-4.010, .960), (-3.985, .960)], 'l', *sorted((s*.110, s*.154)), 'metal_asa', .002)
    plate('viga_tras', [(-3.40, .420), (-3.75, .420), (-3.75, .452), (-3.40, .480)], 'l', *sorted((s*.915, s*.988)), 'metal_asa', .003)
    retrovisor(s, (-.515, .900, .800), (-.440, .845, topo(-.44*E, s*.845*E)/E), .16, .070)
    # aleta do para-lama: chapa fina que nasce na lataria e sobe para tras
    fs = np.linspace(.700, .425, 16); zs = np.interp(fs, [.425, .50, .60, .70], [.272, .212, .172, .158]); A, B = [], []
    for i, (f, z) in enumerate(zip(fs, zs)): p = raio((f*E, s*3, z*E), (0, -s, 0))/E; w = .070*np.sin(np.pi*min(1, .10+.62*i/15)); A.append((f, p[1]-s*.004, z)); B.append((f-.012, p[1]+s*w, z+.006))
    k = 16; W = A+B+[(x, y, h-.004) for x, y, h in A+B]; t = [(i, i+1, k+i+1, k+i) for i in range(k-1)]+[(2*k+i, 3*k+i, 3*k+i+1, 2*k+i+1) for i in range(k-1)]+[(k+i, k+i+1, 3*k+i+1, 3*k+i) for i in range(k-1)]+[(0, k, 3*k, 2*k), (k-1, 3*k-1, 4*k-1, 2*k-1)]; obj('aleta', W, t if s < 0 else [x[::-1] for x in t], 'escuro', smooth=False)
plate('assoalho', [(.42, .056), (-3.40, .056), (-3.40, .062), (.42, .062)], 'l', -.60, .60, 'escuro', 0)
# suspensao dianteira: dois triangulos, tirante e barra de direcao de cada lado, presos em suportes pretos no bico
def lado_bico(f, z): return raio((f*E, 0.0005, z*E), (0, 1, 0), 0)[1]/E
for s in (1, -1):
    H = {'c': (.0, .70, .455), 'b': (.0, .70, .185)}
    def pino(f, z):
        q = R.intersects_location([[f*E*1000, 3000., z*E*1000]], [[0, -1., 0]], multiple_hits=True)[0][:, 1]/1000/E; q = q[(q < .52) & (q > .05)]; return (f, s*(q.max() if len(q) else .36), z)
    for f, z, h in ((.24, .475, 'c'), (-.16, .455, 'c'), (.27, .235, 'b'), (-.17, .230, 'b')):
        p = pino(f, z); a = H[h]; b_ = (a[0]+(.045 if f > 0 else -.045), s*a[1], a[2]); tube('braco', [p, b_], .0125, 'escuro', 16); tube('suporte', [(f, p[1]-s*.02, z), (f, p[1]+s*.022, z)], .024, 'escuro', 16); tube('rotula', [(p[0], p[1]+s*.006, p[2]), (p[0], p[1]+s*.034, p[2])], .016, 'metal', 14)
    p = pino(.05, .52); tube('tirante', [p, (.0, s*.68, .215)], .011, 'escuro', 14); tube('suporte', [(p[0], p[1]-s*.02, p[2]), (p[0], p[1]+s*.022, p[2])], .026, 'escuro', 16)
    p = pino(.13, .36); tube('direcao', [p, (.115, s*.70, .35)], .0095, 'metal', 14); tube('coifa', [(p[0], p[1]-s*.02, p[2]), (p[0], p[1]+s*.05, p[2])], [.024, .016], 'escuro', 16)
escala(antes, (E, E, E))
# cabine: piso, paredes, corta-fogo, painel, banco, gaiola
for s in (1, -1): plate('parede', [(-.70, .07), (-.70, .56), (-1.60, .56), (-1.60, .07)], 'l', *sorted((s*.350, s*.362)), 'cinza', .002)
plate('piso', [(-.45, .065), (-1.62, .065), (-1.62, .080), (-.45, .080)], 'l', -.34, .34, 'cinza', .002); plate('fogo', [(-1.60, .07), (-1.615, .07), (-1.615, .92), (-1.60, .92)], 'l', -.27, .27, 'cinza', .002)
plate('painel', [(-.690, .520), (-.650, .490), (-.600, .580), (-.615, .645), (-.680, .655)], 'l', -.345, .345, 'cinza', .008)
plate('banco', [(-1.12, .10), (-1.13, .15), (-1.30, .17), (-1.50, .68), (-1.545, .68), (-1.36, .10)], 'l', S-.215, S+.215, 'dark', .02)
for s in (1, -1): plate('banco_l', [(-1.05, .10), (-1.06, .24), (-1.27, .30), (-1.40, .54), (-1.52, .56), (-1.36, .10)], 'l', S+s*.215-.012, S+s*.215+.012, 'dark', .01)
piloto((-.835, S, .600), (-1.235, .275), (-1.375, .635), (-1.325, .825), (-.885, .395), (-.500, .235), cor='suit_az', vol='vettore')
pedais(-.480, S, .215); alavanca(-.98, .06, .30); tube('coluna_f', [(-.61, S, .575), (-.707, S, .579)], .045, 'dark', 28); chaves(-.692, .08, .33, .555, .625); C.extras([('radio', -.690, 0, .580), ('luzes', -.680, S+.17, .655), ('extintor', -.86, .15, .085)])
for s in (1, -1):
    tube('gaiola', [(-1.55, s*.36, .08), (-1.55, s*.35, .62), (-1.52, s*.25, .95), (-1.50, 0, 1.03)], .019, 'cinza', 14); tube('gaiola', [(-1.50, s*.22, .985), (-1.05, s*.22, 1.015), (-.80, s*.24, .930), (-.62, s*.31, .760), (-.52, s*.35, .60)], .017, 'cinza', 14)
tube('gaiola', [(-1.55, .35, .22), (-1.52, -.24, .93)], .017, 'cinza', 12)
# lanternas: barra de led de cada lado, no vao de tras
for s in (1, -1):
    P = [raio((-6, s*y*E, .470*E), (1, 0, 0)) for y in (.60, .70, .80)]; f = float(np.nanmedian([q[0] for q in P])); print('lanterna', s, np.round(P, 3).tolist()); plate('lanterna_%d' % s, [(f-.014, .462*E), (f+.006, .462*E), (f+.006, .484*E), (f-.014, .484*E)], 'l', *sorted((s*.560*E, s*.850*E)), 'lanterna', .002)
grava(os.path.abspath(sys.argv[3]))
