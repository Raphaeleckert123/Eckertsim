"""Cabine do MRX: volante redondo, mostrador pequeno, alavancas, bracos e pernas. Forma tirada da foto de cima do carro 28 (endereco em docs/mrx_medidas.md); o carro 65 tambem usa volante redondo.
Diametro 310 mm (ESTIMADO pela largura do vao da cabine na mesma foto, +-15 mm). Sem logotipos. O jogo inclina o volante 18 graus e gira em torno da coluna, por isso ele nasce de pe.
Referencial: x para a direita do piloto, y para cima, d para longe dele, em metros. As pecas moveis dos bracos sao as de cabine.py (manga_, ante_, luva_, punho_)."""
import math
import bpy, numpy as np
from mathutils import Matrix, Vector
import ir18 as I, painel as K, surf
from volante_lotse import Peca, placa_uv

R, r0 = .1385, .0165                                        # raio do eixo do aro e grossura do couro
PLACA = [(0, .034), (.030, .036), (.050, .034), (.074, .025), (.100, .018), (.126, .016), (.128, 0), (.126, -.016), (.100, -.020), (.076, -.028), (.052, -.044), (.034, -.062), (.024, -.084), (.021, -.110), (.021, -.128), (0, -.128)]


def materiais():
    m = I.mat; m("couro", (.013, .013, .014), .62); m("couro_v", (.50, .010, .016), .78); m("placa_p", (.012, .012, .013), .34, .5); m("costura", (.05, .05, .05), .8); m("aluminio", (.016, .016, .018), .42, .55); m("borracha", (.02, .02, .021), .75)
    m("suit", (.42, .012, .016), .85); m("suit_az", (.020, .075, .36), .85); m("luva", (.012, .040, .26), .85); m("luva2", (.010, .012, .030), .85); m("preto", (.012, .012, .013), .6); m("b_green", (.02, .42, .10), .42); m("b_red", (.72, .02, .02), .42); m("b_blue", (.03, .10, .55), .42); m("b_yellow", (.80, .62, .03), .42)


def aro(p):
    """Couro preto em cima, vermelho embaixo, faixa vermelha no topo e apoio de polegar mais grosso junto dos raios."""
    N, k = 132, 16; T = np.linspace(0, 2*math.pi, N, endpoint=False); g = np.degrees(T)
    d = lambda c: np.abs((g-c+180) % 360-180); gordo = 1+.17*np.exp(-(d(8)/13)**4)+.17*np.exp(-(d(172)/13)**4)
    mat = np.where(d(90) < 4.2, 1, np.where((g > 196) & (g < 344), 1, 0)); V = []
    for t, q, b in zip(T, gordo, mat):
        a = r0*q+(.0006 if b else 0)
        for u in np.linspace(0, 2*math.pi, k, endpoint=False): rr = R-.0015*(q-1)/.17+a*math.cos(u)*(1 if math.cos(u) > 0 else 1+.35*(q-1)/.17); V.append(p.pt(rr*math.cos(t), rr*math.sin(t), a*1.04*math.sin(u)))
    for m, nome in ((0, "couro"), (1, "couro_v")): p.add(V, [(i*k+j, i*k+(j+1) % k, (i+1) % N*k+(j+1) % k, (i+1) % N*k+j) for i in range(N) if mat[i] == m for j in range(k)], nome)
    for i in range(0, 360, 6):                              # costura por dentro do aro
        t = math.radians(i+2); q = np.interp(i+2, g, gordo); x = R-r0*q*(1+.35*(q-1)/.17)+.0012; p.disco(x*math.cos(t), x*math.sin(t), [(.0008, -.0045), (.0011, -.0036)], "costura", 5)


def volante(o):
    p = Peca(o, ["couro", "couro_v", "placa_p", "costura", "aluminio", "metal", "borracha", "b_green", "b_yellow", "b_red"]); aro(p)
    q = surf.curve(np.array([(x*1000, 0, y*1000) for x, y in PLACA]), 60)[:, [0, 2]]/1000; Q = [tuple(a) for a in q]+[(-x, y) for x, y in q[-2:0:-1]]; p.chapa(Q, .004, .0085, "placa_p", .0012)
    for s in (1, -1):                                       # couro vermelho que abraca o raio, do lado de baixo
        a = [(s*x, y) for x, y in ((.092, .004), (.124, .010), (.127, -.026), (.112, -.030), (.096, -.024))][::s]; p.chapa(a, -.0015, .012, "couro_v", .003)
        for y in (.0105, -.0125): p.disco(s*.088, y, [(.0030, .0005), (.0036, .0012), (.0036, .004)], "metal", 14)
        for x, y in ((.052, .018), (.052, -.004)): p.disco(s*x, y, [(.0056, -.0040), (.0066, -.0030), (.0066, .004)], "borracha", 20); p.disco(s*x, y, [(.0040, -.0062), (.0046, -.0054), (.0046, -.003)], "metal", 18)
    a = [(-.025, -.100), (.025, -.100), (.028, -.130), (-.028, -.130)]; p.chapa(a, -.004, .012, "couro_v", .003); p.chapa([(-.016, -.1035), (.016, -.1035), (.016, -.1115), (-.016, -.1115)], -.0052, -.0035, "aluminio", .0006)     # raio de baixo, com a plaqueta sem marca
    for x, y, c in ((-.054, -.030, "b_green"), (.054, -.030, "b_red")): p.disco(x, y, [(.0078, -.0020), (.0088, -.0008), (.0088, .004)], "borracha", 24); p.disco(x, y, [(.0052, -.0058), (.0062, -.0046), (.0062, -.001)], c, 22)
    for k in range(6): t = math.radians(60*k+30); p.disco(.035*math.cos(t), .035*math.sin(t), [(.0024, .0008), (.0024, .0004)], "borracha", 6); p.disco(.035*math.cos(t), .035*math.sin(t), [(.0044, .0006), (.0052, .0014), (.0052, .004)], "metal", 18)
    p.disco(0, 0, [(.021, .0014), (.0235, .0028), (.0235, .004)], "aluminio", 40); p.disco(0, 0, [(.034, .0085), (.034, .020)], "aluminio", 40); p.disco(0, 0, [(.030, .020), (.030, .032)], "metal", 40); p.disco(0, 0, [(.037, .032), (.039, .034), (.039, .040), (.037, .042)], "b_yellow", 48, 12); p.disco(0, 0, [(.026, .042), (.026, .060)], "metal", 32)   # cubo e engate rapido
    rim = p.fim("steering_rim"); a = math.radians(18); I.tube("column", [(o[0]+d*math.cos(a), o[1], o[2]-d*math.sin(a)) for d in (.058, .36)], .016, "metal"); return rim


