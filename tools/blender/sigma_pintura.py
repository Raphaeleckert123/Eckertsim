"""Pintura do Sigma G5 no 12 (Tarumã, 2023): azul, faixa branca no bico, flanco preto com filetes brancos e a bandeira no dorso. Sem logotipo de marca; o nome no flanco e o do piloto.
Posicoes lidas nas fotos (docs/sigma_medidas.md). Uso: python sigma_pintura.py -> build/tex/sigma.png"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mc40_pintura as P, surf
from sigma_mapa import X, T, lado, cab, K, SOL
AZUL, BRANCO, PRETO, VERDE, AMAR = (14, 44, 168), (226, 228, 231), (12, 12, 14), (22, 116, 62), (236, 168, 32)
def fino(C, n=60): C = np.array([(*c, 0) for c in C], float); t = surf.chord(C[:, None], .6); return [tuple(q[:2]) for q in surf.spl(t, C, np.linspace(0, t[-1], n))]
def fonte(alt, inclinada=False):
    for f in (("C:/Windows/Fonts/ariblk.ttf", "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf", "/usr/share/fonts/truetype/freefont/FreeSansBold.ttf")):
        if os.path.exists(f): return ImageFont.truetype(f, int(alt*K*1.38))
def escreve(im, txt, alt, larg, f, y, cor, gira=0, esp=False):
    """Texto com altura e largura dadas em mm, centrado em (f, y)."""
    ft = fonte(alt*3); b = ft.getbbox(txt); t = Image.new("L", (b[2]-b[0]+4, b[3]-b[1]+4), 0); ImageDraw.Draw(t).text((2-b[0], 2-b[1]), txt, 255, font=ft); t = t.resize((int(larg*K), int(alt*K)), Image.LANCZOS)
    if esp: t = t.transpose(Image.FLIP_LEFT_RIGHT)
    if gira: t = t.rotate(gira, expand=True, resample=Image.BICUBIC)
    im.paste(Image.new("RGB", t.size, cor), (int(X(f)-t.size[0]/2), int(y-t.size[1]/2)), t)


def pinta():
    im = Image.new("RGB", (4096, 4096), AZUL); g = ImageDraw.Draw(im)
    # bico: faixa branca (curva FAIXA medida em seis fotos) e o numero
    FX = fino([(948, 0), (940, 30), (900, 66), (710, 118), (427, 167), (132, 215), (-98, 250), (-160, 262)]); g.polygon([(X(f), T(l)) for f, l in FX]+[(X(f), T(-l)) for f, l in FX[::-1]], BRANCO)
    escreve(im, "12", 190, 210, 330, T(0), (20, 20, 24), gira=-90)
    for s in (1, -1):
        z = lado(s); q = lambda Q, c: g.polygon([(X(f), z(h)) for f, h in Q], c); e = s < 0
        # para-lama dianteiro: L branco e o canto preto
        q([(-330, 40), (-385, 230), (-410, 300), (-440, 330), (-500, 342), (-880, 322), (-880, 40)], BRANCO); q([(-449, 40), (-505, 235), (-520, 262), (-550, 280), (-600, 284), (-880, 268), (-880, 40)], PRETO)
        # flanco: preto embaixo, com o filete branco que desce ate o vao do radiador
        A = fino([(-880, 300), (-1100, 296), (-1462, 262), (-1750, 205), (-2110, 128)]); B = fino([(-880, 280), (-1100, 274), (-1462, 226), (-1750, 158), (-2110, 82)]); q([(-880, 30)]+A+[(-2110, 30)], PRETO); q(A+B[::-1], BRANCO)
        q(fino([(-1735, 212), (-1900, 222), (-2110, 246)])+[(-2110, 224), (-1900, 206)], BRANCO); q([(-900, 175), (-1330, 180), (-1470, 100), (-900, 85)], (96, 100, 108))
        # traseira: preto embaixo, filete branco antes da roda e outro na cauda
        q([(-2150, 30), (-2150, 235), (-2520, 298), (-2520, 30)], PRETO); q([(-2155, 212), (-2155, 246), (-2520, 298), (-2520, 251)], BRANCO); q([(-3180, 400), (-3560, 545), (-3560, 30), (-3180, 30)], PRETO); q([(-3205, 372), (-3190, 412), (-3560, 540), (-3560, 472)], BRANCO)
        q([(-3265, 140), (-3265, 345), (-3490, 345), (-3490, 140)], BRANCO); escreve(im, "12", 130, 150, -3377, z(240), PRETO, esp=e)
        escreve(im, "KRAUCHER", 150, 877, -1330, z(425), BRANCO, esp=e)
        # bandeira no dorso: moldura branca, verde, losango e faixa
        z = cab(s)
        q([(-1366, 575), (-1445, 775), (-1475, 800), (-1530, 800), (-2215, 578)], BRANCO); q([(-1420, 582), (-1490, 752), (-1530, 762), (-2110, 582)], VERDE); q([(-1500, 648), (-1600, 726), (-1690, 706), (-1650, 600), (-1590, 588)], AMAR); q([(-1870, 640), (-2060, 588), (-1840, 588)], AMAR); q([(-1660, 640), (-1700, 668), (-1800, 660), (-1800, 588), (-1650, 588)], (20, 60, 160)); q([(-1655, 640), (-1700, 672), (-1800, 664), (-1800, 636), (-1705, 645), (-1655, 612)], BRANCO)
        # divisa do pontao em V, com preto por dentro
        t = lambda Q, c: g.polygon([(X(f), T(s*l)) for f, l in Q], c)
        t([(-700, 556), (-1000, 668), (-1235, 772), (-1500, 640), (-1810, 470), (-1790, 440), (-700, 440)], BRANCO); t([(-760, 540), (-1000, 628), (-1225, 728), (-1480, 604), (-1730, 470), (-1700, 430), (-760, 430)], PRETO)
    escreve(im, "KRAUCHER", 44, 330, -560, T(0), BRANCO, gira=-90)
    for n, c in (("azul", AZUL), ("branco", BRANCO), ("preto", PRETO)): x = int(SOL[n][0]*4096); g.rectangle((x-50, 4096-25-22, x+50, 4096), c)
    d = os.path.join(P.R, "build/tex"); os.makedirs(d, exist_ok=True); im.filter(ImageFilter.GaussianBlur(.7)).save(os.path.join(d, "sigma.png"))


if __name__ == "__main__": os.makedirs(os.path.join(P.R, "build/tex"), exist_ok=True); P.colmeia(); pinta()
