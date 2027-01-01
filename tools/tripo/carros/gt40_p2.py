"""MC Tubarao GT40 P2, do bruto do Tripo ao jogo, pela receita de mr18.py. Uso:
blender -b --factory-startup -P tools/tripo/carros/gt40_p2.py -- <enc.npz (bruto no eixo do carro)> <saida.glb>
Fotos: docs/carros_tripo.md. Entre-eixos 2,50 m e largura 1,89 m ESTIMADOS. Sai so o que o Tripo inventou (fosso, hastes e calombo do capo, aletas do para-lama, barbatana do teto); ali entra uma folha suave presa na borda da chapa boa."""
import os, sys, math; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import raios_np
from comum import *
import bmesh, tempfile
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
a = sys.argv[sys.argv.index('--')+1:]; BRUTO, SAIDA = [os.path.abspath(x) for x in a[:2]]; FAB = len(a) > 2;      # FAB: pintura azul da apresentacao, sem numero
WB = 2.50; S = 0.; FONTE = 'C:/Windows/Fonts/ariblk.ttf'; RF, RR = .324, .324
comeca(WB, .44); m = I.mat; m('escuro', (.012, .012, .014), .42); m('branco', (.72, .72, .72), .25, 0, 1.); m('vermelho', (.55, .012, .015), .25, 0, 1.); m('lanterna', (.42, .008, .010), .22); m('cinza', (.022, .022, .024), .5); m('rim_prata', (.42, .43, .45), .30, .8); m('glass', (.045, .055, .065), .03, 0, 0, .55); m('dark', (.020, .020, .022), .55); m('farol_capa', (.10, .11, .12), .03, 0, 0, .30); m('preto_b', (.010, .010, .012), .25, 0, 1.); m('caliper', (.50, .010, .014), .3, 0, 1.); m('escuro', (.33, .34, .36), .38, .7)
# ======== 1. bruto na escala do carro: x = f, y = l, z
d_ = np.load(BRUTO); V = d_['P'].astype(float)*1.083/1000; V[:, 1] *= .94; V[:, 2] -= np.percentile(V[:, 2], .02); b_ = V[:, 2] < .05; V[b_, 2] = .05-(.05-V[b_, 2])*.1
me = bpy.data.meshes.new('carroceria'); FC = d_['F'].astype('i4'); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.astype('f4').ravel()); me.loops.add(len(FC)*3); me.loops.foreach_set('vertex_index', FC.ravel()); me.polygons.add(len(FC)); me.polygons.foreach_set('loop_start', np.arange(len(FC), dtype='i4')*3); me.update(calc_edges=True); me.validate(); o = bpy.data.objects.new('carroceria', me); bpy.context.collection.objects.link(o)
def pts(me): v = np.empty(len(me.vertices)*3, 'f4'); me.vertices.foreach_get('co', v); return v.reshape(-1, 3).astype(float)
bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-5); bm.to_mesh(me); bm.free(); me.shade_smooth()
ref = o.copy(); ref.data = me.copy(); bpy.context.collection.objects.link(ref)      # dono do brilho
Br = BVHTree.FromObject(ref, bpy.context.evaluated_depsgraph_get())
REM = [(-.375, .870, -.440, .440), (.200, .510, -.800, -.530), (-1.56, -1.41, .285, .405), (-1.56, -1.41, -.405, -.285), (-.335, .215, .455, .665), (-.335, .215, -.665, -.455), (-2.08, -1.32, .505, .770), (-2.08, -1.32, -.770, -.505), (-1.93, -1.46, -.06, .06)]
bm = bmesh.new(); bm.from_mesh(me)      # borda de cada remendo cortada no plano, sem serrilhado
for f0, f1, l0, l1 in REM:
    for ax, v_ in ((0, f0), (0, f1), (1, l0), (1, l1)):
        g = [q for q in bm.faces if f0-.02 < q.calc_center_median().x < f1+.02 and l0-.02 < q.calc_center_median().y < l1+.02 and abs(q.calc_center_median()[ax]-v_) < .02]; no = Vector((0, 0, 0)); no[ax] = 1; co = Vector((0, 0, 0)); co[ax] = v_
        bmesh.ops.bisect_plane(bm, geom=list({x for q in g for x in (*q.verts, *q.edges, q)}), plane_co=co, plane_no=no, dist=1e-6)
