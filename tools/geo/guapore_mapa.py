"""O que ha em volta da pista de Guapore, lido na foto aerea (so posicoes; a foto nao entra no jogo). Coordenadas em pontos do mapa de trabalho, 0,6567 m cada."""
import numpy as np
E = 2387 * .4 / 1454; X0, Y0 = -508.684, 463.864
m = lambda pts: np.array([(X0 + x * E, Y0 - y * E) for x, y in pts], float)
# nome: (material, largura, pontos, vale como piso firme na fisica)
VIAS = {
    'servico': ('cascalho', 5.0, m([(690, 478), (660, 520), (640, 565), (618, 625), (600, 700), (590, 780), (588, 850), (592, 930), (598, 1010), (600, 1080), (597, 1140), (582, 1185), (548, 1212)]), True),
    'agulha1': ('asf_velho', 3.6, m([(412, 588), (392, 640), (368, 695), (345, 752), (318, 790), (296, 822)]), True),
    'patio': ('cascalho', 34., m([(700, 505), (780, 478), (850, 455), (930, 420)]), False),
    'clube': ('cascalho', 3.2, m([(497, 1160), (500, 1090), (512, 1010), (508, 960), (485, 935), (470, 880), (455, 860)]), False),
    'rua': ('asf_velho', 7.5, m([(-60, 868), (0, 897), (95, 945), (180, 1015), (255, 1085), (340, 1128), (430, 1172), (492, 1200)]), False),
    'rua2': ('asf_velho', 7., m([(255, 1085), (256, 1200), (258, 1350), (262, 1500)]), False),
    'estrada': ('cascalho', 6., m([(-40, 680), (60, 640), (130, 575), (220, 470), (300, 385), (380, 270), (470, 215), (600, 175), (720, 110), (850, 62), (960, 25), (1090, -5)]), False),
    'estrada2': ('cascalho', 6., m([(-40, 740), (60, 672), (200, 590), (310, 540), (410, 505), (560, 440), (650, 385)]), False),
    'camping': ('cascalho', 5., m([(700, 870), (730, 820), (800, 785), (870, 770), (960, 782), (1072, 806), (1160, 765), (1240, 715), (1310, 660)]), False),
    'camping2': ('cascalho', 4., m([(870, 770), (890, 820), (860, 870), (800, 930), (780, 1010), (772, 1130), (735, 1290), (700, 1430)]), False),
}
LAGOS = [(1110, 366, 58, 52, 0.), (345, 1072, 76, 36, .25), (1008, 1140, 52, 46, 0.), (775, 572, 28, 24, 0.)]      # centro, raios, giro (o ultimo e raso, de barro)
CLUBE = dict(casa=(424, 808), piscina=(424, 846)); CASAS = [(468, 1005, 11, 8, .2), (240, 948, 9, 7, .4), (330, 1188, 20, 10, .5), (392, 1272, 16, 11, .3), (335, 1360, 34, 20, .5), (868, 918, 26, 8, .75), (905, 895, 26, 8, .75), (1105, 480, 12, 9, .6), (1183, 1215, 18, 9, .1), (1390, 818, 9, 16, .1)]
# carros de servico: ponto, giro (graus), tipo do jogo (0 hatch, 2 picape), cor pelo sorteio (.05 branco, .4 vermelho)
SERVICO = [(376, 655, 115, 2, .05), (606, 700, 80, 2, .4), (596, 1055, 95, 2, .05), (588, 1168, 60, 0, .4), (655, 500, 60, 2, .4), (662, 512, 60, 0, .05), (900, 612, 20, 2, .05), (1165, 470, 80, 2, .4)]
ARVORES = [(1252, 285), (1258, 256), (1178, 405), (1091, 496), (1112, 467), (1047, 523), (636, 545), (673, 540), (830, 550), (691, 602), (633, 616), (510, 640)]      # as unicas arvores dentro do tracado
def kart(D):
    import json, os
    KX, KY = np.cos(np.radians(-28.8465)) * 111320, 110850.; j = json.load(open(os.path.join(D, 'osm.json'), encoding='utf-8')); j = j.get('elements', j)
    return [np.array([((p['lon'] + 51.8525) * KX, (p['lat'] + 28.8465) * KY) for p in e['geometry']]) for e in j if e.get('id') in (891726620, 891726621)]
def passo(P, d=2.):
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
    from scipy.interpolate import PchipInterpolator as I
    n = max(3, int(s[-1] / d)); u = np.linspace(0, s[-1], n); return np.c_[I(s, P[:, 0])(u), I(s, P[:, 1])(u)]
