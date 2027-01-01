"""Cenario de Taruma -> game/pistas/taruma/taruma.glb. Medido em foto aerea: eixo, largura, zebras, barreiras, boxes, pintura, mata e terra; terreno oficial de 2,5 m; predios e ruas do OSM.
Estimado por onboards: altura dos predios, zebras e grades."""
import importlib, os, sys
import bpy, numpy as np
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(R, "tools/geo"))
PISTA = os.environ.get("CENARIO", "taruma"); B = importlib.import_module("bake_"+PISTA)
d = np.load(os.path.join(R, "data", PISTA, "pista.npz")); C, NN, T, K, Z, OFF, WR, WL, FAR, LINE, ORG = (d[k] for k in ("q", "n", "t", "k", "Z", "off", "wr", "wl", "far", "line", "org")); KB, GL = d["KB"], d["gl"]; DS = float(d["ds"]); N = len(C); S = np.arange(N)*DS; L = N*DS; HW = d["hw"] if "hw" in d.files else np.full(N, B.WIDTH/2); ALL = np.arange(N); rng = np.random.default_rng(3)
k3 = lambda a: (np.roll(a, 1, 0)+4*a+np.roll(a, -1, 0))/6
P = k3(C); Zp = np.c_[2*Z[:, :1]-Z[:, 1:2], Z, 2*Z[:, -1:]-Z[:, -2:-1]]; Zs = k3((Zp[:, :-2]+4*Zp[:, 1:-1]+Zp[:, 2:])/6)
def h_at(i, lat): f = np.clip(lat-OFF[0], 0, len(OFF)-1.001); j = f.astype(int); f = f-j; return Zs[i, j]*(1-f)+Zs[i, j+1]*f
ground = lambda x, y: B.ground(np.asarray(x)+ORG[0], np.asarray(y)+ORG[1])-ORG[2]


def near(q):
    k = np.concatenate([((q[a:a+3000, None]-P[None])**2).sum(2).argmin(1) for a in range(0, len(q), 3000)]); return k, ((q-P[k])*NN[k]).sum(1), np.hypot(*(q-P[k]).T)


OM = float(d["off"][-1])                                    # alcance lateral da malha da pista
def surf(q): k, l, r = near(q); on = r < (OM-.5); return np.where(on, h_at(k, np.clip(l, -(OM-.1), (OM-.1))), ground(*q.T))


def mat(name, rgb=(1, 1, 1), rough=.8, metal=0., tex=None, alpha=False):
    m = bpy.data.materials.new(name); m.use_nodes = True; p = m.node_tree.nodes["Principled BSDF"]; p.inputs["Base Color"].default_value = (*rgb, 1); p.inputs["Roughness"].default_value = rough; p.inputs["Metallic"].default_value = metal
    if tex:
        t = m.node_tree.nodes.new("ShaderNodeTexImage"); t.image = tex; m.node_tree.links.new(t.outputs[0], p.inputs["Base Color"])
        if alpha: m.node_tree.links.new(t.outputs[1], p.inputs["Alpha"])
    return m


def mesh(name, v, f, material, uv=None, smooth=False, uv2=None, nrm=None):
    me = bpy.data.meshes.new(name); me.from_pydata(np.asarray(v, float).tolist(), [], np.asarray(f).tolist()); me.update(); li = np.empty(len(me.loops), "i4"); me.loops.foreach_get("vertex_index", li)
    for n, u in (("UVMap", uv), ("UV2", uv2)):
        if u is not None: me.uv_layers.new(name=n).data.foreach_set("uv", np.asarray(u, "f4")[li].ravel())
    if smooth: me.shade_smooth()
    if nrm is not None: me.shade_smooth(); me.normals_split_custom_set_from_vertices(np.asarray(nrm, float).tolist())
    me.materials.append(material); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)


def faces(n, m, flip=False):
    i = np.arange(n-1)[:, None]; j = np.arange(m-1)[None]; a = i*m+j; q = np.stack([a, a+m, a+m+1, a+1], -1).reshape(-1, 4); return q[:, ::-1] if flip else q


def runs(mask):
    """Trechos continuos (com volta na emenda) como listas de indices."""
    if mask.all(): return [np.r_[ALL, 0]]
    s = int(np.where(~mask)[0][0]); o = np.roll(ALL, -s); m = mask[o]; e = np.flatnonzero(np.diff(np.r_[0, m.astype(int), 0])); return [o[a:b] for a, b in zip(e[::2], e[1::2]) if b-a > 2]


def ribbon(name, lats, dz, material, uv=(8, 8), mask=None, line=False):
    for r, idx in enumerate(runs(np.ones(N, bool) if mask is None else mask)):
        lt = np.stack([np.broadcast_to(l, N)[idx] for l in lats], 1); n, m = lt.shape; i2 = np.repeat(idx[:, None], m, 1); xy = P[i2]+NN[i2]*lt[..., None]; z = h_at(i2, lt)+(dz[idx] if np.ndim(dz) == 2 else np.broadcast_to(np.asarray(dz), (m,))); s = np.repeat((np.arange(n)*DS+S[idx[0]])[:, None], m, 1)
        mesh(f"{name}_{r}", np.dstack([xy, z]).reshape(-1, 3), faces(n, m), material, np.stack([s/uv[0], lt/uv[1]], -1).reshape(-1, 2), True, np.stack([(lt-LINE[i2])/12, lt*0], -1).reshape(-1, 2) if line else None)


def wall(name, lat, z0, z1, material, uv, mask=None):
    for r, idx in enumerate(runs(np.ones(N, bool) if mask is None else mask)):
        l = np.broadcast_to(lat, N)[idx]; p = P[idx]+NN[idx]*l[:, None]; g = h_at(idx, l); n = len(idx); s = np.arange(n)*DS; a0, a1 = (np.broadcast_to(z_, N)[idx] for z_ in (z0, z1)); v = np.stack([np.c_[p, g+a0], np.c_[p, g+a1]], 1).reshape(-1, 3); u = np.stack([np.c_[s/uv[0], np.zeros(n)], np.c_[s/uv[0], (a1-a0)/uv[1]]], 1).reshape(-1, 2); f = faces(n, 2); mesh(f"{name}_{r}", v, np.vstack([f, f[:, ::-1]]), material, u)


def image(name, a):
    a = np.asarray(a, "f4"); a = np.dstack([a, np.ones(a.shape[:2], "f4")]) if a.shape[2] == 3 else a; im = bpy.data.images.new(name, a.shape[1], a.shape[0], alpha=True); im.pixels.foreach_set(a.ravel()); im.filepath_raw = os.path.join(R, "game/pistas/taruma/texturas", name+".png"); im.file_format = "PNG"; im.save(); return im


def box(V, F, c, ax, sx, sy, z0, z1):
    o = len(V); ay = np.array([-ax[1], ax[0]])
    for z in (z0, z1):
        for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)): V.append((*(c+ax*a*sx/2+ay*b*sy/2), z))
    F.extend([(o+3, o+2, o+1, o), (o+4, o+5, o+6, o+7)]+[(o+i, o+(i+1) % 4, o+4+(i+1) % 4, o+4+i) for i in range(4)])


def drape(name, q, w, material, dz, boca=0.):      # boca: quanto alarga nas pontas (encontro com a pista)
    q = q[np.r_[True, np.hypot(*np.diff(q, axis=0).T) > .05]]; s = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]
    if s[-1] < 6: return
    u = np.linspace(0, s[-1], int(s[-1]/(1.5 if boca else 3))+2); c = np.c_[np.interp(u, s, q[:, 0]), np.interp(u, s, q[:, 1])]; t = np.gradient(c, axis=0); t /= np.hypot(*t.T)[:, None]; m = 13; l = np.linspace(-w/2, w/2, m); ab = 1+boca*np.exp(-np.minimum(u, s[-1]-u)/7); v = c[:, None]+np.c_[-t[:, 1], t[:, 0]][:, None]*(l[None]*ab[:, None])[..., None]
    p = v.reshape(-1, 2); on = near(p); dz = np.where((abs(on[1]) < HW[on[0]]-.1) & (on[2] < HW[on[0]]-.1), -.12, dz)  # por baixo da pista
    mesh(name, np.c_[p, surf(p)+dz], faces(len(c), m), material, np.stack([np.repeat(u[:, None], m, 1)/12, np.repeat(l[None], len(u), 0)/12], -1).reshape(-1, 2), True)