bmesh.ops.triangulate(bm, faces=[q for q in bm.faces if len(q.verts) > 3]); bm.to_mesh(me); bm.free()
# ======== 2. saem rodas, asa e o que o Tripo inventou
n = len(me.polygons); c = np.empty(n*3, 'f4'); me.polygons.foreach_get('center', c); f, l, z = c.reshape(-1, 3).T; al = abs(l); fora = np.zeros(n, bool); ZR = .312
for f0 in (0, -WB): fora |= (np.hypot(f-f0, z-ZR) < .338) & (al > .625)
for i in np.where(fora & (z > .55) & (al < .87))[0]:      # a chapa do para-lama fica: e a primeira vista de cima
    h = Br.ray_cast(Vector((f[i], l[i], 1.5)), Vector((0, 0, -1)))[0]
    if h and h.z-z[i] < .004: fora[i] = False
fora |= (f < -2.90) & (z > np.where(al > .84, .515, np.where(al > .60, .74, .512))); fora |= (f < -2.90) & (al < .16) & (z > .485); fora |= (f < -3.2) & (z > .48)
# remendos: (f0, f1, |l|0, |l|1, folga do z): dentro do retangulo a chapa sai e entra a folha
folhas = []
def folha(f0, f1, l0, l1, H=.01, B=5):      # superficie de curvatura minima presa em 5 cm de chapa boa em volta
    fs, ls = np.arange(f0-B*H, f1+B*H+1e-6, H), np.arange(l0-B*H, l1+B*H+1e-6, H); nf_, nl_ = len(fs), len(ls); Z = np.full((nf_, nl_), np.nan)
    for i, a_ in enumerate(fs):
        for j, b_ in enumerate(ls):
            if i < B or i >= nf_-B or j < B or j >= nl_-B:
                h = Br.ray_cast(Vector((a_, b_, 1.5)), Vector((0, 0, -1)))[0]; Z[i, j] = h.z if h else np.nan
    lv = np.isnan(Z)
    if f0 > -1 and abs(l0+l1) < .1: lv |= (fs[:, None] < f0+.005) & (abs(ls)[None] < .40) | (fs[:, None] > f1-.005) & (abs(ls)[None] < .06)      # a base do vidro e o filete do capo nao servem de apoio
    I_ = np.arange(nf_)[:, None]; pe = (I_ < B) | (I_ >= nf_-B)      # apoio em haste ou calombo sai: compara com a media das medianas dos dois lados, ao longo da borda (chapa inclinada passa)
    for ax, on in ((1, pe | np.zeros((nf_, nl_), bool)), (0, ~pe | np.zeros((nf_, nl_), bool))):
        m1, m2 = (np.nanmedian(np.stack([np.roll(Z, k*sg, ax) for k in range(1, 8)]), 0) for sg in (1, -1)); md = (m1+m2)/2; lv |= on & (abs(Z-md) > .010) & ~np.isnan(md)
    X_ = np.where(lv, np.nanmean(Z), Z); li = lambda u: np.pad(u[2:, 1:-1]+u[:-2, 1:-1]+u[1:-1, 2:]+u[1:-1, :-2]-4*u[1:-1, 1:-1], 1); A_ = lambda u: li(li(u))*lv
    r = -A_(X_); p = r.copy(); rr = (r*r).sum()
    for k in range(14000):
        q = A_(p); a_ = rr/max((p*q).sum(), 1e-30); X_ = X_+a_*p; r = r-a_*q; r2 = (r*r).sum()
        if r2 < 1e-15: break
        p = r+p*(r2/rr); rr = r2
    print('XX folha', (f0, l0), 'apoios', (~lv).sum(), 'passos', k); return fs, ls, X_
for r_ in REM:
    f0, f1, l0, l1 = r_; fs, ls, Zf = folha(*r_); folhas.append((r_, fs, ls, Zf)); i = np.clip(((f-fs[0])/.01), 0, len(fs)-1.001); j = np.clip(((l-ls[0])/.01), 0, len(ls)-1.001); a_, b_ = i.astype(int), j.astype(int); u, v = i-a_, j-b_; zf = Zf[a_, b_]*(1-u)*(1-v)+Zf[a_+1, b_]*u*(1-v)+Zf[a_, b_+1]*(1-u)*v+Zf[a_+1, b_+1]*u*v
    fora |= (f > f0) & (f < f1) & (l > l0) & (l < l1) & (z > zf-np.where((l0 == -.440) & (f < .69), .32, .05)) & ~((l0 == -.440) & (f < -.36+.45*l*l*-1.6) & (z > .60))
bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.faces[i] for i in np.where(fora)[0]], context='FACES')
# ilhas soltas (pontas de haste, retrovisor cortado)
vis = set()
for v0 in bm.verts:
    if v0 in vis: continue
    p = [v0]; vis.add(v0); g = [v0]
    while p:
        for e in p.pop().link_edges:
            for w in e.verts:
                if w not in vis: vis.add(w); p.append(w); g.append(w)
    if len(g) < 2500: bmesh.ops.delete(bm, geom=g, context='VERTS'); 
for e in bm.edges:
    if len(e.link_faces) == 1:
        for w in e.verts:
            for f0 in (0, -WB):
                d = math.hypot(w.co.x-f0, w.co.z-ZR)
                if abs(d-.338) < .0045 and abs(w.co.y) > .62: w.co.x = f0+(w.co.x-f0)*.338/d; w.co.z = ZR+(w.co.z-ZR)*.338/d; break
bm.to_mesh(me); bm.free(); print('XX tirou', fora.sum())
k = o.modifiers.new('d', 'DECIMATE'); k.ratio = min(1, 280000/len(me.polygons)); k.use_collapse_triangulate = True; bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.modifier_apply(modifier='d')
def zfol(q, a_, b_): _, fs, ls, Zf = q; i, j = np.clip((a_-fs[0])/.01, 0, len(fs)-1.001), np.clip((b_-ls[0])/.01, 0, len(ls)-1.001); x, y = int(i), int(j); u, v = i-x, j-y; return float(Zf[x, y]*(1-u)*(1-v)+Zf[x+1, y]*u*(1-v)+Zf[x, y+1]*(1-u)*v+Zf[x+1, y+1]*u*v)
ALE = [(.52-.078*k_, .30) for k_ in range(7)]      # sete aletas do capo (foto do azul): fim da frente, meia largura
def capo_z(a_, b_, z_):      # degrau de veneziana: sobe da frente para tras e cai na boca
    for fa, lg in ALE:
        if fa-.066 < a_ <= fa and abs(b_) < lg: u = (fa-a_)/.066; w = min(1, (lg-abs(b_))/.018); return z_+.017*u*w
    return z_
for q in folhas:      # a folha passa 6 mm por baixo da chapa boa, sem fresta
    (f0, f1, l0, l1), fs, ls, Zf = q; capo = l0 == -.440; h = .0055 if capo else .01; xs, ys = np.linspace(f0-.006, f1+.006, int((f1-f0)/h)), np.linspace(l0-.006, l1+.006, int((l1-l0)/.01)); V_ = []
    for a_ in xs:
        for b_ in ys: z_ = zfol(q, a_, b_); bo = min(a_-xs[0], xs[-1]-a_, b_-ys[0], ys[-1]-b_); z_ = capo_z(a_, b_, z_) if capo else z_; V_.append((a_, b_, z_-(.0012 if bo < .004 else 0)))
    ny = len(ys); FF = [t_ for i in range(len(xs)-1) for j in range(ny-1) for t_ in ((i*ny+j, (i+1)*ny+j, (i+1)*ny+j+1), (i*ny+j, (i+1)*ny+j+1, i*ny+j+1)) if not (capo and (xs[i]+xs[i+1])/2 < -.362+.0-.72*abs(ys[j])**2)]
    mm = bpy.data.meshes.new('remendo'); mm.from_pydata(V_, [], FF); mm.shade_smooth(); x = bpy.data.objects.new('remendo', mm); bpy.context.collection.objects.link(x); x.select_set(True)
o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.join(); me = o.data

# ======== 3. aberturas de contorno exato: cada lado do contorno vira um plano de corte
PARAB = [(-.925, .930), (-.800, .640), (-.300, .640), (-.300, .930)]
PORTA = [(-.990, .895), (-.872, .645), (-1.10, .655), (-1.28, .682), (-1.40, .728), (-1.425, .760), (-1.425, .880), (-1.410, .895)]
FAROL = [(.505, .530), (.520, .512), (.690, .520), (.745, .580), (.738, .665), (.660, .795), (.560, .868), (.515, .862), (.500, .840)]      # vista de cima (|l|, f)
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
pb = recorta('pb', PARAB, ((0, 1), (2, 1)), lambda q, N: abs(q.y) < .30 or abs(q.y) < .52 and N.x*(q.x+1.15)+N.y*q.y > .30*math.hypot(q.x+1.15, q.y))
portas = [recorta(nm, PORTA, ((0, 1), (2, 1)), lambda q, N, s=s: s*q.y > .28 and s*q.y < .60 and s*N.y > .3) for nm, s in (('vidro_esq', 1), ('vidro_dir', -1))]
fundos = {s: recorta('farol_f', FAROL, ((1, s), (0, 1)), lambda q, N: q.z > .36 and N.z > .15) for s in (1, -1)}

