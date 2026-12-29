"""Volante de prototipo no formato do Lotse PRS e painel no formato da FuelTech FT700, para o cockpit do MC40.
Contorno, botoes e seletores medidos na foto frontal do volante (escala: 290 mm de largura, ESTIMADA). Painel: 219 x 138 x 84 mm, tela de 7 pol.,
12 leds em cima e 4 de cada lado (manual do fabricante). Sem logotipos. Textura da tela: legado/godot/ft_display.gd, 1066 x 860."""
import math
import numpy as np
import bpy
import ir18 as I
import surf

TW, TH = 1066., 860.
CORES = {"green": (.02, .42, .10), "blue": (.03, .10, .55), "yellow": (.80, .62, .03), "red": (.72, .02, .02), "grey": (.30, .31, .33)}


class Peca:
    def __init__(s, o, mats): s.o, s.m, s.V, s.F, s.I = o, mats, [], [], []
    def pt(s, x, y, d): return (s.o[0]+d, s.o[1]-x, s.o[2]+y)             # x para a direita do piloto, d para longe dele
    def add(s, v, f, m): n = len(s.V); s.V += v; s.F += [tuple(a+n for a in q) for q in f]; s.I += [s.m.index(m)]*len(f)
    def aneis(s, R, m, fundo=True, frente=True):
        """Une aneis de mesmo numero de pontos [(x, y, d)]; tampa as pontas."""
        n = len(R[0]); k = len(R); s.add([s.pt(*p) for r in R for p in r], [(i*n+j, i*n+(j+1) % n, (i+1)*n+(j+1) % n, (i+1)*n+j) for i in range(k-1) for j in range(n)]+([tuple(range(n))[::-1]] if frente else [])+([tuple(range((k-1)*n, k*n))] if fundo else []), m)
    def chapa(s, Q, d0, d1, m, ch=.0008):
        import painel; q = painel.encolhe_(Q, ch) if hasattr(painel, "encolhe_") else [tuple(np.mean(Q, 0)+(np.array(p)-np.mean(Q, 0))*(1-ch/.05)) for p in Q]
        s.aneis([[(x, y, d) for x, y in r] for r, d in ((q, d0), (Q, d0+ch), (Q, d1-ch), (q, d1))], m)
    def disco(s, x, y, P, m, k=28, dente=0, fundo=True):
        """Peca torneada: P = [(raio, d)], de perto do piloto para longe. dente = quantos gomos na borda."""
        s.aneis([[(x+r*(1+(.045*math.cos(dente*t) if dente else 0))*math.cos(t), y+r*(1+(.045*math.cos(dente*t) if dente else 0))*math.sin(t), d) for t in np.linspace(0, 2*math.pi, k, endpoint=False)] for r, d in P], m, fundo)
    def fim(s, nome): return I.obj(nome, s.V, s.F, s.m, s.I, origin=s.o)


def placa_uv(nome, o, Q, pai=None):
    """Retalhos planos iluminados pela textura da tela: Q = [(cx, cy, larg, alt, d, (u0, v0, u1, v1), redondo)], uv em pixel."""
    V, F, UV = [], [], []
    for cx, cy, w, h, d, (u0, v0, u1, v1), red in Q:
        n = len(V); c = [(math.cos(t), math.sin(t)) for t in np.linspace(0, 2*math.pi, 28, endpoint=False)] if red else [(-1, -1), (1, -1), (1, 1), (-1, 1)]
        V += [(o[0]+d(cx+a*w/2, cy+b*h/2) if callable(d) else o[0]+d, o[1]-(cx+a*w/2), o[2]+cy+b*h/2) for a, b in c]; F.append(tuple(range(n, n+len(c)))[::-1]); UV += [((u0+(a+1)/2*(u1-u0))/TW, 1-(v1+(b+1)/2*(v0-v1))/TH) for a, b in c]
    ob = I.obj(nome, V, F, "display", smooth=False, origin=o); me = ob.data
    for f in me.polygons:                                # uma a uma: I.obj pode virar ilhas soltas
        if f.normal.y > 0: f.flip()
    me.update()
    uv = me.uv_layers.new(name="UVMap").data
    for lp in me.loops: uv[lp.index].uv = UV[lp.vertex_index]
    if pai: ob.parent = pai; ob.location = (0, 0, 0)
    return ob


