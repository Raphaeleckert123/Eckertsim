"""Tracado de Long Beach (3.167 m, 11 curvas) medido na foto NAIP de 30 cm: vertices (ponto da foto), raio do eixo (m), largura depois do vertice (m), nome.
Miolo (T9-T10) e grampo conferidos com as vias 'raceway' do OSM; ordem das curvas conferida com a planta publica do circuito."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stpete_tracado as S
ESC, ALT = 5932/1780, 4400
V = [(1875, 2484, 14, 11.5, 'T1'), (1740, 2633, 45, 11, ''), (1616, 2698, 60, 10.5, ''), (1500, 2719, 14, 10, 'T2'), (1455, 2771, 17, 10, ''), (1402, 2800, 17, 10, ''), (1335, 2774, 17, 10, 'T3'), (1329, 2697, 12, 10.5, ''),
     (1000, 2484, 10.5, 10.5, 'T4'), (1046, 2327, 70, 10.5, ''), (1082, 2238, 90, 11, ''), (1236, 2009, 14, 13.5, 'T5'), (1929, 2439, 900, 13.5, ''), (2464, 2692, 16, 17.5, 'T6'), (2529, 2430, 80, 17.5, 'T7'), (2514, 1702, 16, 14, 'T8'),
     (3547, 1688, 900, 14, ''), (4393, 1765, 500, 12.5, ''), (4645, 1798, 33, 13, 'T9'), (4633, 2110, 300, 13, ''), (4645, 2351, 55, 13, 'T10'), (4939, 2371, 45, 13, ''), (5072, 2247, 8.6, 13, 'T11'), (5128, 2280, 8.6, 13, ''),
     (4953, 2466, 250, 14.5, ''), (4525, 2751, 700, 14.5, ''), (4180, 2965, 700, 14.5, ''), (4000, 3075, 420, 14.5, ''), (3831, 3179, 420, 14.5, ''), (3612, 3209, 420, 14.5, ''), (3419, 3214, 420, 14.5, ''), (3261, 3178, 420, 14.5, ''), (3133, 3145, 600, 14.5, ''), (2689, 2924, 900, 14.5, ''), (2399, 2777, 900, 14, '')]
S.V = V; S.px2m = lambda p: np.array([p[0]/ESC, (ALT-p[1])/ESC]); m2px = S.m2px = lambda q: np.c_[q[:, 0]*ESC, ALT-q[:, 1]*ESC]
linha, px2m = S.linha, S.px2m


if __name__ == "__main__":
    from PIL import ImageDraw
    from foto_pista import foto, vias
    q, w, nm = linha(); L = np.hypot(*(np.roll(q, -1, 0)-q).T).sum(); print("comprimento %.0f m (publicado 3167)" % L); t = np.roll(q, -1, 0)-np.roll(q, 1, 0); t /= np.maximum(np.hypot(*t.T), 1e-9)[:, None]; n = np.c_[-t[:, 1], t[:, 0]]
    I = foto("longbeach").copy(); D = ImageDraw.Draw(I)
    for s, c in ((-1, "red"), (1, "cyan")): a = m2px(q+n*w[:, None]/2*s); D.line([tuple(p) for p in a]+[tuple(a[0])], fill=c, width=3)
    for tg, g in vias("longbeach")[0]:
        if "Seaside" in tg.get("name", "") and "highway" in tg: D.line([tuple(p) for p in m2px(g)], fill="yellow", width=2)
    for k, i in nm.items(): D.text(tuple(m2px(q[i:i+1])[0]), k, fill="yellow", font_size=50)
    I.crop((950, 1600, 5250, 3300)).resize((2150, 850)).save(os.path.join(S.RAIZ, "build/shots/lb4.jpg"), quality=90); a = I.crop((950, 1950, 1950, 2850)); b = I.crop((4350, 1650, 5250, 2550)); a.paste(b.resize((900, 900)), (2000, 0)); o = a.__class__.new if 0 else None
    from PIL import Image
    o = Image.new("RGB", (1900, 900)); o.paste(a, (0, 0)); o.paste(b, (1000, 0)); o.save(os.path.join(S.RAIZ, "build/shots/lb4z.jpg"), quality=90)
