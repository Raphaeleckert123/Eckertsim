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


# Um volante por carro. topo e base: onde o aro e cortado reto (m, None = redondo); aro: cor de cada trecho (graus, 90 = topo).
# 118: tres raios largos, todo preto, aro redondo, lido na foto de um Aldee cupe de corrida de 1995 (docs/carros_tripo.md). Spyder e Vettore: ESTIMADOS, sem foto da cabine.
ESTILO = {"mrx": dict(topo=None, base=None, couro=("couro", "couro_v"), faixa=4.2, baixo=True), "118": dict(topo=None, base=None, couro=("couro", "couro"), faixa=0, baixo=False),
          "spyder": dict(topo=None, base=-.108, couro=("camurca", "couro_az"), faixa=5., baixo=False), "vettore": dict(topo=None, base=-.104, abre=40., couro=("camurca", "couro"), faixa=0, baixo=False)}


def forma(t, e):
    """Ponto do eixo do aro no angulo t, com os cortes retos arredondados; as laterais, onde ficam as maos, nao mudam."""
    x, y = R*math.cos(t), R*math.sin(t); q = .010
    if e["topo"] is not None: y = -q*math.log(math.exp(-y/q)+math.exp(-e["topo"]/q))
    if e["base"] is not None: y = q*math.log(math.exp(y/q)+math.exp(e["base"]/q))
    return x, y


def aro_de(p, e):
    """Aro dos outros carros: secao redonda ao longo de forma(), com o apoio de polegar e a costura do MRX."""
    N, k = 132, 16; g = np.arange(N)*360/N; d = lambda c: np.abs((g-c+180) % 360-180); gordo = 1+.17*np.exp(-(d(8)/13)**4)+.17*np.exp(-(d(172)/13)**4); C = np.array([forma(math.radians(a), e) for a in g]); T = np.roll(C, -1, 0)-np.roll(C, 1, 0); T /= np.linalg.norm(T, axis=1)[:, None]; F = np.c_[T[:, 1], -T[:, 0]]; mat = (d(90) < e["faixa"]).astype(int); V = []; ab = e.get("abre", 0); mat = np.where(d(90) < ab, 9, mat); gordo = gordo*(np.sqrt(np.clip((d(90)-ab+2.8)/9, .02, 1)) if ab else 1)      # abre: graus sem aro para cada lado do topo, com a ponta fechada
    for c, f, q, b in zip(C, F, gordo, mat):
        a = r0*q+(.0006 if b else 0)
        for u in np.linspace(0, 2*math.pi, k, endpoint=False): w = a*math.cos(u); V.append(p.pt(c[0]+f[0]*w, c[1]+f[1]*w, a*1.04*math.sin(u)))
    for m, nome in enumerate(e["couro"]):
        if (mat == m).any(): p.add(V, [(i*k+j, i*k+(j+1) % k, (i+1) % N*k+(j+1) % k, (i+1) % N*k+j) for i in range(N) if mat[i] == m for j in range(k)], nome)
    for i in range(0, N, 2):
        if ab and g[i] > 80-ab and g[i] < 100+ab: continue
        x, y = C[i]-F[i]*(r0*gordo[i]-.0012); p.disco(x, y, [(.0008, -.0045), (.0011, -.0036)], "costura", 5)


def cubo(p, engate="b_yellow", parafuso="metal"):
    for k in range(6): t = math.radians(60*k+30); p.disco(.035*math.cos(t), .035*math.sin(t), [(.0024, .0008), (.0024, .0004)], "borracha", 6); p.disco(.035*math.cos(t), .035*math.sin(t), [(.0044, .0006), (.0052, .0014), (.0052, .004)], parafuso, 18)
    p.disco(0, 0, [(.034, .0085), (.034, .020)], "aluminio", 40); p.disco(0, 0, [(.030, .020), (.030, .032)], "metal", 40); p.disco(0, 0, [(.037, .032), (.039, .034), (.039, .040), (.037, .042)], engate, 48, 12); p.disco(0, 0, [(.026, .042), (.026, .060)], "metal", 32)


def botao(p, x, y, cor, r=.0062): p.disco(x, y, [(r+.0016, -.0020), (r+.0026, -.0008), (r+.0026, .004)], "borracha", 24); p.disco(x, y, [(r-.001, -.0058), (r, -.0046), (r, -.001)], cor, 22)


