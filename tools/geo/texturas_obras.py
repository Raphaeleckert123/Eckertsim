"""Faixas de muro, placas de frenagem e telao das pistas de rua -> game/pistas/stpete/texturas/obras_faixas.png. Marcas inventadas do proprio jogo."""
import os, sys
from PIL import Image, ImageDraw, ImageFont
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(R, "tools/geo")); from patrocinios import cola; F = lambda n: ImageFont.truetype("C:/Windows/Fonts/bahnschrift.ttf", n)
im = Image.new("RGB", (2048, 1024)); d = ImageDraw.Draw(im)
FX = [("INDYSIM", "#0b1f4d", "#ffffff"), ("ECKERT MOTOR", "#e8671b", "#ffffff"), ("GRAND PRIX", "#f2f0ea", "#b3121d"), ("ST. PETERSBURG", "#0c6b78", "#ffffff"), ("ECKERTSIM", "#15171c", "#f3b61f"), ("BAYFRONT", "#f2f0ea", "#0b1f4d")]
for k, (t, a, b) in enumerate(FX):                                    # seis faixas de 1024 x 256 (proporcao 4:1)
    x, y = (k % 2)*1024, (k//2)*256; d.rectangle((x, y, x+1023, y+255), a); n = 190
    while d.textlength(t, F(n)) > 940: n -= 6
    d.text((x+512, y+128), t, b, F(n), "mm")
cola(im, (0, 0, 1024, 256), "logo", .82); cola(im, (0, 512, 1024, 256), "simbolo", .84)
for k, t in enumerate(("3", "2", "1")): x = k*256; d.rectangle((x, 768, x+255, 1023), "#f4f4f0"); d.rectangle((x+8, 776, x+247, 1015), outline="#111111", width=8); d.text((x+128, 898), t, "#111111", F(220), "mm")
d.rectangle((768, 768, 1023, 1023), "#f2c500")                        # painel de luz do posto
[d.ellipse((768+a*32+5, 768+b*32+5, 768+a*32+27, 768+b*32+27), "#fff3a0") for a in range(8) for b in range(8)]
x = 1024; d.rectangle((x, 768, 2047, 1023), "#0a1022"); d.polygon([(x+30, 800), (x+470, 800), (x+440, 850), (x, 850)], "#e8671b"); d.text((x+40, 825), "CLASSIFICAÇÃO", "#ffffff", F(40), "lm")      # telao
for k in range(5): d.text((x+40, 872+30*k), f"{k+1}   CARRO {(7, 26, 10, 5, 60)[k]}", "#dfe6f5", F(26), "lm"); d.text((x+470, 872+30*k), f"+{(0, .4, 1.1, 1.9, 2.6)[k]:.1f}", "#f3b61f", F(26), "rm")
d.rectangle((x+520, 790, 2030, 1003), "#24466e"); d.polygon([(x+520, 1003), (x+700, 880), (x+850, 880), (2030, 1003)], "#5b5d63"); cola(im, (x+600, 796, 340, 78), "logo", .86)
im.save(os.path.join(R, "game/pistas/stpete/texturas/obras_faixas.png"))