def boxes(M, span):
    MID = d["mid"]
    """Boxes de Taruma, medidos na foto aerea (s ao longo da reta, l afastamento para dentro). Altura, portas e interior estimados."""
    VL, FL = [], []; j_ = lambda s: int(round((s % L)/DS)) % N
    def pt(s, l, z=0., base=None): k = j_(s); f = (s % L)-S[k]; p = P[k]+T[k]*f+NN[k]*l; return (*p, (float(h_at(np.array([k]), np.array([l]))[0]) if base is None else base)+z)
    def risca(a, b, w):                                             # faixa pintada de (s, l) a (s, l)
        n = max(2, int(np.hypot(b[0]-a[0], b[1]-a[1])/1.)+1); d_ = np.array([b[0]-a[0], b[1]-a[1]], float); d_ /= np.hypot(*d_); e_ = np.array([-d_[1], d_[0]])*w/2; o = len(VL)
        for x in np.linspace(0, 1, n): s, l = a[0]+(b[0]-a[0])*x, a[1]+(b[1]-a[1])*x; VL.extend([pt(s+e_[0], l+e_[1], .02), pt(s-e_[0], l-e_[1], .02)])
        FL.extend([(o+2*i+1, o+2*i+3, o+2*i+2, o+2*i) for i in range(n-1)]); FL.extend([(o+2*i, o+2*i+2, o+2*i+3, o+2*i+1) for i in range(n-1)])
    # entrada: linha branca, zebrado que empurra para a esquerda (a chicane) e linhas do limite de velocidade
    risca((2724.8, 6.2), (2724.8, 9.8), .35); borda = [(2724.8, 9.8), (2769.8, 16.8), (2782, 19.3), (2792, 16.6)]
    for a, b in zip(borda, borda[1:]): risca(a, b, .15)
    risca((2724.8, 6.2), (2765.6, 6.3), .15); risca((2724.8, 6.3), (2761., 11.3), .15); risca((2761., 11.3), (2765.6, 6.3), .15)
    for s in np.arange(2728., 2761, 1.6): risca((s, 6.35), (s-.5, 6.3+(s-.5-2724.8)*.1381), .32)
    for a, b in (((2771, 12.6), (2771, 16.8)), ((2826, 12.4), (2826, 19.)), ((69, 12.4), (69, 18.4)), ((86, 11.7), (86, 18.9))): risca(a, b, .35)
    risca((61, 18.5), (120, 17.9), .15); mesh("box_pintura", VL, FL, M["line"])
    # ponta da ilha entre a pista e o box: concreto e pneus
    il = span((2768, 2802)); ln = np.interp(S, (2768, 2778, 2800), (9.9, 10.4, 12.3)); ribbon("mureta0", [MID+.35, ln], .14, M["concrete"], mask=il); wall("mureta0_f", ln, -.1, .14, M["concrete"], (4, 4), il)
    PV, PF, PU = [], [], []
    for k, (s, l) in enumerate([(2762.5+a*.62, 7.1+b*.62+a*.15) for a in range(6) for b in range(1+a)]):
        c = np.array(pt(s, l)); q = np.arange(13)/12*2*np.pi
        for z0 in (0, .24, .48, .72): o = len(PV); PV += [(c[0]+.31*np.cos(t), c[1]+.31*np.sin(t), c[2]+z0+h) for h in (.01, .23) for t in q]+[(c[0]+.17*np.cos(t), c[1]+.17*np.sin(t), c[2]+z0+.23) for t in q]; PF += [(o+r*13+i, o+r*13+i+1, o+(r+1)*13+i+1, o+(r+1)*13+i) for r in (0, 1) for i in range(12)]
    M["borracha"] = mat("borracha", (.018, .018, .019), .92); mesh("box_pneus", PV, PF, M["borracha"])
    # predio: 20 boxes de 4,85 m terreos com laje; no fim, dois andares
    s0, s1, sm, lf, lt = 2877., 3002., 2974., 29.8, 40.2; zb = max(pt(s, l)[2] for s in np.arange(s0, s1+1, 5) for l in (24., lf, lt)); G = {}
    def bl(mt, a, b, l0, l1, z0, z1, zb=zb):                               # bloco reto na reta dos boxes
        v, f = G.setdefault(mt, ([], [])); k0, k1 = np.array(pt(a, l0)[:2]), np.array(pt(b, l0)[:2]); nn = NN[j_((s0+s1)/2)]; o = len(v)
        for z in (z0, z1): v.extend([(*(q+nn*x), zb+z) for q, x in ((k0, 0), (k1, 0), (k1, l1-l0), (k0, l1-l0))])
        f.extend([(o+3, o+2, o+1, o), (o+4, o+5, o+6, o+7)]+[(o+i, o+(i+1) % 4, o+4+(i+1) % 4, o+4+i) for i in range(4)])
    M.update(parede=mat("parede", (.66, .65, .61), .9, tex=None), laje=mat("laje", (.40, .39, .36), .92), portao=mat("portao", (.36, .39, .43), .55, .4), vidrobox=mat("vidrobox", (.05, .07, .08), .12), faixabox=mat("faixabox", (.55, .06, .05), .7), luzbox=mat("luzbox", (1, 1, 1), .5), pisobox=mat("pisobox", (.30, .31, .32), .45), ferro=mat("ferro", (.08, .09, .11), .6, .5), telhavelha=mat("telhavelha", (.30, .13, .09), .85, .2), branco=mat("branco", (.85, .85, .84), .6))
    lz = M["luzbox"].node_tree.nodes["Principled BSDF"]; lz.inputs["Emission Color"].default_value = (1, .97, .9, 1); lz.inputs["Emission Strength"].default_value = 2.2; r3 = np.random.default_rng(12)
    nb = 20; ps = (sm-s0)/nb; chao = lambda a, b: max(pt(s, l)[2] for s in (a, (a+b)/2, b) for l in (22., lf, 36., lt-.5))      # o terreno sobe 60 cm ao longo do predio: o piso acompanha, garagem por garagem
    for a in np.arange(s0, s1-.1, ps): bl("pisobox", a, min(a+ps, s1), 20.75, lt, -.6, .012, chao(a, min(a+ps, s1)))
    bl("parede", s0, s1, lt-.2, lt, -1, 3.9)
    for k in range(nb+1): a = s0+k*ps; bl("parede", a-.14, a+.14, lf, lt-.2, -1, 3.1)
    bl("parede", s0-.14, sm+.14, lf-.05, lf+.18, 2.75, 3.55); bl("faixabox", s0-.16, sm+.16, lf-.08, lf-.05, 3.22, 3.42); bl("laje", s0-.5, sm, lf-1.3, lt+.3, 3.55, 3.80); bl("parede", s0-.5, sm, lf-1.3, lf-1.15, 3.8, 4.1)
    for z in (4.45, 4.85): bl("ferro", s0-.45, sm, lf-1.26, lf-1.2, z, z+.05)
    for a in np.arange(s0-.4, sm, 2.4): bl("ferro", a, a+.05, lf-1.26, lf-1.2, 4.1, 4.9)
    for k in range(nb):
        a = s0+k*ps; ab = True; zg = chao(a, a+ps); bl("portao", a+.14, a+ps-.14, lf+.02, lf+.08, 2.45 if ab else 0, 2.76)
        if ab:                                                       # aberto: bancada, armario, luz e pneus no fundo
            bl("luzbox", a+.9, a+ps-.9, 33.2, 33.35, 2.96, 3.0); bl("luzbox", a+.9, a+ps-.9, 37., 37.15, 2.96, 3.0); bl("ferro", a+.3, a+2.6, lt-.95, lt-.25, 0, .9, zg); bl("faixabox" if r3.random() < .5 else "portao", a+2.9, a+4.3, lt-.75, lt-.25, 0, 1.1, zg)
    a, b = sm, s1; bl("parede", a, b, lt-.2, lt, 0, 7.2); bl("parede", b-.2, b, lf, lt, 0, 7.2); bl("parede", a, a+.2, lf, lt, 3.5, 7.2); bl("laje", a-.2, b+.2, lf-1.6, lt+.2, 3.5, 3.75); bl("ferro", a-.6, b+.6, lf-2.2, lt+.8, 7.2, 7.4); bl("vidrobox", a+.2, b-.2, lf+.1, lf+.16, 4.35, 6.6); bl("parede", a, b, lf, lf+.2, 3.7, 4.35); bl("parede", a, b, lf, lf+.2, 6.6, 7.2); bl("faixabox", a, b, lf-.03, lf, 3.85, 4.15)
    for x in np.arange(a, b+.1, 3.5): bl("parede", x-.1, x+.1, lf-.02, lf+.22, 0, 7.2)
    for x in np.arange(a+3.5, b-3, 7): bl("vidrobox", x+.3, x+3.1, lf+.05, lf+.1, .9, 2.9); bl("parede", x, x+3.5, lf, lf+.2, 0, .9); bl("parede", x, x+3.5, lf, lf+.2, 2.9, 3.5)
    bl("branco", 2880, 2921, 44.5, 53.5, 0, 4.6)                     # galpao de telha branca e a fila de conteineres atras
    x = 2934.
    for c in ("telhavelha", "branco", "telhavelha", "telhavelha", "branco", "telhavelha", "telhavelha", "branco", "telhavelha", "telhavelha", "telhavelha", "branco"): bl(c, x, x+6.9, 44., 51.5, 0, 2.9); x += 7.05
    for k in range(20):                                              # mureta dos chefes de equipe: mesa, monitor e guarda-sol
        if r3.random() < .55: a = 2884+k*6.1; bl("ferro", a, a+1.6, 9.9, 10.5, .14, 1.05); bl("vidrobox", a+.2, a+1.4, 10.1, 10.16, 1.1, 1.55); bl(("faixabox", "branco", "portao")[k % 3], a-.5, a+2.1, 9.5, 11.4, 2.35, 2.42); bl("ferro", a+.8, a+.85, 10.4, 10.45, .14, 2.35)
    for mt, (v, f) in G.items(): mesh("boxes_"+mt, v, f, M[mt])


def entorno(M, W):
    """Mata distante (copa continua) e casas, medidas por tools/geo/entorno_taruma.py."""
    e = np.load(os.path.join(R, "data/taruma/entorno.npz")); m = e["mato"].reshape(275, 2, 275, 2).mean((1, 3)) > .55; g = np.arange(275)*16.-2192; X, Y = np.meshgrid(g-ORG[0], g-ORG[1]); q = np.c_[X.ravel(), Y.ravel()]; r_ = near(q)[2].reshape(m.shape); m &= r_ > 150
    pg = P[::10]; pj = np.roll(pg, -1, 0); dentro = np.zeros(len(q), bool)          # no miolo do circuito ficam so as arvores soltas
    for a, b in zip(pg, pj): cz = (a[1] > q[:, 1]) != (b[1] > q[:, 1]); dentro ^= cz & (q[:, 0] < (b[0]-a[0])*(q[:, 1]-a[1])/(b[1]-a[1]+1e-12)+a[0])
    m &= ~dentro.reshape(m.shape)
    q = q+rng.uniform(-5, 5, q.shape); z = surf(q)+rng.uniform(6.5, 15, len(q)); z = np.where(m.ravel(), z, surf(q)-1.5); c = m[:-1, :-1] | m[1:, :-1] | m[:-1, 1:] | m[1:, 1:]; c &= np.minimum(np.minimum(r_[:-1, :-1], r_[1:, 1:]), np.minimum(r_[1:, :-1], r_[:-1, 1:])) > 135; f = faces(275, 275, True)[c.ravel()]; mesh("copa", np.c_[q, z], f, M["copa"], q/34, True)
    C = e["casas"]; area = C[:, 2]*C[:, 3]; C = C[~((C[:, 5] > .5) & (area > 330))]; p = C[:, :2]-ORG[:2]; rr = near(p)[2]; ja = np.array([g_.mean(0) for g_, t_ in W.values() if "building" in t_ and len(g_)]); ok = (rr > 70) & (((p[:, None]-ja[None])**2).sum(2).min(1) > 14**2); C, p = C[ok], p[ok]; zz = surf(p); V, F, RV, RF = [], [], [], []
    for (x, y), c_, z0 in zip(p, C, zz):
        l, w = max(6, c_[2]), max(5, c_[3]); h = 3. if l*w < 260 else 5.5; ax = np.array([np.cos(c_[4]), np.sin(c_[4])]); ay = np.array([-ax[1], ax[0]]); box(V, F, np.array([x, y]), ax, l, w, z0-1.5, z0+h); o = len(RV); t = h+min(2.2, w*.2)
        for a, b, k in ((-1, -1, h), (1, -1, h), (1, 0, t), (-1, 0, t), (1, 1, h), (-1, 1, h)): RV.append((x+ax[0]*a*(l/2+.4)+ay[0]*b*(w/2+.5), y+ax[1]*a*(l/2+.4)+ay[1]*b*(w/2+.5), z0+k))
        RF += [(o, o+1, o+2, o+3), (o+3, o+2, o+4, o+5)]
    mesh("casas", V, F, M["house"]); mesh("telhados", RV, RF, M["telha"]); return len(C), int(m.sum())


