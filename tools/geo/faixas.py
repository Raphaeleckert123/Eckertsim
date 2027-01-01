"""Faixas coloridas dos muros das pistas de rua (nomes do proprio jogo, sem marca de ninguem) -> game/pistas/comum/texturas/faixa_<cor>.png, 16 x 1 m."""
import os, sys
from PIL import Image, ImageDraw, ImageFont
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(R, "tools/geo")); from patrocinios import cola; FONTE = "C:/Windows/Fonts/ariblk.ttf"
CORES = dict(preta=((14, 14, 17), (232, 232, 232)), vermelha=((176, 16, 28), (245, 245, 245)), azul=((14, 62, 150), (245, 245, 245)), roxa=((92, 28, 140), (240, 232, 250)), laranja=((240, 240, 238), (214, 74, 16)), verde=((10, 118, 70), (245, 245, 245)), clara=((236, 236, 232), (190, 22, 36)), amarela=((226, 186, 20), (20, 20, 22)))
TXT = ("LONG BEACH", "", "ECKERT SIM")      # no meio vai o logotipo
for nome, (f, t) in CORES.items():
    im = Image.new("RGB", (4096, 256), f); D = ImageDraw.Draw(im); ft = ImageFont.truetype(FONTE, 150)
    for i, x in enumerate(TXT): w = D.textlength(x, font=ft); D.text((i*4096/3+4096/6-w/2, 18), x, fill=t, font=ft); D.rectangle((i*4096/3-6, 0, i*4096/3+6, 256), fill=tuple(int(c*.72) for c in f))
    if nome in ("laranja", "clara"): D.rectangle((0, 226, 4096, 256), fill=t); D.rectangle((0, 0, 4096, 22), fill=(16, 50, 130) if nome == "laranja" else t)
    cola(im, (4096 // 3 + 6, 0, 4096 // 3 - 6, 256), "logo", .8)
    im.resize((2048, 128), Image.LANCZOS).save(os.path.join(R, "game/pistas/comum/texturas", f"faixa_{nome}.png"))