EX = -1.15; NT, NZ = 97, 27; ZS = np.linspace(.634, .936, NZ); lim = -.800-(ZS-.640)*(.125/.290)-.006
def raio(u, z): h = Br.ray_cast(Vector((EX, 0, z)), Vector((math.cos(u), math.sin(u), 0)), 1.2)[0]; return math.hypot(h.x-EX, h.y) if h else np.nan
TH = np.linspace(-1.7, 1.7, 341); RT = np.array([[raio(u, min(max(z, .650), .922)) for u in TH] for z in ZS]); Y_ = RT*np.sin(TH); RT[abs(Y_-.065) < .095] = np.nan; RT[(ZS[:, None] < .735) & (abs(Y_) < .27)] = np.nan
for i in range(NZ):
    k = ~np.isnan(RT[i]); md = np.array([np.nanmedian(RT[i][max(0, j-4):j+5]) if k[max(0, j-4):j+5].any() else np.nan for j in range(len(TH))]); k &= abs(RT[i]-md) < .012; w = k & (abs(TH) < .75); cf = np.polyfit(TH[w], RT[i][w], 4); v_ = ~k & (abs(TH) < .42); RT[i] = np.where(v_, np.polyval(cf, TH), np.interp(TH, TH[k | v_], np.where(v_, np.polyval(cf, TH), RT[i])[k | v_]))
R0 = RT.copy()
for _ in range(6): Q = np.pad(RT, 1, mode='edge'); RT = .5*RT+.125*(Q[:-2, 1:-1]+Q[2:, 1:-1]+Q[1:-1, :-2]+Q[1:-1, 2:])
G = []; meio = len(TH)//2
for i, zz in enumerate(ZS):
    xx = EX+RT[i]*np.cos(TH); a_ = next(j for j in range(meio, len(TH)) if xx[j] < lim[i]); b_ = next(j for j in range(meio, -1, -1) if xx[j] < lim[i]); T_ = np.linspace(TH[b_], TH[a_], NT); G += [(EX+(r_-.002)*math.cos(u), (r_-.002)*math.sin(u), zz) for u, r_ in zip(T_, np.interp(T_, TH, RT[i]))]
print('XX para-brisa: folha a', np.percentile(abs(RT-R0)*1000, [50, 95]).round(2), 'mm do bruto; meia largura', max(abs(g_[1]) for g_ in G))
bpy.data.objects.remove(pb); mm = bpy.data.meshes.new('vidro_frente'); mm.from_pydata(G, [], [(i*NT+j, i*NT+j+1, (i+1)*NT+j+1, (i+1)*NT+j) for i in range(NZ-1) for j in range(NT-1)]); pb = bpy.data.objects.new('vidro_frente', mm); bpy.context.collection.objects.link(pb); mm.shade_smooth(); mm.materials.append(I.MAT['glass'])
for w_ in portas: w_.data.materials.clear(); w_.data.materials.append(I.MAT['glass'])
# ======== 4. farol: capa fume no lugar do rebaixo, caixa preta e LED em C
for s, fu in fundos.items():
    Q = pts(fu.data); mono = lambda f, l: np.array([np.ones_like(f*1.), f, l, f*f, l*l, f*l, f**3, l**3]).T; A = mono(Q[:, 0], Q[:, 1]); cf = np.linalg.lstsq(A, Q[:, 2], rcond=None)[0]; fz = lambda l, f: float(mono(np.array(f), np.array(l))@cf); print('XX farol', s, 'desvio (mm)', (np.percentile(abs(A@cf-Q[:, 2]), [50, 95])*1000).round(1))
    bpy.data.objects.remove(fu); cx, cf_ = .600, .665; B_ = [(s*l, f) for l, f in FAROL]; nb = len(B_); R_ = []      # a capa nova e lisa: o bruto traz o C em relevo
    for t in np.linspace(0, 1, 9): R_ += [(s*cx+(l-s*cx)*t, cf_+(f-cf_)*t) for (l0_, f0_), (l1_, f1_) in zip(B_, B_[1:]+B_[:1]) for w in np.arange(6)/6 for l, f in [(l0_+(l1_-l0_)*w, f0_+(f1_-f0_)*w)]]
    m_ = nb*6; VV = [(f, l, fz(l, f)) for l, f in R_]; FF = [t_ for k in range(8) for i in range(m_) for t_ in ((k*m_+i, (k+1)*m_+i, (k+1)*m_+(i+1) % m_), (k*m_+i, (k+1)*m_+(i+1) % m_, k*m_+(i+1) % m_))]; x = np.array(VV); nz = np.cross(x[FF[-2][1]]-x[FF[-2][0]], x[FF[-2][2]]-x[FF[-2][0]])[2]; FF = FF if nz > 0 else [t_[::-1] for t_ in FF]; obj('vidro_farol_'+('e' if s > 0 else 'd'), VV, FF, 'farol_capa')
    enc = [(s*cx+(l-s*cx)*.90, cf_+(f-cf_)*.90) for l, f in B_]; VV = [(f, l, fz(l, f)-.001) for l, f in B_]+[(f, l, fz(l, f)-.055) for l, f in enc]+[(cf_, s*cx, fz(s*cx, cf_)-.055)]; FF = [(i, (i+1) % nb, nb+(i+1) % nb, nb+i) for i in range(nb)]+[(nb+i, nb+(i+1) % nb, 2*nb) for i in range(nb)]; FF += [t_[::-1] for t_ in FF]; obj('farol_caixa', VV, FF, 'dark', smooth=False)
    for P_ in ([(.690, .700), (.712, .640), (.700, .565), (.630, .545)], [(.535, .570), (.530, .700), (.545, .800), (.585, .795)]):      # C aberto em dois
        L = [(l, f) for (a0, b0), (a1, b1) in zip(P_, P_[1:]) for w in np.arange(8)/8 for l, f in [(a0+(a1-a0)*w, b0+(b1-b0)*w)]]+[P_[-1]]; tube('farol_led', [(f, s*l, fz(s*l, f)-.016) for l, f in L], .0085, 'lampada', 10)
    for l, f in ((.610, .625), (.625, .705)): h = fz(s*l, f); tube('farol_copo', [(f-.010, s*l, h-.054), (f+.012, s*l, h-.022)], [.022, .032], 'dark', 24); tube('farol_lente', [(f, s*l, h-.040), (f+.006, s*l, h-.032)], [.026, .024], 'lampada', 24)