def volante(o):
    for n, c in CORES.items(): I.mat("b_"+n, c, .42)
    I.mat("camurca", (.011, .011, .012), .97); I.mat("aluminio", (.016, .016, .018), .42, .55); I.mat("borracha", (.02, .02, .021), .75); I.mat("branco", (.8, .8, .8), .6); I.mat("fibra", (.02, .02, .022), .3, .1, .6)
    p = Peca(o, ["aluminio", "camurca", "borracha", "metal", "fibra", "branco"]+["b_"+n for n in CORES])
    meia = [(0, .063), (.040, .063), (.052, .072), (.072, .078), (.078, .064), (.074, .040), (.070, .016), (.060, 0), (.057, -.030), (.057, -.060), (.050, -.066), (.026, -.066), (0, -.063)]
    q = surf.curve(np.array([(x*1000, 0, y*1000) for x, y in meia]), 46)[:, [0, 2]]/1000; Q = [tuple(a) for a in q]+[(-x, y) for x, y in q[-2:0:-1]]; p.chapa(Q, -.006, .004, "aluminio", .0012)
    p.chapa([(x*.93, y*.93) for x, y in Q], .004, .024, "borracha", .003)                                                       # caixa da eletronica atras
    cam = np.array([(.058, .073, .011), (.084, .079, .0135), (.112, .070, .0165), (.127, .042, .0175), (.1285, .004, .0165), (.126, -.036, .0185), (.110, -.074, .0185), (.082, -.087, .0155), (.054, -.070, .010)])
    for s in (1, -1):
        c = surf.curve(np.stack([cam[:, 0], 0*cam[:, 0], cam[:, 1]], 1)*1000, 44)[:, [0, 2]]/1000; dd = np.r_[0, np.cumsum(np.hypot(*np.diff(c, axis=0).T))]; d0 = np.r_[0, np.cumsum(np.hypot(*np.diff(cam[:, :2], axis=0).T))]; r = np.interp(dd/dd[-1], d0/d0[-1], cam[:, 2]); t = np.gradient(c, axis=0); t /= np.hypot(*t.T)[:, None]
        p.aneis([[(s*(x-ty*a*math.cos(u)), y+tx*a*math.cos(u), .001+a*1.02*math.sin(u)) for u in np.linspace(0, 2*math.pi, 22, endpoint=False)[::s]] for (x, y), (tx, ty), a in zip(c, t, r)], "camurca")
        # costura do couro, por dentro do aro
        for i in range(5, 40): x, y = c[i]; tx, ty = t[i]; a = r[i]; X, Y = s*(x+ty*a*.93), y-tx*a*.93; p.disco(X, Y, [(.0009, -.0045), (.0012, -.0035)], "b_grey", 6)
        for x, y in ((.0715, .068), (.070, .014), (.043, -.053)): p.disco(s*x, y, [(.0036, -.0075), (.0042, -.0068), (.0042, -.006)], "metal", 16); p.disco(s*x, y, [(.0018, -.0077), (.0018, -.0070)], "borracha", 6)
        for y, x, R in ((.0633, .0597, .0098), (.0448, .0573, .0076), (.0263, .0627, .0076)): p.disco(s*x, y, [(R*1.16, -.0095), (R*1.28, -.0085), (R*1.30, -.006)], "borracha", 28); p.disco(s*x, y, [(R*.92, -.0122), (R, -.0112), (R, -.009)], "aluminio", 28)
        # borboletas de fibra atras, com mola e apoio
        p.chapa([(s*x, y) for x, y in ((.050, .030), (.076, .046), (.098, .052), (.106, .040), (.104, .000), (.096, -.022), (.080, -.020), (.050, -.004))][::s], .030, .0335, "fibra"); p.chapa([(s*x, y) for x, y in ((.030, .024), (.056, .026), (.056, -.002), (.030, 0))][::s], .024, .038, "aluminio")
        a = [(s*.0885-.0052, .0205), (s*.0885+.0052, .0205), (s*.0885+.0052, .0229), (s*.0885-.0052, .0229)]; p.chapa(a, .0292, .0300, "branco", .0002)
        if s > 0: p.chapa([(.0885-.0012, .0165), (.0885+.0012, .0165), (.0885+.0012, .0269), (.0885-.0012, .0269)], .0291, .0300, "branco", .0002)
    # tres seletores: aro colorido graduado e botao gomado
    for x, y, cor in ((0, .0209, "blue"), (-.033, 0, "green"), (.033, 0, "yellow")):
        p.disco(x, y, [(.0128, -.0068), (.0180, -.0068), (.0184, -.006)], "b_"+cor, 40); p.disco(x, y, [(.0085, -.0215), (.0108, -.0205), (.0118, -.0180), (.0122, -.0065)], "borracha", 48, 8); p.disco(x, y, [(.0052, -.0220), (.0058, -.0212)], "aluminio", 24)
        p.chapa([(x-.0008, y+.0045), (x+.0008, y+.0045), (x+.0008, y+.0105), (x-.0008, y+.0105)], -.0222, -.0205, "branco", .0001)
        for t in np.linspace(-2.2, 2.2, 11): p.disco(x+.0160*math.sin(t), y+.0160*math.cos(t), [(.0007, -.0072), (.0007, -.0066)], "branco", 6)
    for x in (-.0113, .0113): p.disco(x, -.0239, [(.0092, -.0095), (.0102, -.0085), (.0104, -.006)], "borracha", 28); p.disco(x, -.0239, [(.0072, -.0122), (.0079, -.0112), (.0079, -.009)], "aluminio", 28)
    p.disco(0, 0, [(.035, .024), (.035, .030)], "aluminio", 40); p.disco(0, 0, [(.026, .030), (.026, .052)], "metal", 40); p.disco(0, 0, [(.034, .040), (.036, .042), (.036, .047), (.034, .049)], "b_yellow", 48, 12)      # engate rapido
    rim = p.fim("steering_rim")
    leds = [((i-7)*.0067, .0520, .0042, .0042, -.0066, (i*50+6, 686, i*50+44, 704), True) for i in range(15)]; bot = []
    for i, (x, y, R) in enumerate(((-.0597, .0633, .0090), (.0597, .0633, .0090), (-.0573, .0448, .0069), (.0573, .0448, .0069), (-.0627, .0263, .0069), (.0627, .0263, .0069), (-.0113, -.0239, .0071), (.0113, -.0239, .0071))): bot.append((x, y, R*1.8, R*1.8, -.0124, (i*133+4, 722, i*133+128, 846), True))
    placa_uv("wheel_leds", o, leds+bot, rim); I.column((o[0]+.045, o[1], o[2]-.012)); return rim


