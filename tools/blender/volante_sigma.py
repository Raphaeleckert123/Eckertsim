"""Cabine do Sigma: volante de duas empunhaduras, sem aro em cima nem embaixo, painel grande no centro e uma tela de cada lado. Forma lida na foto da cabine do Sigma P1 G5 de 2026 (endereco em docs/sigma_medidas.md); o interior do no 12 de 2023 nao aparece em foto nenhuma.
Largura 280 mm ESTIMADA. Sem logotipos: a plaqueta vermelha fica lisa. Referencial de volante_lotse.py: x para a direita do piloto, y para cima, d para longe dele, em metros."""
import math
import bpy, numpy as np
import ir18 as I, painel as K, surf
from volante_lotse import Peca, placa_uv

# meio contorno da placa central e eixo da empunhadura (x, y, raio)
MEIA = [(0, .062), (.040, .062), (.052, .074), (.070, .092), (.086, .092), (.088, .070), (.082, .040), (.078, .010), (.070, -.024), (.066, -.060), (.078, -.092), (.066, -.106), (.046, -.090), (.038, -.050), (.020, -.040), (0, -.040)]
PUNHO = np.array([(.080, .098, .0115), (.098, .090, .0150), (.116, .062, .0175), (.1235, .024, .0170), (.1235, -.018, .0175), (.119, -.058, .0190), (.104, -.092, .0180), (.082, -.106, .0140), (.066, -.102, .0105)])


def materiais():
    m = I.mat; m("camurca", (.012, .012, .013), .96); m("aluminio", (.014, .014, .016), .40, .5); m("borracha", (.02, .02, .021), .75); m("fibra", (.02, .02, .022), .3, .1, .6); m("costura", (.05, .05, .05), .8); m("placa_r", (.55, .010, .016), .35); m("preto", (.012, .012, .013), .6); m("feltro", (.016, .017, .021), .98)
    m("suit", (.030, .036, .075), .88); m("suit_az", (.030, .036, .075), .88); m("luva", (.62, .62, .62), .85); m("luva2", (.05, .05, .06), .85)
    for n, c in (("b_green", (.02, .42, .10)), ("b_red", (.72, .02, .02)), ("b_blue", (.03, .10, .55)), ("b_yellow", (.80, .62, .03)), ("b_white", (.78, .78, .78))): m(n, c, .42)


def volante(o):
    p = Peca(o, ["aluminio", "camurca", "borracha", "metal", "fibra", "costura", "placa_r", "b_red", "b_white", "b_green", "b_yellow"])
    q = surf.curve(np.array([(x*1000, 0, y*1000) for x, y in MEIA]), 60)[:, [0, 2]]/1000; Q = [tuple(a) for a in q]+[(-x, y) for x, y in q[-2:0:-1]]; p.chapa(Q, -.004, .005, "aluminio", .0012); p.chapa([(-.050, -.036), (.050, -.036), (.062, .056), (-.062, .056)], .005, .026, "borracha", .003)
    p.chapa([(-.046, .034), (.046, .034), (.046, .055), (-.046, .055)], -.0052, -.003, "placa_r", .0004)                       # onde o carro real tem a marca
    for s in (1, -1):
        c = surf.curve(np.stack([PUNHO[:, 0], 0*PUNHO[:, 0], PUNHO[:, 1]], 1)*1000, 48)[:, [0, 2]]/1000; dd = np.r_[0, np.cumsum(np.hypot(*np.diff(c, axis=0).T))]; d0 = np.r_[0, np.cumsum(np.hypot(*np.diff(PUNHO[:, :2], axis=0).T))]; r = np.interp(dd/dd[-1], d0/d0[-1], PUNHO[:, 2]); t = np.gradient(c, axis=0); t /= np.hypot(*t.T)[:, None]
        p.aneis([[(s*(x-ty*a*math.cos(u)), y+tx*a*math.cos(u), .001+a*1.04*math.sin(u)) for u in np.linspace(0, 2*math.pi, 22, endpoint=False)[::s]] for (x, y), (tx, ty), a in zip(c, t, r)], "camurca")
        for i in range(5, 44): x, y = c[i]; tx, ty = t[i]; a = r[i]; p.disco(s*(x+ty*a*.93), y-tx*a*.93, [(.0009, -.0045), (.0012, -.0035)], "costura", 6)
        for y, x, R, cor in ((.0700, .0640, .0078, "b_red"), (.0420, .0690, .0070, "b_white"), (.0120, .0610, .0066, "b_white"), (-.0100, .0480, .0066, "b_white"), (-.0310, .0300, .0062, "b_white")): p.disco(s*x, y, [(R*1.12, -.0075), (R*1.26, -.0064), (R*1.28, -.004)], "borracha", 26); p.disco(s*x, y, [(R*.80, -.0118), (R*.92, -.0106), (R*.92, -.007)], cor, 26)
        for x, y in ((.078, .082), (.072, -.094), (.075, .028)): p.disco(s*x, y, [(.0032, -.0056), (.0038, -.0048), (.0038, -.004)], "metal", 14)
        p.chapa([(s*x, y) for x, y in ((.050, .034), (.078, .052), (.108, .056), (.112, .034), (.108, -.006), (.094, -.024), (.070, -.018), (.050, -.004))][::s], .034, .0375, "fibra"); p.chapa([(s*x, y) for x, y in ((.030, .024), (.056, .026), (.056, -.002), (.030, 0))][::s], .026, .040, "aluminio")
    for x, cor in ((-.017, "b_green"), (.017, "b_yellow")): p.disco(x, .0120, [(.0085, -.0170), (.0104, -.0160), (.0116, -.0140), (.0120, -.004)], "borracha", 40, 8); p.chapa([(x-.0007, .0165), (x+.0007, .0165), (x+.0007, .0215), (x-.0007, .0215)], -.0178, -.0160, cor, .0001)
    p.disco(0, 0, [(.034, .026), (.034, .034)], "aluminio", 40); p.disco(0, 0, [(.027, .034), (.027, .056)], "metal", 40); p.disco(0, 0, [(.035, .043), (.037, .045), (.037, .050), (.035, .052)], "b_yellow", 48, 12)
    rim = p.fim("steering_rim"); a = math.radians(18); I.tube("column", [(o[0]+d*math.cos(a), o[1], o[2]-d*math.sin(a)) for d in (.054, .36)], .017, "metal"); return rim


