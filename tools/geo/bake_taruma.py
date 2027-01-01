"""Gera game/pistas/taruma/taruma.trk (TRK2). Eixo, largura, zebras, barreiras e boxes medidos em foto aerea (taruma_tracado.py; a foto nao entra no jogo).
Relevo: tabela COTA/BARR sobre o terreno de 2,5 m da base cartografica 1:25.000 do RS (fetch_taruma_mdt.py), conferido com curvas de nivel, pontos cotados e carta do Exercito.
ESTIMADOS: altura das zebras. Longe da pista: Copernicus GLO-30 e OpenStreetMap (ODbL)."""
import json, os, struct, xml.etree.ElementTree as E
import sys, types
try: import bpy
except ImportError: sys.modules["bpy"] = bpy = types.ModuleType("bpy")
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); D = os.path.join(R, "data/taruma")
LOOP = [112022834, 260695359, 260695312, 260695362, 260695315, 260695357, 260695325, 260695318, 260695358, 260695368, 260695352, 260695327, 260695361, 260695320, 260695350, 260695322, 260695376]
LAT0, LON0 = -30.0486, -51.0190; KY = 110850.; KX = 111320*np.cos(np.radians(LAT0)); WIDTH = 14.0
# Medidos na foto aerea (metros a partir da chegada, erro tipico +-2 m). Zebras: (inicio, fim, lado, altura, largura); alturas ESTIMADAS em onboards de moto e do MC40.
# Larguras revistas em 25/12/2026: o usuario disse que o Laco e bem estreito e a maioria e menos larga; proporcao com a linha branca na camera baixa da onboard do MC50 (erro tipico 20 cm).
KERBS = [(42, 60, -1, 0.026, 0.5), (128, 252, 1, 0.045, 0.45), (306, 512, -1, 0.014, 0.8), (567, 638, 1, 0.023, 0.55), (680, 762, -1, 0.018, 0.7), (850, 880, -1, 0.026, 0.5), (897, 908, -1, 0.026, 0.5), (1145, 1300, 1, 0.032, 0.35), (1345, 1404, -1, 0.014, 0.8), (1567, 1590, 1, 0.026, 0.5), (1667, 1692, -1, 0.026, 0.5), (1742, 1767, 1, 0.026, 0.5), (1811, 1883, -1, 0.021, 0.6), (1913, 1993, 1, 0.014, 0.8), (2129, 2141, 1, 0.026, 0.5), (2299, 2325, -1, 0.019, 0.65), (2414, 2486, 1, 0.021, 0.6), (2574, 2642, -1, 0.014, 0.8)]      # quanto mais larga, mais baixa (usuario)
# Corda: onde os carros tocam cada zebra (s, lado). A zebra existe porque se passa ali; as da boca das variantes ficam de fora.
# Pintura de cada zebra, na ordem de KERBS, vista na foto aerea: (par branco+vermelho em m, parte branca, gasto no comeco, no meio e no fim (0 nova, 1 no concreto), terra por cima)
PINTURA = [(1.02, .55, .15, .10, .25, .10), (3.9, .52, .25, .35, .45, .15), (1.58, .55, .70, .35, .10, .25), (2.4, .50, .25, .65, .30, .15), (1.6, .50, .55, .80, .30, .60), (2.2, .55, .40, .35, .30, .20), (1.65, .60, .20, .15, .20, .15), (3.4, .45, .55, .60, .35, .25),
           (1.8, .62, .70, .30, .60, .40), (1.85, .55, .30, .20, .35, .15), (2.0, .55, .35, .40, .55, .20), (1.75, .55, .40, .20, .30, .15), (1.7, .50, .30, .70, .45, .35), (1.87, .58, .75, .45, .08, .35), (3.75, .55, .15, .10, .20, .45), (4.3, .56, .08, .12, .10, .10), (2.1, .52, .35, .60, .50, .20), (1.87, .60, .65, .40, .20, .50)]
