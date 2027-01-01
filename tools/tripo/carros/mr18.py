"""Metalmoro MR18 no 4, do bruto do Tripo ao jogo, num passo so. Uso (menos de 2 min):
blender -b --factory-startup -P tools/tripo/carros/mr18.py -- <tripo.glb> <saida.glb>
A chapa e a do bruto: nao alisa, nao espelha, nao parte para pintar (a limpeza antiga, lataria.py, entortava farol e aleta). So saem rodas, asa e o para-brisa com o limpador em relevo;
entram rodas, asa, vidros, farois, cabine e piloto. A tinta e textura: cada ponto da textura sabe o lugar dele no carro e recebe a cor das regras (contornos em mm lidos na foto de lado e nas vistas medidas do bruto)."""
import os, sys, math; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import raios_np
from comum import *
import bmesh, tempfile
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
a = sys.argv[sys.argv.index('--')+1:]; BRUTO, SAIDA = [os.path.abspath(x) for x in a[:2]]; WB = 2.70; S = 0.; FONTE = 'C:/Windows/Fonts/ariblk.ttf'; RF, RR = .325, .335
comeca(WB, .44); m = I.mat; m('escuro', (.012, .012, .014), .42); m('branco', (.72, .72, .72), .25, 0, 1.); m('vermelho', (.55, .012, .015), .25, 0, 1.); m('lanterna', (.42, .008, .010), .22); m('cinza', (.022, .022, .024), .5); m('rim_prata', (.42, .43, .45), .30, .8); m('glass', (.045, .055, .065), .03, 0, 0, .55); m('dark', (.020, .020, .022), .55); m('farol_capa', (.10, .11, .12), .03, 0, 0, .30); m('caliper', (.60, .12, .01), .4); m('metal_asa', (.33, .34, .36), .38, .7)
# ======== 1. bruto na escala do carro: x = f, y = l, z
bpy.ops.import_scene.gltf(filepath=BRUTO); o = [x for x in bpy.data.objects if x.type == 'MESH'][0]; me = o.data; me.transform(o.matrix_world); o.parent = None; o.matrix_world = Matrix.Identity(4); o.name = 'carroceria'
[bpy.data.objects.remove(x) for x in list(bpy.data.objects) if x is not o]
def pts(me): v = np.empty(len(me.vertices)*3, 'f4'); me.vertices.foreach_get('co', v); return v.reshape(-1, 3).astype(float)
V = pts(me)*4.5; V[:, 2] -= V[:, 2].min(); V[:, 1] -= (V[:, 1].max()+V[:, 1].min())/2; V = (V-[1.405, 0, 0])*(2.700/2.763); me.vertices.foreach_set('co', V.astype('f4').ravel()); me.update()
bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-5); bm.to_mesh(me); bm.free(); me.attributes.get('custom_normal') and me.attributes.remove(me.attributes['custom_normal']); me.shade_smooth()
ref = o.copy(); ref.data = me.copy(); bpy.context.collection.objects.link(ref)      # dono do brilho
# ======== 2. saem rodas e asa
n = len(me.polygons); c = np.empty(n*3, 'f4'); me.polygons.foreach_get('center', c); f, l, z = c.reshape(-1, 3).T; l = abs(l); fora = np.zeros(n, bool)
for f0, zc, R in ((0, .329, .341), (-WB, .335, .351)): fora |= (np.hypot(f-f0, z-zc) < R) & (l > .60)
r = np.hypot(f+WB, z-.335); fora &= ~((f < -2.3) & (z > .38) & (r > .3375))      # a cauda do para-lama passa rente ao pneu: fica
fx = np.arange(-3.58, -2.9, .02); q = (l > .79) & (l < .87) & (f < -2.88) & (z < .69); top = np.array([z[q & (abs(f-a_) < .014)].max() if (q & (abs(f-a_) < .014)).any() else .44 for a_ in fx]); top = np.where(fx < -3.22, .462, top)
placa_ = (l > .685) & (l < np.where(f < -3.22, .90, .785)); fora |= (f < -2.96) & (z > np.where(placa_, np.maximum(np.interp(f, fx, top)+.012, .44), np.where(l > .60, .70, np.where(f > -3.25, .60, .475))))
bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.faces[i] for i in np.where(fora)[0]], context='FACES')
for e in bm.edges:
    if len(e.link_faces) == 1:
        for w in e.verts:
            for f0, zc, R in ((0, .329, .341), (-WB, .335, .351), (-WB, .335, .3375)):
                d = math.hypot(w.co.x-f0, w.co.z-zc)
                if abs(d-R) < .0045 and abs(w.co.y) > .60: w.co.x = f0+(w.co.x-f0)*R/d; w.co.z = zc+(w.co.z-zc)*R/d; break
