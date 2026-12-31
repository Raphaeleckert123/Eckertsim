p='/home/user/eck/tools/tripo/carros/ajr_limpa.py';s=open(p).read()
def r(a,b):
    global s
    assert a in s,a[:70];s=s.replace(a,b)
r("[(182, -1440), (182, -930), (285, -930), (285, -1440)], 60, 30, 'vinco do teto')","[(168, -1500), (168, -885), (330, -885), (330, -1500)], 60, 40, 'vinco do teto')\nw = np.clip((V[:, 0]+1650)/250, 0, 1)*np.clip((-650-V[:, 0])/250, 0, 1)*np.clip((V[:, 2]-880)/80, 0, 1)*np.clip((330-abs(V[:, 1]))/200, 0, 1); V[:, 2] -= w*(18+np.clip(V[:, 2]-1045, 0, 120)*.38*np.clip((V[:, 0]+1500)/450, 0, 1))")
r("abs(V[:, 0]) if","abs(V[:, 0]) if") if "abs(V[:, 0]) if" in s else None
r("1056-z_(V), z_(V)-1118","1022-z_(V), z_(V)-1076")
open(p,'w').write(s)
p='/home/user/eck/tools/tripo/carros/ajr.py';s=open(p).read()
r("from comum import *; import trimesh","from comum import *; from varrida import oval; import trimesh")
r("('y', 10, 1.75), .44)","('y', 7, 1., 'gt'), .665)")
i=s.index("; \nfor t, f, r, q in (('FL'") if "; \nfor t, f, r, q in (('FL'" in s else s.index("for t, f, r, q in (('FL'");j=s.index("for t, f, r, q in (('RL'")
s=s[:i]+s[j:]
r("grade(-.215, .225, .700, .900, 11)","grade(-.225, .228, .672, .915, 15)")
r("z0+.017","z0+.013")
# barbatana, asa, bracos
i=s.index("plate('barbatana'");j=s.index("for s in (1, -1):\n    r = sorted")
s=s[:i]+"""plate('barbatana', K.rnd([(-1.60, .985), (-1.66, 1.030), (-1.80, 1.005), (-2.25, .955), (-2.75, .912), (-3.275, .872), (-3.292, .800), (-3.325, .715), (-3.385, .615), (-3.385, .540), (-2.60, .640), (-1.90, .860)], [.01, .03, .05, .1, .1, .012, .05, .08, .02, .02, .02, .02], 6), 'l', -.026, .026, 'livery', .005)
aerofolio('asa', (-3.665, .838), (-3.945, .835), .964, .040, 'escuro', .05); aerofolio('flape', (-3.925, .872), (-4.040, .925), .964, .020, 'escuro', .05)
"""+s[j:]
r("r = sorted((s*.986, s*.996)); plate('placa_asa', K.rnd([(-3.600, .940), (-3.990, .940), (-4.055, .900), (-4.105, .360), (-4.075, .338), (-3.735, .345), (-3.700, .375)]","r = sorted((s*.964, s*.974)); plate('placa_asa', K.rnd([(-3.628, .948), (-3.985, .948), (-4.030, .905), (-4.090, .375), (-4.060, .350), (-3.745, .358), (-3.708, .390)]")
r("tube('rasgo', [(f+.032, s*.999, .655), (f-.020, s*1.013, .665), (f-.036, s*.999, .655)]","tube('rasgo', [(f+.032, s*.977, .655), (f-.020, s*.991, .665), (f-.036, s*.977, .655)]")
r("*sorted((s*.995, s*.9975))","*sorted((s*.973, s*.9755))")
i=s.index("    plate('braco_asa'");j=s.index("    plate('viga_tras'")
s=s[:i]+"""    plate('braco_asa', K.rnd([(-3.415, .440), (-3.560, .440), (-3.585, .580), (-3.690, .860), (-3.735, .905), (-3.800, .925), (-3.955, .925), (-3.955, .968), (-3.840, .990), (-3.710, .985), (-3.615, .945), (-3.560, .875), (-3.425, .610)], [.01, .01, .05, .05, .04, .04, .006, .006, .05, .06, .06, .06, .04], 6), 'l', *sorted((s*.124, s*.136)), 'metal_asa', .002)
    for f, z0, z1 in ((-3.775, .850, .935), (-3.940, .905, .935)): plate('presilha', [(f, z0), (f-.022, z0), (f-.022, z1), (f, z1)], 'l', *sorted((s*.112, s*.148)), 'metal_asa', .002)
"""+s[j:]
r("(-3.40, .420), (-3.75, .420), (-3.75, .452), (-3.40, .480)], 'l', *sorted((s*.915, s*.988))","(-3.40, .395), (-3.55, .405), (-3.74, .465), (-3.74, .505), (-3.40, .490)], 'l', *sorted((s*.940, s*.966))")
r("retrovisor(s, (-.515, .900, .800), (-.440, .845,","retrovisor(s, (-.500, .895, .790), (-.440, .845,")
r("fs = np.linspace(.700, .425, 16); zs = np.interp(fs, [.425, .50, .60, .70], [.272, .212, .172, .158])","fs = np.linspace(.775, .515, 16); zs = np.interp(fs, [.515, .56, .65, .775], [.222, .178, .152, .146])")
# assoalho, splitter, caixa da roda, suspensao
i=s.index("plate('assoalho'");j=s.index("escala(antes, (E, E, E))")
s=s[:i]+'''plate('assoalho', [(.72, .046), (-3.40, .046), (-3.40, .062), (.72, .062)], 'l', -.60, .60, 'escuro', 0)
def malha_(nome, V_, F_, mat, liso=True):
    o = obj(nome, [tuple(p) for p in V_], F_, mat); import bmesh; b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(o.data); b.free(); o.data.shade_smooth(); o.data.set_sharp_from_angle(angle=.6); return o
def vao_asa(nome, S, mat, n=22):
    """Lamina de secao arredondada na frente. S: por estacao (l, ataque f, z de cima no ataque, espessura, fuga f, z de cima na fuga)."""
    V_ = []; x = (1-np.cos(np.linspace(0, np.pi, n)))/2
    for l, f0, z0, e, f1, z1 in S:
        c = f0-f1; cima = [(f0-c*u, z0+(z1-z0)*u**1.25-e*.5*max(0, 1-u*c/(e*.9))**2.) for u in x]; baixo = [(f0-c*u, z0+(z1-z0)*u**1.25-e*(1-.72*u)+e*.5*max(0, 1-u*c/(e*.9))**2.) for u in x]; V_ += [(f, l, z) for f, z in cima+baixo[::-1][:-1]]
    k = 2*n-1; m_ = len(S); return malha_(nome, V_, [(i*k+j, i*k+(j+1) % k, (i+1)*k+(j+1) % k, (i+1)*k+j) for i in range(m_-1) for j in range(k)]+[tuple(range(k)), tuple(range((m_-1)*k, m_*k))], mat)
pe = [(.664, 1.075, .104, .038, .74, .142), (.676, 1.075, .098, .034, .74, .120), (.690, 1.072, .070, .022, .72, .076), (.704, 1.068, .056, .016, .70, .062), (.80, 1.055, .055, .015, .68, .060), (.880, 1.035, .054, .015, .66, .062), (.925, 1.012, .050, .014, .65, .072), (.965, .985, .045, .012, .64, .092)]
vao_asa('splitter', [(-l, *q) for l, *q in pe[::-1]]+[(l, *q) for l, *q in pe], 'escuro')
for s in (1, -1):
    vao_asa('lamina_f', [(s*l, .955, .172, .022, .735, .238) for l in (.285, .620)], 'escuro'); plate('lado_lamina', K.rnd([(.965, .110), (.955, .185), (.730, .250), (.720, .110)], .01, 4), 'l', *sorted((s*.279, s*.286)), 'escuro', .001)
    P = K.suave([(925, s*118, 176), (965, s*140, 150), (1005, s*156, 100)], 10, False)/1000; tube('apoio_bico', [tuple(p) for p in P], .0075, 'metal', 14)
    # caixa da roda da frente: tampa por dentro entre os dois beicos
    A, B = oval((0, .306), .369, .308, 2.35, .042, 90), oval((0, .306), .376, .345, 2.45, .042, 90); la_, lb_ = .614+.028, .975-.028; W = [(f, s*l, z) for X, l in ((A, la_), (B, la_+.002), (B, lb_-.002), (A, lb_)) for f, z in X]; k = 90; malha_('caixa_f', W, [(i*k+j, i*k+j+1, (i+1)*k+j+1, (i+1)*k+j) for i in range(3) for j in range(k-1)], 'dark')
plate('quilha', K.rnd([(.60, .062), (.72, .150), (.55, .178), (-.10, .178), (-.34, .062)], .01, 4), 'l', -.128, .128, 'escuro', .004)
# suspensao da frente, lida na foto de frente: dois triangulos presos em suportes no bico e na manga, dentro da roda; barra de direcao; duas hastes que descem do balancim para a manga; mola curta e estai do aerofolio
def pele(f, z):
    q = R.intersects_location([[f*E*1000, 560., z*E*1000]], [[0, -1., 0]], multiple_hits=False)[0]; return q[0][1]/1000/E if len(q) else .2
RF_ = .306
for s in (1, -1):
    X = lambda f, l, z: (f, s*l, z)
    def pivo(f, l, z):                                   # orelha dupla na chapa do bico e terminal rotulado
        p = pele(f, z)-.004; [plate('orelha', K.rnd([(f+a-.003, z-.016), (f+a+.003, z-.016), (f+a+.003, z+.016), (f+a-.003, z+.016)], .001, 2), 'l', *sorted((s*p, s*(l+.012))), 'escuro', 0) for a in (-.013, .013)]; plate('base_orelha', K.rnd([(f-.030, z-.024), (f+.030, z-.024), (f+.030, z+.024), (f-.030, z+.024)], .006, 3), 'l', *sorted((s*(p-.004), s*(p+.007))), 'escuro', .001); tube('pino', [X(f-.022, l, z), X(f+.022, l, z)], .0055, 'metal', 10)
    def tubo(a, b, r, mat='escuro', t=.030):             # tubo com terminal claro e fino nas pontas
        a, b = np.array(a), np.array(b); u = (b-a)/np.linalg.norm(b-a); tube('braco', [tuple(a+u*t), tuple(a+u*(t+.012)), tuple(b-u*(t+.012)), tuple(b-u*t)], [r*.7, r, r, r*.7], mat, 16); [tube('terminal', [tuple(c), tuple(c+v*(t+.004))], r*.55, 'metal', 10) for c, v in ((a, u), (b, -u))]; [tube('rotula', [tuple(c-u*.010), tuple(c+u*.010)], r*.95, 'metal', 12) for c in (a, b)]
    sup, inf = X(-.008, .684, .392), X(.006, .690, .168)
    for (f, l, z), alvo in (((.150, .249, .386), sup), ((-.170, .312, .378), sup), ((.160, .222, .194), inf), ((-.180, .285, .204), inf)): pivo(f, l, z); tubo(X(f, l, z), alvo, .0125)
    pivo(.092, .262, .352); tubo(X(.092, .262, .352), X(.098, .690, .340), .0095)
    pivo(.020, .326, .372); pivo(-.075, .372, .372); tubo(X(.020, .338, .370), X(.022, .672, .186), .0115); tubo(X(-.075, .384, .370), X(-.030, .672, .192), .0105)
    tube('mola', [X(.022, .272, .448), X(.021, .330, .392)], .017, 'metal', 18); [tube('espira', [X(.022, .272+.058*u, .448-.056*u), X(.022, .278+.058*u, .442-.056*u)], .0215, 'escuro', 18) for u in np.linspace(.08, .86, 6)]; pivo(.022, .270, .450)
    tube('estai', [X(.050, .256, .455), X(.800, .462, .222)], .0028, 'metal', 8)
    # manga de eixo: peca unica entre as duas rotulas, cubo no centro da roda
    plate('manga_eixo'.replace('manga', 'porta'), K.rnd([(-.026, .412), (.012, .412), (.052, .336), (.108, .352), (.112, .330), (.056, .300), (.040, .210), (.026, .148), (-.014, .148), (-.050, .230), (-.056, .330)], .008, 4), 'l', *sorted((s*.688, s*.722)), 'cinza', .003); tube('ponta_eixo', [X(0, .700, RF_), X(0, .800, RF_)], .042, 'cinza', 24)
# pecas de cima da casca: luzes do numero, trinco, tomada
for s in (1, -1):
    def cola(P, d):                                      # contorno (f, z) deitado no flanco, d para fora
        return [np.array(raio((f*E, s*.70, z*E), (0, -s, 0)))/E+[0, s*d, 0] for f, z in P]
    c = (-1.645, .905); q = np.linspace(0, 2*np.pi, 44, endpoint=False); P = [(c[0]+.047*math.cos(a), c[1]+.047*math.sin(a)+(.046 if math.sin(a) > 0 else -.046)) for a in q]; W = cola(P, .004)+cola(P, -.010); k = len(P); m_ = np.mean(W[:k], 0); malha_('luz_numero', [tuple(p) for p in W]+[tuple(m_)], [(i, (i+1) % k, 2*k) for i in range(k)]+[(i, (i+1) % k, k+(i+1) % k, k+i) for i in range(k)], 'escuro')
    for dz in (.045, -.045):
        o_ = cola([(c[0], c[1]+dz), (c[0]+.02, c[1]+dz), (c[0], c[1]+dz+.02)], .004); n_ = np.cross(o_[1]-o_[0], o_[2]-o_[0]); n_ /= np.linalg.norm(n_); n_ *= np.sign(n_[1])*s; tube('aro_luz', [tuple(o_[0]-n_*.004), tuple(o_[0]+n_*.006)], .034, 'branco', 28); tube('luz_n', [tuple(o_[0]+n_*.004), tuple(o_[0]+n_*.0075)], .021, 'farol', 24)
    P = K.rnd([(-1.800, .672), (-1.640, .672), (-1.640, .716), (-1.800, .716)], .006, 3); W = cola(P, .002)+cola(P, -.008); k = len(P); malha_('trinco', [tuple(p) for p in W], [tuple(range(k))]+[(i, (i+1) % k, k+(i+1) % k, k+i) for i in range(k)], 'cinza')
# traseira nova: labio prateado de ponta a ponta, chapas laterais, venezianas, difusor de dois tuneis e caixa do cambio
ls = np.r_[np.linspace(0, .52, 14), np.linspace(.535, .60, 7), np.linspace(.62, .93, 14), [.945, .955, .962]]; ls = np.r_[-ls[:0:-1], ls]; W = []
F0 = -3.391
def alto(l): z = topo(F0*E, l*E)/E; return z
zz = np.array([alto(l) for l in ls]); ok = ~np.isnan(zz) & (zz > .45); print('labio', ok.mean(), zz[ok].min(), zz[ok].max()); zz = np.interp(ls, ls[ok], zz[ok])
borda = np.interp(abs(ls), [0, .52, .60, .93, .955, .962], [.600, .600, .628, .628, .610, .590]); caixa_ = np.array([(ls), zz])
for f, a, d in ((0, 0, 0), (-.018, .15, .001), (-.034, .55, .001), (-.046, .92, 0), (-.052, 1., -.004), (-.055, 1., -.012), (-.056, 1., -.030), (-.052, None, .515), (-.050, None, .508), (-.036, None, .508)): W += [(F0+f, l, (z+(b-z)*a+d) if a is not None else d) for l, z, b in zip(ls, zz, borda)]
k = len(ls); malha_('labio', W, [(i*k+j, i*k+j+1, (i+1)*k+j+1, (i+1)*k+j) for i in range(9) for j in range(k-1)], 'livery')
plate('fundo_tras', [(-3.396, .062), (-3.396, .520), (-3.404, .520), (-3.404, .062)], 'l', -.95, .95, 'dark', 0)
for s in (1, -1):
    plate('chapa_tras', K.rnd([(-3.385, .590), (-3.438, .600), (-3.525, .075), (-3.385, .075)], .004, 3), 'l', *sorted((s*.948, s*.962)), 'livery', .001)
    plate('led_base', [(-3.430, .452), (-3.440, .452), (-3.440, .486), (-3.430, .486)], 'l', *sorted((s*.655, s*.945)), 'cinza', .002)
    for i in range(5): z = .405-i*.074; plate('veneziana', [(-3.405, z+.030), (-3.470-.010*i, z-.028), (-3.474-.010*i, z-.024), (-3.409, z+.036)], 'l', *sorted((s*.652, s*.948)), 'escuro', .0005)
    plate('lado_difusor', K.rnd([(-3.36, .055), (-3.36, .448), (-3.452, .448), (-3.520, .055)], [.004, .004, .02, .01], 4), 'l', *sorted((s*.642, s*.652)), 'escuro', .001)
    plate('defletor', K.rnd([(-3.10, .060), (-3.36, .240), (-3.475, .285), (-3.505, .060)], [.01, .05, .02, .01], 4), 'l', *sorted((s*.408, s*.414)), 'escuro', .001)
    plate('lado_cambio', K.rnd([(-3.30, .080), (-3.30, .448), (-3.452, .448), (-3.505, .115), (-3.480, .080)], [.004, .004, .02, .03, .03], 4), 'l', *sorted((s*.094, s*.104)), 'escuro', .001)
    fd = [(-3.02, .064), (-3.20, .125), (-3.34, .205), (-3.44, .275)]; plate('tunel', fd+[(f, z+.012) for f, z in fd[::-1]], 'l', *sorted((s*.104, s*.642)), 'dark', 0)
plate('teto_difusor', [(-3.36, .436), (-3.452, .436), (-3.452, .450), (-3.36, .450)], 'l', -.650, .650, 'escuro', .002); plate('tampa_cambio', K.rnd([(-3.395, .10), (-3.395, .436), (-3.415, .436), (-3.440, .10)], .004, 3), 'l', -.094, .094, 'cinza', .002)
for z, l, r_ in ((.36, 0, .038), (.27, .036, .026), (.27, -.036, .026), (.19, 0, .032)): tube('cambio_t', [(-3.405, l, z), (-3.455, l, z)], r_, 'metal', 24)
'''+s[j:]
i=s.index("# lanternas: barra de led");j=s.index("grava(os.path")
s=s[:i]+"# lanternas: barra de led de cada lado, entre o labio e as venezianas\nfor s in (1, -1): plate('lanterna_%d' % s, [(-3.438*E, .458*E), (-3.447*E, .458*E), (-3.447*E, .480*E), (-3.438*E, .480*E)], 'l', *sorted((s*.665*E, s*.935*E)), 'lanterna', .002)\n"+s[j:]
open(p,'w').write(s)
