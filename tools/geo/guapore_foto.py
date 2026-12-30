"""Foto aerea de Guapore so para medir (fica em data/raw, fora do repositorio). Saida: foto.jpg em malha local de 0,4 m e foto_marcas.jpg com o eixo e a distancia."""
import os, io, math, json, numpy as np, urllib.request
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); O = os.path.join(R, 'data/raw/guapore'); LA0, LO0 = -28.8465, -51.8525; KX, KY = math.cos(math.radians(LA0)) * 111320, 110850.; Z = 18; n = 256 * 2 ** Z
px = lambda la, lo: ((lo + 180) / 360 * n, (1 - math.asinh(math.tan(math.radians(la))) / math.pi) / 2 * n)
x0, y0 = px(LA0 + 640 / KY, LO0 - 640 / KX); x1, y1 = px(LA0 - 640 / KY, LO0 + 640 / KX); a, b, c, d = int(x0 // 256), int(x1 // 256), int(y0 // 256), int(y1 // 256); M = Image.new('RGB', ((b - a + 1) * 256, (d - c + 1) * 256))
def t(q):
    u = f'https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{Z}/{q[1]}/{q[0]}'
    return q, Image.open(io.BytesIO(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'track-research/1.0'}), timeout=20).read())).convert('RGB')
with ThreadPoolExecutor(8) as ex:
    for q, i in ex.map(t, [(x, y) for x in range(a, b + 1) for y in range(c, d + 1)]): M.paste(i, ((q[0] - a) * 256, (q[1] - c) * 256))
F = M.crop((int(x0 - a * 256), int(y0 - c * 256), int(x1 - a * 256), int(y1 - c * 256))).resize((3200, 3200), Image.LANCZOS); F.save(os.path.join(O, 'foto.jpg'), quality=93)
r = os.path.join(R, 'data/guapore/relevo.npz')
if os.path.exists(r):
    k = np.load(r); E = k['eixo']; D = ImageDraw.Draw(F); p = [(1600 + e[0] / .4, 1600 - e[1] / .4) for e in E]; D.line(p + p[:1], fill=(255, 255, 0), width=2)
    for i in range(0, len(p), 20): D.text((p[i][0] + 8, p[i][1] - 8), str(int(k['s'][i])), fill=(0, 255, 255), font_size=30); D.ellipse([p[i][0] - 5, p[i][1] - 5, p[i][0] + 5, p[i][1] + 5], fill=(255, 0, 0))
    F.resize((1500, 1500), Image.LANCZOS).save(os.path.join(O, 'foto_marcas.jpg'), quality=88)
print('ok', F.size)
