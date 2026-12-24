"""Medidas do volante Cosworth CCW Mk3, em milimetros.

Fonte: folha 29D-641350-P rev 7 (Cosworth, 14/01/2026), pagina 4, lida sobre grade em mm
(escala tirada das cotas 284,00 e 185,00; erro de leitura ~0,3 mm).
Eixos: origem no eixo de giro, x para a direita do piloto, y para cima.
Profundidade d: 0 no plano mais perto do piloto (frente das empunhaduras), cresce para longe dele.
Os contornos sao so a metade esquerda (x < 0); a direita e o espelho.
A versao IndyCar tem aro de 300 mm em carbono nu, sem empunhadura (noticia da Cosworth, 28/02/2025).
"""
LARGURA, ALTURA, LARGURA_INDY = 284.0, 185.0, 300.0
TOPO, BASE = 110.7, -74.3                       # y do ponto mais alto e do mais baixo
D_PAINEL, D_CASULO, D_BOTAO, D_NERVURA = 13.4, 9.9, 7.7, 7.0
D_DEGRAU, D_COSTAS, D_PLACA, D_PALHETA, D_TOTAL = 18.3, 38.0, 45.0, 64.5, 88.0
D_ROTATIVO = 5.2                                # topo dos rotativos
TELA = (-53.3, 18.7, 53.3, 81.0)                # janela visivel (area ativa da folha: 108 x 64,8)
BOTOES = [(-101.3, 86.8), (-83.3, 76.5), (-68.3, 62.0), (-66.3, 41.4), (-66.3, 21.1), (-68.2, 0.0)]
BOTAO_D, BOTAO_ANEL, BOTAO_LED = 14.6, 11.6, 5.0
CASULO_BASE, CASULO_TOPO = 11.1, 8.7            # meia largura em volta da linha que passa pelos botoes
NERVURA = (12.0, 5.0)                           # apoio de dedo entre dois botoes, concavo dos dois lados
ROTATIVOS = [(-39.2, -11.4), (-17.7, -35.6)]
ROT_ANEL, ROT_BASE, ROT_TAMPA, ROT_FENDA = (25.6, 23.0), 14.6, 11.0, 4.6
LEDS = [(-50.0, 95.3), (-38.8, 97.2), (-27.5, 98.7), (-16.7, 99.7), (-5.7, 100.2)]
LEDS_ESTADO = [(-72.3, 89.0), (-65.2, 91.0), (-65.2, 84.0)]
LED_D = 4.4
LETREIRO = (-39.0, 83.2, 39.0, 92.8)
RODA_POLEGAR = dict(x=(-85.5, -79.5), y=11.6, raio=12.4, dentes=12)
# arco de cima: borda de fora e borda do rebaixo do painel
ARCO_FORA = [(-90, 96.0), (-86.5, 96.2), (-83, 97), (-80, 98), (-75, 100), (-70, 101.5), (-60, 103.8), (-50, 106),
             (-40, 108), (-30, 109.5), (-20, 110.3), (-10, 110.6), (0, 110.7)]
ARCO_DENTRO = [(-86, 91), (-80, 94), (-75, 95.5), (-70, 97), (-60, 99.5), (-50, 101.6), (-40, 103.8), (-30, 105.3),
               (-20, 106.2), (-10, 106.5), (0, 106.6)]
CASULO_SILHUETA = [(-111.5, 92.2), (-109, 95), (-106, 97.2), (-103, 98.2), (-100, 98.1), (-97, 97.4), (-94, 96.6), (-90, 96)]
# aberturas para as maos na carcaca (sentido horario)
ABERTURA_CIMA = [(-107, 50), (-104, 54.5), (-100, 60), (-96, 65), (-94, 66.8), (-91, 67.3), (-87, 66.6), (-83, 64),
                 (-80, 61), (-78.3, 57), (-77.6, 52), (-77.6, 35), (-78.5, 31.5), (-80.5, 29), (-83, 27), (-86, 25.6),
                 (-92, 24.6), (-100, 23.6), (-106, 23.6), (-109, 25), (-112, 28.5), (-114, 33), (-114.2, 38), (-113, 42.5)]
ABERTURA_BAIXO = [(-86.5, -2), (-90, 0), (-95, 2.5), (-100, 4), (-105, 5), (-109, 4.7), (-112, 3.2), (-114, 1),
                  (-114.6, -2), (-114.5, -8), (-112, -18), (-108, -30), (-103, -43), (-98, -53), (-95.5, -55.5),
                  (-92, -56.3), (-89, -58.5), (-80, -57.5), (-70, -55.8), (-65, -53.5), (-61, -50.5), (-58.5, -47),
                  (-57.3, -43), (-57.2, -39), (-58, -36), (-60, -32.5), (-64, -28), (-70, -21.5), (-78, -12.5)]
BASE_FORA = [(-84, -67.5), (-70, -65), (-55, -62.3), (-42, -60.5), (-30, -59.9), (-20, -59.6), (0, -59.0)]
PAINEL_BAIXO = [(-64, -16), (-31, -49.5), (-28, -51.2), (-25, -52), (-20, -52.5), (0, -52.2)]
JUNTA = [(-57.3, -43.5), (-42.5, -59.5)]        # emenda entre a carcaca e o braco de baixo
# ilha de carbono entre a tela e os rotativos: barra com pontas redondas e a lingua do meio
ILHA_BARRA = (-55.0, 4.9, 55.0, 12.4)
ILHA_LINGUA = [(-22, 4.9), (-19.8, 4), (-18.5, 2), (-17.3, -2), (-16, -10), (-13, -15), (-9, -18.8), (-5, -20.6), (0, -21.3)]
# costas: cubo de 6 parafusos, engate rapido, palhetas
CUBO_R, CUBO_FUROS = 42.0, [(0, 35), (-30.3, 17.5), (-30.3, -17.5), (0, -34.6)]
ENGATE_FLANGE, ENGATE_CORPO = (-22.5, -17.2, 22.5, 21.0), 14.0
PALHETA_TROCA = [(-106.5, 38.5), (-78, 40.5), (-78, 1), (-104, -1)]
"""Vista de dentro da versao IndyCar (fotos da Cosworth): furos de fixacao da empunhadura no aro, raio de meio fino,
roda de polegar amarela a esquerda e azul a direita, 4 botoes atras, palheta de troca de empurrar e puxar."""