# ======== 5. tinta
AZUL, PRETO, BRANCO, VERM = (.010, .010, .012), (.008, .008, .009), (.72, .72, .72), (.50, .010, .014); PRATA, CHAPA = (.36, .37, .39), (.16, .16, .165)      # AZUL: cor de fundo da tela (aqui, preto brilhante)
T_ = (-9e3, 9e3, 0, 9e3, -9e3, 9e3); DI = lambda a, b: [(a+50, 0), (b+50, 0), (b-500, 1100), (a-500, 1100)]; CAR = (-9e3, 9e3, 0, 9e3, 112, 9e3)
if FAB: AZUL = (.006, .035, .165)
REG = [(VERM, 'L', DI(a, b), CAR) for a, b in ((-1085, -1125), (-1200, -1270), (-1350, -1455), (-1540, -1690), (-1770, -1900), (-1945, -4200))]+[
    *[(VERM, 'L', P_, (a, b, l_, 9e3, -9e3, 9e3)) for P_ in ([(300, 505), (420, 430), (540, 372), (640, 345), (640, 312), (540, 338), (420, 396), (300, 470)], [(300, 440), (400, 320), (500, 245), (640, 200), (640, 165), (500, 210), (400, 285), (300, 405)]) for a, b, l_ in ((300, 400, 885), (400, 520, 855), (520, 640, 815))],
    (VERM, 'L', [(590, 85), (590, 365), (770, 365), (900, 85)], (560, 9e3, 850, 9e3, 60, 9e3)), (PRETO, 'L', [(-4000, -50), (1200, -50), (1200, 62), (-4000, 62)], T_), (PRATA, 'L', [(-2215, 60), (-280, 60), (-280, 112), (-2215, 112)], (-9e3, 9e3, 700, 9e3, -9e3, 9e3)),
    (PRETO, 'F', [(385, 165), (385, 325), (0, 318), (-5, 318), (-5, 165)], (700, 9e3, 0, 9e3, -9e3, 9e3)), (PRETO, 'F', [(395, 175), (500, 170), (522, 220), (515, 330), (400, 330)], (560, 9e3, 0, 9e3, -9e3, 9e3)), (PRETO, 'L', [(-1835, 200), (-1835, 365), (-1665, 340), (-1665, 245)], (-9e3, 9e3, 600, 9e3, -9e3, 9e3)), (CHAPA, 'L', [(-800, 112), (-800, 455), (-420, 455), (-480, 112)], (-9e3, 9e3, 600, 9e3, -9e3, 9e3)), (PRATA, 'L', [(-800, 112), (-800, 455), (-725, 455), (-725, 112)], (-9e3, 9e3, 850, 9e3, -9e3, 9e3)),
    (PRETO, 'C', [(250, -2740), (530, -2740), (530, -2355), (250, -2355)], (-9e3, 9e3, 0, 9e3, 380, 9e3)), (PRETO, 'L', [(-4000, 0), (-3270, 0), (-3270, 440), (-4000, 440)], (-9e3, 9e3, 0, 860, -9e3, 9e3)), (PRETO, 'L', [(-3400, 445), (-3400, 485), (-3290, 485), (-3290, 445)], T_)]