def painel_ft(c, incl=14.):
    """FT700: caixa de 219 x 138 x 84 mm; c = centro da face; incl = quanto a face olha para cima, em graus."""
    p = Peca(c, ["borracha", "aluminio", "metal", "fibra"]); import painel; a = math.tan(math.radians(incl)); D = lambda x, y: y*a
    R = lambda w, h, r: [tuple(q) for q in painel.rnd([(-w, -h), (w, -h), (w, h), (-w, h)], r, 6)]
    def anel(w, h, r, d): return [(x, y, D(x, y)+d) for x, y in R(w, h, r)]
    p.aneis([anel(.1065, .066, .010, -.0005), anel(.1095, .069, .012, .003), anel(.1095, .069, .012, .020), anel(.102, .062, .010, .026), anel(.098, .058, .010, .084)], "borracha")
    for s in (1, -1):
        for y in (.0254, -.0254): p.disco(s*.0825, y, [(.004, .084), (.004, .105)], "metal", 12)
        p.chapa([(s*x, y) for x, y in ((.072, .040), (.094, .040), (.094, -.085), (.072, -.085))][::s], .096, .100, "fibra")
    p.fim("ft_caixa"); return placa_uv("wheel_display", c, [(0, 0, .212, .1315, lambda x, y: D(x, y)-.0011, (0, 0, 1066, 672), False)])