CORDA = [(51, -1), (205, 1), (430, -1), (608, 1), (725, -1), (1240, 1), (1375, -1), (1579, 1), (1680, -1), (1755, 1), (1850, -1), (1960, 1), (2312, -1), (2455, 1), (2612, -1)]
# Caixas de brita por fora da curva 1, medidas na foto: poligonos (s, afastamento)
BRITA = [[(2858.6, -9.5), (3014.5, -9.5), (3014.5, -15), (2864, -15)], [(-.5, -9.5), (38.6, -9.5), (43, -15), (-.5, -15)], [(33.5, -15.4), (42.6, -7.0), (61, -7.0), (100, -6.6), (122, -7.0), (123, -15.4)], [(176, -9.6), (224, -9.6), (227, -16), (217, -20), (216, -31), (205, -29.5), (184, -27.5), (168, -25), (168, -19)], [(232, -10), (302, -10.4), (302, -17.6), (262, -18.4), (240, -16)], [(1168, -8.2), (1200, -8.2), (1240, -8.2), (1292, -8.2), (1284, -12), (1262, -15), (1240, -16.5), (1205, -15.5), (1180, -13.5)]]      # a ultima: faixa de brita por fora do Laco, da pista ate perto dos pneus (vistoria a pe)
# Concreto claro atras da zebra, medido na foto: (inicio, fim, lado, largura alem da zebra)
CONC = [(306, 512, -1, 0.5), (690, 790, -1, 0.6), (1335, 1420, -1, 0.8), (1925, 2005, 1, 0.6), (2112, 2146, 1, 0.4), (2574, 2652, -1, 0.7)]
# Cota do eixo em relacao a chegada (m). A carta 1:25.000 erra ate 3,5 m no leito; valores conferidos com a pista que o usuario indicou como referencia de relevo.
COTA = [(0, 0), (100, -1.4), (200, -2.9), (250, -3.5), (300, -3.9), (350, -4.4), (400, -4.5), (450, -4.), (500, -3.), (550, -1.9), (600, -1.5), (650, -1.5), (700, -1.7), (800, -1.9), (900, -2.2), (1000, -2.5), (1100, -2.5), (1200, -2.7), (1250, -3.1), (1300, -3.1), (1350, -3.), (1400, -2.7), (1500, -2.6), (1600, -3.), (1700, -3.6), (1750, -4.1), (1800, -5.1), (1850, -6.), (1900, -6.9), (1950, -7.9), (2000, -8.8), (2050, -9.4), (2100, -9.9), (2200, -11.1), (2300, -12.2), (2350, -12.4), (2400, -12.), (2450, -11.8), (2500, -11.6), (2550, -11.3), (2600, -10.5), (2650, -9.), (2700, -6.9), (2750, -4.7), (2800, -2.5), (2850, -.9), (2900, .2), (2950, .4)]
# Saida da Tala Larga (1850 a 2060, esquerda): mais alta por indicacao do usuario, valor estimado.
# Barrancos: (s, pe, crista, altura da crista, altura a 44 m); distancias ao eixo, alturas sobre o eixo. Forma pela foto, carta e onboards; altura conferida na referencia.
BARR_L = [(0, 24, 40, 0, 0), (120, 24, 40, 0, 0), (165, 15, 24, -.6, -1.), (190, 14, 22, -3., -3.), (198, 15.4, 17.4, -4.2, -4.2), (214, 15.6, 17.6, -4.2, -4.2), (250, 23, 34, -3.2, -4.), (300, 25, 34, -4., -5.5), (350, 24, 34, -3., -5.), (400, 25, 40, -1., -1.7), (450, 25, 40, 0, 0), (520, 25, 40, -.2, -.3), (600, 25, 40, -.7, -.9), (660, 28, 40, -.4, -.4), (700, 30, 40, 1.2, 1.5), (790, 30, 40, .9, 1.3), (850, 25, 40, -.3, -.4), (950, 20, 40, -.4, -.4), (1100, 20, 40, -.2, -.3), (1300, 20, 40, 0, 0), (1420, 20, 40, 0, .1), (1500, 18, 30, .3, .2), (1600, 19, 34, .6, .9), (1650, 25, 32, 1.5, 1.3), (1700, 28, 40, 4.2, 4.5), (1750, 30, 40, 6., 6.4),
          (1800, 21, 36, 6.2, 7.2), (1850, 24, 38, 6.6, 7.4), (1900, 26, 39, 6.6, 7.4), (1950, 27, 39, 6.4, 7.2), (2000, 28, 40, 5., 5.8), (2060, 31, 42, 1.6, 2.2), (2120, 33, 43, 1., 1.5), (2170, 30, 43, 2.8, 3.8), (2210, 23, 40, 6.5, 7.2), (2250, 21, 34, 6.8, 8.2), (2300, 17, 30, 7.8, 9.), (2350, 24, 37, 5.5, 6.6), (2400, 30, 42, 2.4, 3.), (2450, 32, 43, .2, .6), (2500, 28, 41, 2.8, 3.2), (2550, 18, 35, 5.8, 6.6), (2600, 13, 27, 6.4, 7.), (2650, 12, 23, 5.3, 5.5), (2700, 15, 25, 3.4, 3.6), (2750, 23, 33, 1.4, 1.6), (2800, 24, 40, .4, .6), (2850, 24, 40, 0, 0)]
BARR_R = [(0, 20, 34, 5.3, 6.4), (100, 21, 32, 5., 6.8), (150, 23, 32, 4.4, 4.8), (172, 26, 28, -4., -4.), (195, 27.6, 29.6, -4., -4.), (212, 29.5, 38, -2.5, -3.2), (250, 30, 41, .3, .3), (300, 28, 41, -1.5, -2.4), (350, 24, 42, -2.5, -3.), (400, 18.5, 40, -2.6, -3.5), (450, 13.5, 40, -4., -4.6), (500, 12, 40, -4.5, -5.4), (550, 12.5, 40, -2.4, -3.2), (600, 17.5, 28, 1.2, 1.), (640, 26, 38, .3, .1), (750, 26, 40, -.1, -.1), (950, 26, 40, -.1, -.1), (1090, 28, 40, .3, .6), (1150, 25, 31, 1.6, 1.4), (1200, 19.5, 25, 1.8, 1.3), (1250, 21, 28, 1.4, 1.6), (1300, 14.5, 18, 1.2, .8), (1350, 11.2, 15, 1., 0), (1400, 15.6, 19, .7, -.3), (1500, 13.6, 17, .7, -.6), (1600, 11.8, 14.6, .8, -.5), (1700, 12.2, 15.5, .7, -.5), (1800, 17.6, 21, .7, -.2),
          (1850, 19.6, 24, .7, .3), (1900, 14.2, 18, .9, .6), (1950, 11.4, 15, 1.1, 1.), (2050, 11.8, 15.2, 1.4, 1.5), (2140, 14, 17.5, 1.4, 1.5), (2200, 21.8, 25.5, 1.2, 1.), (2250, 21, 25, .8, .1), (2300, 20.2, 36, -2.5, -2.7), (2350, 14, 32, -6., -6.8), (2400, 10.5, 32, -8., -9.2), (2450, 11, 34, -7.8, -9.4), (2500, 17, 38, -7.4, -8.8), (2550, 17, 38, -6.8, -8.2), (2600, 14.4, 38, -3., -3.8), (2650, 15.8, 19.5, 1., -.2), (2700, 17.6, 21, 1.2, .7), (2750, 17.6, 21.5, .7, .4), (2800, 17.7, 21.5, 1.6, 1.2), (2850, 18, 26, 3., 2.9), (2900, 18.4, 26, 3.8, 3.7), (2950, 19, 29, 5., 5.5)]