REG += [(PRETO, 'C', [(-1, (fa-.0665)*1000-11), (lg*1000-4, (fa-.0665)*1000-11), (lg*1000-4, (fa-.0665)*1000+1), (-1, (fa-.0665)*1000+1)], (-9e3, 9e3, 0, 9e3, 300, 9e3)) for fa, lg in ALE]
def dist(P, x, y):
    P = np.array(P, float); d = np.full(x.shape, 1e9)
    for u, v in zip(P, np.roll(P, -1, 0)): w = v-u; t = np.clip(((x-u[0])*w[0]+(y-u[1])*w[1])/max(w@w, 1e-9), 0, 1); d = np.minimum(d, np.hypot(x-u[0]-t*w[0], y-u[1]-t*w[1]))
    return np.where(dentro(P, x, y), -d, d)
if FAB: REG = [(BRANCO if r_[0] is VERM else r_[0], *r_[1:]) for r_ in REG[6:] if not (r_[0] is VERM and r_[3][0] in (300, 400, 520))]
PX = 1.3; N_ = 4096; X0, X1, Y1, Z1 = -3350., 1110., 960., 1020.; W, HY, HZ = int((X1-X0)/PX), int(2*Y1/PX), int(Z1/PX); tela = np.zeros((N_, N_, 3), 'f4'); tela[:] = AZUL; tela[:, 3600:3800] = PRETO; tela[:, 3960:] = AZUL if FAB else VERM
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
lim_ = np.select([cen[:, 0] < 400, cen[:, 0] < 520], [882, 878], 868); nota[:2, (cen[:, 0] > 280) & (cen[:, 0] < 905) & (cen[:, 2] < 540) & (abs(cen[:, 1]) < lim_)] = -9      # a chapa atras das aletas nao herda a tinta delas
me = o.data; melhor = nota.argmax(0); tem = nota.max(0) > 0; laco = np.empty(len(me.loops), 'i4'); me.loops.foreach_get('vertex_index', laco); dono = np.repeat(np.arange(nf), 3); PV = pts(me)[laco]*1000; UVm = np.empty((len(laco), 2)); baixo = (cen[:, 2] < 420) & (abs(cen[:, 1]) < 800); UVm[:, 0] = np.where(baixo, 3700, 3900)[dono]/N_; UVm[:, 1] = .5; UVm[(~baixo & (cen[:, 0] < -1950))[dono], 0] = 4030/N_
for iv, (nm, li, co_, *_) in enumerate(VIS): k = (tem & (melhor == iv))[dono]; u, v = uv_(nm, PV[k]); UVm[k] = np.c_[(u/PX+co_)/N_, (v/PX+li)/N_]
while me.uv_layers: me.uv_layers.remove(me.uv_layers[0])
me.uv_layers.new(name='UVMap').data.foreach_set('uv', UVm.astype('f4').ravel()); print('XX faces sem vista (cor lisa)', (~tem).sum(), 'de', nf)
srgb = np.where(tela <= .0031308, tela*12.92, 1.055*np.maximum(tela, 1e-9)**(1/2.4)-.055); img = bpy.data.images.new('gt40_tinta', N_, N_); img.pixels.foreach_set(np.concatenate([srgb, np.ones((N_, N_, 1))], 2).astype('f4').ravel()); img.filepath_raw = os.path.join(tempfile.gettempdir(), 'gt40_tinta_%d.png' % os.getpid()); img.file_format = 'PNG'; img.save()
m('livery', (1, 1, 1), .22, .0, 1.); nt = I.MAT['livery'].node_tree; tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = bpy.data.images.load(img.filepath_raw); nt.links.new(tx.outputs[0], nt.nodes['Principled BSDF'].inputs['Base Color']); me.materials.clear(); me.materials.append(I.MAT['livery']); me.polygons.foreach_set('material_index', np.zeros(nf, 'i4'))
# brilho da malha cheia
kv = o.data.attributes.get("sharp_face"); o.data.shade_smooth()
for w_ in portas:
    w_.data.shade_smooth(); k = w_.modifiers.new('t', 'DATA_TRANSFER'); k.object = ref; k.use_loop_data = True; k.data_types_loops = {'CUSTOM_NORMAL'}; k.loop_mapping = 'POLYINTERP_NEAREST'; bpy.context.view_layer.objects.active = w_; w_.select_set(True); bpy.ops.object.modifier_apply(modifier='t')
