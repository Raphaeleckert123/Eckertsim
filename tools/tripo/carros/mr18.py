"""Metalmoro MR18, passo 3: carroceria reduzida, vidros, rodas, cabine e piloto. Uso: mr18.py <pasta de trabalho> <triangulos> <saida.glb>"""
import os, sys, math, numpy as np; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import tintas as T
from comum import *
D = sys.argv[1].rstrip('/')+'/'; g = np.load(D+'g.npz'); wb = float(g['wb'])/1000; comeca(wb, .44); S = -.235   # piloto a direita, como nas fotos do 4 e do 91
V, F, cor = T.corta(g['P'], g['F'], g['cl'], 6, 40); m = I.mat; m('livery', (.010, .030, .190), .22, .15, 1.); m('escuro', (.012, .012, .014), .5); m('branco', (.72, .72, .72), .25, 0, 1.); m('vermelho', (.55, .012, .015), .25, 0, 1.); m('farol', (.16, .17, .19), .10, .6); m('lanterna', (.42, .008, .010), .22); m('cinza', (.022, .022, .024), .5)
q = V[F].mean(1); q = (cor != 2) & (abs(q[:, 1]) < 90) & (q[:, 0] > -840) & (q[:, 0] < -385) & (q[:, 2] > 648); F, cor = F[~q], cor[~q]      # braco do limpador
z = cor == 2; co = corpo(V, F[~z], cor[~z], ['escuro', 'livery', 'glass', 'branco', 'vermelho', 'farol'], int(sys.argv[2]), plana=True)
u, i = np.unique(F[z], return_inverse=True); vd = obj('vidros', [tuple(p) for p in V[u]/1000], [tuple(t) for t in i.reshape(-1, 3).tolist()], 'glass'); reduz(vd, .12)
m('friso', (.010, .010, .011), .45)
friso('friso_frente', V, F, ((-640, 0, 780), (0, 1, 0), (-.80, 0, .60)), [(0, -160), (180, -157), (300, -148), (385, -125), (412, -92), (395, 20), (345, 130), (290, 176), (180, 194), (0, 200)], 34., 3.)
# forro: a cabine vista de dentro
c = V[F].mean(1); n = np.cross(V[F[:, 1]]-V[F[:, 0]], V[F[:, 2]]-V[F[:, 0]]); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]; k = ~z & (c[:, 0] > -1750) & (c[:, 0] < -330) & (abs(c[:, 1]) < 590) & (c[:, 2] > 560) & (((c-[-1100, 0, 560])*n).sum(1) > 0)
vn = np.zeros_like(V); [np.add.at(vn, F[k][:, j], n[k]) for j in range(3)]; vn /= np.maximum(np.linalg.norm(vn, axis=1), 1e-9)[:, None]; u, i = np.unique(F[k], return_inverse=True); fo = obj('forro', [tuple(p) for p in (V[u]-vn[u]*14)/1000], [tuple(t[::-1]) for t in i.reshape(-1, 3).tolist()], 'dark'); reduz(fo, .30)
letreiro('fundo_bico', co, '\u25a0', (.118, 0, .60), .21, (0, 0, -1), (-1, 0, 0), 'vermelho'); letreiro('num_bico', co, '4', (.118, 0, .60), .15, (0, 0, -1), (-1, 0, 0), 'branco', alt=.0030)
for s in (1, -1): letreiro('num_asa_%d' % s, co, '4', (-3.25, s*.95, .652), .15, (0, -s, 0), (0, 0, 1), 'branco')
b = g['band']/1000; rf, rr = g['rod']/1000; wf, wr = b[0][1]-b[0][0], b[1][1]-b[1][0]; tf, tr = b[0].sum(), b[1].sum(); print('pneus', rf, rr, 'bitolas', tf, tr, 'larguras', wf, wr)
rodas(rf, rr, tf, tr, wf, wr, .235, ('raios', 10), b[0][0]-.10)
for t, f, r, q in (('FL', 0, rf, b[0]), ('FR', 0, rf, b[0]), ('RL', -wb, rr, b[1]), ('RR', -wb, rr, b[1])): poco(t, f, r, q[0]-.05, q[1]-.05, r+.012, .10)
# cabine: piso, paredes, parede corta-fogo, painel, banco, gaiola
for s in (1, -1): plate('parede', [(-.42, .07), (-.42, .46), (-.62, .53), (-1.62, .53), (-1.62, .07)], 'l', *sorted((s*.418, s*.430)), 'cinza', .002)
plate('piso', [(-.40, .065), (-1.62, .065), (-1.62, .080), (-.40, .080)], 'l', -.42, .42, 'cinza', .002); plate('fogo', [(-1.62, .07), (-1.635, .07), (-1.635, .80), (-1.62, .80)], 'l', -.34, .34, 'cinza', .002)
plate('painel', [(-.700, .500), (-.660, .470), (-.610, .560), (-.630, .625), (-.690, .632)], 'l', -.375, .375, 'cinza', .008)
plate('banco', [(-1.12, .10), (-1.13, .15), (-1.30, .17), (-1.50, .62), (-1.545, .62), (-1.36, .10)], 'l', S-.215, S+.215, 'dark', .02)
for s in (1, -1): plate('banco_l', [(-1.05, .10), (-1.06, .24), (-1.27, .30), (-1.40, .50), (-1.52, .52), (-1.36, .10)], 'l', S+s*.215-.012, S+s*.215+.012, 'dark', .01)
piloto((-.845, S, .585), (-1.255, .275), (-1.395, .600), (-1.345, .785), (-.900, .385), (-.520, .235), cor='suit_az', vol='vettore')
pedais(-.500, S, .215); alavanca(-.98, .02, .30); tube('coluna_f', [(-.62, S, .560), (-.717, S, .564)], .045, 'dark', 28); chaves(-.702, .08, .36, .535, .605); C.extras([('radio', -.700, -.02, .560), ('luzes', -.690, S+.17, .632), ('extintor', -.80, .24, .080)])
for s in (1, -1):
    tube('gaiola', [(-1.57, s*.38, .08), (-1.57, s*.37, .55), (-1.54, s*.26, .83), (-1.52, 0, .885)], .019, 'cinza', 14); tube('gaiola', [(-1.52, s*.24, .845), (-1.15, s*.25, .905), (-.96, s*.27, .860), (-.80, s*.33, .690), (-.72, s*.36, .56)], .017, 'cinza', 14)
tube('gaiola', [(-1.57, .37, .20), (-1.54, -.25, .81)], .017, 'cinza', 12)
# lanternas: tiras deitadas na borda de tras, onde a foto mostra
import trimesh; R = trimesh.ray.ray_pyembree.RayMeshIntersector(trimesh.Trimesh(V, F, process=False))
for s in (1, -1):
    P = [R.intersects_location([[-6000, s*y, h]], [[1, 0, 0]], multiple_hits=False)[0] for h in (395, 420) for y in (580, 620, 660)]; print('lanterna', s, [q.round().tolist() for q in P]); f = float(np.median([q[0][0] for q in P if len(q)]))/1000; plate('lanterna_%d' % s, [(f-.006, .388), (f+.010, .388), (f+.010, .428), (f-.006, .428)], 'l', *sorted((s*.555, s*.680)), 'lanterna', .002)
grava(os.path.abspath(sys.argv[3]))