# Barreiras: (s, distancia ao eixo). 44 = fora do alcance (grama aberta ou barranco).
MURO_R = [(0, 15.4), (120, 15.6), (130, 17.6), (143, 18.), (160, 19.8), (174, 24.4), (190, 25.4), (205, 27.6), (220, 33), (237, 33), (256, 28), (290, 27), (300, 27), (350, 23), (400, 17.5), (430, 13.2), (462, 10.6), (500, 10.6), (550, 11), (595, 15.4), (622, 23.5), (640, 36), (660, 35), (680, 32), (700, 28.5), (730, 28.5), (750, 34), (764, 42.4), (768, 44), (1062, 44), (1066, 42.4), (1080, 41), (1100, 38), (1120, 31), (1140, 24), (1160, 20), (1176, 17), (1200, 18), (1240, 20), (1290, 14), (1330, 9.4), (1345, 10), (1370, 14), (1420, 16), (1468, 16), (1501, 13), (1530, 11), (1583, 11), (1665, 12), (1747, 11), (1780, 13), (1804, 18), (1840, 20), (1873, 17), (1905, 13), (1938, 11), (1985, 10.4), (2037, 11.2), (2136, 12), (2152, 15),
          (2185, 21.5), (2300, 19.5), (2325, 20), (2342, 15), (2360, 11), (2372, 9), (2444, 9), (2460, 12.5), (2480, 16), (2540, 16.6), (2590, 14), (2638, 13), (2660, 17), (2850, 17.3), (2925, 15.4), (3014, 15.4)]      # reta: muro de 2 m que escora o primeiro barranco (usuario), a 15,4 m do eixo na foto aerea
MURO_L = [(0, 29), (40, 29), (62, 24), (90, 26), (128, 18.4), (155, 15.6), (187, 14.4), (214, 14.8), (235, 20), (262, 24), (300, 24.3), (350, 22.6), (381, 21.8), (395, 44), (869, 44), (871, 39), (876, 32.2), (891, 26.4), (900, 22.8), (915, 17.4), (932, 14.6), (966, 12.9), (1000, 14), (1030, 17.5), (1063, 21.4), (1068, 22.6), (1097, 26.9), (1109, 29.5), (1111, 44), (1389, 44), (1395, 38), (1412, 28), (1424, 23), (1440, 17), (1460, 13), (1480, 11.8), (1508, 11.3), (1550, 11.5), (1590, 13), (1619, 15), (1628, 15.2), (1631, 30), (1634.5, 30), (1637.5, 19.5), (1648, 27), (1656, 32), (1664, 34), (1680, 31.5), (1700, 32), (1714, 36), (1726, 37.5), (1740, 35), (1750, 33.3), (1760, 31.2), (1770, 29), (1780, 27.2), (1795, 26.3), (1805, 27.5), (1815, 31), (1825, 37.5), (1845, 38.5), (1880, 38.5), (1910, 37.5), (1925, 33), (1940, 31), (1965, 31), (1985, 34.5), (2008, 37), (2022, 44), (2085, 44), (2220, 22.5), (2300, 18), (2350, 24.5), (2400, 32), (2420, 33), (2440, 37), (2460, 38), (2480, 35), (2500, 27), (2540, 19), (2580, 13), (2605, 10.6), (2640, 10.6), (2670, 12.4), (2700, 15.4), (2722, 18), (2740, 20), (2790, 20.5), (2800, 23.4), (2862, 23.4), (2872, 29), (3014, 29)]
GARAGEM = (2877., 2974., 29.8, 39.9)      # vao aberto do predio dos boxes (s, s, frente, parede do fundo): os carros entram ali
PNEUS_R = ((126, 466), (560, 624), (1098, 1290), (2120, 2500)); PNEUS_L = ((896, 1064), (1440, 1612), (1730, 1846)); CERCA_VIVA_L = ((2540, 2722),); CONCRETO_R = ((466, 560), (1290, 2120), (2500, 3014), (0, 126)); PNEUS4_R = ((126, 181),)      # comeco da curva 1: quatro fileiras (usuario; fileiras de 130 a 181 m vistas na foto aerea)
# Barranco escavado que segura os pneus por tras: face quase reta, topo plano, cerca do publico em cima (descrito pelo usuario; o Assetto erra aqui). (inicio, fim, lado, altura acima do pe). Altura estimada.
# Barranco externo da curva 2 ao Laco (usuario, 25/12/2026): pe na borda da mata, medido na foto (s, distancia ao eixo); as arvores ficam atras. Alem de 44 m nao cabe na faixa da pista e vira malha propria. Altura estimada.
EXTERNO = [(600, 16), (622, 23.5), (640, 36), (660, 35), (680, 32), (700, 28.5), (730, 28.5), (750, 34), (770, 46), (790, 58), (810, 68), (840, 80), (870, 90), (900, 93), (950, 93), (1000, 80), (1020, 68), (1040, 54), (1060, 46), (1080, 42), (1100, 38), (1120, 31), (1140, 24), (1160, 20)]
COSTAS = [(2950, 3020, -1, 2.), (-6, 126, -1, 2.), (126, 164, -1, 1.7), (207, 466, -1, 1.7), (216, 384, 1, 1.4), (560, 768, -1, 1.7), (1062, 1290, -1, 1.7), (1641, 1730, 1, 1.6), (1730, 2018, 1, 2.), (2120, 2655, -1, 1.8), (2095, 2690, 1, 1.6)]      # a cerca do miolo fica sempre em cima do morrinho (usuario)
# Morrinho entre a curva 3 e a entrada do Tala: baixo, de grama, cerca de 5 m de largura, pneus encostados do lado da 3 (vistoria a pe do Nobres do Grid, fotos da 3 e da 5) e ponta junto da estradinha do resgate (usuario).
# (s, pe do lado do Laco, face do lado da curva 3), medido na foto aerea no eixo do trecho do Laco
MORRO = [(1389, 42, 43.6), (1395, 38.3, 41), (1412, 28.4, 33.2), (1424, 23.4, 29), (1440, 17.4, 24.6), (1453, 14.8, 21.4), (1460, 13.4, 20.2), (1480, 12.2, 18), (1508, 11.7, 17.2), (1524, 11.6, 16.5), (1551, 11.9, 17.5), (1570, 12.5, 18.6), (1598, 13.8, 20), (1616, 15.2, 20.8), (1622, 15.6, 20), (1628, 16.2, 17.4)]; MORRO_H = 1.5
def morro(s, l):      # altura do morrinho acima do chao, em (s, afastamento) do trecho do Laco
    st = lambda x: np.clip(x, 0, 1)**2*(3-2*np.clip(x, 0, 1)); a, b = (np.interp(s, [m[0] for m in MORRO], [m[k] for m in MORRO]) for k in (1, 2)); w = np.maximum(b-a, .5)
    return np.where((l > a) & (l < b), MORRO_H*np.minimum(1, w/4.5)*st((l-a)/np.minimum(2.8, w*.55))*st((b-l)/.7)*st((s-1389)/12)*st((1628-s)/16), 0)