bpy.data.objects.remove(ref)

# pe do para-brisa: chapa do fim do capo ate a beira de baixo do vidro
qc = next(q for q in folhas if q[0][2] == -.440); V_, FF = [], []; g0 = sorted((tuple(G[j]) for j in range(NT)), key=lambda p: p[1]); gl, gf, gz = (np.array([p[k] for p in g0]) for k in (1, 0, 2)); ys = np.linspace(-.445, .445, 90)
for y in ys:
    fe = -.345-.72*y*y; a_ = np.array([fe, y, zfol(qc, fe, y)-.0015]); b_ = np.array([np.interp(y, gl, gf)-.012, y, np.interp(y, gl, gz)+.004])
    for w in np.linspace(0, 1, 8): V_.append(tuple(a_*(1-w)+b_*w))
print('XX pe do vidro: capo', np.round(V_[45*8], 3), 'vidro', np.round(V_[45*8+7], 3), 'lado', np.round(V_[0], 3), np.round(V_[7], 3))
for i in range(89):
    for k in range(7): p = i*8+k; FF += [(p, p+8, p+9), (p, p+9, p+1)]
n_ = np.cross(np.subtract(V_[FF[600][1]], V_[FF[600][0]]), np.subtract(V_[FF[600][2]], V_[FF[600][0]])); obj('pe_vidro', V_, FF if n_[2] > 0 else [t_[::-1] for t_ in FF], 'preto_b')
# ======== 6. do eixo do bruto para o do jogo, com a normal junto
giro = Matrix.Translation((0, I.A, 0)) @ Matrix.Rotation(math.pi/2, 4, 'Z')
for w_ in (o, pb, *portas): w_.data.transform(giro)
# forro: a cabine vista de dentro
V = pts(o.data); F = laco.reshape(-1, 3); N3 = np.cross(V[F[:, 1]]-V[F[:, 0]], V[F[:, 2]]-V[F[:, 0]]); N3 /= np.maximum(np.linalg.norm(N3, axis=1), 1e-12)[:, None]; c = V[F].mean(1); c[:, 1] -= I.A; k = (c[:, 1] > -1.62) & (c[:, 1] < -.40) & (abs(c[:, 0]) < .56) & (c[:, 2] > .59) & (((c-[0, -1.13, .56])*N3).sum(1) > 0); vn = np.zeros_like(V); [np.add.at(vn, F[k][:, j], N3[k]) for j in range(3)]; vn /= np.maximum(np.linalg.norm(vn, axis=1), 1e-9)[:, None]
u, i = np.unique(F[k], return_inverse=True); mm = bpy.data.meshes.new('forro'); mm.from_pydata((V[u]-vn[u]*.012).tolist(), [], i.reshape(-1, 3)[:, ::-1].tolist()); mm.materials.append(I.MAT['dark']); mm.shade_smooth(); fo = bpy.data.objects.new('forro', mm); bpy.context.collection.objects.link(fo); reduz(fo, .25)
# ======== 7. pecas
letreiro('num_bico', o, '5', (.632, 0, .60), .145, (0, 0, -1), (-1, 0, 0), 'branco', FONTE, alt=.0030)
ja = {x.name for x in bpy.data.objects}; b = [[.640, .905], [.605, .905]]; rodas(RF, RR, sum(b[0]), sum(b[1]), .265, .30, .2435, ('y', 10), .50)
for t, f, r, q in (('FL', 0, RF, b[0]), ('FR', 0, RF, b[0]), ('RL', -WB, RR, b[1]), ('RR', -WB, RR, b[1])): poco(t, f, r, q[0]-.03, q[1]-.05, r+.004, .08)
RODA = {x.name for x in bpy.data.objects}-ja; antes = {x.name for x in bpy.data.objects}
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
tube('limpador', [no_vidro(.0, .650, .016), no_vidro(.0, .76, .016)], [.006, .004], 'escuro', 10); tube('limpador', [no_vidro(-.012+.004*i, .665+.03*i, .007) for i in range(8)], .0045, 'escuro', 8)
# asa dupla, dois pilares no meio, placas grandes (60 mm mais atras que o bruto, lido nas fotos)
aerofolio('asa', (-3.030, .872), (-3.270, .905), .880, .030, 'preto_b'); aerofolio('asa2', (-3.255, .925), (-3.385, .985), .880, .016, 'preto_b')
for s in (1, -1):
    r = sorted((s*.880, s*.892)); x = plate('placa_num', K.rnd([(-3.395, .500), (-3.395, 1.005), (-3.020, .995), (-3.020, .835), (-3.145, .750), (-3.145, .500)], [.01, .015, .015, .015, .03, .01], 6), 'l', *r, 'vermelho', .0015)
    letreiro('num_asa_%d' % s, x, '5', (-3.270, s*1.1, .665), .20, (0, -s, 0), (0, 0, 1), 'branco', FONTE); plate('pilar', [(-3.190, .455), (-3.045, .455), (-3.060, .880), (-3.170, .895)], 'l', *sorted((s*.100, s*.110)), 'preto_b', .0015); tube('pilar_haste', [(-2.90, s*.045, .515), (-3.06, s*.100, .80)], .009, 'escuro', 12)
