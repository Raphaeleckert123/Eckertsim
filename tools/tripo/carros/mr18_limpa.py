"""Metalmoro MR18, passos 1 e 2: nivela, poe em mm, fica com o lado direito (o da foto) e espelha, corta rodas, refaz os vidros e marca as cores pelas fotos do no 4. Uso: mr18_limpa.py <pasta com p.npy e f.npy do Tripo>"""
import numpy as np, sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import tintas as T
from lataria import *
D = sys.argv[1].rstrip('/')+'/'; RAIO = 312.          # o aro de 18 pol. (487 mm com a aba) ocupa 78% do pneu na foto de lado: e ele que da a escala
V, F = abre(D); V, M = encaixa(V, F, {'F': (1405, 337, 337), 'R': (-1358, 337, 337)}, RAIO); M['lado'] = -1
k = RAIO/320.; V /= k; LARG = .965     # contornos abaixo na escala antiga (pneu de 320); a largura corrige a foto de frente tirada de perto (camera ajustada em duas fotos de longe, docs/carros_tripo.md)
for q in ('wb', 'rf', 'rr', 'zf', 'zr'): M[q] = M[q]/k
for q in ('bf', 'br'): M[q] = {s: v/k for s, v in M[q].items()}
V, F = metade(V, F, -1); V = lapida(V, F, 5, 22., 8); V = faira(V, F, 70., 26.); V, F = tira_rodas(V, F, rodas_de(M, -1), fundo=-6.)
# refeitos a mao em mr18.py: espelhos, asa com placas e pilares, aletas da frente
V, F = apaga(V, F, (-535, -345, 380, 628, 588, 740), (-3400, -2750, -1, 690, 600, 1100), (-3300, -2950, 60, 135, 470, 640), (-3400, -2930, 670, 800, 605, 1100)); V, F = ilhas(V, F, 400)
V, F = saia(V, F, (150., -700.), 112., 300., -44., 36., nome='para-lama da frente')
# restos: bocal e tampas sobre o para-lama traseiro (viram chapa lisa), motor do limpador
V, F, _ = assenta(V, F, CIMA, [(545, -2230), (545, -1640), (800, -1600), (800, -2230)], 4, 50, 130, nome='para-lama traseiro')
V, F = T.espelha(V, F)[:2]
V, F, _ = assenta(V, F, CIMA, [(-180, -1900), (-180, -1330), (180, -1330), (180, -1900)], 4, 60, 150, True, nome='teto', escala=4.)
q = np.clip((V[:, 2]-740)/190, 0, 1); w = q*q*(3-2*q)*np.clip((V[:, 0]+2300)/850, 0, 1)*np.clip((-450-V[:, 0])/100, 0, 1); V[:, 2] += 45*w      # nas duas fotos de longe o teto passa 40 a 50 mm acima do modelo
V, F, _ = assenta(V, F, CIMA, [(-230, -380), (230, -380), (170, -190), (-170, -190)], 4, 40, 90, True, nome='base do para-brisa', escala=3.)
ip = ((-640, 0, 780), (0, 1, 0), (-.6, 0, .8)); pb = [(0, -150), (180, -147), (300, -138), (378, -115), (402, -85), (390, 25), (350, 135), (296, 190), (180, 212), (0, 219)]; pb = pb+[(-a, b) for a, b in pb[::-1]]
V, F, frente = janela(V, F, ip, pb, 6, 40, 90, True, aro=11., nome='para-brisa', escala=5.)
V, F, _ = assenta(V, F, LADO, [(-1500, 700), (-1500, 912), (-1380, 912), (-1380, 700)], 3, 25, 90, ref=[(-1500, 640), (-1500, 915), (-900, 915), (-900, 640)], nome='coluna'); V, F, _ = assenta(V, F, ((0, 0, 0), (-1, 0, 0), (0, 0, 1)), [(1500, 700), (1500, 912), (1380, 912), (1380, 700)], 3, 25, 90, ref=[(1500, 640), (1500, 915), (900, 915), (900, 640)], nome='coluna')
lat = [(-1440, 725), (-1452, 902), (-1000, 912), (-862, 668), (-1300, 650)]
V, F, dir_ = janela(V, F, LADO, lat, 4, 35, 90, aro=11., nome='direito', escala=5.); V, F, esq = janela(V, F, ((0, 0, 0), (-1, 0, 0), (0, 0, 1)), [(-a, b) for a, b in lat], 4, 35, 90, aro=11., nome='esquerdo', escala=5.)
far = [(603, 312), (590, 436), (624, 498), (828, 460), (796, 296)]; V, F, fd = janela(V, F, FRENTE, [(-a, b) for a, b in far], 3, 20, 70, canto=26., aro=5., nome='farol direito'); V, F, fe = janela(V, F, FRENTE, far, 3, 20, 70, canto=26., aro=5., nome='farol esquerdo')
# 0 escuro, 1 pintura, 2 fibra, 3 branco, 4 vermelho
wb = M['wb']; R = rodas_de(M, -1); f, l, h = range(3); al = lambda V: abs(V[:, 1]); caixa = lambda *b: lambda V: np.max([s*(V[:, i] if i != 1 else al(V))-s*v for i, v, s in b], 0)      # caixa((eixo, limite, sinal)...): dentro quando s*x < s*limite em todos
V, F, cl = pinta(V, F, [
    (LADO, 0, [(-1500, 690), (-1500, 912), (-1440, 922), (-965, 926), (-815, 640), (-1300, 622)]),            # moldura da janela
    (ip, 0, list(contorno(pb).buffer(24).exterior.coords), None, -.5),
    (FRENTE, 0, [(75, 172), (205, 600), (230, 650), (430, 640), (458, 560), (462, 190), (440, 150), (110, 150)]),   # lados do bico, entre a cunha e o para-lama
    (CIMA, 0, [(95, 560), (205, -250), (300, -330), (440, -420), (490, -100), (455, 560)], None, .3),
    (LADO, 0, [(-2260, 90), (-2260, 215), (-1700, 395), (-1590, 380), (-1520, 432), (-1190, 432), (-1190, 395), (-700, 432), (-440, 400), (-330, 90)]),      # painel escuro de baixo
    (LADO, 2, [(-1590, 130), (-1560, 432), (-1210, 432), (-1210, 130)]),                                     # duto de fibra
    (LADO, 3, faixa([(-2300, 205), (-1710, 395), (-1610, 378), (-1560, 330)], 24)), (LADO, 3, faixa([(-1190, 378), (-720, 432)], 24)), (LADO, 3, faixa([(-440, 330), (-300, 80)], 24)),
    (LADO, 3, [(-2300, 640), (-1690, 868), (-1590, 868), (-1530, 640)]), (LADO, 4, [(-2246, 654), (-1690, 842), (-1608, 842), (-1560, 654)]),
    (LADO, 3, [(-1650, 75), (-1650, 95), (-420, 95), (-420, 75)]),
    (CIMA, 3, [(68, 600), (195, -385), (-195, -385), (-68, 600)], (0, 1), .1), (CIMA, 3, [(193, -375), (205, -540), (-205, -540), (-193, -375)], (1,), .1),      # cunha branca
    (FRENTE, 3, faixa([(452, 330), (445, 162), (170, 132)], 24), (0, 1)),
    (FRENTE, 0, list(contorno(far).buffer(3).exterior.coords)),
    (caixa((h, 72, 1)), 0), (caixa((h, 800, -1), (f, -2500, 1)), 0), (caixa((f, -2900, 1), (l, 700, -1), (h, 545, -1)), 0), (caixa((f, -3130, 1), (l, 700, -1), (h, 545, -1), (h, 760, 1)), 4),
    (caixa((f, -2700, 1), (l, 330, 1), (h, 420, -1)), 0), (caixa((f, -2700, 1), (l, 690, 1), (h, 372, 1)), 0),                                                                   # suportes da asa e difusor
    (caixa((f, -560, -1), (f, -200, 1), (l, 430, -1), (h, 655, -1)), 0), (caixa((h, 950, -1), (f, -1440, 1), (f, -1720, -1), (l, 140, 1)), 0)])                                                 # espelhos e tomada de ar do teto
