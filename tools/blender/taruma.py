"""Cenario de Taruma -> game/models/taruma.glb. Medido: tracado, boxes, ruas e predios (OSM), relevo (GLO-30).
Estimado a partir de voltas onboard: arvores, zebras, pneus, muros, barrancos, portico e altura dos predios."""
import importlib, os, sys
import bpy, numpy as np
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(R, "tools/geo"))
PISTA = os.environ.get("CENARIO", "taruma"); B = importlib.import_module("bake_"+PISTA)
d = np.load(os.path.join(R, "data", PISTA, "pista.npz")); C, NN, T, K, Z, OFF, WR, WL, FAR, LINE, ORG = (d[k] for k in ("q", "n", "t", "k", "Z", "off", "wr", "wl", "far", "line", "org")); KB, GL = d["KB"], d["gl"]; DS = float(d["ds"]); N = len(C); S = np.arange(N)*DS; L = N*DS; HW = B.WIDTH/2; ALL = np.arange(N); rng = np.random.default_rng(3)
k3 = lambda a: (np.roll(a, 1, 0)+4*a+np.roll(a, -1, 0))/6
P = k3(C); Zp = np.c_[2*Z[:, :1]-Z[:, 1:2], Z, 2*Z[:, -1:]-Z[:, -2:-1]]; Zs = k3((Zp[:, :-2]+4*Zp[:, 1:-1]+Zp[:, 2:])/6)
def h_at(i, lat): f = np.clip(lat-OFF[0], 0, len(OFF)-1.001); j = f.astype(int); f = f-j; return Zs[i, j]*(1-f)+Zs[i, j+1]*f
ground = lambda x, y: B.ground(np.asarray(x)+ORG[0], np.asarray(y)+ORG[1])-ORG[2]


def near(q):
    k = np.concatenate([((q[a:a+3000, None]-P[None])**2).sum(2).argmin(1) for a in range(0, len(q), 3000)]); return k, ((q-P[k])*NN[k]).sum(1), np.hypot(*(q-P[k]).T)


def surf(q): k, l, r = near(q); on = r < 27.5; return np.where(on, h_at(k, np.clip(l, -27.9, 27.9)), ground(*q.T))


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
        l = np.broadcast_to(lat, N)[idx]; p = P[idx]+NN[idx]*l[:, None]; g = h_at(idx, l); n = len(idx); s = np.arange(n)*DS; v = np.stack([np.c_[p, g+z0], np.c_[p, g+z1]], 1).reshape(-1, 3); u = np.stack([np.c_[s/uv[0], np.zeros(n)], np.c_[s/uv[0], np.ones(n)*(z1-z0)/uv[1]]], 1).reshape(-1, 2); f = faces(n, 2); mesh(f"{name}_{r}", v, np.vstack([f, f[:, ::-1]]), material, u)


def image(name, a):
    a = np.asarray(a, "f4"); a = np.dstack([a, np.ones(a.shape[:2], "f4")]) if a.shape[2] == 3 else a; im = bpy.data.images.new(name, a.shape[1], a.shape[0], alpha=True); im.pixels.foreach_set(a.ravel()); im.filepath_raw = os.path.join(R, "game/textures", name+".png"); im.file_format = "PNG"; im.save(); return im


def box(V, F, c, ax, sx, sy, z0, z1):
    o = len(V); ay = np.array([-ax[1], ax[0]])
    for z in (z0, z1):
        for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)): V.append((*(c+ax*a*sx/2+ay*b*sy/2), z))
    F.extend([(o+3, o+2, o+1, o), (o+4, o+5, o+6, o+7)]+[(o+i, o+(i+1) % 4, o+4+(i+1) % 4, o+4+i) for i in range(4)])


