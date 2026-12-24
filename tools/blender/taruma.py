"""Cenario de Taruma -> game/models/taruma.glb. Medido em foto aerea: eixo, largura, zebras, barreiras, boxes, pintura, mata e terra; terreno oficial de 2,5 m; predios e ruas do OSM.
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
        l = np.broadcast_to(lat, N)[idx]; p = P[idx]+NN[idx]*l[:, None]; g = h_at(idx, l); n = len(idx); s = np.arange(n)*DS; v = np.stack([np.c_[p, g+z0], np.c_[p, g+z1]], 1).reshape(-1, 3); u = np.stack([np.c_[s/uv[0], np.zeros(n)], np.c_[s/uv[0], np.ones(n)*(z1-z0)/uv[1]]], 1).reshape(-1, 2); f = faces(n, 2); mesh(f"{name}_{r}", v, np.vstack([f, f[:, ::-1]]), material, u)


def image(name, a):
    a = np.asarray(a, "f4"); a = np.dstack([a, np.ones(a.shape[:2], "f4")]) if a.shape[2] == 3 else a; im = bpy.data.images.new(name, a.shape[1], a.shape[0], alpha=True); im.pixels.foreach_set(a.ravel()); im.filepath_raw = os.path.join(R, "game/textures", name+".png"); im.file_format = "PNG"; im.save(); return im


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


def entorno(M, W):
    """Mata distante (copa continua) e casas, medidas por tools/geo/entorno_taruma.py."""
    e = np.load(os.path.join(R, "data/taruma/entorno.npz")); m = e["mato"].reshape(275, 2, 275, 2).mean((1, 3)) > .55; g = np.arange(275)*16.-2192; X, Y = np.meshgrid(g-ORG[0], g-ORG[1]); q = np.c_[X.ravel(), Y.ravel()]; r_ = near(q)[2].reshape(m.shape); m &= r_ > 75
    pg = P[::10]; pj = np.roll(pg, -1, 0); dentro = np.zeros(len(q), bool)          # no miolo do circuito ficam so as arvores soltas
    for a, b in zip(pg, pj): cz = (a[1] > q[:, 1]) != (b[1] > q[:, 1]); dentro ^= cz & (q[:, 0] < (b[0]-a[0])*(q[:, 1]-a[1])/(b[1]-a[1]+1e-12)+a[0])
    m &= ~dentro.reshape(m.shape)
    q = q+rng.uniform(-5, 5, q.shape); z = surf(q)+rng.uniform(6.5, 15, len(q)); z = np.where(m.ravel(), z, surf(q)-1.5); c = m[:-1, :-1] | m[1:, :-1] | m[:-1, 1:] | m[1:, 1:]; c &= np.minimum(np.minimum(r_[:-1, :-1], r_[1:, 1:]), np.minimum(r_[1:, :-1], r_[:-1, 1:])) > 60; f = faces(275, 275, True)[c.ravel()]; mesh("copa", np.c_[q, z], f, M["copa"], q/34, True)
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
        livre = np.where(r < (OM-.6), np.where(lat > 0, lat > WL[k]+2.5, -lat > WR[k]+2.2), True); keep = np.where(de, mt & livre & (rng.random(len(q)) < np.interp(r, (0, 90, 260, 500), (1, .8, .22, .12))), keep)
        idx = np.flatnonzero(keep); cel = np.unique((lx[idx]//5.2).astype(int)*100000+(ly[idx]//5.2).astype(int), return_index=True)[1]; keep = np.zeros(len(q), bool); keep[idx[cel]] = True
    for w, (g_, tg) in W.items():                                    # nada de arvore em rua, predio, kartodromo ou agua
        m = 14 if "building" in tg else 9 if "highway" in tg else 0
        if tg.get("natural") == "water": keep &= np.hypot(*(q-g_.mean(0)).T) > np.ptp(g_, 0).max()/2+6
        if not m or len(g_) < 2: continue
        e = np.concatenate([np.linspace(a, b, max(2, int(np.hypot(*(b-a))/8)+1)) for a, b in zip(g_[:-1], g_[1:])]); idx = np.flatnonzero(keep)
        if len(idx): keep[idx] = ((q[idx, None]-e[None])**2).sum(2).min(1) > m*m
    q = q[keep][:7500 if PISTA == "taruma" else 4200]; z = surf(q); V, F, U, O, TV, TF = [], [], [], [], [], []; n = 0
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
    xx, yy = np.meshgrid(np.arange(256), np.arange(256)); fw = ((xx+yy) % 32 < 2) | ((xx-yy) % 32 < 2) | (yy % 128 < 4) | (xx < 5)
    M = {"asphalt2": mat("asphalt2", (.9, .9, .9), .9, tex=asp), "pitwall": mat("pitwall", (.10, .10, .11), .8), "asphalt": mat("asphalt", rough=.88, tex=asp), "apron": mat("apron", (.8, .8, .8), .92, tex=asp), "kerb": mat("kerb", rough=.6, tex=image("tar_kerb", rw)), "tyres": mat("tyres", rough=.85, tex=image("tar_tyres", ty)), "leaf": mat("leaf", rough=.85, tex=image("tar_leaf", lf), alpha=True), "hedge": mat("hedge", (.055, .10, .03), .95), "fence": mat("fence", rough=.5, metal=.6, tex=image("tar_fence", np.dstack([np.full((256, 256, 3), .5), fw.astype(float)])), alpha=True), "trunk": mat("trunk", (.13, .09, .06), .95), "grass": mat("grass", (.1, .16, .04)), "earth": mat("earth", (.3, .12, .05)), "line": mat("line", (.8, .8, .8), .6), "white": mat("white", (.74, .74, .72), .7), "concrete": mat("concrete", (.42, .41, .39), .9), "house": mat("house", (.62, .58, .50), .9), "roof": mat("roof", (.33, .12, .07), .9), "dark": mat("dark", (.03, .03, .035), .6), "steel": mat("steel", (.35, .37, .39), .5, .7), "dirtroad": mat("dirtroad", (.27, .15, .09), .95), "water": mat("water", (.03, .06, .06), .08)}
    curv = np.max([np.roll(abs(K), o) for o in range(-3, 4)], 0); dil = lambda m, a, b: np.any([np.roll(m, o) for o in range(-int(a/DS), int(b/DS)+1)], 0); left, right = K > 1/230, K < -1/230
    ribbon("road", np.linspace(-HW, HW, 13), 0, M["asphalt"], (12, 12), line=True); ribbon("line_r", [-HW+.12, -HW+.27], .01, M["line"]); ribbon("line_l", [HW-.27, HW-.12], .01, M["line"])
    GR = d["gr"]; MID = d["mid"]; VAR = d["var"]; er, el = np.minimum((OM-.5), FAR[:, 0]), np.minimum((OM-.5), FAR[:, 1]); fr = np.array([0, .06, .13, .2, .3, .4, .5, .62, .74, .87, 1]); span = lambda *q_: np.any([(S >= a) & (S <= b) for a, b in q_], 0)
    ribbon("verge_r", [-(HW+(er-HW)*f) for f in fr[::-1]], 0, M["grass"]); ribbon("verge_l", [HW+(el-HW)*f for f in fr], 0, M["grass"])
    CO = d["CO"]; lg = span((110, 270), (2290, 2335)); M["conczebra"] = mat("conczebra", (1.75, 1.72, 1.66), .92, tex=asp)
    u = np.array([0, .1, .2, .35, .5, .65, .8, .9, 1]); sm = lambda x: np.clip(x, 0, 1)**2*(3-2*np.clip(x, 0, 1)); pf = sm(u/.35)*sm((1-u)/.35)
    for e, sg in ((0, -1), (1, 1)):                                  # mesmo perfil da fisica
        o = u if sg > 0 else u[::-1]; ribbon(f"kerb{e}", [sg*(HW+KB[:, 2+e]*x) for x in o], KB[:, e:e+1]*pf[None]+.012, M["kerb"], (2.4, 4), (KB[:, e] > .003) & ~lg); ribbon(f"kerbg{e}", [sg*(HW+KB[:, 2+e]*x) for x in o], KB[:, e:e+1]*pf[None]+.012, M["kerb"], (3.8, 4), (KB[:, e] > .003) & lg)
        uc = np.linspace(0, 1, 5) if sg > 0 else np.linspace(1, 0, 5); ribbon(f"conc{e}", [sg*(HW+np.where(KB[:, e] > .003, KB[:, 2+e], 0)-.05+(CO[:, e]+.05)*x) for x in uc], .014, M["conczebra"], (6, 6), CO[:, e] > .12)
    ribbon("apron_l", [HW+GL*f for f in np.linspace(0, 1, 13)], .008, M["asphalt2"], (12, 12), d["asl"]-HW > 1.9); ribbon("apron_r", [-(HW+GR*f) for f in np.linspace(1, 0, 9)], .008, M["asphalt2"], (12, 12), d["asr"]-HW > 1.9)
    for e, (Vv, w) in enumerate(B.VARIANTES):                        # variantes e escapes asfaltados, em (s, afastamento)
        Vv = np.array(Vv, float); i = Vv[:, 0].astype(int) % N; g = P[i]+NN[i]*Vv[:, 1:]; t_ = np.linspace(0, 1, 60); c = np.r_[0, np.cumsum(np.hypot(*np.diff(g, axis=0).T))]; c /= c[-1]; g = np.c_[np.interp(t_, c, g[:, 0]), np.interp(t_, c, g[:, 1])]
        for _ in range(12): g[1:-1] = (g[:-2]+2*g[1:-1]+g[2:])/4
        drape(f"var{e}", g, w, M["asphalt2"], .045, .7)
    # barreiras medidas: pneus, concreto, cerca viva sobre o talude e grade; so desenha onde a barreira esta ao alcance
    perto = lambda w, f, e: (w < OM-1) & ~((f < w+1.) & (S > (1300 if e else 1400))); pr_, pl_ = perto(WR, FAR[:, 0], 0), perto(WL, FAR[:, 1], 1); tr, tl, cv, cr = span(*B.PNEUS_R), span(*B.PNEUS_L), span(*B.CERCA_VIVA_L), span(*B.CONCRETO_R)
    wall("tyres_r", -WR, -.3, .85, M["tyres"], (4, 1), tr & pr_); wall("tyres_l", WL, -.3, .85, M["tyres"], (4, 1), tl & pl_); wall("wall_r", -WR, -.3, 1.0, M["white"], (4, 4), cr & pr_); ribbon("wtop_r", [-WR-.3, -WR], 1.0, M["white"], mask=cr & pr_); wall("wback_r", -WR-.3, -1., 1.0, M["white"], (4, 4), cr & pr_)
    rest = ~tr & ~cr & pr_; wall("guard_r", -WR, .25, .75, M["steel"], (4, 1), rest); wall("fence_r2", -WR-.15, .3, 1.8, M["fence"], (1.6, 1.6), rest); wall("fence_r", -WR-.25, .95, 3.2, M["fence"], (1.6, 1.6), span((2850, 3014), (0, 172)))
    hd = cv & pl_; ribbon("viva_l", [WL, WL+.15, WL+.8, WL+1.0], np.broadcast_to(np.array([0, 1.15, 1.2, 0.]), (N, 4)), M["hedge"], (3, 3), hd); wall("murob_l", WL, -.3, 1.0, M["pitwall"], (4, 4), span((128, 385)) & pl_)
    bx = MID > .1; fim = 12.3; wall("pitwall", MID, -.3, 1.0, M["white"], (4, 4), bx); wall("pitwall2", MID+.35, -.3, 1.0, M["white"], (4, 4), bx); ribbon("pitwall_t", [MID, MID+.35], 1.0, M["white"], mask=bx); wall("pitfence", MID+.2, 1., 2.6, M["fence"], (1.6, 1.6), bx)
    pa = span((2800, 3014), (0, 62)); ribbon("mureta", [MID+.35, np.full(N, fim)], .14, M["concrete"], mask=pa); wall("mureta_f", np.full(N, fim), -.1, .14, M["concrete"], (4, 4), pa); ribbon("mureta_l", [np.full(N, fim-.25), np.full(N, fim)], .15, M["line"], mask=pa); ribbon("box_l", [np.full(N, 20.55), np.full(N, 20.7)], .02, M["line"], mask=span((2872, 2998)))
    ribbon("saida_l", [HW+GL-.15, HW+GL], .02, M["line"], mask=span((62, 352))); ribbon("arrancada_r", [np.full(N, -9.45), np.full(N, -9.3)], .02, M["line"], mask=span((2864, 3014), (0, 32)))
    cp = np.zeros((256, 256, 3)); ru = B.smooth2(rng.standard_normal((256, 256)), 3.); ru = (ru-ru.min())/np.ptp(ru); cp[:] = (.105, .16, .06); cp *= (.35+1.3*ru)[..., None]
    M["copa"] = mat("copa", rough=.95, tex=image("tar_copa", cp)); M["telha"] = mat("telha", (.42, .20, .12), .85)
    W = {k: (g-ORG[:2], t) for k, (g, t) in B.osm().items() if len(g)}
    eixo = lambda a, b, c_: np.r_[np.arange(-2190-c_, a-60, 18.), np.arange(a-60, b+60, 3.6), np.arange(b+60, 2190-c_, 18.)]; x = eixo(P[:, 0].min(), P[:, 0].max(), ORG[0]); y = eixo(P[:, 1].min(), P[:, 1].max(), ORG[1]); X, Y = np.meshgrid(x, y); q = np.c_[X.ravel(), Y.ravel()]; k, lat, r = near(q); z = np.where(r < (OM-.5), h_at(k, np.clip(lat, -(OM-.1), (OM-.1))), ground(*q.T))-np.where(r < np.minimum(OM-5, np.where(lat > 0, FAR[k, 1], FAR[k, 0])+3), .7, .03); mesh("terrain", np.c_[q, z], faces(len(y), len(x), True), M["grass"], smooth=True)
    V, F, RV, RF, DV, DF = [], [], [], [], [], []; HT = {260695299: 8, 260695341: 4.6, 260695334: 5, 260695346: 5}
    for w, (g, tg) in W.items():
        hw = tg.get("highway"); lim = np.hypot(*(g.mean(0)-P.mean(0))) < 2100
        if w in (260695307, 677321320, 260695364, 260695353): continue      # boxes e variantes ja medidos
        if hw == "raceway" and w not in B.LOOP: drape(f"rw{w}", g, 9 if w == 260695307 else 7 if w != 260695371 else 7, M["apron"], .045 if w != 677321320 else .03)
        elif hw and hw != "raceway" and lim: drape(f"st{w}", g, 7 if hw in ("trunk", "secondary", "tertiary") else 5, M["dirtroad"] if tg.get("surface") in ("unpaved", "dirt", "compacted", "ground", "mud") else M["apron"], .07)
        elif tg.get("natural") == "water" and len(g) > 3: p = g[:-1]; o = len(p); mesh(f"wt{w}", np.c_[p, np.full(o, surf(p).max()+.12)], [list(range(o))], M["water"])
        elif "building" in tg and len(g) > 3 and lim:
            p = g[:-1]; p = p if np.sum(p[:, 0]*np.roll(p[:, 1], -1)-np.roll(p[:, 0], -1)*p[:, 1]) > 0 else p[::-1]; z = surf(p); h = HT.get(w, 3.4 if tg["building"] == "house" else 4.2); o, m = len(V), len(p); V += [(*a_, z.min()-1) for a_ in p]+[(*a_, z.max()+h) for a_ in p]; F += [(o+i, o+(i+1) % m, o+m+(i+1) % m, o+m+i) for i in range(m)]; c = p.mean(0); o = len(RV); e = p+(p-c)/np.hypot(*(p-c).T)[:, None]*.5; RV += [(*a_, z.max()+h) for a_ in e]+[(*c, z.max()+h+(1.1 if m < 7 else .3))]; RF += [(o+i, o+(i+1) % m, o+m) for i in range(m)]
    mesh("houses", V, F, M["house"]); mesh("roofs", RV, RF, M["roof"])
    # portico da largada, faixa de chegada e grid (posicao estimada)
    V, F, D, E = [], [], [], []; z0 = float(h_at(np.array([0]), np.array([0.]))[0]); ax = T[0]
    for l in (-17.6, 11.0): box(V, F, P[0]+NN[0]*l, ax, .5, .5, z0-1, z0+6.4)
    box(V, F, P[0]-NN[0]*3.3, ax, .6, 29., z0+6.2, z0+6.6); box(D, E, P[0]-ax*.35, ax, .15, 14, z0+5.3, z0+7.3); mesh("gantry", V, F, M["steel"]); mesh("gantry_sign", D, E, M["dark"]); V, F = [], []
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
    mesh("paint", V, F, M["line"]); ne = entorno(M, W); nt = trees(M, W); print("casas, copa:", ne); out = os.path.join(R, "game/models/taruma.glb"); bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", export_apply=True)
    print("arvores", nt, "tris", sum(len(p.vertices)-2 for o in bpy.data.objects for p in o.data.polygons), "MB", round(os.path.getsize(out)/1e6, 1))


if __name__ == "__main__": main()