N = normal(V, F); m = V[F].mean(1)
for x, r, z, b in R: cl[(np.hypot(m[:, 0]-x, m[:, 2]-z) < r-14) & (abs(m[:, 1]) > 440)] = 0
for x, r, z, b in R: cl[(np.hypot(m[:, 0]-x, m[:, 2]-z) < r+45) & (N[:, 0]*(m[:, 0]-x)+N[:, 2]*(m[:, 2]-z) < -.35*np.hypot(m[:, 0]-x, m[:, 2]-z)) & (abs(m[:, 1]) > 480)] = 0
# volta para a escala de verdade
e = np.array([k, k*LARG, k]); V = V*e; ch = dict(frente=frente, dir=dir_, esq=esq, farol_d=fd, farol_e=fe); ch = {n: (a*e, b, q) for n, (a, b, q) in ch.items()}
for q in ('wb', 'rf', 'rr', 'zf', 'zr'): M[q] = M[q]*k
for q in ('bf', 'br'): M[q] = {s: v*k*LARG for s, v in M[q].items()}
desce = M['zf']-300.; b_ = lambda a: np.c_[a[:, :2], np.where(a[:, 2] < 120, 42+a[:, 2]*.65, a[:, 2])-desce]; V = b_(V); ch = {n: (b_(a), b, q) for n, (a, b, q) in ch.items()}; M['rf'], M['rr'] = 300., 304.      # pneu das fotos de longe: 4% menor que o do Tripo, com vao no para-lama
salva(D, V, F, cl, M, ch)
