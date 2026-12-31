"""Metalmoro MR18, passo 3: carroceria reduzida, vidros, rodas, cabine e piloto. Uso: mr18.py <pasta de trabalho> <triangulos> <saida.glb>"""
import os, sys, math, numpy as np; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import tintas as T
from comum import *
D = sys.argv[1].rstrip('/')+'/'; g = np.load(D+'g.npz'); wb = float(g['wb'])/1000; comeca(wb, .44); S = -.195   # piloto a direita, como nas fotos do 4 e do 91
V, F, cor = g['P'], g['F'], g['cl']; m = I.mat; m('livery', (.004, .013, .105), .20, .35, 1.); m('escuro', (.012, .012, .014), .42); m('branco', (.72, .72, .72), .25, 0, 1.); m('vermelho', (.55, .012, .015), .25, 0, 1.); m('farol', (.16, .17, .19), .10, .6); m('lanterna', (.42, .008, .010), .22); m('cinza', (.022, .022, .024), .5); m('friso', (.010, .010, .011), .45); m('rim_prata', (.16, .16, .17), .34, .75); m('glass', (.045, .055, .065), .03, 0, 0, .55); m('dark', (.020, .020, .022), .55); m('farol_capa', (.30, .34, .38), .03, 0, 0, .16)
co = corpo(V, F, cor, ['escuro', 'livery', 'carbon', 'branco', 'vermelho', 'farol'], int(sys.argv[2])); z = np.zeros(len(F), bool); chapas(g)
e_ = lambda l, z: (l*.975*.965, z*.975-.012)
for q in 'de': farol(g, 'farol_'+q, [e_(.655, .385)], .05, .038); barra_led(g, 'farol_'+q, e_(.612, .452), e_(.812, .405))
# forro: a cabine vista de dentro
c = V[F].mean(1); n = np.cross(V[F[:, 1]]-V[F[:, 0]], V[F[:, 2]]-V[F[:, 0]]); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]; k = ~z & (c[:, 0] > -1750) & (c[:, 0] < -330) & (abs(c[:, 1]) < 590) & (c[:, 2] > 560) & (((c-[-1100, 0, 560])*n).sum(1) > 0)
vn = np.zeros_like(V); [np.add.at(vn, F[k][:, j], n[k]) for j in range(3)]; vn /= np.maximum(np.linalg.norm(vn, axis=1), 1e-9)[:, None]; u, i = np.unique(F[k], return_inverse=True); fo = obj('forro', [tuple(p) for p in (V[u]-vn[u]*14)/1000], [tuple(t[::-1]) for t in i.reshape(-1, 3).tolist()], 'dark'); reduz(fo, .30)
letreiro('fundo_bico', co, '\u25a0', (.115, 0, .57), .19, (0, 0, -1), (-1, 0, 0), 'vermelho'); letreiro('num_bico', co, '4', (.115, 0, .57), .135, (0, 0, -1), (-1, 0, 0), 'branco', alt=.0030)
for s in (1, -1): plate('num_%d' % s, [(-3.30, .54), (-3.30, .74), (-3.09, .74), (-3.09, .54)], 'l', *sorted((s*.7055, s*.7065)), 'vermelho', 0); letreiro("num_asa_%d" % s, bpy.data.objects['num_%d' % s], '4', (-3.195, s*.95, .638), .135, (0, -s, 0), (0, 0, 1), 'branco')
b = g['band']/1000; rf, rr = g['rod']/1000; wf, wr = b[0][1]-b[0][0], b[1][1]-b[1][0]; tf, tr = b[0].sum(), b[1].sum(); print('pneus', rf, rr, 'bitolas', tf, tr, 'larguras', wf, wr)
rodas(rf, rr, tf, tr, wf, wr, .2435, ('y', 10), b[0][0]-.10)
for t, f, r, q in (('FL', 0, rf, b[0]), ('FR', 0, rf, b[0]), ('RL', -wb, rr, b[1]), ('RR', -wb, rr, b[1])): poco(t, f, r, q[0]-.004, q[1]-.05, r+.012, .10)
antes = {o.name for o in bpy.data.objects}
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
# asa de um elemento, placas em duas cores, pilares (forma lida nas fotos da estreia, 12 Horas de Taruma de 2013)
m('metal_asa', (.33, .34, .36), .38, .7)
aerofolio('asa', (-2.990, .868), (-3.335, .915), .742, .034, 'metal_asa')
for s in (1, -1):
    r = sorted((s*.742, s*.750)); plate('placa_asa', K.rnd([(-3.385, .775), (-3.385, .985), (-2.985, .985), (-2.950, .945), (-2.950, .835), (-3.075, .775)], [.02, .03, .03, .02, .02, .02], 6), 'l', *r, 'escuro', .0015); plate('placa_num', [(-3.385, .560), (-3.385, .775), (-3.165, .775), (-3.165, .560)], 'l', *r, 'vermelho', .0015)
    plate('pilar', [(-3.255, .400), (-3.135, .425), (-3.120, .884), (-3.225, .893)], 'l', *sorted((s*.126, s*.134)), 'metal_asa', .0015)
    retrovisor(s, (-.455, .555, .735), (-.420, .515, .655))
    for z in (.250, .165): plate('aleta', K.rnd([(f, s*l) for f, l in ((.470, .800), (.500, .845), (.462, .905), (.400, .930), (.342, .934), (.342, .860), (.400, .800))], .025, 5), 'z', z, z+.005, 'escuro', .001)
# tomada de ar baixa atras do teto
plate('tomada', K.rnd([(-1.445, .960), (-1.445, 1.012), (-1.475, 1.022), (-1.82, .905), (-1.82, .86)], [.004, .012, .02, .01, .004], 6), 'l', -.105, .105, 'escuro', .010)
escala(antes, (.975, .941, .975), .012)
# lanternas: tiras deitadas na borda de tras, onde a foto mostra
import trimesh; R = trimesh.ray.ray_pyembree.RayMeshIntersector(trimesh.Trimesh(V, F, process=False))
for s in (1, -1):
    P = [R.intersects_location([[-6000, s*y, h]], [[1, 0, 0]], multiple_hits=False)[0] for h in (373, 397) for y in (546, 583, 621)]; print('lanterna', s, [q.round().tolist() for q in P]); f = float(np.median([q[0][0] for q in P if len(q)]))/1000; plate('lanterna_%d' % s, [(f-.006, .366), (f+.010, .366), (f+.010, .405), (f-.006, .405)], 'l', *sorted((s*.522, s*.640)), 'lanterna', .002)
grava(os.path.abspath(sys.argv[3]))
