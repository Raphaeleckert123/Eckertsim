"""Pintura do Sigma V8 no 121 (Tech Force, Taruma, abril de 2025): a do no 12 (sigma_pintura.py) com o azul mais vivo, bico em V, numero em quadro preto e rabeta preta. Sem logotipo de marca: ficam o nome do piloto e o da equipe, em letra comum.
Posicoes lidas nas fotos (docs/sigma_v8.md). Uso: python sigma_v8_pintura.py -> build/tex/sigma_v8.png"""
import os
from PIL import Image, ImageDraw, ImageFilter
import sigma_pintura as SP
from sigma_pintura import P, X, T, lado, cab, SOL, fino, escreve, BRANCO, PRETO, VERDE, AMAR
AZUL = (22, 42, 158)


def pinta():
    im = Image.new("RGB", (4096, 4096), AZUL); g = ImageDraw.Draw(im); pol = lambda Q, c: g.polygon(Q, c)
    # bico: V branco de ponta redonda, aberto ate o para-brisa, com o numero em quadro preto
    FX = fino([(885, 0), (880, 28), (858, 52), (800, 68), (427, 122), (132, 178), (-98, 236), (-160, 256)]); pol([(X(f), T(l)) for f, l in FX]+[(X(f), T(-l)) for f, l in FX[::-1]], BRANCO)
    pol([(X(f), T(l)) for f, l in ((330, -118), (330, 118), (120, 118), (120, -118))], PRETO); escreve(im, "121", 118, 196, 215, T(0), BRANCO, gira=-90); escreve(im, "TECH FORCE", 34, 176, 480, T(0), (30, 34, 70), gira=-90)
    for s in (1, -1):
        z = lado(s); q = lambda Q, c: pol([(X(f), z(h)) for f, h in Q], c); e = s < 0
        # para-lama dianteiro: L branco e o canto preto; o nome da equipe em cima dele
        q([(-330, 40), (-385, 230), (-410, 300), (-440, 330), (-500, 342), (-880, 322), (-880, 40)], BRANCO); q([(-449, 40), (-505, 235), (-520, 262), (-550, 280), (-600, 284), (-880, 268), (-880, 40)], PRETO)
        escreve(im, "TECH FORCE", 62, 400, -640, z(408), (12, 14, 40), esp=e)
        # flanco: preto embaixo, com o filete branco que desce ate o vao do radiador
        A = fino([(-880, 300), (-1100, 296), (-1462, 262), (-1750, 205), (-2110, 128)]); B = fino([(-880, 280), (-1100, 274), (-1462, 226), (-1750, 158), (-2110, 82)]); q([(-880, 30)]+A+[(-2110, 30)], PRETO); q(A+B[::-1], BRANCO)
        q([(-900, 175), (-1330, 180), (-1470, 100), (-900, 85)], (96, 100, 108))
        # antes da roda de tras: painel preto com o numero; rabeta azul em cima e preta embaixo
        q([(-2150, 30), (-2150, 330), (-2520, 330), (-2520, 30)], PRETO); escreve(im, "121", 118, 190, -2385, z(200), BRANCO, esp=e); q([(-3180, 400), (-3560, 545), (-3560, 30), (-3180, 30)], PRETO)
        # bandeira no dorso: moldura branca, verde, losango e faixa
        z = cab(s)
        q([(-1366, 575), (-1445, 775), (-1475, 800), (-1530, 800), (-2215, 578)], BRANCO); q([(-1420, 582), (-1490, 752), (-1530, 762), (-2110, 582)], VERDE); q([(-1500, 648), (-1600, 726), (-1690, 706), (-1650, 600), (-1590, 588)], AMAR); q([(-1870, 640), (-2060, 588), (-1840, 588)], AMAR); q([(-1660, 640), (-1700, 668), (-1800, 660), (-1800, 588), (-1650, 588)], (20, 60, 160)); q([(-1655, 640), (-1700, 672), (-1800, 664), (-1800, 636), (-1705, 645), (-1655, 612)], BRANCO)
        # filete em V da tampa do pontao
        t = lambda Q, c: pol([(X(f), T(s*l)) for f, l in Q], c); V = [(-700, 556), (-1000, 668), (-1235, 772), (-1500, 640), (-1810, 470)]; W = [(f+(25 if i > 2 else 0), l-34) for i, (f, l) in enumerate(V)]; t(V+W[::-1], BRANCO)
    escreve(im, "KRAUCHER", 44, 330, -560, T(0), BRANCO, gira=-90)
    for n, c in (("azul", AZUL), ("branco", BRANCO), ("preto", PRETO)): x = int(SOL[n][0]*4096); g.rectangle((x-50, 4096-25-22, x+50, 4096), c)
    d = os.path.join(P.R, "build/tex"); os.makedirs(d, exist_ok=True); im.filter(ImageFilter.GaussianBlur(.7)).save(os.path.join(d, "sigma_v8.png"))


if __name__ == "__main__": os.makedirs(os.path.join(P.R, "build/tex"), exist_ok=True); P.colmeia(); pinta()
