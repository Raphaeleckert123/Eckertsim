"""Piso da pista de arrancada do Velopark: uma textura so, no comprimento da faixa. Larguras, trilhas de borracha, V da largada, junta central e linha final MEDIDOS na foto aerea (luminancia em 24 faixas); juntas serradas a cada 6 m e granulado ESTIMADOS."""
import numpy as np
from scipy.ndimage import gaussian_filter, gaussian_filter1d
ESQ = [(384, 97.1), (326, 93.2), (130, 78.5), (-62, 65.9)]; DIR = [(384, 115.6), (326, 112), (130, 101.5), (-62, 86.9)]      # y, x de cada lado, no mundo
Y0, Y1, FOL = 385., -63., 1.5; FORA = [(x, y) for y, x in ESQ][::-1] + [(x, y) for y, x in DIR]
CONC = [(67.9, -62), (78.6, 100), (80.9, 130), (87.2, 230), (94.2, 326), (97.1, 384), (115.6, 384), (112, 326), (105.9, 230), (100.4, 150), (96.9, 100), (94, 60), (89, -20), (86, -62)]      # acaba no muro; FORA: dali ate a linha antiga e asfalto
ip = lambda T, y, k=1: np.interp(-np.asarray(y), [-t[0] for t in T], [t[k] for t in T])
def uv(p): a, b = ip(ESQ, p[:, 1]) - FOL, ip(DIR, p[:, 1]) + FOL; return np.c_[(p[:, 0] - a) / (b - a), (Y0 - p[:, 1]) / (Y0 - Y1)]
# y, trilha esquerda (comeco, fim), trilha direita, forca; posicoes em 1/24 da largura
TRI = [(384, 5.2, 9.9, 14.8, 20., 0.), (376, 5.2, 9.9, 14.8, 20., .28), (366, 5.1, 9.9, 14.9, 20., .72), (350, 5.1, 10., 14.9, 20., .95), (326, 5.1, 10.1, 14.8, 19.8, 1.), (300, 5.2, 10.9, 13.6, 18.8, 1.), (230, 5.8, 11.2, 13., 18., 1.), (150, 5.9, 10.7, 12.9, 17.1, 1.), (128, 6.1, 10.4, 13., 16.7, .95), (110, 6.9, 10., 13.4, 16.3, .72), (95, 7.4, 9.8, 13.7, 15.9, .36), (75, 7.6, 9.6, 13.9, 15.7, .13), (40, 7.8, 9.4, 14., 15.6, .03), (-63, 7.8, 9.4, 14., 15.6, 0.)]
def pinta(W=1024, H=8192):
    r = np.random.default_rng(12); y = np.linspace(Y0, Y1, H)[:, None]; c = (np.linspace(0, 24, W, endpoint=False) + 12 / W)[None]; yy = y[:, 0]; st = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1)); m_ = 24 / ip(DIR, 130) * 0 + 24 / 26.      # m_: faixas por metro
    fi = r.standard_normal((H, W)).astype('f4'); ris = gaussian_filter(fi, (90, .7)); ris /= ris.std(); lon = gaussian_filter(r.standard_normal((H, W)).astype('f4'), (420, 5)); lon /= lon.std(); man = gaussian_filter(r.standard_normal((H // 8, W // 8)), (9, 5)); man = np.kron(man / man.std(), np.ones((8, 8))); man = gaussian_filter(man, 6)
    con = np.array([.60, .565, .50]); T = con[None, None] * (1 + .030 * fi + .030 * ris + .035 * lon + .040 * man)[..., None]
    T *= (1 - .10 * st((5.2 - c) / 1.2) - .10 * st((c - 18.6) / 1.2))[..., None]      # beiradas mais escuras, sem uso
    def risca(mask, cor, f=1.): nonlocal T; T = T + (np.broadcast_to(np.asarray(mask), (H, W))[..., None] * f) * (np.array(cor)[None, None] - T)
    for k in (11.6, 12.3): risca((abs(c - k) < .05) * st((140 - y) / 25), (.47, .39, .24), .75)      # junta central dupla, com a massa amarelada
    for k in np.arange(4.4, 20, 1.3): risca(abs(c - k) < .016, (.40, .37, .33), .45)      # ranhuras no comprimento
    d = (Y0 - y) % 6.; risca((np.minimum(d, 6 - d) < .045) * (y < 326), (.34, .32, .29), .75)
    asf = np.array([.255, .25, .245])[None, None] * (1 + .07 * fi + .03 * ris + .05 * man)[..., None]; bico = 326 + np.where(abs(c - 12.35) < 2.3, -2.6 * (1 - abs(c - 12.35) / 2.3), np.where(c < 5, 2.2 * (1 - np.clip(c - 2.6, 0, 2.2) / 2.2) - 1, 1.2 - np.clip(21 - c, 0, 2) * .8)); n = st((y - bico) / .12); T = T * (1 - n[..., None]) + asf * n[..., None]      # largada em asfalto; o concreto entra em V
    # borracha
    l0, l1, r0, r1, fo = (np.array(ip(TRI, yy, k))[:, None] for k in range(1, 6)); ond = gaussian_filter1d(r.standard_normal((H, 4)), 160, axis=0); ond = ond / ond.std() * .10; be = .22 + .9 * st((135 - y) / 50)
    t = np.maximum(st((c - l0 - ond[:, :1]) / be + .5) * st((l1 + ond[:, 1:2] - c) / be + .5), st((c - r0 - ond[:, 2:3]) / be + .5) * st((r1 + ond[:, 3:4] - c) / be + .5)); fra = 1 - fo; g = np.clip(fo + (.16 * ris + .20 * lon) * np.clip(4 * fo * fra + .10, 0, 1), 0, 1); roda = 1 - .10 * (np.cos((c - (l0 + l1) / 2) * 2.6) < -.2) * (c < 12) - .10 * (np.cos((c - (r0 + r1) / 2) * 2.6) < -.2) * (c > 12); k = (t * g * roda)[..., None] * .96; bor = np.array([.085, .082, .085])[None, None] * (1 + .10 * ris + .06 * lon)[..., None]; T = T * (1 - k) + bor * k
    p = np.clip(.10 * st((abs(lon) - 1.1) / .8) * (t < .5) * (c > 4) * (c < 20) * st((y - 20) / 90), 0, 1)[..., None]; T = T * (1 - p) + bor * p      # riscos soltos fora das trilhas
    # pintura da largada
    cr, br = (.56, .55, .47), (.80, .80, .77); lin = lambda a, b, e=.06: abs(c - a) < e; faixa = lambda a, b: (y < a) & (y > b)
    for a in (10.15, 14.55): risca(lin(a, 0) * faixa(369, 326), cr, .8)
    for a in (4.75, 20.5): risca(lin(a, 0) * faixa(369, 327), cr, .8)
    risca((abs(abs(c - 12.35) - 2.2 * np.clip((375.5 - y) / 5.5, 0, 1)) < .07) * faixa(375, 369), cr, .8); risca(faixa(383.9, 383.6), cr, .9); risca(faixa(352.3, 352.1) * ((c < 5) | (c > 20) | (abs(c - 12.35) < 2.2)), cr, .7)
    for a in (375.6, 361.2): risca(((abs(c - 12.35) < 1.45) & faixa(a + 1.3, a - 1.3)) & ~((abs(c - 12.35) < .95) & faixa(a + .75, a - 1.4)), br, .9)
    for a, b in ((359, 353.4), (351, 340)): risca(lin(12.35, 0, .27) * faixa(a, b), br, .85)
    for a, b in ((3.2, 4.6), (19.0, 20.4)): risca((c > a) * (c < b) * faixa(151.3, 151.0), (.80, .76, .62), .9)      # marcas do cronometro
    risca(faixa(-49.8, -50.4), (.72, .60, .34), .75)      # linha do fim
    return np.clip(T, 0, 1)