AGULHA = (1627, 1639); CAMINHO = [(1652, 9), (1645, 12), (1635, 18.5), (1624, 27), (1613, 35)]      # entrada do resgate antes do Tala, medida na foto aerea: vao no barranco e caminho de terra (s, afastamento)
FACE, FACE_SP = 1.0, .35                                     # do limite do carro ate a face da terra: com pneus na frente e sem
MURO_BOX = [(2766, 7.), (2860, 7.05), (3014, 7.1), (35, 7.1), (60, 7.15), (85, 7.6), (96, 7.8), (110, 7.6), (124, 7.05), (130, 7.05)]          # face do muro do lado da pista: encostada na linha branca (usuario; confere com a base escura na foto e com a referencia, 0,7 m)
ASF_L = [(0, 29.4), (40, 29.4), (52, 23.6), (62, 22), (100, 18.6), (128, 17.8), (155, 15.2), (187, 13.6), (214, 13.), (235, 12), (300, 10.6), (350, 9.5), (367, 9.2), (369, 0), (2688, 0), (2690, 6.4), (2708, 7.8), (2725, 10), (2770, 17), (2782, 19.5), (2791, 21), (2800, 23.6), (2862, 23.6), (2870, 29.4), (3014, 29.4)]   # saida dos boxes colada na zebra da curva 1
ASF_R = [(0, 9.6), (38.5, 9.6), (42.1, 6), (43, 0), (2854, 0), (2855, 6), (2858.6, 9.6), (3014, 9.6)]      # faixa da largada Le Mans: comeca e acaba em 45 graus; acaba na zebra de fora da entrada da 1
VARIANTES = [([(891, -6), (897, -22), (904, -30), (912, -34), (922, -31), (930, -24), (952, -6)], 8), ([(2029, 6), (2043, 18), (2052, 25), (2062, 28), (2073, 25), (2086, 18), (2107, 6)], 11), ([(2402, 6), (2413, 18), (2424, 24), (2441, 26.5), (2456, 24.5), (2470, 19), (2493, 6)], 7)]
# Inclinacao lateral (inicio, fim, graus, transicao); + = sobe para a esquerda, entao curva a esquerda inclinada para dentro e negativa.
# 1, 2, Laco, Tala e 9: valores dados pelo usuario, que conhece a pista (projeto taruma_open_sim, 08/2026). 3, 5, 6 e 8: ESTIMADOS pela media do terreno na curva.
INCL = [(96, 352, -3., 55), (512, 696, -3., 45), (816, 974, .8, 50), (1142, 1330, -3., 50), (1356, 1464, 1.8, 45), (1646, 1750, 1., 45), (1780, 1930, 5., 42), (2034, 2268, -1., 60), (2368, 2570, -6., 58)]
MDT_D = (6., -7.)            # deslocamento do terreno em relacao a foto: curvas de nivel (2,-7), barrancos na foto (4,-5) e declive no leito (10,-8) concordam em +-4 m
# Medidos na foto aerea: barranco comprido que cerca o miolo por dentro das curvas 2 e 3, e eixo do tunel sob a curva 1 (boca de dentro, boca de fora). Metros na malha local; alturas estimadas.
ANEL = [(34.0, 144.0), (59.2, 150.8), (85.8, 161.1), (115.4, 173.0), (145.0, 180.4), (168.7, 184.2), (189.4, 184.2), (213.1, 177.4), (229.4, 164.1), (245.7, 146.4), (263.4, 122.7), (273.8, 102.0), (279.7, 81.2), (281.2, 63.5), (275.3, 39.8), (263.4, 13.1), (253.1, -10.5), (250.1, -19.4)]
TUNEL = [(324.9, -148.6), (368.1, -181.3)]
XY = lambda la, lo: ((lo-LON0)*KX, (la-LAT0)*KY)



def osm():
    r = E.parse(os.path.join(D, "osm.xml")).getroot(); nd = {n.get("id"): XY(float(n.get("lat")), float(n.get("lon"))) for n in r.iter("node")}
    return {int(w.get("id")): (np.array([nd[x.get("ref")] for x in w.iter("nd") if x.get("ref") in nd]), {x.get("k"): x.get("v") for x in w.iter("tag")}) for w in r.iter("way")}


def dem():
    f = os.path.join(D, "dem.npy")
    if os.path.exists(f): return np.load(f)
    im = bpy.data.images.load(os.path.join(D, "glo30.tif")); im.colorspace_settings.name = "Non-Color"; w, h = im.size; a = np.empty(w*h*im.channels, "f4"); im.pixels.foreach_get(a)
    a = a.reshape(h, w, im.channels)[:, :, 0]; j = int((LAT0+31)*3600); i = int((LON0+52)*3600); a = a[j-80:j+80, i-80:i+80].astype(float); np.save(f, a); return a


def smooth2(a, s):
    r = int(3*s+1); k = np.exp(-.5*(np.arange(-r, r+1)/s)**2); k /= k.sum(); p = np.pad(a, r, "edge")
    return np.apply_along_axis(lambda v: np.convolve(v, k, "valid"), 1, np.apply_along_axis(lambda v: np.convolve(v, k, "valid"), 0, p))


_G = None
def longe(x, y):
    """Relevo suave (B-spline cubica sobre o modelo de 30 m)."""
    global _G
    if _G is None: _G = smooth2(dem(), 1.1)
    j0, i0 = int((LAT0+31)*3600)-80, int((LON0+52)*3600)-80
    r = (np.asarray(y)/KY+LAT0+31)*3600-j0-.5+.5; c = (np.asarray(x)/KX+LON0+52)*3600-i0; r, c = np.clip(r, 2, _G.shape[0]-3.01), np.clip(c, 2, _G.shape[1]-3.01); j, i = r.astype(int), c.astype(int); t, u = r-j, c-i
    w = lambda t: ((1-t)**3/6, (3*t**3-6*t**2+4)/6, (3*(1-t)**3-6*(1-t)**2+4)/6, t**3/6); a, b = w(t), w(u)
    return sum(a[m]*b[n]*_G[j+m-1, i+n-1] for m in range(4) for n in range(4))