# fecha as frestas que os cortes deixaram em cima do para-lama (voltas pequenas, longe da boca da roda)
solta = {e for e in bm.edges if len(e.link_faces) == 1}; fecha = 0
while solta:
    p = [solta.pop()]; g = list(p)
    while p:
        e = p.pop()
        for w in e.verts:
            for x in w.link_edges:
                if x in solta: solta.remove(x); p.append(x); g.append(x)
    P = np.array([w.co[:] for e in g for w in e.verts]); d = np.ptp(P, 0)
    if P[:, 2].min() > .40 and P[:, 0].max() < -2.3 and d[1] < .30 and d[0] < .62 and len(g) > 2:
        x = bmesh.ops.triangle_fill(bm, edges=g, use_beauty=True, use_dissolve=False); fecha += len([y for y in x['geom'] if isinstance(y, bmesh.types.BMFace)])
bmesh.ops.recalc_face_normals(bm, faces=[x for x in bm.faces if len(x.edges) and x.calc_center_median().x < -2.9 and x.calc_area() > 1e-4]) if fecha else None
bm.to_mesh(me); bm.free(); print('XX tirou', fora.sum(), 'remendo de fresta', fecha)
k = o.modifiers.new('d', 'DECIMATE'); k.ratio = min(1, 300000/len(me.polygons)); k.use_collapse_triangulate = True; bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.modifier_apply(modifier='d'); me = o.data
# ======== 3. aberturas de contorno exato: cada lado do contorno vira um plano de corte
PARAB = [(-.972, .908), (-.806, .622), (-.440, .622), (-.440, .908)]                                            # vista de lado (f, z): coluna inclinada, base e borda do teto
PORTA = [(-1.037, .900), (-.907, .630), (-1.050, .637), (-1.200, .653), (-1.300, .675), (-1.380, .702), (-1.380, .900)]
FAROL = [(.606, .408), (.845, .460), (.872, .446), (.880, .360), (.862, .318), (.836, .272), (.632, .272), (.612, .318), (.597, .385)]      # vista de frente (|l|, z): fundo do rebaixo que o bruto ja traz
def dentro(P, x, y):
    P = np.array(P); r = np.zeros(np.shape(x), bool); j = len(P)-1
    for i in range(len(P)): u, v = P[i], P[j]; r ^= ((u[1] > y) != (v[1] > y)) & (x < (v[0]-u[0])*(y-u[1])/(v[1]-u[1]+1e-12)+u[0]); j = i
    return r
def recorta(nome, P, eixos, filtro, guarda=True):
    """Tira da carroceria o que a vista mostra dentro do contorno P. eixos: (i, sinal), (j, 1) das coordenadas da vista. Devolve a peca tirada."""
    (i, si), (j, _) = eixos; bm = bmesh.new(); bm.from_mesh(o.data); P_ = np.array(P); lo, hi = P_.min(0)-.02, P_.max(0)+.02
    ok = lambda x: (lambda q: lo[0] < si*q[i] < hi[0] and lo[1] < q[j] < hi[1] and filtro(q, x.normal))(x.calc_center_median())
    for u, v in zip(P_, np.roll(P_, -1, 0)):
        co, no = Vector((0, 0, 0)), Vector((0, 0, 0)); co[i], co[j] = si*u[0], u[1]; no[i], no[j] = si*(v[1]-u[1]), -(v[0]-u[0]); F_ = [x for x in bm.faces if ok(x)]
        bmesh.ops.bisect_plane(bm, geom=F_+list({e for x in F_ for e in x.edges})+list({w for x in F_ for w in x.verts}), plane_co=co, plane_no=no, dist=1e-6)
    sai = [x for x in bm.faces if ok(x) and dentro(P, si*x.calc_center_median()[i], x.calc_center_median()[j])]; s = {x.index for x in sai}; bm.faces.index_update(); s = {x.index for x in sai}
    nova = None
    if guarda: b2 = bm.copy(); b2.faces.ensure_lookup_table(); bmesh.ops.delete(b2, geom=[x for x in b2.faces if x.index not in s], context='FACES'); nova = bpy.data.objects.new(nome, bpy.data.meshes.new(nome)); b2.to_mesh(nova.data); b2.free(); bpy.context.collection.objects.link(nova)
    bmesh.ops.delete(bm, geom=sai, context='FACES'); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); print('XX', nome, len(s)); return nova
