"""MC Tubarao GT40 P2, passos 1 e 2: casca do Tripo limpa, levada para a medida das fotos, com vidros, grades e cores. Uso: gt40_p2_limpa.py <pasta com enc.npz (abre + encaixa, pneu de 299) e ba.npz (tools/tripo/medida.py)>
Metodo: fica a chapa boa do Tripo; o que esta derretido (caixa do capo, limpadores, aletas da frente, farois) e cortado e refeito com folha lisa costurada; asa, placas, splitter, aletas e venezianas sao novos em gt40_p2.py."""
import os, sys, numpy as np; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import bpy, tintas as T
from lataria import *; from medida import Foto, dobra; from varrida import *; from shapely.geometry import LineString, Point, box
D = sys.argv[1].rstrip('/')+'/'; g = np.load(D+'enc.npz'); V, F = g['P'], g['F']; WB = 2305.; ESC = 1.083; C = {}          # ESC: entre-eixos de 2,50 m (chassi do MR18) e pneu de 648 mm
V, F = metade(V, F, 1); c = V[F].mean(1); a = abs(c[:, 1])
# sai: rodas, asa, placas, espelho, frente de baixo (splitter, aletas, placas), hastes soltas
k = (np.hypot(c[:, 0], c[:, 2]-297) < 318) & (a > 560); k |= (np.hypot(c[:, 0]+2305, c[:, 2]-297) < 318) & (a > 560)
V, F = usa(V, F[~k]); V, F = apaga(V, F, (-4000, -2640, 0, 1200, 500, 1200), (-4000, -2790, 0, 1200, 0, 1200), (-560, -120, 420, 640, 606, 760)); V, F = ilhas(V, F, 800)
np.savez(D+'p1.npz', V=V, F=F)