Bo = BVHTree.FromObject(o, bpy.context.evaluated_depsgraph_get()); jogo = lambda f, l, z: Vector((-l, f+I.A, z))
for s in (1, -1):      # espelho pequeno em haste sobre o para-lama (foto do no 5)
    h = Bo.ray_cast(jogo(-.17, s*.60, 1.2), Vector((0, 0, -1)))[0].z; tube('haste_esp', [(-.17, s*.600, h-.01), (-.19, s*.603, h+.075)], .008, 'escuro', 12); plate('espelho_caixa', K.rnd([(-.215, h+.065), (-.215, h+.135), (-.165, h+.125), (-.150, h+.100), (-.165, h+.070)], [.006]*5, 4), 'l', *sorted((s*.535, s*.680)), 'preto_b', .006); espelho('L' if s > 0 else 'R', (-.219, s*.6075, h+.100), (-1, -s*.12, .03), .135, .060)
    plate('lanterna_%d' % s, [(-3.305, .385), (-3.285, .385), (-3.285, .425), (-3.305, .425)], 'l', *sorted((s*.715, s*.850)), 'lanterna', .002)
tube('luz_teto', [(-1.02, 0, .985), (-1.02, 0, 1.025)], [.018, .014], 'lanterna', 16)
BT = [BVHTree.FromObject(x, bpy.context.evaluated_depsgraph_get()) for x in bpy.data.objects if x.type == 'MESH' and x.name.startswith(('carroceria', 'pe_vidro', 'vidro', 'para', 'glass', 'farol'))]; fu = []
for a_ in np.arange(-.70, .90, .01):
    for b_ in np.arange(-.84, .841, .01):
        h = [r_.ray_cast(jogo(a_, b_, 1.5), Vector((0, 0, -1)))[0] for r_ in BT]; h = max((x.z for x in h if x), default=0)
        if h < (.50 if a_ < .25 else .36 if a_ < .6 else .25) and abs(b_) < .86-max(0, a_-.25)*.45: fu.append((round(a_, 2), round(b_, 2), round(h, 2)))
print('XX furos na dianteira', len(fu), fu[:12])
ALT = .022      # o bruto veio arrastando no chao e a roda furava o para-lama: a carroceria sobe, as rodas ficam
for x in bpy.data.objects:
    if x.parent is None and x.name not in RODA: x.location.z += ALT
bpy.context.view_layer.update(); fo_ = []
for f0, l0, l1 in ((0, .64, .88), (-WB, .605, .88)):
    for a_ in np.arange(-.30, .301, .02):
        for b_ in np.arange(l0, l1, .02):
            for s in (1, -1):
                h = Bo.ray_cast(jogo(f0+a_, s*b_, 1.5), Vector((0, 0, -1)))[0]
                if h: fo_.append((h.z+ALT-(.324+math.sqrt(.328**2-a_*a_)), round(f0+a_, 2), round(s*b_, 2)))
print('XX furos: folga chapa-roda (mm) pior', [(round(q[0]*1000), q[1], q[2]) for q in sorted(fo_)[:6]], 'pontos <4mm', sum(q[0] < .004 for q in fo_), 'de', len(fo_))
if FAB:
    for x in list(bpy.data.objects):
        if x.name.startswith(('num_bico', 'num_asa')): bpy.data.objects.remove(x)
        elif x.name.startswith('placa_num'): x.data.materials.clear(); x.data.materials.append(I.MAT['branco'])
grava(SAIDA)
