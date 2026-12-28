"""Pintura do MC40 em projecao: faixa de cima (f, l) e um lado para cada flanco (f, z). 4600 mm em 4096 pontos. Sem logotipo de marca.
Uso: python mc40_pintura.py  -> game/carros/mc40/fonte/mc40_<2026|2022>.png"""
import os
from PIL import Image, ImageDraw, ImageFont
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); K = 4096/4600; F0 = 1250; FT = "C:/Windows/Fonts/"
X = lambda f: (F0-f)*K                                   # frente a esquerda da imagem
T = lambda l: 900*K+l*K                                  # vista de cima: l > 0 (esquerda do carro) para baixo
def lado(s): b = (1830*K if s > 0 else 2950*K); return lambda z: b+(1080-z)*K


def escreve(im, txt, fonte, alt, f, y, cor, gira=0, esp=False):
    ft = ImageFont.truetype(FT+fonte, int(alt*K*1.4)); b = ft.getbbox(txt); t = Image.new("L", (b[2]-b[0]+8, b[3]-b[1]+8), 0); ImageDraw.Draw(t).text((4-b[0], 4-b[1]), txt, 255, font=ft)
    if esp: t = t.transpose(Image.FLIP_LEFT_RIGHT)
    if gira: t = t.rotate(gira, expand=True, resample=Image.BICUBIC)
    im.paste(Image.new("RGB", t.size, cor), (int(X(f)-t.size[0]/2), int(y-t.size[1]/2)), t)


def pinta(ano):
    branco, preto, verm = (194, 195, 194), (10, 10, 12), (196, 22, 26); im = Image.new("RGB", (4096, 4096), branco if ano == 2026 else preto); g = ImageDraw.Draw(im); q = lambda f0, f1, a, b, c: g.rectangle([X(f0), min(a, b), X(f1), max(a, b)], c)
    if ano == 2026:
        for s in (1, -1):                                # duas faixas pretas debruadas de vermelho, por cima do carro todo
            for a, b, c in ((50, 64, verm), (64, 192, preto), (192, 206, verm)): q(1250, -1500, T(s*a), T(s*b), c)
        q(1250, -1500, T(-50), T(50), branco)
        for s in (1, -1):
            z = lado(s)
            for a, b, c in ((225, 236, verm), (246, 336, preto), (346, 357, verm)): q(-480, -2180, z(a), z(b), c)
            escreve(im, "5", "georgiaz.ttf", 235, -2990, z(545), preto, esp=s < 0); escreve(im, "MC TUBARÃO", "ariblk.ttf", 60, -1130, z(520), preto, gira=0, esp=s < 0)
            for q_ in (((780, 668), (780, 540), (800, 540), (800, 648), (890, 640), (890, 545), (910, 545), (910, 660)), ((835, 525), (835, 455), (892, 448), (892, 492), (876, 492), (876, 470), (852, 472), (852, 525))): g.polygon([(X(f), T(s*l)) for f, l in q_], preto)     # recorte dos farois na foto de frente de 2026
        escreve(im, "5", "georgiaz.ttf", 200, 130, T(560), preto, gira=-90); escreve(im, "MC TUBARÃO", "ariblk.ttf", 48, 520, T(0), preto, gira=-90)
    else:
        for s in (1, -1):
            z = lado(s); escreve(im, "5", "georgiaz.ttf", 235, -2990, z(545), (232, 232, 232), esp=s < 0); escreve(im, "MC TUBARÃO", "ariblk.ttf", 62, -1290, z(500), (232, 232, 232), esp=s < 0)
            g.polygon([(X(f), T(s*l)) for f, l in ((985, 640), (930, 610), (840, 612), (740, 640), (640, 690), (598, 735), (606, 765), (660, 790), (760, 800), (860, 765), (940, 705))], (52, 62, 74))
        escreve(im, "MC TUBARÃO", "ariblk.ttf", 70, 120, T(0), (232, 232, 232), gira=-90)
    d = os.path.join(R, "build/tex"); os.makedirs(d, exist_ok=True); im.save(os.path.join(d, f"mc40_{ano}.png"))


def colmeia(n=256):
    """Tela de alveolos hexagonais, repete sem emenda: 4 por 60 mm."""
    import numpy as np
    x, y = np.meshgrid(np.arange(n)/n*4, np.arange(n)/n*4); a = np.full((n, n), 9.); s = 1.; h = 1.
    P = [(i+(j % 2)*.5, j) for i in range(-1, 6) for j in range(-1, 6)]; d = np.sort(np.stack([np.hypot(x-p, y-q) for p, q in P]), 0); e = d[1]-d[0]
    v = np.clip((.17-e)/.05, 0, 1); im = (4+58*v).astype("u1"); Image.fromarray(np.dstack([im]*3)).save(os.path.join(R, "build/tex/colmeia.png")); a = np.clip((.20-e)/.08, 0, 1)*255; Image.fromarray(np.dstack([np.full((n, n), 40.)]*3+[a]).astype("u1"), "RGBA").save(os.path.join(R, "build/tex/tela.png"))


if __name__ == "__main__": colmeia(); pinta(2026); pinta(2022)
