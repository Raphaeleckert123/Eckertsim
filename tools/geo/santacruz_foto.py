"""Foto aerea do autodromo de Santa Cruz do Sul so para medir e achar as arvores (fica em data/raw, fora do repositorio): 0,2 m por pixel, x de -650 a 450, y de -500 a 850."""
import os, math, io, urllib.request
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
import santacruz_tracado as V
O = os.path.join(V.R, 'data/raw/santacruz'); Z = 18; n = 256 * 2 ** Z; X0, X1, Y0, Y1 = -650, 450, -500, 850
px = lambda la, lo: ((lo + 180) / 360 * n, (1 - math.asinh(math.tan(math.radians(la))) / math.pi) / 2 * n)
def main():
    os.makedirs(O, exist_ok=True); x0, y0 = px(V.LA0 + Y1 / V.KY, V.LO0 + X0 / V.KX); x1, y1 = px(V.LA0 + Y0 / V.KY, V.LO0 + X1 / V.KX); a, b, c, d = (int(v // 256) for v in (x0, x1, y0, y1)); M = Image.new('RGB', ((b - a + 1) * 256, (d - c + 1) * 256))
    def t(q): return q, Image.open(io.BytesIO(urllib.request.urlopen(f'https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{Z}/{q[1]}/{q[0]}', timeout=20).read())).convert('RGB')
    with ThreadPoolExecutor(8) as ex:
        for q, i in ex.map(t, [(x, y) for x in range(a, b + 1) for y in range(c, d + 1)]): M.paste(i, ((q[0] - a) * 256, (q[1] - c) * 256))
    M.crop((int(x0 - a * 256), int(y0 - c * 256), int(x1 - a * 256), int(y1 - c * 256))).resize((5500, 6750), Image.LANCZOS).save(os.path.join(O, 'foto.png'))
if __name__ == '__main__': main()