def volante_de(o, qual):
    e = ESTILO[qual]; m = I.mat; m("camurca", (.022, .022, .024), .95); m("couro_az", (.02, .09, .50), .8); m("raio_al", (.46, .47, .49), .32, .9); m("fibra_v", (.020, .021, .024), .22, .1, .8); m("b_white", (.75, .76, .78), .42)
    p = Peca(o, ["couro", "couro_v", "placa_p", "costura", "aluminio", "metal", "borracha", "b_green", "b_yellow", "b_red", "camurca", "couro_az", "raio_al", "fibra_v", "b_blue", "b_white"]); aro_de(p, e)
    esp = lambda Q: Q+[(-x, y) for x, y in Q[::-1] if x > 1e-6]
    if qual == "118":                                      # raios largos em T, com ressalto no centro e dois rasgos por raio
        p.chapa(esp([(0, .042), (.030, .042), (.052, .034), (.086, .024), (.126, .024), (.129, 0), (.126, -.020), (.092, -.022), (.060, -.034), (.040, -.056), (.030, -.086), (.030, -.128), (0, -.128)]), .003, .0085, "placa_p", .0014)
        for s in (1, -1):
            p.chapa([(s*x, y) for x, y in ((.062, -.012), (.108, -.010), (.108, .010), (.062, .014))][::s], .0022, .0034, "borracha", .003)
            for x in (.054, .116): p.disco(s*x, .001, [(.0030, .0005), (.0036, .0012), (.0036, .004)], "metal", 14)
        p.chapa([(-.013, -.116), (.013, -.116), (.013, -.066), (-.013, -.066)], .0022, .0034, "borracha", .003); p.disco(0, 0, [(.016, -.010), (.024, -.0085), (.027, -.004), (.027, .004)], "borracha", 40); botao(p, -.046, .024, "b_red", .0075); botao(p, .046, .024, "b_yellow", .0055); cubo(p, "b_red")
    elif qual == "spyder":                                 # tres raios de aluminio furados, camurca e marca azul no topo
        for s in (1, -1):
            p.chapa([(s*x, y) for x, y in ((.030, -.013), (.127, -.010), (.129, .016), (.090, .018), (.030, .024))][::s], .003, .0075, "raio_al", .001)
            for x, r in ((.054, .0085), (.077, .0075), (.098, .0065)): p.disco(s*x, .0035, [(r, .0024), (r+.0008, .0030)], "borracha", 26)
        p.chapa([(-.016, -.110), (.016, -.110), (.020, -.028), (-.020, -.028)], .003, .0075, "raio_al", .001)
        for y, r in ((-.054, .0085), (-.076, .0075), (-.095, .0062)): p.disco(0, y, [(r, .0024), (r+.0008, .0030)], "borracha", 26)
        p.disco(0, 0, [(.040, .0026), (.0425, .0036), (.0425, .008)], "raio_al", 48); p.disco(0, 0, [(.018, .0004), (.021, .0020), (.021, .004)], "placa_p", 40); cubo(p, "b_blue"); botao(p, -.040, -.044, "b_red", .0070); botao(p, .040, -.044, "b_green", .0070)
        for s in (1, -1): p.chapa([(s*x, y) for x, y in ((.028, -.058), (.052, -.056), (.052, -.032), (.028, -.028))][::s], .0042, .0075, "placa_p", .003)
    else:                                                  # GT: placa de fibra larga embaixo, aro aberto em cima para ver a tela, seis botoes e dois seletores
        p.chapa(esp([(0, .012), (.044, .014), (.070, .030), (.100, .040), (.123, .034), (.129, 0), (.124, -.030), (.100, -.046), (.078, -.070), (.056, -.100), (0, -.100)]), .002, .0085, "fibra_v", .0012)
        for s in (1, -1):
            for (x, y), c in zip(((.092, .024), (.104, .002), (.096, -.022)), ("b_red", "b_yellow", "b_white") if s > 0 else ("b_green", "b_blue", "b_white")): botao(p, s*x, y, c)
            p.disco(s*.040, -.064, [(.006, -.0165), (.0095, -.0155), (.0105, -.0135), (.0115, -.002), (.0115, .003)], "borracha", 28); p.chapa([(s*.040-.0008, -.062), (s*.040+.0008, -.062), (s*.040+.0008, -.055), (s*.040-.0008, -.055)], -.0172, -.0160, "b_white", .0002)
            for x, y in ((.070, .010), (.070, -.046)): p.disco(s*x, y, [(.0024, .0002), (.0032, .0008), (.0032, .003)], "metal", 12)
            p.chapa([(s*x, y) for x, y in ((.066, -.018), (.104, -.026), (.112, .026), (.070, .020))][::s], .022, .025, "placa_p", .003)      # borboletas do cambio
        cubo(p, "b_yellow")
    rim = p.fim("steering_rim"); a = math.radians(18); I.tube("column", [(o[0]+d*math.cos(a), o[1], o[2]-d*math.sin(a)) for d in (.058, .36)], .016, "metal"); return rim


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


def volante(o, qual="mrx"):
    if qual != "mrx": return volante_de(o, qual)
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