_M = None; _A = None
def ajuste(x, y):
    """Diferenca entre o relevo corrigido em volta da pista e a carta, sumindo aos poucos com a distancia (malha de 10 m)."""
    global _A
    if _A is None:
        f = os.path.join(D, "ajuste.npy"); _A = np.load(f) if os.path.exists(f) else np.zeros((241, 241))
    r, c = np.clip((np.asarray(y)+1200)/10, 0, 239.999), np.clip((np.asarray(x)+1200)/10, 0, 239.999); i, j = r.astype(int), c.astype(int); u, v = r-i, c-j
    return (_A[i, j]*(1-v)+_A[i, j+1]*v)*(1-u)+(_A[i+1, j]*(1-v)+_A[i+1, j+1]*v)*u


def ground(x, y): return carta(x, y)+ajuste(x, y)


def carta(x, y):
    """Terreno oficial de 2,5 m (tools/geo/fetch_taruma_mdt.py) em volta do autodromo; fora dele, o modelo de 30 m."""
    global _M
    def bil(g, r, c): r, c = np.clip(r, 0, g.shape[0]-1.001), np.clip(c, 0, g.shape[1]-1.001); i, j = r.astype(int), c.astype(int); u, v = r-i, c-j; return (g[i, j]*(1-v)+g[i, j+1]*v)*(1-u)+(g[i+1, j]*(1-v)+g[i+1, j+1]*v)*u
    if _M is None:
        f = os.path.join(D, "mdt25_limpo.npy")
        if not os.path.exists(f):                                    # tira as faixas do arquivo original (precisa de scipy; o Blender so le o resultado)
            from scipy.ndimage import median_filter
            g = np.load(os.path.join(D, "mdt25.npy")).astype(float); m = median_filter(g, 5); np.save(f, smooth2(np.where(abs(g-m) > .12, m, g), .7).astype("f4"))
        g = np.load(f).astype(float); X, Y = np.meshgrid(np.arange(-1000., 1001, 100), np.arange(-900., 901, 100)); _M = g, float(np.median(bil(g, (Y+1000)/2.5, (X+1100)/2.5)-longe(X, Y)))
    x, y = np.asarray(x, float), np.asarray(y, float); w = np.clip(np.minimum(1080-abs(x), 980-abs(y))/150, 0, 1); w = w*w*(3-2*w)
    return bil(_M[0], (y+MDT_D[1]+1000)/2.5, (x+MDT_D[0]+1100)/2.5)*w+(longe(x, y)+_M[1])*(1-w)


def periodic(a, wl, ds, p=6):                                   # passa-baixa suave na distancia
    f = np.fft.rfftfreq(len(a), ds); return np.fft.irfft(np.fft.rfft(a, axis=0)/(1+(f*wl)**p).reshape(-1, *[1]*(a.ndim-1)), len(a), axis=0)


def resample(p, step):
    p = np.vstack([p, p[:1]]); s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; n = round(s[-1]/step); q = np.arange(n)*s[-1]/n; return np.c_[np.interp(q, s, p[:, 0]), np.interp(q, s, p[:, 1])], s[-1]


def frame(q):
    t = np.roll(q, -1, 0)-np.roll(q, 1, 0); t /= np.hypot(*t.T)[:, None]; n = np.c_[-t[:, 1], t[:, 0]]; h = np.unwrap(np.arctan2(t[:, 1], t[:, 0])); L = np.hypot(*(np.roll(q, -1, 0)-q).T)
    dh = np.angle(np.exp(1j*(np.roll(h, -1)-np.roll(h, 1)))); return t, n, dh/(L+np.roll(L, 1))


def racing_line(q, n, lim):
    """Minimiza a curvatura dentro da pista (Gauss-Seidel projetado) em passo de 6 m."""
    k = 3; P, U = q[::k], n[::k]; m = len(P); a = np.zeros(m)
    for w in range(1500):
        for c in range(3):                                       # atualizacao em cores, vetorizada
            X = P+a[:, None]*U; r = lambda o: np.roll(X, -o, 0); g = r(-2)-4*r(-1)+6*X-4*r(1)+r(2); d = (g*U).sum(1)/6; i = np.arange(m) % 3 == c; a[i] = np.clip(a[i]-d[i]*.9, -lim, lim)
    a = np.interp(np.arange(len(q)), np.r_[np.arange(m)*k, len(q)], np.r_[a, a[0]]); return periodic(a, 30, 2.)


def speed(k, ds, slope):
    """Perfil de velocidade com aero de circuito misto; 90% da aderencia do modelo de pneu."""
    M, CL, CD, MU, RHO, PW = 900, 4., 1.08, 1.55, 1.17, 470e3; G = 9.81; g_ = lambda v: MU*.86*(G+.5*RHO*CL*v*v/M); v = np.full(len(k), 85.)
    for _ in range(60): v = np.minimum(85, np.sqrt(g_(v)/np.maximum(abs(k), 1e-5)))
    for _ in range(2):
        for i in list(range(len(k)-1, -1, -1)):                   # freada
            j = (i+1) % len(k); u = v[j]; ay = u*u*abs(k[j]); ax = .72*np.sqrt(max(0, g_(u)**2-ay**2))+.5*RHO*CD*u*u/M; v[i] = min(v[i], np.sqrt(u*u+2*ax*ds))
        for i in range(len(k)):
            j = (i+1) % len(k); u = v[i]; ay = u*u*abs(k[i]); ax = min(.6*np.sqrt(max(0, g_(u)**2-ay**2)), PW/max(u, 20)/M)-.5*RHO*CD*u*u/M-G*slope[i]; v[j] = min(v[j], np.sqrt(max(25, u*u+2*ax*ds)))
    return v