pb = recorta('pb', PARAB, ((0, 1), (2, 1)), lambda q, N: abs(q.y) < .30 or abs(q.y) < .50 and N.x*(q.x+1.15)+N.y*q.y > .30*math.hypot(q.x+1.15, q.y))
recorta('toco', [(-.60, .6225), (-.60, .80), (-.30, .80), (-.30, .6225)], ((0, 1), (2, 1)), lambda q, N: abs(q.y) < .045, False)
portas = [recorta(nm, PORTA, ((0, 1), (2, 1)), lambda q, N, s=s: s*q.y > .30 and s*q.y < .56 and s*N.y > .3) for nm, s in (('vidro_esq', 1), ('vidro_dir', -1))]
fundos = {s: recorta('farol_f', FAROL, ((1, s), (2, 1)), lambda q, N: q.x > .15 and N.x > .15) for s in (1, -1)}
# para-brisa novo: o vidro do bruto lido de dentro para fora (raio por angulo e altura); o vao do limpador e fechado pela curva dos dois lados
EX = -1.15; Br = BVHTree.FromObject(ref, bpy.context.evaluated_depsgraph_get()); NT, NZ = 97, 27; ZS = np.linspace(.616, .914, NZ); lim = -.806-(ZS-.622)*(.166/.286)-.006
def raio(u, z): h = Br.ray_cast(Vector((EX, 0, z)), Vector((math.cos(u), math.sin(u), 0)), 1.2)[0]; return math.hypot(h.x-EX, h.y) if h else np.nan
TH = np.linspace(-1.7, 1.7, 341); RT = np.array([[raio(u, min(max(z, .628), .900)) for u in TH] for z in ZS]); Y_ = RT*np.sin(TH); RT[abs(Y_) < .075] = np.nan
for i in range(NZ):
    k = ~np.isnan(RT[i]); md = np.array([np.nanmedian(RT[i][max(0, j-4):j+5]) if k[max(0, j-4):j+5].any() else np.nan for j in range(len(TH))]); k &= abs(RT[i]-md) < .012; w = k & (abs(TH) < .45); cf = np.polyfit(TH[w], RT[i][w], 4); v_ = ~k & (abs(TH) < .3); RT[i] = np.where(v_, np.polyval(cf, TH), np.interp(TH, TH[k | v_], np.where(v_, np.polyval(cf, TH), RT[i])[k | v_]))
R0 = RT.copy()
for _ in range(6): Q = np.pad(RT, 1, mode='edge'); RT = .5*RT+.125*(Q[:-2, 1:-1]+Q[2:, 1:-1]+Q[1:-1, :-2]+Q[1:-1, 2:])
G = []; meio = len(TH)//2
for i, zz in enumerate(ZS):
    xx = EX+RT[i]*np.cos(TH); a_ = next(j for j in range(meio, len(TH)) if xx[j] < lim[i]); b_ = next(j for j in range(meio, -1, -1) if xx[j] < lim[i]); T_ = np.linspace(TH[b_], TH[a_], NT); G += [(EX+(r_-.002)*math.cos(u), (r_-.002)*math.sin(u), zz) for u, r_ in zip(T_, np.interp(T_, TH, RT[i]))]