def mostrador(c, incl=24.):
    """Mostrador digital pequeno, solto sob a beirada do capuz, virado para os olhos do piloto."""
    p = Peca(c, ["borracha", "aluminio", "metal"]); a = math.tan(math.radians(incl)); r = lambda w, h, q: [tuple(x) for x in K.rnd([(-w, -h), (w, -h), (w, h), (-w, h)], q, 6)]; anel = lambda w, h, q, d: [(x, y, y*a+d) for x, y in r(w, h, q)]
    p.aneis([anel(.0795, .0505, .005, -.0004), anel(.0815, .0525, .006, .001), anel(.0815, .0525, .006, .004)], "metal"); p.aneis([anel(.079, .050, .006, .004), anel(.079, .050, .006, .026), anel(.060, .036, .008, .034)], "borracha")
    for s in (1, -1): p.disco(s*.055, .030, [(.004, .030), (.004, .075)], "metal", 12)
    p.fim("mostrador"); return placa_uv("wheel_display", c, [(0, 0, .154, .0971, lambda x, y: y*a-.0012, (0, 0, 1066, 672), False)])


def comandos(l):
    """Tres plaquetas com botao vermelho, alavanca de bola preta e botao azul (repartidor), entre as pernas do piloto e a longarina."""
    I.plate("comando_base", [(-.770, .30), (-.770, .425), (-.965, .400), (-.965, .30)], "l", l-.022, l+.022, "aluminio", .002)
    z = lambda f: .425+(f+.770)*.128
    for k, f in enumerate((-.795, -.832, -.869)):
        I.plate(f"comando_p{k}", [(f+.015, z(f+.015)), (f+.015, z(f+.015)+.0025), (f-.015, z(f-.015)+.0025), (f-.015, z(f-.015))], "l", l-.019, l+.019, "metal", 0); I.tube(f"comando_v{k}", [(f, l, z(f)), (f-.002, l, z(f)+.012), (f-.003, l, z(f)+.024)], [.006, .0085, .0095], "b_red", 18)
    I.tube("comando_h", [(-.900, l, z(-.900)), (-.905, l, .440)], .0035, "metal", 10); bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, radius=.0125); b = bpy.context.object; b.name = "comando_bola"; b.location = I.B3((-.905, l, .446)); b.data.materials.append(I.MAT["preto"]); b.data.shade_smooth()
    I.tube("comando_f", [(-.940, l, z(-.940)), (-.941, l, z(-.940)+.018)], .0165, "b_blue", 24); I.tube("comando_ft", [(-.941, l, z(-.940)+.018), (-.9411, l, z(-.940)+.0195)], .0085, "b_red", 18)


def corpo(rim, o):
    """Bracos com cotovelo e pulso que o jogo move, maos no aro e pernas."""
    import cabine as C; K.MAT = I.MAT; K.Y0[0] = I.A; C.F0, C.Z0 = o[0]*1000, o[2]*1000; C.OMB, C.COT = np.array([-1392., 158., 565.]), np.array([-1160., 196., 420.]); C.PUL = (160., -40., -66.); C.bracos(rim)
    for n in ("manga_L", "manga_R", "ante_L", "ante_R"): bpy.data.objects[n].location.x -= o[1]
    for n, q in (("luva_L", .5), ("luva_R", .5), ("manga_L", .6), ("manga_R", .6), ("ante_L", .6), ("ante_R", .6)): b = bpy.data.objects[n]; md = b.modifiers.new("d", "DECIMATE"); md.ratio = q; me = bpy.data.meshes.new_from_object(b.evaluated_get(bpy.context.evaluated_depsgraph_get())); b.modifiers.clear(); b.data = me; [me.attributes.remove(me.attributes[x]) for x in ("custom_normal",) if x in me.attributes]; me.shade_smooth()
    for s in (1, -1):
        Q = K.suave([(-1130, o[1]*1000+s*88, 215), (-950, o[1]*1000+s*104, 262), (-760, o[1]*1000+s*112, 318), (-690, o[1]*1000+s*108, 316), (-590, o[1]*1000+s*96, 250), (-500, o[1]*1000+s*88, 180)], 12, False); u = np.linspace(0, 1, len(Q)); K.tubo(f"perna_{s}", Q, np.interp(u, (0, .3, .55, .65, .85, 1), (82, 76, 64, 60, 50, 42)), "suit_az", 22)


def monta(seat):
    o = (-.872, seat, .500); rim = volante(o); mostrador((-.775, seat, .552)); comandos(.040); corpo(rim, o); return rim
