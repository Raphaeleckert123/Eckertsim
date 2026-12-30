"""Metalmoro MR18, passo 3 (so por fora): carroceria reduzida e rodas. Falta cabine, vidro de verdade e piloto. Uso: mr18.py <pasta de trabalho> <triangulos> <saida.glb>"""
import os, sys, numpy as np; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import tintas as T
from comum import *
D = sys.argv[1].rstrip('/')+'/'; g = np.load(D+'g.npz'); wb = float(g['wb'])/1000; comeca(wb, .44)
V, F, cor = T.corta(g['P'], g['F'], g['cl'], 3, 10); m = I.mat; m('livery', (.012, .035, .20), .25, .15, 1.); m('escuro', (.012, .012, .014), .5); m('fume', (.010, .012, .015), .06, .2)
corpo(V, F, cor, ['escuro', 'livery', 'fume'], int(sys.argv[2]), plana=True)
b = g['band']/1000; rf, rr = g['rod']/1000; wf, wr = b[0][1]-b[0][0], b[1][1]-b[1][0]; tf, tr = b[0].sum(), b[1].sum(); print('pneus', rf, rr, 'bitolas', tf, tr, 'larguras', wf, wr)
rodas(rf, rr, tf, tr, wf, wr, .235, ('raios', 10), b[0][0]-.10)
for t, f, r, q in (('FL', 0, rf, b[0]), ('FR', 0, rf, b[0]), ('RL', -wb, rr, b[1]), ('RR', -wb, rr, b[1])): poco(t, f, r, q[0]-.05, q[1]-.03, r+.045, .10)
grava(os.path.abspath(sys.argv[3]))