print('XX para-brisa: folha a', np.percentile(abs(RT-R0)*1000, [50, 95]).round(2), 'mm do bruto; meia largura', max(abs(g_[1]) for g_ in G))
bpy.data.objects.remove(pb); mm = bpy.data.meshes.new('vidro_frente'); mm.from_pydata(G, [], [(i*NT+j, i*NT+j+1, (i+1)*NT+j+1, (i+1)*NT+j) for i in range(NZ-1) for j in range(NT-1)]); pb = bpy.data.objects.new('vidro_frente', mm); bpy.context.collection.objects.link(pb); mm.shade_smooth(); mm.materials.append(I.MAT['glass'])
for w_ in portas: w_.data.materials.clear(); w_.data.materials.append(I.MAT['glass'])
# ======== 4. farol: caixa preta funda, barra de LED inclinada no alto, dois canhoes e a capa fume no lugar do fundo do rebaixo
L_ = lambda p: (p[0], p[1], p[2])
for s, fu in fundos.items():
    Q = pts(fu.data); A = np.c_[np.ones(len(Q)), Q[:, 1:], Q[:, 1]**2, Q[:, 2]**2, Q[:, 1]*Q[:, 2]]; cf = np.linalg.lstsq(A, Q[:, 0], rcond=None)[0]; fh = lambda l, z: float(np.array([1, l, z, l*l, z*z, l*z])@cf); print('XX farol', s, 'desvio (mm)', (np.percentile(abs(A@cf-Q[:, 0]), [50, 95])*1000).round(1))
    nm = 'vidro_farol_'+('e' if s > 0 else 'd'); fu.name = nm; fu.data.materials.clear(); fu.data.materials.append(I.MAT['farol_capa']); cx, cz = .740, .362; B_ = [(s*l, z) for l, z in FAROL]; enc = [(s*(cx+(l-cx)*.86), cz+(z-cz)*.84) for l, z in FAROL]; nb = len(B_)
    VV = [(fh(l, z)-.001, l, z) for l, z in B_]+[(fh(l, z)-.075, l, z) for l, z in enc]+[(fh(s*cx, cz)-.075, s*cx, cz)]; FF = [(i, (i+1) % nb, nb+(i+1) % nb, nb+i) for i in range(nb)]+[(nb+i, nb+(i+1) % nb, 2*nb) for i in range(nb)]; FF += [t_[::-1] for t_ in FF]
    obj('farol_caixa', VV, FF, 'dark', smooth=False)
    a_, b_ = (.640, .398), (.838, .441); H = []                                       # barra de LED
    for u in np.linspace(0, 1, 13): l, z = a_[0]+(b_[0]-a_[0])*u, a_[1]+(b_[1]-a_[1])*u; f_ = fh(s*l, z)-.014; H += [(f_, s*l, z-.010), (f_, s*l, z+.010), (f_-.02, s*l, z+.010), (f_-.02, s*l, z-.010)]
    F_ = [(4*i+j, 4*i+4+j, 4*i+4+(j+1) % 4, 4*i+(j+1) % 4) for i in range(12) for j in range(4)]; obj('farol_barra', H, F_+[t_[::-1] for t_ in F_], 'lampada', smooth=False)
    for l, z in ((.695, .330), (.795, .345)):
        f_ = fh(s*l, z); tube('farol_copo', [(f_-.070, s*l, z), (f_-.022, s*l, z)], [.026, .036], 'cromo', 28); tube('farol_lente', [(f_-.040, s*l, z), (f_-.030, s*l, z)], [.029, .026], 'lampada', 28)