def painel_central(c, incl=16.):
    """Mostrador grande de cantos redondos, leds em cima e dos lados; e as duas telas menores, viradas para o piloto."""
    a = math.tan(math.radians(incl)); p = Peca(c, ["borracha", "aluminio", "metal", "b_white"]); R = lambda w, h, r: [tuple(q) for q in K.rnd([(-w, -h), (w, -h), (w, h), (-w, h)], r, 6)]; anel = lambda w, h, r, d: [(x, y, y*a+d) for x, y in R(w, h, r)]
    p.aneis([anel(.1060, .0660, .012, -.0005), anel(.1160, .0750, .020, .002), anel(.1220, .0800, .024, .014), anel(.1220, .0800, .024, .030), anel(.102, .064, .012, .050), anel(.098, .060, .010, .090)], "borracha")
    for i in range(10): x = -.081+i*.018; p.disco(x, .0702, [(.0016, .0702*a-.0008), (.0016, .0702*a+.003)], "b_white", 8)
    for s in (1, -1):
        for y in (.045, .022, -.001, -.024, -.047): p.disco(s*.1105, y, [(.0016, y*a-.0002), (.0016, y*a+.004)], "b_white", 8)
    p.fim("mostrador"); t = placa_uv("wheel_display", c, [(0, 0, .206, .1290, lambda x, y: y*a-.0014, (0, 0, 1066, 672), False)])
    for s, w, h in ((-1, .058, .036), (1, .050, .032)):
        b = math.radians(24); V = []; cx, cy = s*.255, -.010
        for ww, hh, d in ((w-.005, h-.005, -.001), (w, h, .002), (w, h, .022), (w*.9, h*.9, .028)): V.append([(cx+x*math.cos(b), cy+y, d+y*a+c_off(s, x, b)) for x, y in R(ww, hh, .005)])
        q = Peca(c, ["borracha", "preto"]); q.aneis(V, "borracha"); q.aneis([[(cx+x*math.cos(b), cy+y, -.0022+y*a+c_off(s, x, b)) for x, y in R(w-.008, h-.008, .003)], [(cx+x*math.cos(b), cy+y, .001+y*a+c_off(s, x, b)) for x, y in R(w-.008, h-.008, .003)]], "preto"); q.fim(f"tela_{'E' if s < 0 else 'D'}")
    return t


def c_off(s, x, b): return -s*x*math.sin(b)-.030


def monta(seat):
    o = (-.845, seat, .560); rim = volante(o)
    I.loft("dash", [(-.34, -.36, .36, .46, .600, 5, .02), (-.52, -.415, .415, .47, .628, 5, .02), (-.625, -.430, .430, .47, .636, 5, .02), (-.655, -.425, .425, .48, .622, 5, .02)], 16, 56, "feltro"); painel_central((-.700, seat, .612))
    for k, (z, c) in enumerate(((.560, "b_red"), (.525, "metal"), (.500, "metal"))): I.tube(f"chave_{k}", [(-.655, seat+.385, z), (-.668, seat+.385, z)], .009, c, 18); I.tube(f"chave_h{k}", [(-.668, seat+.385, z), (-.690, seat+.382, z-.004)], .003, "metal", 10)
    import cabine as C; K.MAT = I.MAT; K.Y0[0] = I.A; C.F0, C.Z0 = o[0]*1000, o[2]*1000; C.OMB, C.COT = np.array([-1360., 178., 585.]), np.array([-1130., 226., 440.]); C.PUL = (152., -40., -66.); C.bracos(rim)
    for n in ("luva_L", "luva_R", "manga_L", "manga_R", "ante_L", "ante_R"):
        b = bpy.data.objects[n]; md = b.modifiers.new("d", "DECIMATE"); md.ratio = .5; me = bpy.data.meshes.new_from_object(b.evaluated_get(bpy.context.evaluated_depsgraph_get())); b.modifiers.clear(); b.data = me; [me.attributes.remove(me.attributes[x]) for x in ("custom_normal",) if x in me.attributes]; me.shade_smooth()
    for s in (1, -1): Q = K.suave([(-1100, s*90, 225), (-930, s*106, 290), (-750, s*114, 350), (-680, s*110, 348), (-560, s*98, 285), (-440, s*88, 215)], 12, False); u = np.linspace(0, 1, len(Q)); K.tubo(f"perna_{s}", Q, np.interp(u, (0, .3, .55, .65, .85, 1), (82, 76, 64, 60, 50, 42)), "suit_az", 22)
    return rim