def trees(M, W):
    NQ = 160000 if PISTA == "taruma" else 60000
    q = np.c_[rng.uniform(P[:, 0].min()-420, P[:, 0].max()+420, NQ), rng.uniform(P[:, 1].min()-420, P[:, 1].max()+420, NQ)]; k, lat, r = near(q); g = B.smooth2(rng.standard_normal((160, 160)), 2.); g /= g.std(); c = ((q-q.min(0))/np.ptp(q, 0).max()*158).astype(int); pat = g[c[:, 1], c[:, 0]]
    right = lat < 0; pr = np.where(right & (r < 95), .55, .12)*(pat > np.where(right & (r < 95), -.7, .5)); keep = (r > 31) & (rng.random(len(q)) < pr)
    if PISTA == "taruma":                                            # mata medida na foto (classes); fora dela, sorteio
        MT = np.load(os.path.join(R, "data/taruma/mato.npy")); lx, ly = q[:, 0]+ORG[0], q[:, 1]+ORG[1]; i, j = ((460-ly)/2).astype(int), ((lx+560)/2).astype(int); de = (i >= 0) & (j >= 0) & (i < MT.shape[0]) & (j < MT.shape[1]); mt = np.zeros(len(q), bool); mt[de] = MT[i[de], j[de]]
        livre = np.where(r < (OM-.6), np.where(lat > 0, lat > WL[k]+7.5, -lat > WR[k]+7.5), True)      # barranco e topo ficam limpos: a mata comeca atras deles
        atras = lambda k_, l_: ~((l_ < 0) & (S[k_] > 600) & (S[k_] < 1160) & (-l_ < np.interp(S[k_], *np.array(B.EXTERNO, float).T)+8.5)); livre &= atras(k, lat)
        pg = P[::10]; dentro = np.zeros(len(q), bool)
        for a, b in zip(pg, np.roll(pg, -1, 0)): cz = (a[1] > q[:, 1]) != (b[1] > q[:, 1]); dentro ^= cz & (q[:, 0] < (b[0]-a[0])*(q[:, 1]-a[1])/(b[1]-a[1]+1e-12)+a[0])
        mi = MT.copy()                                               # no miolo a sombra dos morrinhos parecia mata: so fica mancha com mais de 9 m de largura
        for op in (False, True):
            for _ in range(2): z_ = np.pad(mi, 1, constant_values=not op); mi = np.logical_and.reduce([z_[1:-1, 1:-1], z_[:-2, 1:-1], z_[2:, 1:-1], z_[1:-1, :-2], z_[1:-1, 2:]]) if not op else np.logical_or.reduce([z_[1:-1, 1:-1], z_[:-2, 1:-1], z_[2:, 1:-1], z_[1:-1, :-2], z_[1:-1, 2:]])
        mt[de] &= ~dentro[de] | mi[i[de], j[de]]; keep = np.where(de, mt & livre & (rng.random(len(q)) < np.interp(r, (0, 60, 100, 160, 200, 260, 500), (.75, .65, .42, .34, .06, .03, .02))), keep)
        idx = np.flatnonzero(keep); cel = np.unique((lx[idx]//7.5).astype(int)*100000+(ly[idx]//7.5).astype(int), return_index=True)[1]; keep = np.zeros(len(q), bool); keep[idx[cel]] = True
    for w, (g_, tg) in W.items():                                    # nada de arvore em rua, predio, kartodromo ou agua
        m = 14 if "building" in tg else 9 if "highway" in tg else 0
        if tg.get("natural") == "water": keep &= np.hypot(*(q-g_.mean(0)).T) > np.ptp(g_, 0).max()/2+6
        if not m or len(g_) < 2: continue
        e = np.concatenate([np.linspace(a, b, max(2, int(np.hypot(*(b-a))/8)+1)) for a, b in zip(g_[:-1], g_[1:])]); idx = np.flatnonzero(keep)
        if len(idx): keep[idx] = ((q[idx, None]-e[None])**2).sum(2).min(1) > m*m
    q = q[keep][:7500 if PISTA == "taruma" else 4200]; z = surf(q)
    if PISTA == "taruma":                                            # so as posicoes: o jogo planta as especies de arvores.py
        r2 = np.random.default_rng(17); g = B.smooth2(r2.standard_normal((128, 128)), 5.); g /= g.std(); c = ((q-q.min(0))/np.ptp(q, 0).max()*126).astype(int); g = g[c[:, 1], c[:, 0]]+r2.normal(0, .35, len(q)); rr = near(q)[2]; u = r2.random(len(q))
        sp = np.where(g > .35, np.where(u < .5, 0, 1), np.where(g > -.35, 2, np.where(u < .5, 3, 4))); sp = np.where(r2.random(len(q)) < .12, 5, sp); es = r2.normal(.86, .13, len(q)).clip(.55, 1.15); ex = q[(rr < 75) & (r2.random(len(q)) < .30)]; ex = ex+r2.normal(0, 3.2, ex.shape); ke, le, re_ = near(ex); ex = ex[(re_ > 33) & np.where(le > 0, le > WL[ke]+7.5, -le > WR[ke]+7.5) & atras(ke, le)]
        A = np.vstack([np.c_[q[:, 0], z, -q[:, 1], u*6.28, es, sp], np.c_[ex[:, 0], surf(ex), -ex[:, 1], r2.random(len(ex))*6.28, r2.uniform(.5, 1.2, len(ex)), np.full(len(ex), 5)]]); A.astype("<f4").tofile(os.path.join(R, "game/pistas/taruma/mato_tar.bin")); return len(A)
    V, F, U, O, TV, TF = [], [], [], [], [], []; n = 0
    for (x, y), h0 in zip(q, z):
        pine = rng.random() < .45; H = rng.uniform(13, 21) if pine else rng.uniform(8, 17); base = .28 if pine else .38; rad = H*(.17 if pine else .27); m = 13
        f = (np.arange(m)+rng.random(m))/m; cz = H*(base+(1-base)*f*.93); sc = (1.08-f)*rad if pine else rad*np.sqrt(np.clip(1-(2*f-1)**2, .12, 1)); a = rng.uniform(0, 6.28, m); rr = sc*rng.uniform(.15, .6, m); cen = np.c_[x+rr*np.cos(a), y+rr*np.sin(a), h0+cz]; sz = np.maximum(sc*.95, H*.075)
        yaw = rng.uniform(0, 3.14, m); e1 = np.c_[np.cos(yaw), np.sin(yaw), rng.uniform(-.25, .25, m)]*sz[:, None]; e2 = np.c_[rng.uniform(-.5, .5, (m, 2)), np.ones(m)]*sz[:, None]*(.9 if pine else .75)
        v = np.stack([cen-e1-e2, cen+e1-e2, cen+e1+e2, cen-e1+e2], 1).reshape(-1, 3); V.append(v); o = v-[x, y, h0+H*.5]; o[:, 2] = o[:, 2]*.6+H*.12; O.append(o/np.linalg.norm(o, axis=1)[:, None]); qx = rng.integers(0, 2, m)*.5; U.append(np.stack([np.c_[qx+a_, np.full(m, b_)] for a_, b_ in ((.01, .01), (.49, .01), (.49, .99), (.01, .99))], 1).reshape(-1, 2)); F.append(np.arange(n, n+4*m).reshape(-1, 4)); n += 4*m
        t = len(TV); w = H*.016
        for zz, ww in ((-.5, w), (H*.85, w*.35)): TV += [(x+ww*np.cos(b), y+ww*np.sin(b), h0+zz) for b in (0, 1.57, 3.14, 4.71)]
        TF += [(t+i, t+(i+1) % 4, t+4+(i+1) % 4, t+4+i) for i in range(4)]
    mesh("trees", np.vstack(V), np.vstack(F), M["leaf"], np.vstack(U), nrm=np.vstack(O)); mesh("trunks", TV, TF, M["trunk"], smooth=True); return len(q)


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    n = 1024; a = np.zeros((n, n))
    for f, amp in ((450, 1), (60, .5), (5, .5)):
        r = np.hypot(np.fft.fftfreq(n)[:, None], np.fft.rfftfreq(n)[None])*n; x = np.fft.irfft2(np.fft.rfft2(rng.standard_normal((n, n)))*np.exp(-(r/f)**2), (n, n)); a += amp*x/x.std()
    a = (.33 if PISTA == "taruma" else .44)+.026*a; asp = image("tar_asphalt", np.dstack([a*1.06, a, a*.93])); rw = np.zeros((16, 64, 3)); rw[:, :26] = (.13, .125, .12); rw[:, 26:] = (.76, .75, .71); rw = np.kron(rw, np.ones((8, 8, 1))); rw = rw*(1-.45*np.clip(rng.random((128, 512, 1))*1.6-.7, 0, 1))
    ty = np.zeros((64, 256, 3)); ty[:, :128] = (.60, .04, .03); ty[:, 128:] = (.80, .80, .78); yy, xx = np.mgrid[:64, :256]; ty *= (.55+.45*np.abs(np.sin(xx/16*np.pi)))[..., None]*(.6+.4*np.abs(np.sin(yy/16*np.pi)))[..., None]
    lf = np.zeros((512, 1024, 4)); yy, xx = np.mgrid[:512, :1024]
    for h in (0, 1):                                                 # dois ramalhetes de folhas
        for _ in range(620):
            rr = 215*np.sqrt(rng.random()); b = rng.uniform(0, 6.28); cx, cy = 256+512*h+rr*np.cos(b), 256+rr*np.sin(b)*.95; th = rng.uniform(0, 3.14); la, lb = rng.uniform(13, 27), rng.uniform(4, 8); x0, x1, y0, y1 = int(max(cx-28, 512*h+2)), int(min(cx+28, 512*h+510)), int(max(cy-28, 2)), int(min(cy+28, 510)); X, Y = xx[y0:y1, x0:x1]-cx, yy[y0:y1, x0:x1]-cy; m = ((X*np.cos(th)+Y*np.sin(th))/la)**2+((Y*np.cos(th)-X*np.sin(th))/lb)**2 < 1; lf[y0:y1, x0:x1][m] = (*np.array([(.27, .38, .15), (.32, .44, .17)][h])*rng.uniform(.55, 1.35), 1)
    lf[..., :3] = np.where(lf[..., 3:] > 0, lf[..., :3], (.26, .36, .14))
    xx, yy = np.meshgrid(np.arange(256), np.arange(256)); fw = ((xx+yy) % 16 < 1.5) | ((xx-yy) % 16 < 1.5) | (yy % 256 < 3) if PISTA == "taruma" else ((xx+yy) % 32 < 2) | ((xx-yy) % 32 < 2) | (yy % 128 < 4) | (xx < 5)
    M = {"asphalt2": mat("asphalt2", (.9, .9, .9), .9, tex=asp), "pitwall": mat("pitwall", (.10, .10, .11), .8), "asphalt": mat("asphalt", rough=.88, tex=asp), "apron": mat("apron", (.8, .8, .8), .92, tex=asp), "kerb": mat("kerb", rough=.6, tex=image("tar_kerb", rw)), "tyres": mat("tyres", rough=.85, tex=image("tar_tyres", ty)), "leaf": mat("leaf", rough=.85, tex=image("tar_leaf", lf), alpha=True), "hedge": mat("hedge", (.055, .10, .03), .95), "fence": mat("fence", rough=.5, metal=.6, tex=image("tar_fence", np.dstack([np.full((256, 256, 3), .5), fw.astype(float)])), alpha=True), "trunk": mat("trunk", (.13, .09, .06), .95), "grass": mat("grass", (.1, .16, .04)), "earth": mat("earth", (.3, .12, .05)), "line": mat("line", (.8, .8, .8), .6), "white": mat("white", (.74, .74, .72), .7), "concrete": mat("concrete", (.42, .41, .39), .9), "house": mat("house", (.62, .58, .50), .9), "roof": mat("roof", (.33, .12, .07), .9), "dark": mat("dark", (.03, .03, .035), .6), "steel": mat("steel", (.35, .37, .39), .5, .7), "dirtroad": mat("dirtroad", (.27, .15, .09), .95), "water": mat("water", (.03, .06, .06), .08)}
    curv = np.max([np.roll(abs(K), o) for o in range(-3, 4)], 0); dil = lambda m, a, b: np.any([np.roll(m, o) for o in range(-int(a/DS), int(b/DS)+1)], 0); left, right = K > 1/230, K < -1/230
    ribbon("road", np.linspace(-HW, HW, 13), 0, M["asphalt"], (12, 12), line=True); ribbon("line_r", [-HW+.12, -HW+.27], .01, M["line"]); sx = np.array([40, 45, 60, 75, 100, 112, 120, 128, 134, 251, 300, 310, 320, 330, 340, 348]); ll = HW-.195
    if PISTA == "taruma": i_ = (S >= 40) & (S <= 128); ll = np.where(i_, np.interp(S, sx[:8], (HW[int(40/DS)]-.2, 6.3, 6., 5.8, 5.75, 6.1, 6.35, HW[int(128/DS)]-.2)), ll); i_ = (S > 295) & (S <= 348); ll = np.where(i_, np.interp(S, (295, 300, 310, 320, 330, 340, 348), (HW[int(295/DS)]-.2, 6.3, 6.02, 5.75, 5.45, 5., 4.45)), ll)      # linha da saida do box, medida na foto: entra na pista em diagonal e acaba em 348 m
    fino = ~((S > 251) & (S < 369)) if PISTA == "taruma" else np.ones(N, bool); ribbon("line_l", [ll-.075, ll+.075], .01, M["line"], mask=fino); fino.all() or ribbon("saida_box", [ll-.11, ll+.11], .012, M["line"], mask=(S > 250) & (S <= 348))
    GR = d["gr"]; MID = d["mid"]; VAR = d["var"]; er, el = np.minimum((OM-.5), FAR[:, 0]), np.minimum((OM-.5), FAR[:, 1]); fr = np.array([0, .06, .13, .2, .3, .4, .5, .62, .74, .87, 1]); span = lambda *q_: np.any([(S >= a) & (S <= b) for a, b in q_], 0)
    def verga(W, e_):                                                 # pontos da grama presos ao pe do corte: plano ate a face, sobe so atras dela
        pe_ = np.clip(W+1.05, HW+1.5, e_-.05) if hasattr(B, "COSTAS") else HW+(e_-HW)*.6; return [HW+(pe_-HW)*f for f in (0, .08, .18, .3, .42, .55, .7, .85, 1)]+[pe_+np.minimum(1.15, (e_-pe_)*.4)]+[pe_+np.minimum(1.6, (e_-pe_)*.6)+(e_-pe_-np.minimum(1.6, (e_-pe_)*.6))*f for f in (0, .12, .3, .6, 1)]
    def baixa(W, sg, ls):                                          # dentro do barranco cortado o terreno fica no pe: nao fura a face
        on = np.zeros(N, bool)
        for c_ in getattr(B, "COSTAS", ()): on |= (c_[2] == sg) & (S >= c_[0]-1) & (S <= c_[1]+1)
        g_ = h_at(ALL, sg*W); g_ = np.convolve(np.pad(g_, 5, mode="wrap"), np.ones(11)/11, "valid")
        return np.stack([np.where(on & (l_ > W-.3) & (l_ < W+2.3), np.minimum(0, g_-.04-h_at(ALL, sg*l_)), 0) for l_ in ls], 1)
    vr, vl_ = verga(WR, er), verga(WL, el); ribbon("verge_r", [-x for x in vr[::-1]], baixa(WR, -1, vr)[:, ::-1], M["grass"]); ribbon("verge_l", vl_, baixa(WL, 1, vl_), M["grass"])
    CO = d["CO"]; lg = span((110, 270), (2290, 2335)); M["conczebra"] = mat("conczebra", (1.75, 1.72, 1.66), .92, tex=asp)
    u = np.array([0, .1, .2, .35, .5, .65, .8, .9, 1]); sm = lambda x: np.clip(x, 0, 1)**2*(3-2*np.clip(x, 0, 1)); pf = sm(u/.35)*sm((1-u)/.35)
    for e, sg in ((0, -1), (1, 1)):                                  # mesmo perfil da fisica
        o = u if sg > 0 else u[::-1]
        if PISTA != "taruma":
            ribbon(f"kerb{e}", [sg*(HW+KB[:, 2+e]*x) for x in o], KB[:, e:e+1]*pf[None]+.012, M["kerb"], (2.4, 4), (KB[:, e] > .003) & ~lg); ribbon(f"kerbg{e}", [sg*(HW+KB[:, 2+e]*x) for x in o], KB[:, e:e+1]*pf[None]+.012, M["kerb"], (3.8, 4), (KB[:, e] > .003) & lg)
        uc = np.linspace(0, 1, 5) if sg > 0 else np.linspace(1, 0, 5); ribbon(f"conc{e}", [sg*(HW+np.where(KB[:, e] > .003, KB[:, 2+e], 0)-.05+(CO[:, e]+.05)*x) for x in uc], .014, M["conczebra"], (6, 6), CO[:, e] > .12)
    if PISTA == "taruma":                                            # cada zebra com a sua pintura; a cor base leva o desgaste (comeco, meio, fim), o motor desenha (tipo 11)
        for k_, ((a_, b_, sg, h_, w_), (par, br_, g0_, g1_, g2_, te_)) in enumerate(zip(B.KERBS, B.PINTURA)):
            e = int(sg > 0); on_ = (S > a_-6) & (S < b_+6) & (KB[:, e] > .003); ix = np.flatnonzero(on_); ix = np.r_[ix, (ix[-1]+1) % N]; lt = sg*(HW[ix, None]+KB[ix, 2+e][:, None]*u[None]); z_ = np.stack([h_at(ix, lt[:, q_]) for q_ in range(9)], 1)+KB[ix, e][:, None]*pf[None]+.012
            v = np.concatenate([P[ix][:, None]+NN[ix][:, None]*lt[..., None], z_[..., None]], -1); m_ = mat(f"zebra{k_:02d}", (g0_, g1_, g2_), br_, te_); m_.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = ((ix[-1]-ix[0])*DS/par/200, 0, 0, 1); m_.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 1
            f_ = faces(len(ix), 9); mesh(f"kerb_{k_:02d}", v.reshape(-1, 3), f_ if sg > 0 else f_[:, ::-1], m_, np.stack([np.repeat(((ix-ix[0])*DS/par)[:, None], 9, 1), np.repeat(u[None], len(ix), 0)], -1).reshape(-1, 2))
    ribbon("apron_l", [HW+GL*f for f in np.linspace(0, 1, 13)], .008, M["asphalt2"], (12, 12), d["asl"]-HW > (.12 if PISTA == "taruma" else 1.9)); ribbon("apron_r", [-(HW+GR*f) for f in np.linspace(1, 0, 9)], .008, M["asphalt2"], (12, 12), d["asr"]-HW > 1.9)
    for e, (Vv, w) in enumerate(B.VARIANTES):                        # variantes e escapes asfaltados, em (s, afastamento)
        Vv = np.array(Vv, float); i = Vv[:, 0].astype(int) % N; g = P[i]+NN[i]*Vv[:, 1:]; t_ = np.linspace(0, 1, 60); c = np.r_[0, np.cumsum(np.hypot(*np.diff(g, axis=0).T))]; c /= c[-1]; g = np.c_[np.interp(t_, c, g[:, 0]), np.interp(t_, c, g[:, 1])]
        for _ in range(12): g[1:-1] = (g[:-2]+2*g[1:-1]+g[2:])/4
        drape(f"var{e}", g, w, M["asphalt2"], .045, .7)
    # barreiras medidas: pneus, concreto, cerca viva sobre o talude e grade; so desenha onde a barreira esta ao alcance
    perto = lambda w, f, e: (w < OM-1) & ~((f < w+1.) & (S > (1300 if e else 1400))); pr_, pl_ = perto(WR, FAR[:, 0], 0), perto(WL, FAR[:, 1], 1); pl_ |= span((864, 945)) & (WL < OM-1); tr, tl, cv, cr = span(*B.PNEUS_R), span(*B.PNEUS_L), span(*B.CERCA_VIVA_L), span(*B.CONCRETO_R)
    wall("tyres_r", -WR, -.3, .85, M["tyres"], (4, 1), tr & pr_); wall("tyres_l", WL, -.3, .85, M["tyres"], (4, 1), tl & pl_); pub = span((2950, 3014), (0, 126))                               # na frente da arquibancada a mureta e baixa (altura estimada)
    for nm_, on_, al_ in (("", cr & pr_ & (~pub | ~np.roll(pub, 1) | ~np.roll(pub, -1)), 1.0), ("b", cr & pr_ & pub, np.maximum(1., 2.05*np.clip((np.where(S > 1500, S-L, S)+62)/6, 0, 1)*np.clip((126-np.where(S > 1500, S-L, S))/6, 0, 1)))): wall("wall_r"+nm_, -WR, -.3, al_, M["white"], (8, 2), on_); ribbon("wtop_r"+nm_, [-WR-.3, -WR], np.repeat(np.broadcast_to(al_, N)[:, None], 2, 1), M["white"], mask=on_); wall("wback_r"+nm_, -WR-.3, -1., al_, M["white"], (8, 2), on_)
    rest = ~tr & ~cr & pr_ & ~((S > 620) & (S < 1102));      # da curva 2 ao Laco quem segura e o barranco, sem mureta
    wall("guard_r", -WR, .25, .75, M["steel"], (4, 1), rest); PV, PF = [], []
    def alambrado(nome, lat, h, onde, z0=np.zeros(N)):                               # tela, postes a cada 3 m e tubo em cima (altura estimada)
        wall(nome, lat, z0, z0+h, M["fence"], (1.6, 1.6), onde); l = np.broadcast_to(lat, N)
        for idx in runs(onde):
            for i in idx[::3]: g_ = float(h_at(np.array([i]), l[i:i+1])[0])+z0[i]; box(PV, PF, P[i]+NN[i]*l[i], T[i], .06, .06, g_-.3, g_+h+.05)
        wall(nome+"t", lat, z0+h-.02, z0+h+.04, M["steel"], (4, 1), onde)
    # barranco escavado: a malha do terreno tem 1 m e nao desenha corte reto, entao face, quina e topo sao malha propria por cima dela
    liso = lambda x_, m_: np.convolve(np.pad(np.convolve(np.pad(x_, m_, mode="wrap"), np.ones(2*m_+1)/(2*m_+1), "valid"), m_, mode="wrap"), np.ones(2*m_+1)/(2*m_+1), "valid"); teto = lambda x_, m_: np.max([np.roll(x_, k_) for k_ in range(-m_, m_+1)], 0)
    AS = span((2956, 3014), (0, 122)); ar = np.where(S > 1500, S-L, S); jo = int(10/DS)      # arquibancada da reta: uma linha so do comeco ao fim, 3 m acima da mureta (altura estimada)
    pe_ = h_at(ALL, -WR); c1, c0 = np.polyfit(ar[AS], pe_[AS], 1); LINHA = c0+c1*ar+3.8; LINHA += max(0., float(np.percentile((h_at(ALL, np.full(N, -21.))-LINHA)[AS], 95))); wa = np.clip((ar+60)/6, 0, 1)*np.clip((128-ar)/6, 0, 1)
    CB, CF, alto = np.zeros((N, 2)), np.full((N, 2), B.FACE_SP), lambda a, b, r=3.: np.clip((S-a)/r+.5, 0, 1)*np.clip((b-S)/r+.5, 0, 1)
    for a_, b_, sg, h_ in B.COSTAS: e = int(sg > 0); CB[:, e] = np.maximum(CB[:, e], h_*alto(a_, b_))
    CF[tr, 0] = B.FACE; CF[tl, 1] = B.FACE; CF = np.stack([np.convolve(np.pad(CF[:, e], 4, mode="wrap"), np.ones(9)/9, "valid") for e in (0, 1)], 1); TOPO = np.zeros((N, 2))
    for e, (sg, w_, on_) in enumerate(((-1, WR, pr_), (1, WL, pl_))):
        on_ = on_ & (CB[:, e] > .05); g0 = h_at(ALL, sg*w_); g0 = liso(g0, jo); f_ = w_+CF[:, e]; lt_ = np.where(FAR[:, e] < 46, np.clip(FAR[:, e]-f_+1, 2.2, 4.2), 4.2); H_ = CB[:, e]
        rug = lambda k_: 0.             # face lisa: o barranco nao ondula (usuario)
        if e == 0: H_ = H_*(1-wa)+(LINHA-g0)*wa; lt_ = np.maximum(lt_, np.where(AS, 20.6-f_, 0))
        crista = liso(teto(np.maximum(g0+H_, h_at(ALL, sg*(f_+1.8))+.03), jo//2), jo); H_ = np.where((e == 0) & (wa > 0), H_, crista-g0); perf = [(f_, None), (f_+.14+rug(0), .27), (f_+.29+rug(1), .56), (f_+.46+rug(2), .81), (f_+.68+rug(3), .95), (f_+1., 1.), (f_+1.+(lt_-1.)*.5, 1.), (f_+lt_, 1.), (f_+lt_+.35, None)]; LT, ZZ = [], []
        for l_, u_ in perf: h0 = h_at(ALL, sg*l_); LT.append(sg*l_); ZZ.append((h0-.35 if u_ is None and l_ is not f_ else g0-.35 if u_ is None else np.maximum(g0+H_, h0+.03) if u_ == 1. and l_ is perf[-2][0] else g0+H_ if u_ == 1. else g0+H_*u_)-h0)
        falta = (tr if e == 0 else tl) & (w_ < OM-1) & ~on_
        for g_ in runs(falta): print("pneu sem barranco", "DE"[e], int(S[g_[0]]), int(S[g_[-1]]))
        TOPO[:, e] = g0+H_; o_ = 1 if sg > 0 else -1
        dois = (e == 0) & (ar > -75) & (ar < 127)
        if e == 0:      # reta (usuario): muro de 2 m escora um primeiro barranco, plano, onde fica a torre; atras dele sobe o barranco ate o publico. Muro e faixa medidos na foto aerea; altura do segundo estimada
            t2 = 2.*wa; c2 = np.maximum(t2+.2, LINHA-g0)*wa; pp = [(w_+.02, t2-.05), (w_+.3, t2), (np.full(N, 17.2), t2+.05), (np.full(N, 18.7), t2+.12), (np.full(N, 19.), t2+.3*(c2-t2)), (np.full(N, 19.35), t2+.75*(c2-t2)), (np.full(N, 19.7), c2), (np.full(N, 20.6), c2), (np.full(N, 20.9), c2-1.)]
            ribbon("degrau", [-l_ for l_, _ in pp[::-1]], np.stack([g0+z_-h_at(ALL, -l_) for l_, z_ in pp[::-1]], 1), M["grass"], mask=on_ & (wa > 0)); TOPO[:, 0] = np.where(dois, g0+t2, TOPO[:, 0])
        for nm_, a_, b_, mt_ in (("corte", 0, 5, "earth"), ("topo", 4, 9, "grass")): ribbon(f"{nm_}{e}", LT[a_:b_][::o_], np.stack(ZZ[a_:b_][::o_], 1), M[mt_], mask=on_ & ~dois & ~((nm_ == "corte") & (e == 0) & (ar > 100) & (ar < 200)))
    if hasattr(B, "MORRO"):      # morrinho de grama entre a curva 3 e a entrada do Tala: malha propria, lisa, com a mesma forma da fisica
        sm_ = np.arange(1389.5, 1628., 1.5); im_ = np.round(sm_/DS).astype(int) % N; a_, b_ = (np.interp(sm_, [x[0] for x in B.MORRO], [x[k_] for x in B.MORRO]) for k_ in (1, 2)); fx = np.r_[-.04, 0, .06, .13, .21, .3, .4, .5, .65, .8]; lm_ = np.c_[a_[:, None]+(b_-a_-.75)[:, None]*fx[None], b_-.7, b_-.5, b_-.35, b_-.2, b_-.02, b_+.15]
        zb = h_at(im_, a_-.8); zc_ = h_at(im_, np.minimum(b_+1., OM-.2)); zm = zb[:, None]+(zc_-zb)[:, None]*np.clip((lm_-a_[:, None])/np.maximum(b_-a_, .5)[:, None], 0, 1)+np.stack([B.morro(sm_, lm_[:, k_]) for k_ in range(lm_.shape[1])], 1)+.05; zm[:, 0] -= .3; zm[:, -1] -= .4
        v = np.concatenate([P[im_][:, None]+NN[im_][:, None]*lm_[..., None], zm[..., None]], -1); mesh("morro3", v.reshape(-1, 3), faces(len(im_), lm_.shape[1]), M["grass"], np.stack([np.repeat(sm_[:, None]/4, lm_.shape[1], 1), lm_/4], -1).reshape(-1, 2), True)
    # curva 1 (usuario): muro de concreto atras dos pneus; no morro ele escora a terra e o alambrado fica em cima do morro; no aterro novo, sem morro, vai ate depois do tunel. Alturas estimadas
    mc_ = (ar > 125) & (ar < 217); hm_ = np.where(ar < 158, np.maximum(1.1, TOPO[:, 0]-h_at(ALL, -WR)+.08), 1.1); hm_ = liso(np.where(mc_, hm_, 1.1), 3); lm_c = WR+np.maximum(CF[:, 0]-.06, .94)
    wall("muro_c1", -lm_c, -.4, hm_, M["white"], (8, 2), mc_); ribbon("muro_c1t", [-lm_c-.3, -lm_c], np.repeat(hm_[:, None], 2, 1), M["white"], mask=mc_); wall("muro_c1f", -lm_c-.3, -.8, hm_, M["white"], (8, 2), mc_)
    uc_ = np.clip((ar-122)/6, 0, 1); lc1 = -(19.9*(1-uc_)+(WR+3.)*uc_); alambrado("alamb_c1", lc1, 2.4, (ar >= 121.5) & (ar < 162), LINHA*(1-uc_)+TOPO[:, 0]*uc_-h_at(ALL, lc1))
    noalto = np.where(CB[:, 1] > .05, TOPO[:, 1]-h_at(ALL, WL+CF[:, 1]+1.8), 0)
    alto_ = np.minimum(OM-.8, WL+4.8); alambrado("alamb_t", alto_, 2.4, pl_ & span((1726, 2010)), 0*WL)      # no Tala a cerca fica no alto do morro, na frente da arquibancada; no barranco so os pneus (usuario)
    alambrado("alamb_l", WL+CF[:, 1]+1.8, 2.4, pl_ & ~span((2690, 3014), (0, 135), (700, 1640), (1727, 2030)), noalto);      # publico: so no miolo e na reta ate a entrada da 1
    la = np.interp(ar, (-64, -58, 122, 134), (0, 1, 1, 0)); lc_ = -(WR+.25)*(1-la)-19.9*la; za = (LINHA-h_at(ALL, lc_))*(ar > -61)*(ar < 126); alambrado("fence_r9", lc_, 3.2, span((2956, 3014), (0, 122)), za)      # a cerca fica no alto, na frente da arquibancada (usuario); acaba com a arquibancada, na entrada da 1 (usuario)
    mesh("postes", PV, PF, M["steel"])
   
    hd = cv & pl_; vl = [WL+CF[:, 1]+x_ for x_ in (.95, 1.05, 1.5, 1.6)]; ribbon("viva_l", vl, np.stack([TOPO[:, 1]-h_at(ALL, l_)+z_ for l_, z_ in zip(vl, (0, .9, .95, 0.))], 1), M["hedge"], (3, 3), hd); wall("murob_l", WL, -.3, 1.0, M["pitwall"], (4, 4), span((128, 385)) & pl_)
    bx = MID > .1; fim = 12.3; wall("pitwall", MID, -.3, 1.0, M["white"], (8, 2), bx); wall("pitwall2", MID+.35, -.3, 1.0, M["white"], (8, 2), bx); ribbon("pitwall_t", [MID, MID+.35], 1.0, M["white"], mask=bx); wall("pitfence", MID+.2, 1., 2.6, M["fence"], (1.6, 1.6), bx)
    pa = span((2800, 3014), (0, 62)); ribbon("mureta", [MID+.35, np.full(N, fim)], .14, M["concrete"], mask=pa); wall("mureta_f", np.full(N, fim), -.1, .14, M["concrete"], (4, 4), pa); ribbon("mureta_l", [np.full(N, fim-.25), np.full(N, fim)], .15, M["line"], mask=pa); ribbon("box_l", [np.full(N, 20.55), np.full(N, 20.7)], .02, M["line"], mask=span((2872, 2998)))
    ribbon("saida_l", [HW+GL-.15, HW+GL], .02, M["line"], mask=span((62, 352))); lm = -np.interp(S, (0, 32, 42, 43, 2855, 2864, 3014), (9.3, 9.3, 6.05, 6.05, 6.05, 9.3, 9.3)); ribbon("arrancada_r", [lm-.15, lm], .02, M["line"], mask=span((2855, 3014), (0, 42)))
    cp = np.zeros((256, 256, 3)); ru = B.smooth2(rng.standard_normal((256, 256)), 3.); ru = (ru-ru.min())/np.ptp(ru); cp[:] = (.105, .16, .06); cp *= (.35+1.3*ru)[..., None]
    M["copa"] = mat("copa", rough=.95, tex=image("tar_copa", cp)); M["telha"] = mat("telha", (.42, .20, .12), .85)
    W = {k: (g-ORG[:2], t) for k, (g, t) in B.osm().items() if len(g)}
    eixo = lambda a, b, c_: np.r_[np.arange(-2190-c_, a-60, 18.), np.arange(a-60, b+60, 3.6), np.arange(b+60, 2190-c_, 18.)]; x = eixo(P[:, 0].min(), P[:, 0].max(), ORG[0]); y = eixo(P[:, 1].min(), P[:, 1].max(), ORG[1]); X, Y = np.meshgrid(x, y); q = np.c_[X.ravel(), Y.ravel()]; k, lat, r = near(q); z = np.where(r < (OM-.5), h_at(k, np.clip(lat, -(OM-.1), (OM-.1))), ground(*q.T))-np.where(r < np.minimum(OM-5, np.where(lat > 0, FAR[k, 1], FAR[k, 0])+3), .7, .03)
    for a_, b_, sg, h_ in getattr(B, "COSTAS", ()):                  # malha grossa: atras do barranco cortado fica abaixo do pe, senao o triangulo passa na frente da face e cobre os pneus
        w_ = (WL if sg > 0 else WR)[k]; m_ = (S[k] >= a_-5) & (S[k] <= b_+5) & (lat*sg > w_-6) & (lat*sg < w_+6.3) & (r < OM+2); z[m_] = np.minimum(z[m_], h_at(k[m_], sg*w_[m_])-.7)
    mesh("terrain", np.c_[q, z], faces(len(y), len(x), True), M["grass"], smooth=True)
    if hasattr(B, "EXTERNO"):                                         # barranco externo: a parte que passa de 44 m do eixo
        se, le = np.array(B.EXTERNO, float).T; sx = np.arange(752., 1082., 1.); ke = np.round(sx/DS).astype(int) % N; c_ = P[ke]-NN[ke]*(np.interp(sx, se, le)+3.4)[:, None]
        for _ in range(3): c_ = np.stack([np.convolve(np.pad(c_[:, e], 5, mode="edge"), np.ones(11)/11, "valid") for e in (0, 1)], 1)
        ue = np.r_[0, np.cumsum(np.hypot(*np.diff(c_, axis=0).T))]; uu = np.arange(0, ue[-1], 1.5); c_ = np.c_[np.interp(uu, ue, c_[:, 0]), np.interp(uu, ue, c_[:, 1])]; t_ = np.gradient(c_, axis=0); t_ /= np.hypot(*t_.T)[:, None]; n_ = np.c_[t_[:, 1], -t_[:, 0]]      # n_ para fora
        pf = [(-3.7, -.5), (-3.4, 0), (-3., .62), (-2.6, .93), (-2., 1.), (1.5, 1.04), (3.2, .9), (5.2, .4), (7., 0), (7.6, -.5)]; ht = 1.75*(1+.08*np.sin(uu*.21)+.05*np.sin(uu*.67)); m_ = len(pf)
        v = np.stack([np.c_[c_+n_*a_, surf(c_+n_*a_)+(ht*b_ if b_ > 0 else b_)] for a_, b_ in pf], 1); mesh("externo", v.reshape(-1, 3), faces(len(uu), m_, True), M["earth"], np.stack([np.repeat(uu[:, None]/8, m_, 1), np.repeat(np.arange(m_)[None]/8., len(uu), 0)], -1).reshape(-1, 2), True)
    if hasattr(B, "ANEL"):
        an = np.array(B.ANEL)-ORG[:2]; u_ = np.r_[0, np.cumsum(np.hypot(*np.diff(an, axis=0).T))]; uu = np.arange(0, u_[-1], 1.5); c_ = np.c_[np.interp(uu, u_, an[:, 0]), np.interp(uu, u_, an[:, 1])]; c_ = np.stack([np.convolve(np.pad(c_[:, e], 6, mode="edge"), np.ones(13)/13, "valid") for e in (0, 1)], 1); t_ = np.gradient(c_, axis=0); t_ /= np.hypot(*t_.T)[:, None]; n_ = np.c_[-t_[:, 1], t_[:, 0]]
        lg = np.interp(uu, (0, u_[-1]*.6, u_[-1]), (3.6, 3.8, 5.2)); pf = [(-1.12, -.5), (-1, 0), (-.86, .52), (-.7, .9), (-.5, 1.), (0, 1.04), (.45, 1.), (.68, .82), (.86, .4), (1, 0), (1.12, -.5)]; ht = 2.1*np.clip(uu/5, 0, 1)*np.clip((u_[-1]-uu)/5, 0, 1)*(1+.08*np.sin(uu*.23)+.05*np.sin(uu*.71))
        v = np.stack([np.c_[c_+n_*(a_*lg)[:, None], surf(c_+n_*(a_*lg)[:, None])+(ht*b_ if b_ > 0 else b_)] for a_, b_ in pf], 1); m_ = len(pf); mesh("anel", v.reshape(-1, 3), faces(len(uu), m_), M["earth"], np.stack([np.repeat(uu[:, None]/8, m_, 1), np.repeat(np.arange(m_)[None]/8., len(uu), 0)], -1).reshape(-1, 2), True)
        AV_, AF_, FV, FF, FU = [], [], [], [], []; zt = v[:, 5, 2]          # cerca do publico em cima
        for i in range(0, len(uu), 2): box(AV_, AF_, c_[i], t_[i], .06, .06, zt[i]-.3, zt[i]+2.05)
        for i in range(len(uu)): FV += [(*c_[i], zt[i]), (*c_[i], zt[i]+2.)]; FU += [(uu[i]/1.6, 0), (uu[i]/1.6, 1.25)]
        f_ = faces(len(uu), 2); mesh("anel_postes", AV_, AF_, M["steel"]); mesh("anel_tela", FV, np.vstack([f_, f_[:, ::-1]]), M["fence"], FU)
        ra = np.random.default_rng(77); AM = []; ce = c_.mean(0)+np.array([-60, -10])      # vida no miolo: carros, barracas e churrasco atras do barranco (posicao sorteada; o publico fica ali nas corridas)
        den = np.where(((ce-c_)*n_).sum(1) > 0, 1., -1.)
        def poe(i, d_, kind, giro): p_ = c_[i]+n_[i]*den[i]*d_+t_[i]*ra.normal(0, .3); AM.append((p_[0], float(surf(p_[None])[0]), -p_[1], giro, kind, ra.random()))
        for fila, chance in ((lg.max()+5.5, .62), (lg.max()+24., .38)):
            for i in range(14, len(uu)-14, 2):
                if ra.random() < chance: f_ = -n_[i]*den[i]*(1 if ra.random() < .7 else -1); poe(i, fila, int(ra.choice((0, 0, 1, 1, 2))), np.arctan2(-f_[0], f_[1])+ra.normal(0, .05))
        for i in range(16, len(uu)-16, 9):
            if ra.random() < .75: g_ = ra.uniform(0, 6.28); poe(i, lg.max()+13+ra.uniform(-1, 1), 3, g_); poe(i+2, lg.max()+13+ra.uniform(-1, 1), 4, g_); poe(i, lg.max()+13, 5, g_)
        for i in range(6, len(uu)-6, 16): poe(i, 1.6, 6, 0.)
        np.array(AM, "<f4").tofile(os.path.join(R, "game/pistas/taruma/ambiente_tar.bin")); print("ambiente publico no miolo", len(AM)); GENTE = [(c_[i], n_[i]*den[i], v[i, 5, 2], uu[i]) for i in range(len(uu))]
    if hasattr(B, "TUNEL"):                                          # tunel sob a curva 1: portal de concreto, muros de ala e boca escura (nao da para atravessar)
        tn = np.array(B.TUNEL)-ORG[:2]; dt = tn[1]-tn[0]; dt /= np.hypot(*dt); PV_, PF_, NV, NF = [], [], [], []
        for c_, sai in ((tn[0], -dt), (tn[1], dt)):
            la = np.array([-sai[1], sai[0]]); k_, l_, r_ = near(c_[None]); zp = float(h_at(k_, np.zeros(1))[0]); zc = float(surf((c_+sai*2.5)[None])[0]); topo_ = max(zp-.4, zc+3.9); print("tunel: chao", round(zc-zp, 2), "topo", round(topo_-zp, 2), "em relacao a pista")
            for s_ in (-1, 1):
                box(PV_, PF_, c_+la*s_*3.5, sai, .6, 2.4, zc-1, topo_); fim_ = c_+la*s_*4.7+(sai+la*s_*.8)*3; m__ = (c_+la*s_*4.7+fim_)/2; e_ = fim_-(c_+la*s_*4.7); box(PV_, PF_, m__, e_/np.hypot(*e_), np.hypot(*e_), .35, zc-1, topo_-.8)
            box(PV_, PF_, c_, sai, .6, 9.6, zc+3.1, topo_); box(NV, NF, c_-sai*.1, sai, .3, 4.8, zc-.5, zc+3.2)
        mesh("tunel", PV_, PF_, M["concrete"]); mesh("tunel_boca", NV, NF, M["dark"])
    V, F, RV, RF, DV, DF = [], [], [], [], [], []; HT = {260695299: 8, 260695341: 4.6, 260695334: 5, 260695346: 5}
    for w, (g, tg) in W.items():
        hw = tg.get("highway"); lim = np.hypot(*(g.mean(0)-P.mean(0))) < 2100
        if w in (260695307, 677321320, 260695364, 260695353): continue      # boxes e variantes ja medidos
        if hw == "raceway" and w not in B.LOOP: drape(f"rw{w}", g, 9 if w == 260695307 else 7 if w != 260695371 else 7, M["apron"], .045 if w != 677321320 else .03)
        elif hw and hw != "raceway" and lim: drape(f"st{w}", g, 7 if hw in ("trunk", "secondary", "tertiary") else 5, M["dirtroad"] if tg.get("surface") in ("unpaved", "dirt", "compacted", "ground", "mud") else M["apron"], .07)
        elif tg.get("natural") == "water" and len(g) > 3: p = g[:-1]; o = len(p); mesh(f"wt{w}", np.c_[p, np.full(o, surf(p).max()+.12)], [list(range(o))], M["water"])
        elif "building" in tg and len(g) > 3 and lim:
            kb_, lb_, _ = near(g[:-1].mean(0)[None])
            if PISTA == "taruma" and 26 < lb_[0] < 56 and (S[kb_[0]] > 2860 or S[kb_[0]] < 25): continue      # boxes e galpoes sao modelo proprio (boxes())
            p = g[:-1]; p = p if np.sum(p[:, 0]*np.roll(p[:, 1], -1)-np.roll(p[:, 0], -1)*p[:, 1]) > 0 else p[::-1]; z = surf(p); h = HT.get(w, 3.4 if tg["building"] == "house" else 4.2); o, m = len(V), len(p); V += [(*a_, z.min()-1) for a_ in p]+[(*a_, z.max()+h) for a_ in p]; F += [(o+i, o+(i+1) % m, o+m+(i+1) % m, o+m+i) for i in range(m)]; c = p.mean(0); o = len(RV); e = p+(p-c)/np.hypot(*(p-c).T)[:, None]*.5; RV += [(*a_, z.max()+h) for a_ in e]+[(*c, z.max()+h+(1.1 if m < 7 else .3))]; RF += [(o+i, o+(i+1) % m, o+m) for i in range(m)]
    mesh("houses", V, F, M["house"]); mesh("roofs", RV, RF, M["roof"])
    # PSDP: passarela alta por cima do pitlane, da mureta ate os boxes, com placa e semaforo pendurados na ponta da pista (fotos publicas de 2011 e 2023). Alturas tiradas das fotos pelo tamanho das pessoas (erro de uns 50 cm); ponta do lado dos boxes estimada
    ax = T[0]; lm_ = float(MID[0]); z0 = float(h_at(np.array([0]), np.array([lm_]))[0]); pc = lambda s_, l_: P[0]+ax*s_+NN[0]*l_; G9 = {}
    def pz(m_, s_, l_, sx, sy, a_, b_): v_, f_ = G9.setdefault(m_, ([], [])); box(v_, f_, pc(s_, l_), ax, sx, sy, z0+a_, z0+b_)
    LF_ = 23.5; lc_, la_ = (lm_-1.3+LF_)/2, LF_-lm_+1.3; pz("aco", -1, lc_, 1.2, la_, 8.75, 8.87)
    for s_ in (-1.62, -.38): pz("preto", s_, lc_, .05, la_, 8.5, 9.75); pz("aco", s_, lc_, .05, la_, 10.05, 10.1)
    for l_ in np.arange(lm_-1.3, LF_+.1, 1.8):
        for s_ in (-1.62, -.38): pz("aco", s_, l_, .05, .05, 8.6, 10.1)
    for l_ in (lm_+1.6, 12.9, LF_-.2):
        for s_ in (-1.8, -.2): pz("concreto", s_, l_, .22, .28, -.3, 10.9)
    for k_ in range(6): a_, b_ = np.pi/2*k_/6, np.pi/2*(k_+1)/6; pz("aco", -1, lm_+.6-1.7*(1-np.cos((a_+b_)/2)), .07, 1.7*abs(np.cos(b_)-np.cos(a_))+.07, 6.8+1.7*np.sin(a_), 6.8+1.7*np.sin(b_)+.05)
    pz("preto", -1.70, lm_, .12, 2.6, 6.35, 8.4); pz("preto", -1.70, lm_, .14, 2.6, 5.75, 6.3)
    for i_ in range(12):
        for j_ in range(3):
            if (i_+j_) % 2: pz("branco", -1.77, lm_-1.1+.2*i_, .02, .2, 7.55+.2*j_, 7.75+.2*j_)
    for k_ in range(8):
        for j_, c_ in ((0, "verm"), (1, "verd")): pz("laranja" if k_ == 7 else c_, -1.79, lm_-1.08+.31*k_, .05, .19, 5.83+.25*j_, 6.02+.25*j_)
    cu = bpy.data.curves.new("txt", "FONT"); cu.body = "TARUM\u00c3"; cu.align_x = "CENTER"; cu.size = .60; ob_ = bpy.data.objects.new("txt", cu); bpy.context.collection.objects.link(ob_); dg_ = bpy.context.evaluated_depsgraph_get(); me_ = ob_.evaluated_get(dg_).to_mesh()
    vt = np.array([v.co for v in me_.vertices]); ft = [tuple(q_.vertices) for q_ in me_.polygons]; bpy.data.objects.remove(ob_); c0 = pc(-1.775, lm_); mesh("psdp_txt", [(*(c0-NN[0]*v[0]), z0+6.72+v[1]) for v in vt], ft, M["white"])      # quem chega ve o lado +l a esquerda
    # Casa de alvenaria na mureta, logo depois da linha (telhado medido na foto aerea)
    pz("cinza", 1.35, 11.6, 2.7, 1.9, .1, 2.5); pz("branco", 1.35, 11.6, 3., 2.2, 2.5, 2.6); pz("vidro", 1.35, 10.64, 1.1, .04, .9, 2.0)
    # Posto 1: casinha envidracada na ponta da mureta, quase sempre vazia (usuario e onboard do MC40). Largura e altura estimadas pela onboard
    k1 = int(round(95/DS)); ax = T[k1]; l1 = float(MID[k1])+.2; z0 = float(h_at(np.array([k1]), np.array([l1]))[0]); pc = lambda s_, l_: P[k1]+T[k1]*s_+NN[k1]*l_
    pz("preto", 0, l1, 2.5, 1.7, -.2, 2.5); pz("preto", 0, l1, 2.8, 2.0, 4.6, 4.72)
    for a_ in (-1.2, 0, 1.2):
        for l_ in (-.8, .8): pz("preto", a_, l1+l_, .09, .09, 2.5, 4.6)
    for l_ in (-.8, .8): pz("vidro", 0, l1+l_, 2.4, .02, 3.15, 4.55); pz("preto", 0, l1+l_, 2.4, .05, 2.5, 3.15)
    for a_ in (-1.2, 1.2): pz("vidro", a_, l1, .02, 1.6, 3.15, 4.55); pz("preto", a_, l1, .05, 1.6, 2.5, 3.15)
    wall("mureta_placas", MID+.1, .95, 2.5, M["dark"], (4, 4), span((58, 95))); wall("mureta_placas2", MID+.28, .95, 2.5, M["dark"], (4, 4), span((58, 95)))      # placas pretas na mureta, da onboard
    CO9 = {"aco": M["steel"], "preto": M["dark"], "branco": M["white"], "concreto": M["concrete"], "vidro": mat("psdp_vidro", (.10, .16, .18), .06), "cinza": mat("psdp_cinza", (.32, .32, .31), .85), "verm": mat("psdp_verm", (.32, .02, .02), .3), "verd": mat("psdp_verd", (.01, .20, .12), .3), "laranja": mat("psdp_laranja", (.50, .13, .01), .3)}
    for m_, (v_, f_) in G9.items(): mesh("psdp_"+m_, v_, f_, CO9[m_])
    # Refletores fortes so onde ha publico: atras da arquibancada da reta e, no miolo, apontados para os barrancos e o Tala (usuario). A pista em si nao tem iluminacao. Quantidade, altura e lugar exato estimados
    PV, PF, LV, LF, LZ, RL = [], [], [], [], [], []
    for s_ in (2964, 2998, 18, 54, 90): i_ = int(s_/DS) % N; RL.append((P[i_]-NN[i_]*28.6, P[i_]-NN[i_]*11., float(LINHA[i_])+1.6, float(LINHA[i_]), 11.))
    an = np.array(B.ANEL)-ORG[:2]; ua = np.r_[0, np.cumsum(np.hypot(*np.diff(an, axis=0).T))]; ce = an.mean(0)+np.array([-60, -10])
    alvos = [np.array([np.interp(q_*ua[-1], ua, an[:, e]) for e in (0, 1)]) for q_ in (.08, .27, .46, .65, .84)]+[np.array([132., y_]) for y_ in (12., 36., 60.)]
    for n_a, t_a in enumerate(alvos):
        if n_a < 5: v_ = ce-t_a
        else: v_ = NN[int(near(t_a[None])[0][0])]*1.
        o_ = t_a+v_/np.hypot(*v_)*(15. if n_a < 5 else 11.); RL.append((o_, t_a, float(surf(o_[None])[0]), float(surf(t_a[None])[0])+1., 10.))
    for o_, t_a, g_, gt, alt_l in RL:
        fr_ = (t_a-o_)/np.hypot(*(t_a-o_)); la_ = np.array([-fr_[1], fr_[0]]); box(PV, PF, o_, la_, .22, .22, g_-2, g_+alt_l); f_ = o_+fr_*.35; box(PV, PF, f_, la_, 3.2, .12, g_+alt_l-.1, g_+alt_l)
        for u_ in (-1.2, -.4, .4, 1.2): box(PV, PF, f_+la_*u_, la_, .62, .16, g_+alt_l-.02, g_+alt_l+.44); box(LV, LF, f_+la_*u_+fr_*.1, la_, .54, .05, g_+alt_l+.03, g_+alt_l+.39)
        LZ.append((f_[0], g_+alt_l+.2, -f_[1], t_a[0], gt, -t_a[1]))
    M["refletor"] = mat("refletor", (1, 1, 1), .5); lz = M["refletor"].node_tree.nodes["Principled BSDF"]; lz.inputs["Emission Color"].default_value = (1, .98, .92, 1); lz.inputs["Emission Strength"].default_value = 3.
    mesh("refletor_poste", PV, PF, M["steel"]); mesh("refletor_luz", LV, LF, M["refletor"]); np.array(LZ, "<f4").tofile(os.path.join(R, "game/pistas/taruma/luzes_tar.bin"))
    V, F = [], []
    def patch(s, l0, l1, w): i = int(s/DS) % N; f = (s/DS) % 1; j = (i+1) % N; c = lambda l, u: (*(P[i]*(1-f)+P[j]*f+NN[i]*l+T[i]*u), float(h_at(np.array([i]), np.array([l]))[0]*(1-f)+h_at(np.array([j]), np.array([l]))[0]*f)+.02); o = len(V); V.extend([c(l0, 0), c(l0, w), c(l1, w), c(l1, 0)]); F.append((o, o+1, o+2, o+3))
    for a_ in range(18):                                             # faixa quadriculada da chegada
        for b_ in range(3): (a_+b_) % 2 or patch(b_*.6-.9, -9.2+a_, -8.2+a_, .6)
    for i in range(38): s_ = 2996-7*i; c = 3.2 if i % 2 else -2.9; patch(s_, c-1.5, c+1.5, .18)   # grid medido: 14 m por coluna, 7 m de defasagem
    for i in range(31):                                              # largada Le Mans das 12 Horas: vagas em diagonal na faixa da direita, medidas na foto (passo de 6 m)
        s0 = 2861+6.05*i; cs = []
        for ds_, l_ in ((0, -9.3), (.16, -9.3), (6.66, -5.6), (6.5, -5.6)): s_ = (s0+ds_) % L; j_ = int(s_/DS) % N; cs.append((*(P[j_]+NN[j_]*l_+T[j_]*(s_-S[j_])), float(h_at(np.array([j_]), np.array([l_]))[0])+.02))
        o = len(V); V += cs; F.append((o, o+1, o+2, o+3))
    for i in range(21): patch(2785.2+15.6*i, 16.6, 20.4, .12)
    for i in range(9): patch(2729+4*i, 6.5+.3*i, 7+1.2*i, .5)          # zebrado na entrada dos boxes
    for s_, l_ in ((2735, 7), (2768, 13), (122, 12.5)): patch(s_, l_, l_+4.6, .3)
    patch(355, 5.9, 8.5, .3)              # fim da saida do box; o muro acaba na zebra da 1, sem linha branca por dentro (usuario)
    if PISTA == "taruma":
        SEG = {"0": "abcdef", "1": "bc", "5": "acdfg"}
        for s_, l_, t_ in ((406, 1.75, "100"), (460, 1.9, "50"), (1071, -1.75, "100"), (1112, -1.5, "50"), (1531, -1.25, "100"), (1580, -1.4, "50"), (2224, -1.2, "100"), (2273, 1.7, "50")):      # distancia pintada antes das curvas; posicao medida na foto
            w_, g_, h_, e_ = (.80, .22, 2.2, .20) if len(t_) == 3 else (1.25, .25, 2.2, .24); x0 = l_+(len(t_)*w_+(len(t_)-1)*g_)/2
            for c_ in t_:                                             # x0: esquerda do numero, visto de quem chega
                b_ = x0-w_; X = {"a": (h_-e_*1.4, x0, b_, e_*1.4), "g": (h_/2-e_*.7, x0, b_, e_*1.4), "d": (0, x0, b_, e_*1.4), "f": (h_/2, x0, x0-e_, h_/2), "e": (0, x0, x0-e_, h_/2), "b": (h_/2, b_+e_, b_, h_/2), "c": (0, b_+e_, b_, h_/2)}
                for k_ in SEG[c_]: u0, la, lb, L_ = X[k_]; patch(s_-h_/2+u0, lb, la, L_)
                x0 -= w_+g_
        import json                                                  # postos fiscais e placas de frenagem em cima do barranco ou atras do muro (placas nas marcas pintadas da foto)
        def sobre(s_, sg, rec):
            k_ = np.array([int(round(s_/DS)) % N]); e = int(sg > 0); w_ = (WL if e else WR)[k_]; on_ = CB[k_[0], e] > .05; l_ = sg*(w_+CF[k_, e]+rec) if on_ else sg*(w_+rec); z_ = max(float(h_at(k_, l_)[0]), float(TOPO[k_[0], e]) if on_ else -99.)
            p_ = P[k_[0]]+NN[k_[0]]*l_[0]; return [round(float(v_), 3) for v_ in (p_[0], z_, -p_[1])]
        def em(s_, l_):                                              # posto medido: afastamento lido na foto aerea
            k_ = np.array([int(round(s_/DS)) % N]); e = int(l_ > 0); mu = float((WL if e else WR)[k_[0]]+CF[k_[0], e])+1.5; l_ = min(l_, -mu) if l_ < 0 else l_      # do lado de fora, nunca na frente do muro
            z_ = max(float(h_at(k_, np.array([l_+q_]))[0]) for q_ in (-.9, 0., .9)); p_ = P[k_[0]]+NN[k_[0]]*l_; return [round(float(v_), 3) for v_ in (p_[0], z_, -p_[1])]
        # torres vistas na foto aerea pela sombra: 190, 890 (tambem na onboard), 1875 e 2291; 2460 duvidosa; 500 e 1235 estimadas (mata tapa). O posto 1 nao fica mais na casinha da mureta: fica no barranco do outro lado, um pouco antes (usuario, 25/12/2026); s 64, medido na foto aerea pela sombra. A de 1600 e a mesma de 890, no barranco que divide a pista: o 1 no fim diz que so leva a luz
        k1_ = int(round(64/DS)); c1p = P[k1_]-NN[k1_]*17.1; z1_ = float(TOPO[k1_, 0])+.05      # posto 1: em cima do primeiro barranco, atras do muro de 2 m (usuario e sombra na foto aerea)
        json.dump({"postos": [[s_, 1 if l_ > 0 else -1]+(em(s_, l_) if s_ != 1600 else em(890, 29.)+[1]) for s_, l_ in ((190, 16.6), (890, 29.), (1600, 19.), (1875, -14.), (2291, -19.), (2460, -14.5))]+[[64, -1]+[round(float(v_), 3) for v_ in (c1p[0], z1_, -c1p[1])]]+[[s_, -1]+sobre(s_, -1, 2.2) for s_ in (500, 1235)],
                   "placas": [[s_, -1]+sobre(s_, -1, 1.1)+[m_] for s_, m_ in ((3010, 100), (46, 50), (406, 100), (460, 50), (1071, 100), (1112, 50), (1531, 100), (1580, 50), (1690, 100), (1740, 50), (2224, 100), (2273, 50))]}, open(os.path.join(R, "game/pistas/taruma/postos_tar.json"), "w"))
        GP, rp = [], np.random.default_rng(31)                       # publico: x, y, z, giro, pose (0 em pe, 1 filma, 2 torce, 3 e 4 sentados), semente; lotacao estimada
        def pessoa_(p_, z_, alvo, pose_): d_ = np.asarray(alvo)-p_; GP.append((p_[0], z_, -p_[1], np.arctan2(-d_[0], d_[1])+rp.normal(0, .22), pose_, rp.random()))
        kz_ = float(h_at(np.array([0]), np.array([float(MID[0])]))[0])+8.87      # diretor e bandeirinha em cima do PSDP
        for l_, q_ in ((float(MID[0])-.7, 0), (float(MID[0])+1.4, 0), (float(MID[0])+3., 1)): pessoa_(P[0]-T[0]*1.1+NN[0]*l_, kz_, P[0]-T[0]*60, q_)
        AV, AF, AU = [], [], []                                      # arquibancada: degraus de concreto no barranco da reta (faixa medida na foto; numero de degraus estimado)
        for idx in runs(span((2956, 3014), (0, 122))):
            pr = []; nd_ = 5; base = LINHA[idx]                      # degraus em cima do barranco, 3 m acima da pista (usuario; altura estimada)
            for k_ in range(nd_): z1 = base+.42*(k_+1); z0_ = base-.6 if k_ == 0 else pr[-1][1]; pr += [(-20.4-1.25*k_, z0_), (-20.4-1.25*k_, z1), (-20.4-1.25*(k_+1), z1)]
            for k_ in range(nd_):
                gr_ = rp.random(40); u_ = 1.
                while u_ < len(idx)*DS-1: q_ = int(u_/DS); ch = .62*gr_[int(u_/9) % 40]**1.3+.10; (rp.random() < ch) and pessoa_(P[idx[q_]]+NN[idx[q_]]*(-20.4-1.25*k_-(.15 if (sn := rp.random() < .74) else .6)), float(pr[3*k_+1][1][q_])-(.40 if sn else 0), P[idx[q_]], int(rp.choice((3, 4))) if sn else int(rp.choice((0, 1, 2), p=(.5, .2, .3)))); u_ += rp.uniform(.62, .95)
            v = np.stack([np.c_[P[idx]+NN[idx]*l_, z_] for l_, z_ in pr], 1); m_ = v.shape[1]; o = sum(len(a_) for a_ in AV); f_ = faces(len(idx), m_); AV.append(v.reshape(-1, 3)); AF.append(np.vstack([f_, f_[:, ::-1]])+o); AU.append(np.stack([np.repeat((np.arange(len(idx))*DS/8)[:, None], m_, 1), np.repeat((np.arange(m_)*.5/2)[None], len(idx), 0)], -1).reshape(-1, 2))
        X0, Y0, Y1, nd_, pf_ = 97.3-ORG[0], 19.6-ORG[1], 63.-ORG[1], 5, .84       # arquibancada do Tala: faixa de degraus vista na foto aerea; altura e numero de degraus estimados
        yy_ = np.arange(Y0, Y1+.1, 1.); hz = lambda x_: np.convolve(np.pad(surf(np.c_[np.full(len(yy_), x_), yy_]), 4, mode="edge"), np.ones(9)/9, "valid"); b0 = np.maximum(hz(X0), float(np.median(h_at(np.arange(1736, 1774), HW[1736:1774])))+5.); c1_, c0_ = np.polyfit(yy_, b0, 1); b0 = c0_+c1_*yy_+float(np.max(b0-c0_-c1_*yy_))*.7; pr = []      # no alto do morro, por igual (usuario; altura estimada)
        for k_ in range(nd_): z1 = (pr[-1][1] if k_ else b0)+.40; pr += [(X0+pf_*k_, pr[-1][1] if k_ else np.minimum(b0, hz(X0))-.5), (X0+pf_*k_, z1), (X0+pf_*(k_+1), z1)]
        for k_ in range(nd_):
            u_ = .6
            while u_ < len(yy_)-1.6: q_ = int(u_); (rp.random() < .55) and pessoa_(np.array([X0+pf_*k_+(.15 if (sn := rp.random() < .74) else .5), Y0+u_]), float(pr[2+3*k_-1][1][q_])-(.40 if sn else 0), np.array([X0-30, Y0+u_-6]), int(rp.choice((3, 4))) if sn else int(rp.choice((0, 1, 2), p=(.5, .2, .3)))); u_ += rp.uniform(.62, .95)
        cerca_ = np.flatnonzero(pl_ & (CB[:, 1] > .05) & ~span((2690, 3014), (0, 135), (700, 1640), (1727, 2030)))      # no miolo, em grupos, atras da cerca e em cima do barranco
        for c_ in rp.choice(cerca_, 26):
            for _ in range(int(rp.integers(2, 8))): i = int((c_+rp.normal(0, 3)/DS)) % N; l_ = WL[i]+CF[i, 1]+rp.uniform(2.3, 3.3); (CB[i, 1] > .05) and pessoa_(P[i]+NN[i]*l_, float(max(TOPO[i, 1], h_at(np.array([i]), np.array([l_]))[0])), P[i], int(rp.choice((0, 1, 2), p=(.6, .25, .15))))
        for s_ in (968, 975, 1004): i = int(s_/DS); l_ = WL[i]+CF[i, 1]+1.7; pessoa_(P[i]+NN[i]*l_, float(TOPO[i, 1]), P[i-30], 1)      # fotografos em cima do morro que divide a pista na curva 3
        for i_ in rp.choice(np.arange(8, len(GENTE)-8), 46):             # publico do anel do miolo: grupos na cerca e em volta das barracas
            c0, n0, z0_, _ = GENTE[i_]; tn = np.array([-n0[1], n0[0]]); longe_ = rp.random() < .4
            for _ in range(int(rp.integers(2, 7))): p_ = c0+tn*rp.normal(0, 1.6)+n0*(rp.uniform(16, 20) if longe_ else rp.uniform(.4, 1.5)); pessoa_(p_, float(surf(p_[None])[0]) if longe_ else z0_-.06, p_+(rp.normal(0, 1, 2) if longe_ else -n0*30), int(rp.choice((0, 1, 2), p=(.65, .2, .15))))
        np.array(GP, "<f4").tofile(os.path.join(R, "game/pistas/taruma/publico_tar.bin")); print("publico", len(GP))
        pr.append((X0+pf_*nd_, np.minimum(b0, hz(X0+pf_*nd_))-1.)); v = np.stack([np.c_[np.full(len(yy_), x_), yy_, z_] for x_, z_ in pr], 1); m_ = v.shape[1]; o = sum(len(a_) for a_ in AV); f_ = faces(len(yy_), m_); tampa = np.array([[o+r_*m_+3*k_, o+r_*m_+3*k_+1, o+r_*m_+3*k_+2, o+r_*m_+3*k_+2] for r_ in (0, len(yy_)-1) for k_ in range(nd_)])
        AV.append(v.reshape(-1, 3)); AF.append(np.vstack([f_, f_[:, ::-1]])+o); AU.append(np.stack([np.repeat((np.arange(len(yy_))/8.)[:, None], m_, 1), np.repeat((np.arange(m_)*.5/2)[None], len(yy_), 0)], -1).reshape(-1, 2)); print("arquibancada do Tala: base", b0.min().round(1), b0.max().round(1), "topo", pr[-2][1].max().round(1))
        mesh("arquibancada", np.vstack(AV), np.vstack(AF), M["white"], np.vstack(AU))
    if PISTA == "taruma": boxes(M, span)
    mesh("paint", V, F, M["line"]); ne = entorno(M, W); nt = trees(M, W); print("casas, copa:", ne); out = os.path.join(R, "game/pistas/taruma/taruma.glb"); bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", export_apply=True)
    print("arvores", nt, "tris", sum(len(p.vertices)-2 for o in bpy.data.objects for p in o.data.polygons), "MB", round(os.path.getsize(out)/1e6, 1))


if __name__ == "__main__": main()
