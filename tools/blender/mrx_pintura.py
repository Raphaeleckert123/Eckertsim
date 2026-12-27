"""Pintura do MRX de 2009 (vermelho e prata, numero 28) no mapa de mc40.pinta_uv: uma vista de cima e uma para cada flanco. Sem logotipo de marca.
As divisas de cor sao as proprias curvas medidas do carro. Uso: python mrx_pintura.py -> build/tex/mrx.png"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import surf, mc40_pintura as P
from mc40_pintura import X, T, lado, R, K
VERM, PRATA, BRANCO, FIO = (190, 14, 20), (196, 201, 206), (222, 223, 224), (28, 24, 26)
def fino(C, n=200): C = np.asarray(C, float); t = surf.chord(C[:, None], .6); return surf.spl(t, C, np.linspace(0, t[-1], n))
def fonte(alt):
    for f in ("C:/Windows/Fonts/ariali.ttf", "/usr/share/fonts/truetype/freefont/FreeSansBoldOblique.ttf"):
        if os.path.exists(f): return ImageFont.truetype(f, int(alt*K*1.4))
def numero(im, txt, alt, f, y, cor, gira=0, esp=False, larg=0):
    ft = fonte(alt); b = ft.getbbox(txt); t = Image.new("L", (b[2]-b[0]+8, b[3]-b[1]+8), 0); ImageDraw.Draw(t).text((4-b[0], 4-b[1]), txt, 255, font=ft); t = t.resize((int(larg*abs(T(1)-T(0))), int(alt*abs(X(1)-X(0)))), Image.LANCZOS) if larg else t; t = t.transpose(Image.FLIP_LEFT_RIGHT) if esp else t; t = t.rotate(gira, expand=True, resample=Image.BICUBIC) if gira else t; im.paste(Image.new("RGB", t.size, cor), (int(X(f)-t.size[0]/2), int(y-t.size[1]/2)), t)


def pinta(ombro, ombrot, interno, faixa):
    im = Image.new("RGB", (4096, 4096), VERM); g = ImageDraw.Draw(im)
    def poli(Q, cor): g.polygon(Q, cor); g.line(Q+[Q[0]], FIO, 5, joint="curve")
    O, OT, N, FX = fino(ombro), fino(ombrot), fino(interno), fino(faixa); e = 700
    for s in (1, -1):
        t = lambda C: [(X(f), T(s*l)) for f, l, z in C]
        # para-lama dianteiro prata, da ponta ate a faixa do flanco
        fim = [(f, l, 0) for f, l in ((-300, 625), (-460, 700), (-717, 775), (-1334, 850), (-1884, 880), (-2130, 850))]; poli(t(list(O)+fim[::-1]+list(N[::-1])), PRATA)
        # para-lama traseiro prata
        poli(t(list(OT)+[(-3230, 850, 0), (-3230, 560, 0), (-2950, 575, 0), (-2600, 612, 0), (-2300, 660, 0), (-2129, 800, 0)]), PRATA)
        poli([(X(f), T(s*l)) for f, l in ((345, 160), (330, 235), (300, 310), (262, 365), (228, 420), (215, 470), (240, 520), (200, 560), (60, 560), (40, 300), (180, 232), (300, 190))], PRATA)
        z = lado(s); b = lambda C, dz=0: [(X(f), z(h+dz)) for f, l, h in C]
        poli(b(O)+[(X(-1884), z(1080)), (X(700), z(1080)), (X(700), z(32))], PRATA); poli(b(OT)+[(X(-3230), z(1080)), (X(-2129), z(1080))], PRATA)
        g.line(b(O), FIO, 6); numero(im, "28", 150, -1150, z(250), BRANCO, esp=s < 0)
    # faixa em U do bico, que continua pelos lados da cabine
    U = [(f, l) for f, l, z in FX]; poli([(X(f), T(l)) for f, l in U]+[(X(f), T(-l)) for f, l in U[::-1]], PRATA)
    W = [(432, 0, 0), (427, 22, 0), (415, 42, 0), (396, 66, 0), (374, 86, 0), (340, 108, 0), (290, 133, 0), (232, 154, 0), (160, 178, 0), (110, 191, 0), (0, 219, 0), (-124, 250, 0), (-206, 268, 0), (-320, 292, 0), (-450, 330, 0), (-597, 398, 0), (-954, 545, 0), (-1428, 592, 0), (-1890, 616, 0), (-2309, 648, 0)]; V = [(f, l) for f, l, _ in fino(W)]; poli([(X(f), T(l)) for f, l in V]+[(X(f), T(-l)) for f, l in V[::-1]], VERM)
    numero(im, "28", 170, 165, T(12), PRATA, gira=-90, larg=335)
    for u, cor in ((.985, VERM), (.955, PRATA), (.925, BRANCO)): x = int(u*4096); g.rectangle((x-50, 4096-61-50, x+50, 4096), cor)
    d = os.path.join(R, "build/tex"); os.makedirs(d, exist_ok=True); im.filter(ImageFilter.GaussianBlur(.9)).save(os.path.join(d, "mrx.png"))


if __name__ == "__main__":
    P.colmeia()
    FAIXA = [(581, 0, 0), (577, 30, 0), (566, 56, 0), (540, 84, 0), (513, 103, 0), (481, 124, 0), (430, 143, 0), (384, 160, 0), (325, 179, 0), (250, 203, 0), (127, 237, 0), (-20, 273, 0), (-98, 285, 0), (-283, 322, 0), (-595, 484, 0), (-940, 645, 0), (-1419, 687, 0), (-1885, 707, 0), (-2305, 739, 0)]     # contorno do U lido em duas fotos (frente e tres quartos 1), que concordam em 15 mm
    import ast; src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "mrx.py"), encoding="utf8").read(); g = {n: ast.literal_eval(src.split("\n"+n+" = ")[1].split("\n")[0]) for n in ("OMBRO", "OMBROT", "INTERNO")}; pinta(g["OMBRO"], g["OMBROT"], g["INTERNO"], FAIXA)