def racing(q, n, lim, h=5., lim_dir=None, alvo=None, peso=None):
    """Linha de menor curvatura com limites: conjunto ativo primal-dual (sistemas de banda), relinearizado sobre a linha anterior."""
    from scipy.sparse import csr_matrix, diags, identity
    from scipy.sparse.linalg import spsolve
    N = len(q); I = np.round(np.linspace(0, N, round(N/h), endpoint=False)).astype(int); P, U, lm, ld = q[I], n[I], lim[I], (lim if lim_dir is None else lim_dir)[I]; m = len(I); i = np.arange(m); a = np.zeros(m); pe = np.zeros(m) if peso is None else peso[I]; al = np.zeros(m) if alvo is None else alvo[I]
    for w in range(25):
        X = P+a[:, None]*U; L = np.hypot(*(np.roll(X, -1, 0)-X).T); Lp = np.roll(L, 1); d = (L+Lp)/2; M = np.roll(X, -1, 0)-np.roll(X, 1, 0); M /= np.hypot(*M.T)[:, None]; nn = np.c_[-M[:, 1], M[:, 0]]; W = 1/np.sqrt(d); ca, cb, cc = W/Lp, -W*(1/L+1/Lp), W/L; g = lambda V, c: c*(nn*V).sum(1)
        J = csr_matrix((np.r_[g(np.roll(U, 1, 0), ca), g(U, cb), g(np.roll(U, -1, 0), cc)], (np.r_[i, i, i], np.r_[(i-1) % m, i, (i+1) % m])), (m, m)); r = g(np.roll(P, 1, 0), ca)+g(P, cb)+g(np.roll(P, -1, 0), cc); H = (J.T@J+1e-9*identity(m)+diags(pe)).tocsr(); f = -(J.T@r)+pe*al; at = np.zeros(m, int); x = a.copy()
        for _ in range(60):
            fr = at == 0; x = np.where(at > 0, lm, np.where(at < 0, -ld, 0.)); x[fr] = spsolve(H[fr][:, fr].tocsc(), (f-H@x)[fr]); mu = f-H@x; nv = np.where(fr, (x > lm).astype(int)-(x < -ld), np.where(mu*at > 0, at, 0))
            if (nv == at).all(): break
            at = nv
        x = np.clip(x, -ld, lm); p = x-a; a = a+p*(.6 if w < 4 else .85)
        if abs(p).max() < .03: break
    print("linha: passos", w+1, "ultima mudanca %.3f m" % abs(p).max()); return periodic(np.interp(np.arange(N), np.r_[I, N], np.r_[a, a[0]]), 10, 1.)