# ======== 5. tinta
def antes_(z): q = np.arange(0, 1200.); st = lambda x: np.clip(x, 0, 1)**2*(3-2*np.clip(x, 0, 1)); return float(np.interp(z, q+53*st((q-250)/387)+20*np.clip((q-637)/341, 0, 1.2), q))      # foto de lado -> altura do bruto (ele e 3 a 7% mais baixo em cima)
KF = 2700/700; ch = lambda x: 365+(x-240)*9/700; L1 = lambda P: [((x-938)*KF, antes_((ch(x)-y)*KF)) for x, y in P]; LC = lambda P: [((765+(x-765)*1.04-938)*KF, antes_(1500+((ch(x)-y)*KF-1500)*1.04)) for x, y in P]
def faixa(P, larg):
    P = np.array(P, float); d = np.diff(P, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; n_ = np.c_[-d[:, 1], d[:, 0]]; N = [n_[0]]+[(u+v)/max(.35, 1+u@v) for u, v in zip(n_, n_[1:])]+[n_[-1]]; N = np.array(N)*larg/2; return [tuple(p) for p in np.r_[P+N, (P-N)[::-1]]]
AZUL, PRETO, BRANCO, VERM = (.004, .020, .165), (.012, .012, .014), (.72, .72, .72), (.55, .012, .015); sobe = lambda P, k: [(x, z) for x, z in P]
# regra: cor, vista ('L' f,z | 'C' |l|,f | 'F' |l|,z), contorno em mm, caixa (f0, f1, |l|0, |l|1, z0, z1) onde vale
T_ = (-9e3, 9e3, 0, 9e3, -9e3, 9e3); LAT = (-9e3, 9e3, 560, 9e3, -9e3, 9e3); CAB = (-9e3, -300, 0, 600, 560, 9e3)
REG = [(PRETO, 'L', L1([(322, 318), (465, 262), (500, 262), (815, 262), (866, 364), (303, 350)]), (-9e3, 9e3, 420, 9e3, -9e3, 9e3)), (PRETO, 'L', [(-4000, -50), (1000, -50), (1000, 62), (-4000, 62)], T_), (PRETO, 'L', L1([(18, 306), (152, 328), (152, 380), (18, 380)]), T_),
    (BRANCO, 'L', faixa(L1([(322, 317), (465, 263), (497, 287)]), 30), LAT), (BRANCO, 'L', faixa(L1([(594, 284), (680, 273), (782, 263)]), 26), LAT), (BRANCO, 'L', faixa(L1([(823, 290), (860, 346)]), 22), LAT), (BRANCO, 'L', faixa(L1([(303, 352), (870, 368)]), 22), LAT),
    (VERM, 'L', LC([(322, 192), (484, 137), (488, 192)]), (-9e3, 9e3, 120, 560, 560, 9e3)), (BRANCO, 'L', faixa(LC([(484, 134), (522, 196)]), 34), (-9e3, 9e3, 120, 560, 560, 9e3)),
    (BRANCO, 'C', [(-1, -425), (226, -425), (82, 700), (-1, 700)], (-9e3, 9e3, 0, 9e3, 200, 9e3)), (PRETO, 'C', [(292, -330), (548, -330), (548, 330), (205, 330), (250, 0)], T_), (PRETO, 'L', [(-640, 625), (-380, 625), (-380, 830), (-640, 830)], (-640, -380, 415, 700, 625, 9e3)),
    (PRETO, 'F', [(110, -50), (130, 200), (200, 262), (1000, 262), (1000, -50)], (330, 9e3, 0, 9e3, -9e3, 9e3)), (PRETO, 'F', [(300, 200), (300, 430), (560, 430), (560, 200)], (-200, 9e3, 0, 580, -9e3, 9e3)),
    (PRETO, 'F', [(588, 412), (600, 428), (850, 480), (880, 472), (898, 445), (902, 350), (880, 312), (850, 262), (600, 262), (578, 385)], (150, 9e3, 560, 9e3, -9e3, 9e3)),
    (PRETO, 'L', [(-1000, 935), (-1560, 935), (-1560, 740), (-1500, 735), (-1380, 680), (-1200, 628), (-1000, 606), (-420, 596), (-420, 640), (-800, 935)], (-1560, -420, 0, 600, 596, 9e3)), (PRETO, 'L', [(-4000, 0), (-3475, 0), (-3475, 385), (-4000, 385)], (-9e3, 9e3, 0, 700, -9e3, 9e3))]
def dist(P, x, y):
    P = np.array(P, float); d = np.full(x.shape, 1e9)
    for u, v in zip(P, np.roll(P, -1, 0)): w = v-u; t = np.clip(((x-u[0])*w[0]+(y-u[1])*w[1])/max(w@w, 1e-9), 0, 1); d = np.minimum(d, np.hypot(x-u[0]-t*w[0], y-u[1]-t*w[1]))
    return np.where(dentro(P, x, y), -d, d)
PX = 1.3; N_ = 4096; X0, X1, Y1, Z1 = -3590., 840., 985., 1085.; W, HY, HZ = int((X1-X0)/PX), int(2*Y1/PX), int(Z1/PX); tela = np.zeros((N_, N_, 3), 'f4'); tela[:] = AZUL; tela[:, 3600:3800] = PRETO
# vista: nome, canto (linha, coluna), tamanho, direcao para fora, ponto 3D de (u, v)
VIS = [('e', 0, 0, W, HZ, (0, 1, 0)), ('d', HZ+4, 0, W, HZ, (0, -1, 0)), ('c', 2*HZ+8, 0, W, HY, (0, 0, 1)), ('f', 2*HZ+HY+12, 0, HY, HZ, (1, 0, 0)), ('t', 2*HZ+HY+12, HY+4, HY, HZ, (-1, 0, 0))]; print('XX atlas', W, HY, HZ, 'altura usada', 3*HZ+HY+12)
def uv_(nome, P): f, l, z = P.T; return {'e': (f-X0, z), 'd': (f-X0, z), 'c': (f-X0, l+Y1), 'f': (l+Y1, z), 't': (l+Y1, z)}[nome]
BV = BVHTree.FromObject(o, bpy.context.evaluated_depsgraph_get()); nf = len(o.data.polygons); cen = np.empty(nf*3, 'f4'); o.data.polygons.foreach_get('center', cen); cen = cen.reshape(-1, 3)*1000; nor = np.empty(nf*3, 'f4'); o.data.polygons.foreach_get('normal', nor); nor = nor.reshape(-1, 3); nota = np.full((len(VIS), nf), -9.)
for iv, (nm, li, co_, tw, th_, di) in enumerate(VIS):
    PASSO = 6; gu, gv = np.meshgrid(np.arange(0, tw*PX+PASSO, PASSO), np.arange(0, th_*PX+PASSO, PASSO)); d = Vector(di); D = np.full(gu.shape, np.nan)
    for (r_, c_), u in np.ndenumerate(gu):
        v = gv[r_, c_]; p = {'e': (u+X0, 3000, v), 'd': (u+X0, -3000, v), 'c': (u+X0, v-Y1, 3000), 'f': (5000, u-Y1, v), 't': (-6000, u-Y1, v)}[nm]; h = BV.ray_cast(Vector(p)/1000, -d, 12)
        if h[0]: D[r_, c_] = h[0][{'e': 1, 'd': 1, 'c': 2, 'f': 0, 't': 0}[nm]]*1000
    for _ in range(6):                                  # estende a beira para o filtro da textura
        q = np.isnan(D); E_ = np.stack([np.roll(D, s_, ax) for s_, ax in ((1, 0), (-1, 0), (1, 1), (-1, 1))]); cnt = (~np.isnan(E_)).sum(0); D = np.where(q & (cnt > 0), np.nansum(E_, 0)/np.maximum(cnt, 1), D)
    D = np.nan_to_num(D, nan=0.); u, v = uv_(nm, cen); i0, j0 = np.clip((v/PASSO+.5).astype(int), 0, D.shape[0]-1), np.clip((u/PASSO+.5).astype(int), 0, D.shape[1]-1); prof = cen@np.abs(np.array(di)); esc = nor@np.array(di); perto = np.min([abs(D[np.clip(i0+a_, 0, D.shape[0]-1), np.clip(j0+b_, 0, D.shape[1]-1)]-prof) for a_ in (-1, 0, 1) for b_ in (-1, 0, 1)], 0); nota[iv] = np.where((esc > .25) & (perto < 9), esc, -9)
    U, Vv = np.meshgrid((np.arange(tw)+.5)*PX, (np.arange(th_)+.5)*PX); a0, b0 = Vv/PASSO, U/PASSO; i, j = a0.astype(int), b0.astype(int); ta, tb = a0-i, b0-j; d00, d01, d10, d11 = D[i, j], D[i, j+1], D[i+1, j], D[i+1, j+1]; bil = d00*(1-ta)*(1-tb)+d01*(1-ta)*tb+d10*ta*(1-tb)+d11*ta*tb; salto = np.ptp(np.stack([d00, d01, d10, d11]), 0) > 40; Z = np.where(salto, D[(a0+.5).astype(int), (b0+.5).astype(int)], bil)
    F3, L3, Z3 = {'e': (U+X0, abs(Z), Vv), 'd': (U+X0, abs(Z), Vv), 'c': (U+X0, abs(Vv-Y1), Z), 'f': (Z, abs(U-Y1), Vv), 't': (Z, abs(U-Y1), Vv)}[nm]; im = np.empty((th_, tw, 3), 'f4'); im[:] = AZUL
    for cor, vis, Pg, cx_ in REG:
        x, y = {'L': (F3, Z3), 'C': (L3, F3), 'F': (L3, Z3)}[vis]; b_ = np.array(Pg); k = (x > b_[:, 0].min()-3) & (x < b_[:, 0].max()+3) & (y > b_[:, 1].min()-3) & (y < b_[:, 1].max()+3) & (F3 > cx_[0]) & (F3 < cx_[1]) & (L3 > cx_[2]-1) & (L3 < cx_[3]) & (Z3 > cx_[4]) & (Z3 < cx_[5])
        if k.any(): w = np.clip(.5-dist(Pg, x[k], y[k])/PX, 0, 1)[:, None]; im[k] = im[k]*(1-w)+np.array(cor, 'f4')*w
    tela[li:li+th_, co_:co_+tw] = im
me = o.data; melhor = nota.argmax(0); tem = nota.max(0) > 0; laco = np.empty(len(me.loops), 'i4'); me.loops.foreach_get('vertex_index', laco); dono = np.repeat(np.arange(nf), 3); PV = pts(me)[laco]*1000; UVm = np.empty((len(laco), 2)); baixo = (cen[:, 2] < 210) | ((cen[:, 2] < 560) & (abs(cen[:, 1]) < 520) & (cen[:, 0] > -1500) & ~((abs(cen[:, 1]) < 300) & (cen[:, 0] > -330) & (cen[:, 2] > 262))) | ((cen[:, 2] < 400) & (abs(cen[:, 1]) < 700) & (cen[:, 0] < -2900)) | ((cen[:, 2] > 625) & (abs(cen[:, 1]) > 415) & (abs(cen[:, 1]) < 700) & (abs(cen[:, 0]+510) < 130)); UVm[:, 0] = np.where(baixo, 3700, 3900)[dono]/N_; UVm[:, 1] = .5
for iv, (nm, li, co_, *_) in enumerate(VIS): k = (tem & (melhor == iv))[dono]; u, v = uv_(nm, PV[k]); UVm[k] = np.c_[(u/PX+co_)/N_, (v/PX+li)/N_]
while me.uv_layers: me.uv_layers.remove(me.uv_layers[0])
me.uv_layers.new(name='UVMap').data.foreach_set('uv', UVm.astype('f4').ravel()); print('XX faces sem vista (cor lisa)', (~tem).sum(), 'de', nf)
srgb = np.where(tela <= .0031308, tela*12.92, 1.055*np.maximum(tela, 1e-9)**(1/2.4)-.055); img = bpy.data.images.new('mr18_tinta', N_, N_); img.pixels.foreach_set(np.concatenate([srgb, np.ones((N_, N_, 1))], 2).astype('f4').ravel()); img.filepath_raw = os.path.join(tempfile.gettempdir(), 'mr18_tinta.png'); img.file_format = 'PNG'; img.save()
m('livery', (1, 1, 1), .22, .0, 1.); nt = I.MAT['livery'].node_tree; tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = bpy.data.images.load(img.filepath_raw); nt.links.new(tx.outputs[0], nt.nodes['Principled BSDF'].inputs['Base Color']); me.materials.clear(); me.materials.append(I.MAT['livery']); me.polygons.foreach_set('material_index', np.zeros(nf, 'i4'))
# brilho da malha cheia
for w_ in (o, *portas, *fundos.values()):
    w_.data.shade_smooth(); k = w_.modifiers.new('t', 'DATA_TRANSFER'); k.object = ref; k.use_loop_data = True; k.data_types_loops = {'CUSTOM_NORMAL'}; k.loop_mapping = 'POLYINTERP_NEAREST'; bpy.context.view_layer.objects.active = w_; w_.select_set(True); bpy.ops.object.modifier_apply(modifier='t')
bpy.data.objects.remove(ref)
# ======== 6. do eixo do bruto para o do jogo, com a normal junto
giro = Matrix.Translation((0, I.A, 0)) @ Matrix.Rotation(math.pi/2, 4, 'Z')
for w_ in (o, pb, *portas, *fundos.values()): w_.data.transform(giro)
# forro: a cabine vista de dentro
V = pts(o.data); F = laco.reshape(-1, 3); N3 = np.cross(V[F[:, 1]]-V[F[:, 0]], V[F[:, 2]]-V[F[:, 0]]); N3 /= np.maximum(np.linalg.norm(N3, axis=1), 1e-12)[:, None]; c = V[F].mean(1); c[:, 1] -= I.A; k = (c[:, 1] > -1.62) & (c[:, 1] < -.40) & (abs(c[:, 0]) < .56) & (c[:, 2] > .57) & (((c-[0, -1.13, .56])*N3).sum(1) > 0); vn = np.zeros_like(V); [np.add.at(vn, F[k][:, j], N3[k]) for j in range(3)]; vn /= np.maximum(np.linalg.norm(vn, axis=1), 1e-9)[:, None]
u, i = np.unique(F[k], return_inverse=True); mm = bpy.data.meshes.new('forro'); mm.from_pydata((V[u]-vn[u]*.012).tolist(), [], i.reshape(-1, 3)[:, ::-1].tolist()); mm.materials.append(I.MAT['dark']); mm.shade_smooth(); fo = bpy.data.objects.new('forro', mm); bpy.context.collection.objects.link(fo); reduz(fo, .25)
# ======== 7. pecas
letreiro('fundo_bico', o, '\u25a0', (.20, 0, .57), .19, (0, 0, -1), (-1, 0, 0), 'vermelho', 'C:/Windows/Fonts/seguisym.ttf'); letreiro('num_bico', o, '4', (.20, 0, .57), .135, (0, 0, -1), (-1, 0, 0), 'branco', FONTE, alt=.0030)
b = [[.655, .925], [.605, .890]]; rodas(RF, RR, sum(b[0]), sum(b[1]), .27, .285, .2435, ('y', 10), .50)
for t, f, r, q in (('FL', 0, RF, b[0]), ('FR', 0, RF, b[0]), ('RL', -WB, RR, b[1]), ('RR', -WB, RR, b[1])): poco(t, f, r, q[0]-.03, q[1]-.05, r+.012, .08)
antes = {x.name for x in bpy.data.objects}
for s in (1, -1): plate('parede', [(-.42, .07), (-.42, .46), (-.62, .53), (-1.62, .53), (-1.62, .07)], 'l', *sorted((s*.418, s*.430)), 'cinza', .002)
plate('piso', [(-.40, .065), (-1.62, .065), (-1.62, .080), (-.40, .080)], 'l', -.42, .42, 'cinza', .002); plate('fogo', [(-1.62, .07), (-1.635, .07), (-1.635, .80), (-1.62, .80)], 'l', -.34, .34, 'cinza', .002)
plate('painel', [(-.700, .500), (-.660, .470), (-.610, .560), (-.630, .625), (-.690, .632)], 'l', -.375, .375, 'cinza', .008)
plate('banco', [(-1.12, .10), (-1.13, .15), (-1.30, .17), (-1.50, .62), (-1.545, .62), (-1.36, .10)], 'l', S-.215, S+.215, 'dark', .02)
for s in (1, -1): plate('banco_l', [(-1.05, .10), (-1.06, .24), (-1.27, .30), (-1.40, .50), (-1.52, .52), (-1.36, .10)], 'l', S+s*.215-.012, S+s*.215+.012, 'dark', .01)
piloto((-.845, S, .585), (-1.255, .275), (-1.395, .600), (-1.345, .785), (-.900, .385), (-.520, .235), cor='suit_az', vol='vettore')
pedais(-.500, S, .215); alavanca(-.93, -.315, .30); tube('coluna_f', [(-.62, S, .560), (-.717, S, .564)], .045, 'dark', 28); chaves(-.702, .17, .365, .535, .605); C.extras([('radio', -.700, -.27, .560), ('luzes', -.690, S+.0, .640), ('extintor', -1.00, .325, .080)])
for s in (1, -1):
    tube('gaiola', [(-1.57, s*.38, .08), (-1.57, s*.37, .55), (-1.54, s*.26, .83), (-1.52, 0, .885)], .019, 'cinza', 14); tube('gaiola', [(-1.52, s*.24, .845), (-1.15, s*.25, .905), (-.96, s*.27, .860), (-.80, s*.33, .690), (-.72, s*.36, .56)], .017, 'cinza', 14)
tube('gaiola', [(-1.57, .37, .20), (-1.54, -.25, .81)], .017, 'cinza', 12); escala(antes, (1.0, 1., .985), .0)
# limpador fino, pousado no vidro novo
Bp = BVHTree.FromPolygons([tuple(p) for p in G], [(i*NT+j, i*NT+j+1, (i+1)*NT+j+1, (i+1)*NT+j) for i in range(NZ-1) for j in range(NT-1)])
def no_vidro(l, z, d): h = Bp.ray_cast(Vector((1, l, z)), Vector((-1, 0, 0)))[0]; return (h.x+d, l, z)
tube('limpador', [no_vidro(.0, .625, .016), no_vidro(.0, .74, .016)], [.006, .004], 'escuro', 10); tube('limpador', [no_vidro(-.012+.004*i, .645+.03*i, .007) for i in range(8)], .0045, 'escuro', 8)
aerofolio('asa', (-3.160, .925), (-3.500, .975), .742, .034, 'metal_asa')
for s in (1, -1):
    r = sorted((s*.742, s*.752)); plate('placa_asa', K.rnd([(-3.545, .735), (-3.545, 1.045), (-3.130, 1.045), (-3.095, 1.0), (-3.095, .85), (-3.20, .735)], [.02, .03, .03, .02, .02, .02], 6), 'l', *r, 'escuro', .0015); x = plate('placa_num', [(-3.545, .43), (-3.545, .735), (-3.20, .735), (-3.20, .45)], 'l', *r, 'vermelho', .0015)
    letreiro('num_asa_%d' % s, x, '4', (-3.372, s*.95, .605), .15, (0, -s, 0), (0, 0, 1), 'branco', FONTE); plate('pilar', [(-3.40, .40), (-3.27, .42), (-3.24, .935), (-3.35, .948)], 'l', *sorted((s*.126, s*.134)), 'metal_asa', .0015)
# vidro do espelho: atras da caixa que o bruto traz; lanterna na beira de tras
Bo = BVHTree.FromObject(o, bpy.context.evaluated_depsgraph_get()); jogo = lambda f, l, z: Vector((-l, f+I.A, z))
for s in (1, -1):
    H = [(l, z, Bo.ray_cast(jogo(-1.4, s*l, z), Vector((0, 1, 0)), 1.2)[0]) for l in np.arange(.40, .70, .01) for z in np.arange(.62, .82, .01)]; H = [(l, z, h.y-I.A) for l, z, h in H if h and -.62 < h.y-I.A < -.38]; M_ = np.array(H); print('XX espelho', s, len(H), M_.min(0).round(3), M_.max(0).round(3), np.median(M_, 0).round(3))
    cl, cz_ = (M_[:, 0].min()+M_[:, 0].max())/2, np.median(M_[:, 1]); fe = np.percentile(M_[:, 2], 8); espelho('L' if s > 0 else 'R', (fe-.003, s*cl, cz_), (-1, -s*.12, .03), .135, .060)
    h = [Bo.ray_cast(jogo(-4.2, s*l, z), Vector((0, 1, 0)), 2)[0] for l in (.62, .68, .74) for z in (.395, .425)]; f = float(np.median([x.y-I.A for x in h if x])); plate('lanterna_%d' % s, [(f-.006, .390), (f+.010, .390), (f+.010, .430), (f-.006, .430)], 'l', *sorted((s*.600, s*.760)), 'lanterna', .002)
grava(SAIDA)