def drape(name, q, w, material, dz):
    q = q[np.r_[True, np.hypot(*np.diff(q, axis=0).T) > .05]]; s = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]
    if s[-1] < 6: return
    u = np.linspace(0, s[-1], int(s[-1]/3)+2); c = np.c_[np.interp(u, s, q[:, 0]), np.interp(u, s, q[:, 1])]; t = np.gradient(c, axis=0); t /= np.hypot(*t.T)[:, None]; m = 13; l = np.linspace(-w/2, w/2, m); v = c[:, None]+np.c_[-t[:, 1], t[:, 0]][:, None]*l[None, :, None]
    p = v.reshape(-1, 2); on = near(p); dz = np.where((abs(on[1]) < HW-.1) & (on[2] < HW-.1), -.12, dz)  # por baixo da pista
    mesh(name, np.c_[p, surf(p)+dz], faces(len(c), m), material, np.stack([np.repeat(u[:, None], m, 1)/12, np.repeat(l[None], len(u), 0)/12], -1).reshape(-1, 2), True)


def trees(M, W):
    q = np.c_[rng.uniform(P[:, 0].min()-420, P[:, 0].max()+420, 60000), rng.uniform(P[:, 1].min()-420, P[:, 1].max()+420, 60000)]; k, lat, r = near(q); g = B.smooth2(rng.standard_normal((160, 160)), 2.); g /= g.std(); c = ((q-q.min(0))/np.ptp(q, 0).max()*158).astype(int); pat = g[c[:, 1], c[:, 0]]
    right = lat < 0; pr = np.where(right & (r < 95), .55, .12)*(pat > np.where(right & (r < 95), -.7, .5)); keep = (r > 31) & (rng.random(len(q)) < pr)
    for w, (g_, tg) in W.items():                                    # nada de arvore em rua, predio, kartodromo ou agua
        m = 14 if "building" in tg else 9 if "highway" in tg else 0
        if tg.get("natural") == "water": keep &= np.hypot(*(q-g_.mean(0)).T) > np.ptp(g_, 0).max()/2+6
        if not m or len(g_) < 2: continue
        e = np.concatenate([np.linspace(a, b, max(2, int(np.hypot(*(b-a))/8)+1)) for a, b in zip(g_[:-1], g_[1:])]); idx = np.flatnonzero(keep)
        if len(idx): keep[idx] = ((q[idx, None]-e[None])**2).sum(2).min(1) > m*m
    q = q[keep][:4200]; z = surf(q); V, F, U, O, TV, TF = [], [], [], [], [], []; n = 0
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
    a = .44+.026*a; asp = image("tar_asphalt", np.dstack([a*1.02, a, a*.98])); rw = np.zeros((16, 64, 3)); rw[:, :32] = (.62, .035, .03); rw[:, 32:] = (.74, .73, .69); rw = np.kron(rw, np.ones((8, 8, 1))); rw = rw*(1-.45*np.clip(rng.random((128, 512, 1))*1.6-.7, 0, 1))
    ty = np.zeros((64, 256, 3)); ty[:, :128] = (.60, .04, .03); ty[:, 128:] = (.80, .80, .78); yy, xx = np.mgrid[:64, :256]; ty *= (.55+.45*np.abs(np.sin(xx/16*np.pi)))[..., None]*(.6+.4*np.abs(np.sin(yy/16*np.pi)))[..., None]
    lf = np.zeros((512, 1024, 4)); yy, xx = np.mgrid[:512, :1024]
    for h in (0, 1):                                                 # dois ramalhetes de folhas
        for _ in range(620):
            rr = 215*np.sqrt(rng.random()); b = rng.uniform(0, 6.28); cx, cy = 256+512*h+rr*np.cos(b), 256+rr*np.sin(b)*.95; th = rng.uniform(0, 3.14); la, lb = rng.uniform(13, 27), rng.uniform(4, 8); x0, x1, y0, y1 = int(max(cx-28, 512*h+2)), int(min(cx+28, 512*h+510)), int(max(cy-28, 2)), int(min(cy+28, 510)); X, Y = xx[y0:y1, x0:x1]-cx, yy[y0:y1, x0:x1]-cy; m = ((X*np.cos(th)+Y*np.sin(th))/la)**2+((Y*np.cos(th)-X*np.sin(th))/lb)**2 < 1; lf[y0:y1, x0:x1][m] = (*np.array([(.27, .38, .15), (.32, .44, .17)][h])*rng.uniform(.55, 1.35), 1)
    lf[..., :3] = np.where(lf[..., 3:] > 0, lf[..., :3], (.26, .36, .14))
    xx, yy = np.meshgrid(np.arange(256), np.arange(256)); fw = ((xx+yy) % 32 < 2) | ((xx-yy) % 32 < 2) | (yy % 128 < 4) | (xx < 5)
    M = {"asphalt2": mat("asphalt2", (.9, .9, .9), .9, tex=asp), "pitwall": mat("pitwall", (.10, .10, .11), .8), "asphalt": mat("asphalt", rough=.88, tex=asp), "apron": mat("apron", (.8, .8, .8), .92, tex=asp), "kerb": mat("kerb", rough=.6, tex=image("tar_kerb", rw)), "tyres": mat("tyres", rough=.85, tex=image("tar_tyres", ty)), "leaf": mat("leaf", rough=.85, tex=image("tar_leaf", lf), alpha=True), "fence": mat("fence", rough=.5, metal=.6, tex=image("tar_fence", np.dstack([np.full((256, 256, 3), .5), fw.astype(float)])), alpha=True), "trunk": mat("trunk", (.13, .09, .06), .95), "grass": mat("grass", (.1, .16, .04)), "earth": mat("earth", (.3, .12, .05)), "line": mat("line", (.8, .8, .8), .6), "white": mat("white", (.74, .74, .72), .7), "concrete": mat("concrete", (.42, .41, .39), .9), "house": mat("house", (.62, .58, .50), .9), "roof": mat("roof", (.33, .12, .07), .9), "dark": mat("dark", (.03, .03, .035), .6), "steel": mat("steel", (.35, .37, .39), .5, .7), "dirtroad": mat("dirtroad", (.27, .15, .09), .95), "water": mat("water", (.03, .06, .06), .08)}
    curv = np.max([np.roll(abs(K), o) for o in range(-3, 4)], 0); dil = lambda m, a, b: np.any([np.roll(m, o) for o in range(-int(a/DS), int(b/DS)+1)], 0); left, right = K > 1/230, K < -1/230
    ribbon("road", np.linspace(-HW, HW, 13), 0, M["asphalt"], (12, 12), line=True); ribbon("line_r", [-HW+.12, -HW+.27], .01, M["line"]); ribbon("line_l", [HW-.27, HW-.12], .01, M["line"])
    er, el = np.minimum(27.5, FAR[:, 0]), np.minimum(27.5, FAR[:, 1]); fr = np.array([0, .08, .17, .25, .35, .5, .65, .8, 1])
    ribbon("verge_r", [-(HW+(er-HW)*f) for f in fr[::-1]], [.0]*9, M["grass"]); hill = (S > 2205) & (S < 2455); ribbon("verge_l", [HW+(el-HW)*f for f in fr], 0, M["grass"], mask=~hill); ribbon("verge_h", [HW+(el-HW)*f for f in fr[:4]], 0, M["grass"], mask=(S > 2203) & (S < 2457)); ribbon("verge_e", [HW+(el-HW)*f for f in fr[3:]], 0, M["earth"], mask=(S > 2203) & (S < 2457))
    u = np.array([0, .1, .2, .35, .5, .65, .8, .9, 1]); sm = lambda x: np.clip(x, 0, 1)**2*(3-2*np.clip(x, 0, 1)); pf = sm(u/.35)*sm((1-u)/.35)
    for e, sg in ((0, -1), (1, 1)):                                  # mesmo perfil da fisica
        o = u if sg > 0 else u[::-1]; ribbon(f"kerb{e}", [sg*(HW+KB[:, 2+e]*x) for x in o], KB[:, e:e+1]*pf[None]+.012, M["kerb"], (5, 4), KB[:, e] > .003)
    ribbon("apron_l", [HW+(GL)*f for f in np.linspace(0, 1, 9)], .006, M["asphalt2"], (12, 12), GL > .4)
    span = lambda *q_: np.any([(S > a) & (S < b) for a, b in q_], 0)
    ribbon("strip_l", [HW, HW+.7], .014, M["concrete"], mask=span((2166, 2235), (2290, 2425))); ribbon("strip_r", [-HW-.45, -HW], .014, M["concrete"], mask=span((1000, 1160), (1590, 1700), (1850, 1980)))
    bank = np.zeros((N, 2), bool)
    for a_, b_, sg, H in B.BANKS: bank[(S > a_) & (S < b_), int(sg > 0)] = True
    pitgap = np.zeros(N, bool); st = (S > L-140) | (S < 200)
    tr = np.any([(S > a) & (S < b) for a, b in ((200, 600), (1130, 1440), (2090, 2790))], 0); tl = (S > 1000) & (S < 1290) | (S > 1840) & (S < 2110) | (S > 285) & (S < 330)
    shared = lambda f, w: f < w+1.                                   # muro comum a dois trechos: so um deles desenha
    dr = ~bank[:, 0] & ~(shared(FAR[:, 0], WR) & (S > 1400)); dl = ~bank[:, 1] & ~(shared(FAR[:, 1], WL) & (S > 1400))
    pw = (S > L-70) | (S < 285); wall("bankfence_l", WL, 0, 1.7, M["fence"], (1.6, 1.6), bank[:, 1]); wall("bankfence_r", -WR, 0, 1.7, M["fence"], (1.6, 1.6), bank[:, 0])
    wall("tyres_r", -WR, -.3, .95, M["tyres"], (4, 1), tr & dr & ~st); wall("tyres_l", WL, -.3, .95, M["tyres"], (4, 1), tl & dl); wall("wall_r", -WR, -.3, 1.05, M["white"], (4, 4), (~tr | st) & dr); wall("wall_l", WL, -.3, 1.0, M["white"], (4, 4), ~tl & dl & ~pw); wall("pitwall", WL, -.3, 1.3, M["pitwall"], (4, 4), pw)
    ribbon("wtop_r", [-WR-.3, -WR], 1.05, M["white"], mask=(~tr | st) & dr); ribbon("wtop_l", [WL, WL+.3], 1.0, M["white"], mask=~tl & dl); wall("fence_r", -WR-.25, 1., 3.4, M["fence"], (1.6, 1.6), st); wall("fence_l", WL+.2, .95, 2.6, M["fence"], (1.6, 1.6), (S > L-70) | (S < 285))
    W = {k: (g-ORG[:2], t) for k, (g, t) in B.osm().items() if len(g)}
    x = np.arange(P[:, 0].min()-1500, P[:, 0].max()+1500, 9.); y = np.arange(P[:, 1].min()-1500, P[:, 1].max()+1500, 9.); X, Y = np.meshgrid(x, y); q = np.c_[X.ravel(), Y.ravel()]; k, lat, r = near(q); z = np.where(r < 27.5, h_at(k, np.clip(lat, -27.9, 27.9)), ground(*q.T))-np.where(r < 17.5, .7, .03); mesh("terrain", np.c_[q, z], faces(len(y), len(x), True), M["grass"], smooth=True)
    V, F, RV, RF, DV, DF = [], [], [], [], [], []; HT = {260695299: 8, 260695341: 4.6, 260695334: 5, 260695346: 5}
    for w, (g, tg) in W.items():
        hw = tg.get("highway"); lim = np.hypot(*(g.mean(0)-P.mean(0))) < 1700
        if hw == "raceway" and w not in B.LOOP: drape(f"rw{w}", g, 9 if w == 260695307 else 7 if w != 260695371 else 7, M["apron"], .045 if w != 677321320 else .03)
        elif hw and hw != "raceway" and lim: drape(f"st{w}", g, 7 if hw in ("trunk", "secondary", "tertiary") else 5, M["dirtroad"] if tg.get("surface") in ("unpaved", "dirt", "compacted", "ground", "mud") else M["apron"], .07)
        elif tg.get("natural") == "water" and len(g) > 3: p = g[:-1]; o = len(p); mesh(f"wt{w}", np.c_[p, np.full(o, surf(p).max()+.12)], [list(range(o))], M["water"])
        elif "building" in tg and len(g) > 3 and lim:
            p = g[:-1]; p = p if np.sum(p[:, 0]*np.roll(p[:, 1], -1)-np.roll(p[:, 0], -1)*p[:, 1]) > 0 else p[::-1]; z = surf(p); h = HT.get(w, 3.4 if tg["building"] == "house" else 4.2); o, m = len(V), len(p); V += [(*a_, z.min()-1) for a_ in p]+[(*a_, z.max()+h) for a_ in p]; F += [(o+i, o+(i+1) % m, o+m+(i+1) % m, o+m+i) for i in range(m)]; c = p.mean(0); o = len(RV); e = p+(p-c)/np.hypot(*(p-c).T)[:, None]*.5; RV += [(*a_, z.max()+h) for a_ in e]+[(*c, z.max()+h+(1.1 if m < 7 else .3))]; RF += [(o+i, o+(i+1) % m, o+m) for i in range(m)]
    mesh("houses", V, F, M["house"]); mesh("roofs", RV, RF, M["roof"])
    # portico da largada, faixa de chegada e grid (posicao estimada)
    V, F, D, E = [], [], [], []; z0 = float(h_at(np.array([0]), np.array([0.]))[0]); ax = T[0]
    for l in (-11.2, 11.0): box(V, F, P[0]+NN[0]*l, ax, .5, .5, z0-1, z0+6.4)
    box(V, F, P[0]-NN[0]*.1, ax, .6, 22.8, z0+6.2, z0+6.6); box(D, E, P[0]-ax*.35, ax, .15, 14, z0+5.3, z0+7.3); mesh("gantry", V, F, M["steel"]); mesh("gantry_sign", D, E, M["dark"])
    ribbon("finish", np.linspace(-HW+.3, HW-.3, 7), .012, M["line"], mask=np.isin(ALL, (N-1, 0, 1)) & False | (S < 0)) if 0 else None
    V, F = [], []
    def patch(s, l0, l1, w): i = int(s/DS) % N; f = (s/DS) % 1; j = (i+1) % N; c = lambda l, u: (*(P[i]*(1-f)+P[j]*f+NN[i]*l+T[i]*u), float(h_at(np.array([i]), np.array([l]))[0]*(1-f)+h_at(np.array([j]), np.array([l]))[0]*f)+.013); o = len(V); V.extend([c(l0, 0), c(l0, w), c(l1, w), c(l1, 0)]); F.append((o, o+1, o+2, o+3))
    for a_ in np.arange(-HW+.3, HW-.4, 1.): patch(0, a_, min(a_+1, HW-.3), .5)
    for i in range(14): c = -2.6 if i % 2 else 2.6; s = L-8-i*8; patch(s, c-1.1, c+1.1, .14); patch(s-1.2, c-1.1, c-.98, 1.2); patch(s-1.2, c+.98, c+1.1, 1.2)
    mesh("paint", V, F, M["line"]); nt = trees(M, W); out = os.path.join(R, "game/models/taruma.glb"); bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", export_apply=True)
    print("arvores", nt, "tris", sum(len(p.vertices)-2 for o in bpy.data.objects for p in o.data.polygons), "MB", round(os.path.getsize(out)/1e6, 1))


if __name__ == "__main__": main()