def main():
    from scipy.ndimage import gaussian_filter1d
    m = np.load(os.path.join(D, "medidas.npz")); q = np.load(os.path.join(D, "eixo_limpo.npz"))["q"]; m = {x: np.interp(np.arange(len(q))/len(q), np.arange(len(m[x]))/len(m[x]), m[x]) for x in ("l", "e")}; N = len(q); q, L = resample(q, 1.) if len(q) != round(N) else (q, float(np.hypot(*(np.roll(q, -1, 0)-q).T).sum())); N = len(q); ds = L/N; ss = np.arange(N)*ds; t, n, k = frame(q); k = periodic(k, 10, ds)
    ap = lambda T_: np.interp(ss, *zip(*sorted(T_)), period=L); st5 = lambda x: np.clip(x, 0, 1)**2*(3-2*np.clip(x, 0, 1)); pulse = lambda a, b, r: st5((ss-a)/r+.5)*st5((b-ss)/r+.5)
    hw = (m["l"]+m["e"])/2; hw = np.where((ss > 2715) | (ss < 60), 6.1, np.clip(hw, 5.4, 7.8)); hw = np.where((ss > 120) & (ss < 200), np.minimum(hw, 7.4), hw); hw = periodic(np.r_[[np.median(np.take(hw, range(i-7, i+8), mode="wrap")) for i in range(N)]], 80, ds, 2)      # abaixo de 80 m as duas bordas medidas na foto nao concordam (0,04 a 0,35): e ruido
    lc = np.arange(-5, 5.1, 1.); Zc = carta(*(q[:, None]+n[:, None]*lc[None, :, None]).transpose(2, 0, 1)); li = np.arange(3, 12.1, 1.); Zi = carta(*(q[:, None]+n[:, None]*li[None, :, None]).transpose(2, 0, 1)); wi = np.clip(pulse(385, 565, 40)+pulse(1295, 1490, 40), 0, 1)     # barranco externo colado na pista: usa o lado de dentro, plano
    z = periodic(np.median(Zc, 1)*(1-wi)+np.median(Zi, 1)*wi, 210, ds, 3)          # rampa longa de pista: o mapa tem degraus que o asfalto nao tem
    from scipy.ndimage import gaussian_filter1d as nd1           # aqui dentro: o Blender importa este arquivo e nao tem scipy
    zc = float(np.median(z-ap(COTA))); z = periodic(ap(COTA), 110, ds, 3)+zc      # nivel medio da carta, forma conferida
    b = sum(np.tan(np.radians(g_))*pulse(a_, b_, tr) for a_, b_, g_, tr in INCL); b = periodic(b, 40, ds, 2)      # o terreno de 2,5 m mistura barranco e ondula dentro da curva; nao serve para a inclinacao
    off = np.arange(-44., 44.01, 1.); X = q[:, None]+n[:, None]*off[None, :, None]; road = z[:, None]+b[:, None]*off
    asl, asr = np.maximum(ap(ASF_L), hw), np.maximum(ap(ASF_R), hw); asl[(ss >= GARAGEM[0]-1) & (ss <= GARAGEM[1]+1)] = GARAGEM[3]; lar = np.where(off[None] < 0, asr[:, None], asl[:, None]); Z = road.copy(); far = np.full((N, 2), 99.)
    for i in range(N):
        r = q-q[i]; al, la = r@t[i], r@n[i]; g = abs(ss-ss[i]); g = np.minimum(g, L-g) > 150
        for e, sg in enumerate((-1, 1)):
            c = g & (abs(al) < 6) & (la*sg > 0) & (la*sg < 70)
            if c.any(): far[i, e] = (la*sg)[c].min()/2
    lo = lambda f: np.min([np.roll(f, o) for o in range(-9, 10, 3)], 0); far = np.c_[lo(far[:, 0]), lo(far[:, 1])]; pts, dzs = [q], [z-carta(*q.T)]
    for e, sg, T_ in ((0, -1, BARR_R), (1, 1, BARR_L)):              # perfil: acostamento no plano da pista, pe, crista, 44 m
        pe, cr, hc, h4 = (periodic(np.interp(ss, [x[0] for x in T_], [x[c_] for x in T_], period=L), 25, ds, 2)[:, None] for c_ in (1, 2, 3, 4)); a_ = (off[None]*sg); lb = np.maximum(asl if sg > 0 else asr, hw)[:, None]+1.; pe = np.maximum(pe, lb+.5); pe = np.maximum(pe, np.where((ss > 1628) & (ss < 2008), ap(MURO_L)+.8, 0)[:, None]) if sg > 0 else pe; cr = np.maximum(cr, pe+2.5); beira = road[np.arange(N), (44+sg*np.clip(np.round(lb[:, 0]), 1, 43)).astype(int)][:, None]
        f1 = st5((a_-lb)/np.maximum(pe-lb, 4.)); acost = road*(1-f1)+np.minimum(road, beira*.5+z[:, None]*.5)*f1; f2 = st5((a_-pe)/(cr-pe)); H = acost*(1-f2)+(z[:, None]+hc)*f2+(h4-hc)*np.clip((a_-cr)/np.maximum(44-cr, 1.), 0, 1); Z = np.where(a_ > lb, H, Z)
        ok = far[:, e] > 46; o = q+sg*44*n; pts.append(o[ok]); dzs.append((Z[:, 88 if sg > 0 else 0]-carta(*o.T))[ok])
    pts, dzs = np.vstack(pts)[::4], np.concatenate(dzs)[::4]; gx = np.arange(241)*10.-1200; A_ = np.zeros((241, 241))
    for r_, y_ in enumerate(gx): d2 = (gx[:, None]-pts[None, :, 0])**2+(y_-pts[None, :, 1])**2; w_ = np.exp(-d2/(2*18.**2))+1e-3*np.exp(-d2/(2*70.**2))+1e-9; dm = np.sqrt(d2.min(1)); A_[r_] = (w_*dzs).sum(1)/w_.sum(1)*(1-st5((dm-60)/180))
    np.save(os.path.join(D, "ajuste.npy"), A_); global _A; _A = A_; G = ground(X[..., 0], X[..., 1]); f3 = st5((abs(off)-36)/8)[None]; Z = Z*(1-f3)+G*f3
    for e, sg in enumerate((-1, 1)): f3 = st5((off[None]*sg-far[:, e:e+1]+9)/9)*(far[:, e:e+1] < 46); f3 = np.minimum(f3, st5((off[None]*sg-np.maximum(asl if sg > 0 else asr, hw)[:, None]-1)/5)); Z = Z*(1-f3)+G*f3
    KB = np.zeros((N, 4))
    for a_, b_, sg, h, w in KERBS: e = int(sg > 0); KB[:, e] = np.maximum(KB[:, e], h*pulse(a_, b_, 5)); KB[:, 2+e] = np.where((ss > a_-6) & (ss < b_+6), w, KB[:, 2+e])
    KB[:, 2:] = np.maximum(KB[:, 2:], .3); CO = np.zeros((N, 2))
    for a_, b_, sg, w in CONC: CO[:, int(sg > 0)] = np.maximum(CO[:, int(sg > 0)], w*pulse(a_, b_, 4))
    wr, wl = (np.maximum(periodic(np.minimum(np.minimum(ap(T_), 43.6), far[:, e]-.25), 12, ds, 2), hw+KB[:, 2+e]+.6) for e, T_ in enumerate((MURO_R, MURO_L))); solta_ = ((ss > 864) & (ss < 942)) | ((ss > 1062) & (ss < 1111)) | ((ss > 1390) & (ss < 1434)); wl[solta_] = np.minimum(nd1(ap(MURO_L), 1.5), 43.6)[solta_];      # o barranco real passa do meio das duas pistas
    viva = (ss > 1600) & (ss < 1850); wl[viva] = np.maximum(np.minimum(nd1(ap(MURO_L), 1.), far[:, 1]-.25), hw+KB[:, 3]+.6)[viva]; gr_ = (ss >= GARAGEM[0]-5) & (ss <= GARAGEM[1]+4); wl[gr_] = GARAGEM[3]; bx = (ss >= 2766) | (ss <= 129.5); mid = np.where(bx, ap(MURO_BOX), 0)
    for a_, b_, sg, h_ in COSTAS:
        w_ = (wl if sg > 0 else wr)[:, None]; d_ = off[None]*sg-w_-2.6; pe_ = Z[np.arange(N), (44+sg*np.clip(np.round(w_[:, 0]), 1, 43)).astype(int)][:, None]; p_ = pulse(a_, b_, 4)[:, None]; mei_ = far[:, int(sg > 0)][:, None]; p2_ = p_*np.where(mei_ < 46, st5((mei_-off[None]*sg)/6), 1)      # perto do meio das duas pistas volta ao chao: do outro lado o terreno e o mesmo
        c_ = off[None]*sg-w_; ref = np.array([np.interp(sg*(w_[i, 0]-4), off, Z[i]) for i in range(N)])[:, None]; inc_ = np.array([np.interp(sg*(w_[i, 0]-4), off, Z[i])-np.interp(sg*(w_[i, 0]-6), off, Z[i]) for i in range(N)])[:, None]/2      # chao plano ate a face: o corte nao tem rampa na frente
        plano = ref+np.clip(inc_, -.06, .04)*(c_+4); Z = np.where((c_ > -4) & (c_ < 2.7), Z+p_*np.minimum(0, plano-Z), Z); pe_ = plano+(0-c_)*np.clip(inc_, -.06, .04)
        Z = np.where((d_ > 0) & (p_ > 0), Z+p2_*np.maximum(0, pe_+h_*st5(d_/1.)-.05*np.maximum(0, d_-5)-Z), Z)
    la_ = (ss > 1380) & (ss < 1640); Z[la_] += morro(ss[la_][:, None], off[None]); c3_ = np.flatnonzero((ss > 850) & (ss < 1125)); iL = np.flatnonzero(la_)      # o mesmo morrinho nos dois trechos
    for i in c3_:
        r = X[i][:, None]-q[iL][None]; j_ = np.argmin((r**2).sum(-1), 1); k_ = iL[j_]; l_ = ((X[i]-q[k_])*n[k_]).sum(1); ds_ = ((X[i]-q[k_])*t[k_]).sum(1); Z[i] += np.where(off > 0, morro(ss[k_]+ds_, l_), 0)
    asl, asr = np.minimum(asl, wl), np.minimum(asr, wr); mask = (off[None] <= np.maximum(asl, hw+KB[:, 3]+CO[:, 1])[:, None]+.3) & (off[None] >= -np.maximum(asr, hw+KB[:, 2]+CO[:, 0])[:, None]-.3); SS, OO = np.meshgrid(ss, off, indexing="ij"); mv = np.zeros_like(mask)
    for V, w in VARIANTES:
        for (s0, l0), (s1, l1) in zip(V[:-1], V[1:]): dx, dy = s1-s0, l1-l0; f = np.clip(((SS-s0)*dx+(OO-l0)*dy)/(dx*dx+dy*dy), 0, 1); mv |= np.hypot(SS-s0-f*dx, OO-l0-f*dy) < w/2
    mask |= mv; mask = mask.astype("u1"); bri = np.zeros_like(mask, bool)
    for V in BRITA:
        V = np.array(V, float); x1, y1 = np.roll(V[:, 0], -1), np.roll(V[:, 1], -1); c_ = np.zeros_like(bri)
        for (ax, ay), bx_, by in zip(V, x1, y1): c_ ^= ((ay > OO) != (by > OO)) & (SS < (bx_-ax)*(OO-ay)/(by-ay+1e-9)+ax)
        bri |= c_
    mask[bri & (mask == 0)] = 2; gl, gr = np.maximum(asl-hw, np.where(KB[:, 1] > .003, KB[:, 3], .35)+CO[:, 1]), np.maximum(asr-hw, np.where(KB[:, 0] > .003, KB[:, 2], .35)+CO[:, 0])
    # Limite do centro do carro: roda (0,94 m do centro) a 0,2 m da linha branca onde nao ha zebra; onde ha, sobe 0,5 m nela (so encosta na da curva 1, que e alta)
    sobe = lambda e: periodic(np.where(KB[:, e] > .003, np.interp(KB[:, e], (.035, .05), (.5, .3)), -.2), 8, ds); ze, zd = sobe(1), sobe(0)
    pes, alv = np.zeros(N), np.zeros(N)
    for s_, sg in CORDA: j_ = np.abs((ss-s_+L/2) % L-L/2) < 9; pes[j_] = float(os.environ.get("CORDA", 1e-4)); alv[j_] = (hw-.94+ze)[j_] if sg > 0 else -(hw-.94+zd)[j_]
    a = racing(q, n, hw-.94+ze, lim_dir=hw-.94+zd, alvo=alv, peso=pes); lq = q+n*a[:, None]; lk = periodic(frame(lq)[2], 14, ds); slope = (np.roll(z, -1)-np.roll(z, 1))/(2*ds); v = speed(lk, ds, slope); org = np.array([*q.mean(0), Z.min()])
    with open(os.path.join(R, "game/pistas/taruma/taruma.trk"), "wb") as f:
        f.write(b"TRK2"+struct.pack("<ii3f3d", N, len(off), ds, off[0], 1., *org)); f.write(struct.pack("<8f", 13., 13., .9, .9, 1, 2, 0, 0))
        em = lambda z: np.any([(ss >= x0) & (ss <= x1) for x0, x1 in z], 0); PN = em(PNEUS_R)*1.+em(PNEUS_L)*2.+em(PNEUS4_R)*4.
        f.write(np.c_[q-org[:2], -hw, hw].astype("<f4").tobytes()); f.write((Z-org[2]).astype("<f4").tobytes()); f.write(np.c_[a, v, wr-hw, wl-hw, gr, gl, KB, mid, PN].astype("<f4").tobytes()); f.write(mask.astype("u1").tobytes())
    np.savez(os.path.join(D, "pista.npz"), q=q-org[:2], n=n, t=t, k=k, Z=Z-org[2], off=off, wr=wr, wl=wl, far=far, line=a, KB=KB, gl=gl, gr=gr, hw=hw, mid=mid, CO=CO, asl=asl, asr=asr, mask=mask == 1, bri=mask == 2, var=mv, b=b, ds=ds, org=org); json.dump({"org": org.tolist()}, open(os.path.join(D, "org.json"), "w"))
    json.dump(org.tolist(), open(os.path.join(R, "game/pistas/taruma/taruma_org.json"), "w")); open(os.path.join(R, "game/pistas/taruma/taruma.box"), "w", newline="\n").write("rug 0.9\nsorteio 1\nvia 0\ns_in 2570\ns_ent 2790\ns_volta 365\nlim0 2771\nlim1 86\nvlim 16.7\ngaragens 40\ngar_s0 2877\ngar_vao 4.85\ngar_lat 34.6\nvagas 20\nvaga0 2793\npasso 15.6\nlat_vaga 18.4\nlat_via 14.6\nsai_off 3.6\nresg_s 118\nresg_lat 16.6\nposto_s 1646\nposto_lat 12.5\n")
    print(f"L {L:.0f} m (oficial 3016), desnivel {np.ptp(z):.1f} m, rampa {slope.min()*100:.1f}..{slope.max()*100:.1f}%, inclinacao {b.min()*100:.1f}..{b.max()*100:.1f}%, largura {2*hw.min():.1f}..{2*hw.max():.1f}, raio min {1/abs(k).max():.0f} m, muros {wr.min():.1f}/{wl.min():.1f}"); tl = np.hypot(*(np.roll(lq, -1, 0)-lq).T); print(f"volta prevista {np.sum(tl/v):.1f} s, v {v.min()*3.6:.0f}-{v.max()*3.6:.0f} km/h")


if __name__ == "__main__": main()
