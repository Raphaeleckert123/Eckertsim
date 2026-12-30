"""Relevo publico de Guapore no eixo da pista: ANA (se cobrir) e Copernicus GLO-30. Saida: data/guapore/relevo.npz (eixo a cada 5 m, altura de cada fonte)."""
import os, sys, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tif_remoto import Tif
from fetch_taruma_mdt import geo2sad, albers
from scipy.interpolate import splprep, splev
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); D = os.path.join(R, 'data/guapore')
el = {e['id']: np.array([[p['lat'], p['lon']] for p in e['geometry']]) for e in json.load(open(os.path.join(D, 'osm.json'), encoding='utf-8'))['elements'] if 'geometry' in e}
LA0, LO0 = -28.8465, -51.8525; KX, KY = np.cos(np.radians(LA0)) * 111320, 110850.
xy = lambda g: np.c_[(g[:, 1] - LO0) * KX, (g[:, 0] - LA0) * KY]
a, b = xy(el[103598914]), xy(el[446405589]); d = lambda p, q: np.hypot(*(p - q))
if d(a[-1], b[0]) > d(a[-1], b[-1]): b = b[::-1]
o = np.vstack([a, b[1:-1] if d(b[-1], a[0]) < 5 else b[1:]]); tck, _ = splprep(np.vstack([o, o[:1]]).T, s=len(o) * .5, per=1); P = np.array(splev(np.linspace(0, 1, 20001), tck)).T
s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; L = s[-1]; S = np.arange(0, L, 5.); E = np.c_[np.interp(S, s, P[:, 0]), np.interp(S, s, P[:, 1])]; la, lo = LA0 + E[:, 1] / KY, LO0 + E[:, 0] / KX
def bil(t, c, r):
    c0, r0 = int(c.min()) - 2, int(r.min()) - 2; Z = janela(t, c0, int(c.max()) + 4, r0, int(r.max()) + 4); c, r = c - c0, r - r0; i, j = c.astype(int), r.astype(int); u, v = c - i, r - j
    return Z[j, i] * (1 - u) * (1 - v) + Z[j, i + 1] * u * (1 - v) + Z[j + 1, i] * (1 - u) * v + Z[j + 1, i + 1] * u * v
def janela(t, c0, c1, r0, r1):
    of = t.g(273, r0, r1 - r0).astype(np.int64); return np.array([np.frombuffer(t.r(int(q) + c0 * 4, (c1 - c0) * 4), '<f4') for q in of]).astype(float)
out = dict(s=S, eixo=E, comprimento=L)
try:
    t = Tif('https://metadados.snirh.gov.br/files/c83db2c2-bc0c-4a52-ac63-5cebe91e856f/dem_me_02m.tif'); q = t.g(33550)[0]; ox, oy = t.g(33922)[3:5]; W, H = int(t.g(256)[0]), int(t.g(257)[0]); ax, ay = albers(*geo2sad(la, lo)); c, r = (ax - ox) / q - .5, (oy - ay) / q - .5
    print('ANA: grade %d x %d, pista na coluna %d linha %d' % (W, H, c.mean(), r.mean()))
    if 5 < c.min() and c.max() < W - 5 and 5 < r.min() and r.max() < H - 5: z = bil(t, c, r); out['ana'] = z; print('ANA altura', z.min().round(1), z.max().round(1))
    else: print('ANA nao cobre')
except Exception as e: print('ANA falhou', repr(e)[:200])
np.savez(os.path.join(D, 'relevo.npz'), **out); print('eixo %.0f m, %d pontos' % (L, len(S)))
