"""Cenario do IMS -> game/models/ims.glb. Coordenadas Blender = pista (x leste, y norte, z cima);
o exportador glTF converte para Y-cima, igual ao modulo nativo."""
import json, math, os, struct, sys
import bpy, numpy as np
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(R, "tools/geo"))
import strip
from fetch import RAW, utm16
from measure import read_dem
from ims_layout import AUX, BOX_E, KERB0, KERB_H, KERB_RIB, KERB_W, KERBS, MAINWALL, PIT_E, PIT_T, PITLANE, PITWALL, SAFER, SAFER_T, SEM_TINTA, WALL_T, Layout, span

b = open(os.path.join(R, "game/data/ims.trk"), "rb").read()
N, M = struct.unpack("<ii", b[4:12]); DS, O0, DO = struct.unpack("<3f", b[12:24]); ORG = np.array(struct.unpack("<3d", b[24:48]))
C = np.frombuffer(b, "<f4", N*4, 80).reshape(N, 4).astype(float); Z = np.frombuffer(b, "<f4", N*M, 80+N*16).reshape(N, M).astype(float)
OFF = O0+DO*np.arange(M)
k3 = lambda a: (np.roll(a, 1, 0)+4*a+np.roll(a, -1, 0))/6              # valor da B-spline nos nos
P = k3(C); Zp = np.c_[2*Z[:, :1]-Z[:, 1:2], Z, 2*Z[:, -1:]-Z[:, -2:-1]]; Zs = k3((Zp[:, :-2]+4*Zp[:, 1:-1]+Zp[:, 2:])/6)
T = np.roll(C[:, :2], -1, 0)-np.roll(C[:, :2], 1, 0); T /= np.hypot(*T.T)[:, None]; NN = np.c_[-T[:, 1], T[:, 0]]
S = np.arange(N)*DS; EXT, INT = P[:, 2], P[:, 3]
DEM = read_dem()[::-1]
bb = strip.bb


def h_at(i, lat):
    i = np.atleast_1d(i); u = np.clip((np.broadcast_to(lat, i.shape)-O0)/DO, 0, M-1.0001); j = u.astype(int); w = u-j; return Zs[i, j]*(1-w)+Zs[i, j+1]*w
def xy(i, lat): return P[i, :2]+NN[i]*np.broadcast_to(lat, np.shape(i))[..., None]
def ortho_uv(x, y): return np.c_[(x+.79+ORG[0]-bb[0])/(bb[2]-bb[0]), (y-.17+ORG[1]-bb[1])/(bb[3]-bb[1])]   # a foto aerea esta deslocada em relacao ao laser
def ground(x, y): return strip.sample(DEM, np.asarray(x)+ORG[0], np.asarray(y)+ORG[1])-ORG[2]


def mat(name, rgb=(1, 1, 1), rough=.8, metal=0., tex=None, alpha=False):
    m = bpy.data.materials.new(name); m.use_nodes = True; p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*rgb, 1); p.inputs["Roughness"].default_value = rough; p.inputs["Metallic"].default_value = metal
    if tex:
        t = m.node_tree.nodes.new("ShaderNodeTexImage"); t.image = tex; m.node_tree.links.new(t.outputs[0], p.inputs["Base Color"])
        if alpha: m.node_tree.links.new(t.outputs[1], p.inputs["Alpha"])
    return m


def mesh(name, v, f, material, uv=None, smooth=False, uv2=None):
    me = bpy.data.meshes.new(name); me.from_pydata(np.asarray(v, float).tolist(), [], [tuple(map(int, q)) for q in f]); me.update()
    if uv is not None:
        lay = me.uv_layers.new(name="UVMap"); li = np.empty(len(me.loops), "i4"); me.loops.foreach_get("vertex_index", li)
        lay.data.foreach_set("uv", np.asarray(uv, "f4")[li].ravel())
        if uv2 is not None: me.uv_layers.new(name="UV2").data.foreach_set("uv", np.asarray(uv2, "f4")[li].ravel())
    if smooth: me.shade_smooth()
    me.materials.append(material); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); return o


def grid_faces(n, m, wrap, flip=False):
    i = np.arange(n if wrap else n-1)[:, None]; j = np.arange(m-1)[None]; a = i*m+j; c = ((i+1) % n)*m+j
    q = np.stack([a, c, c+1, a+1], -1).reshape(-1, 4); return q[:, ::-1] if flip else q


def ribbon(name, lats, dz, material, uvw=(8, 8), idx=None, uv_fn=None, v2=None):
    """Faixa ao longo da pista. lats: lista de afastamentos (escalar ou vetor N)."""
    idx = np.arange(N) if idx is None else idx; L = np.stack([np.broadcast_to(l, N)[idx] for l in lats], 1); n, m = L.shape
    v = np.concatenate([np.c_[xy(idx, L[:, j]), h_at(idx, L[:, j])+(dz[j] if np.ndim(dz) else dz)] for j in range(m)]).reshape(m, n, 3).transpose(1, 0, 2).reshape(-1, 3)
    wrap = n == N
    if uv_fn: uv = uv_fn(v)
    else: uv = np.stack([np.repeat(S[idx][:, None]/uvw[0], m, 1), L/uvw[1]], -1).reshape(-1, 2)
    if wrap and not uv_fn:                                   # emenda: duplica a ultima fileira
        v = np.vstack([v, v[:m]]); e = uv[:m].copy(); e[:, 0] = N*DS/uvw[0]; uv = np.vstack([uv, e]); n += 1; wrap = False
    u2 = None if v2 is None else np.stack([np.repeat((np.arange(n)/N)[:, None], m, 1), np.repeat(np.asarray(v2, float)[None], n, 0)], -1).reshape(-1, 2)
    return mesh(name, v, grid_faces(n, m, wrap), material, uv, True, u2)


def wall(name, lat, z0, z1, material, uvw, idx=None, both=True):
    idx = np.arange(N) if idx is None else idx; l = np.broadcast_to(lat, N)[idx]; p = xy(idx, l); g = h_at(idx, l); n = len(idx); s = S[idx].copy()
    if n == N: p = np.vstack([p, p[:1]]); g = np.r_[g, g[0]]; s = np.r_[s, N*DS]; n += 1
    v = np.stack([np.c_[p, g+z0], np.c_[p, g+z1]], 1).reshape(-1, 3); uv = np.stack([np.c_[s/uvw[0], np.zeros(n)], np.c_[s/uvw[0], np.full(n, (z1-z0)/uvw[1])]], 1).reshape(-1, 2)
    f = grid_faces(n, 2, False); return mesh(name, v, np.vstack([f, f[:, ::-1]]) if both else f, material, uv)


def runs(mask):
    if mask.all(): return [np.arange(N)]
    s0 = int(np.flatnonzero(~mask)[0]); o = np.roll(np.arange(N), -s0); e = np.flatnonzero(np.diff(np.r_[0, mask[o].astype(int), 0])); return [o[a:b] for a, b in zip(e[::2], e[1::2]) if b-a > 1]


def profile(name, prof, mask, material, uvw=(8, 1.), smooth=False, cap=True):
    """Extrusao de um perfil (afastamento, altura) ao longo da pista; prof: funcao de i -> [(lat, z)] vetorial."""
    for r, idx in enumerate(runs(mask)):
        full = len(idx) == N; ii = np.r_[idx, idx[:1]] if full else idx; pr = prof(ii); n, m = len(ii), len(pr); s = np.arange(n)*DS+S[ii[0]]; base = h_at(ii, pr[0][0]); v = np.stack([np.c_[xy(ii, l), base+z] for l, z in pr], 1).reshape(-1, 3)
        d = np.r_[0, np.cumsum([math.hypot(float(np.mean(b[0]-a[0])), float(np.mean(np.subtract(b[1], a[1])))) for a, b in zip(pr, pr[1:])])]; uv = np.stack([np.repeat(s[:, None]/uvw[0], m, 1), np.repeat(d[None]/uvw[1], n, 0)], -1).reshape(-1, 2); f = grid_faces(n, m, False).tolist()
        if cap and not full: f += [list(range(m)), list(range((n-1)*m, n*m))[::-1]]
        mesh(f"{name}_{r}", v, f, material, uv, smooth)


def image(name, a, ext="png"):
    a = np.asarray(a, "f4"); a = np.dstack([a, np.ones(a.shape[:2], "f4")]) if a.shape[2] == 3 else a
    im = bpy.data.images.new(name, a.shape[1], a.shape[0], alpha=True); im.pixels.foreach_set(a.ravel())
    im.filepath_raw = os.path.join(R, "game/textures", f"{name}.{ext}"); im.file_format = "PNG" if ext == "png" else "JPEG"; im.save(); return im


def textures():
    rng = np.random.default_rng(7)
    def noise(n, *oct):
        a = np.zeros((n, n))
        for f, amp in oct:
            g = np.fft.rfft2(rng.standard_normal((n, n))); r = np.hypot(np.fft.fftfreq(n)[:, None], np.fft.rfftfreq(n)[None])*n
            x = np.fft.irfft2(g*np.exp(-(r/f)**2), (n, n)); a += amp*x/x.std()
        return a
    n = 2048; asp = .385+.022*noise(n, (900, 1), (120, .5), (8, .5)); t = {}
    t["asphalt"] = image("asphalt", np.dstack([asp, asp, asp*1.03]))
    yy, xx = np.mgrid[:256, :256]; row = yy//32; bx = (xx+32*(row % 2)) % 64; mort = (bx < 4) | (yy % 32 < 4)
    tone = rng.uniform(.75, 1.15, (8, 5))[row, ((xx+32*(row % 2))//64)]
    t["bricks"] = image("bricks", np.where(mort[..., None], (.36, .34, .32), np.array([.36, .15, .10])*tone[..., None]))
    xx, yy = np.meshgrid(np.arange(256), np.arange(256)); w = ((xx+yy) % 32 < 2) | ((xx-yy) % 32 < 2) | (yy % 128 < 4) | (xx < 5)
    t["fence"] = image("fence", np.dstack([np.full((256, 256, 3), .55), w.astype(float)]))
    # publico e assentos: 1 celula = 0,5 m
    pal = np.array([(.75, .75, .73), (.55, .07, .06), (.06, .10, .30), (.05, .05, .06), (.35, .36, .38), (.60, .52, .40), (.10, .22, .12), (.70, .42, .08)])
    c = np.full((512, 512, 3), .30); c[np.mgrid[:512, :512][0] % 16 < 3] = .12                      # degraus de aluminio
    for r in range(32):
        for q in range(64):
            if rng.random() < .72:
                x = q*8+rng.integers(0, 2); y = r*16+3; c[y:y+8, x:x+6] = pal[rng.integers(8)]*rng.uniform(.6, 1.1); c[y+8:y+12, x+1:x+5] = np.array((.50, .34, .25))*rng.uniform(.5, 1.1)
    t["crowd"] = image("crowd", c); h, w = 256, 2048                # tinta branca com marcas de pneu, emendas a cada 6 m e base suja
    a = np.full((h, w), .86)+.012*noise(2048, (300, 1), (20, 1))[:h]; yy, xx = np.mgrid[:h, :w]
    for _ in range(16): x0, y0, L_, dy, tk = rng.uniform(0, w), rng.uniform(40, 170), rng.uniform(80, 700), rng.uniform(-14, 14), rng.uniform(1., 3.5); u_ = ((xx-x0) % w)/L_; a -= (u_ < 1)*np.exp(-((yy-y0-dy*u_)/tk)**2)*np.sin(np.pi*np.clip(u_, 0, 1))*rng.uniform(.04, .16)
    a -= .16*np.exp(-yy/12.); a[:, (xx[0] % 1024) < 3] *= .55; a = np.clip(a, .12, .92); t["wall"] = image("wall", np.dstack([a, a, a*.985]))
    cb = np.full((128, 1024), .47)+.05*(rng.random((128, 1024))-.5); cb *= 1-.22*(.5+.5*np.cos(np.arange(1024)/1024*3/.45*2*np.pi))[None]**2; cb[:, ::341] *= .6; t["curb"] = image("curb", np.dstack([cb, cb*.985, cb*.94]))
    kb = np.zeros((32, 256, 3)); kb[:, :128] = (.36, .66, .86); kb[:, 128:] = (.88, .88, .86); t["kerb"] = image("kerb", kb*(1-.25*rng.random((32, 256, 1)))); return t


def drape(name, q, w, material, dz, surf, lat=(0,)):
    """Faixa sobre o terreno seguindo uma polilinha do mapa."""
    q = q[np.r_[True, np.hypot(*np.diff(q, axis=0).T) > .05]]
    if len(q) < 3: return
    t = np.gradient(q, axis=0); t /= np.hypot(*t.T)[:, None]; l = np.linspace(-w/2, w/2, max(2, int(w/2)+1)) if np.isscalar(w) else np.asarray(w); v = (q[:, None]+np.c_[-t[:, 1], t[:, 0]][:, None]*l[None, :, None]); p = v.reshape(-1, 2)
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; mesh(name, np.c_[p, surf(p)+dz], grid_faces(len(q), len(l), False), material, p/12 if np.isscalar(w) else np.stack([np.repeat(s[:, None]/12, len(l), 1), np.repeat(((l-l[0])/(l[-1]-l[0]))[None], len(q), 0)], -1).reshape(-1, 2), True)


def reta_local(y, larg):
    """A tinta medida no laser treme +-10 cm; a faixa real e pintada em curva suave: regressao linear local (metade da janela = larg amostras)."""
    y = np.asarray(y, float); n = len(y); x = np.arange(n); out = np.empty(n); r = np.zeros(n)
    for volta in range(3):
        for i in range(n):
            a, b_ = max(0, i-larg), min(n, i+larg+1); u = (x[a:b_]-i)/(larg+1.); w = (1-abs(u)**3)**3/(1+(r[a:b_]/.06)**2); m = np.polyfit(u, y[a:b_], 1, w=np.sqrt(w)); out[i] = m[1]
        r = y-out
    return out


def fachadas(rng):
    """Texturas de predio (janelas em fita) e da estrutura das arquibancadas (colunas e vigas de aco). 1 celula = 4 m x 3,4 m."""
    a = np.full((256, 512, 3), (.60, .59, .56)); yy, xx = np.mgrid[:256, :512]; col = xx//64; lin = yy//64; jan = (yy % 64 > 20) & (yy % 64 < 50) & (xx % 64 > 5) & (xx % 64 < 59)
    a[jan] = (np.array([.10, .15, .19])*rng.uniform(.6, 1.7, (4, 8))[lin, col][..., None])[jan]; a[(yy % 64 < 3)] *= .72; a[jan & (abs(xx % 64-32) < 1.5)] = .5
    b_ = np.full((256, 512, 3), (.13, .135, .14)); v = (xx % 128 < 12); b_[v] = (.55, .56, .57); b_[(yy % 128 < 14)] = (.50, .51, .52); d = abs(((xx % 128)+(yy % 128)*1.) - 128) < 4; b_[d & ~v] = (.36, .37, .38)
    return image("predio", a*(1-.05*rng.random((256, 512, 1)))), image("estrutura", b_)


def cobertura(rows, top, M_, k):
    """Cobertura de aco sobre a metade de tras da arquibancada, com colunas a cada 12 m (altura estimada)."""
    V, F, CV, CF = [], [], [], []
    for a, (i, n_, f_) in enumerate(rows):
        q0, q1 = xy(np.array([i]), n_+(f_-n_)*.38)[0], xy(np.array([i]), n_+(f_-n_)*1.04)[0]; g = float(h_at([i], EXT[i] if n_ < 0 else min(n_, 29))[0]); z = g+top
        V.extend([(*q0, z+5.2), (*q1, z+3.6), (*q1, z+3.3), (*q0, z+4.6)])
        if a % 6 == 0:
            for u, zb in ((.62, g+1.8+(top-1.8)*.62), (.98, g+top)): c = xy(np.array([i]), n_+(f_-n_)*u)[0]; box(CV, CF, c, T[i], .28, .28, zb-.3, z+3.7+(1-u)*2)
    for a in range(len(rows)-1): F.extend([(4*a+j, 4*a+(j+1) % 4, 4*a+4+(j+1) % 4, 4*a+4+j) for j in range(4)])
    F += [(0, 1, 2, 3), tuple(4*(len(rows)-1)+j for j in (3, 2, 1, 0))]; mesh(f"cobertura_{k}", V, F, M_["white"]); mesh(f"colunas_{k}", CV, CF, M_["steel"])


def arvores(ortho, M_, surf):
    """Arvores onde a foto aerea mostra copa: verde escuro. Copa em planos cruzados com textura de folha gerada."""
    rng = np.random.default_rng(11); c = P[:, :2].mean(0); q = c+rng.uniform(-1, 1, (260000, 2))*np.ptp(P[:, :2], axis=0)*.72; uv = ortho_uv(q[:, 0], q[:, 1]); ok = ((uv > .003) & (uv < .997)).all(1); q, uv = q[ok], uv[ok]
    o = np.asarray(ortho, float); o = o/255. if o.max() > 2 else o; H, W = o.shape[:2]; px = lambda dx, dy: o[np.clip((uv[:, 1]*H).astype(int)+dy, 0, H-1), np.clip((uv[:, 0]*W).astype(int)+dx, 0, W-1), :3]
    m = np.mean([px(a, d) for a in (-4, 0, 4) for d in (-4, 0, 4)], 0); lum = m.mean(1); print("foto", o.shape, "brilho mediano %.3f" % np.median(lum)); esc = np.percentile(lum, 22); q = q[(lum < esc) & (m[:, 1] > m[:, 0]*1.02) & (m[:, 1] > m[:, 2]*1.04)]
    k, l = LY_.near(q); r = np.hypot(*(q-P[k, :2]).T); q = q[(r > 48) | ((l < -34) & (r > 34))]; pega = []; cel = {}
    for p in q:
        key = tuple((p//7).astype(int))
        if key in cel: continue
        cel[key] = 1; pega.append(p)
        if len(pega) >= 2600: break
    z = surf(np.array(pega)); V, F, U = [], [], []; TV, TF = [], []
    for p, zz in zip(pega, z):
        h = rng.uniform(7, 14); w = h*rng.uniform(.36, .5); a0 = rng.uniform(0, 3)
        for j in range(3):
            d = np.array([math.cos(a0+j*1.047), math.sin(a0+j*1.047)])*w; o_ = len(V); V.extend([(*(p-d), zz+h*.12), (*(p+d), zz+h*.12), (*(p+d), zz+h), (*(p-d), zz+h)]); U.extend([(0, 0), (1, 0), (1, 1), (0, 1)]); F.append((o_, o_+1, o_+2, o_+3))
        box(TV, TF, p, np.array([1., 0.]), .32, .32, zz-.4, zz+h*.4)
    mesh("arvores", V, F, M_["leaf"], U); mesh("troncos", TV, TF, M_["tronco"]); print("arvores", len(pega))


def copa(rng):
    n = 512; a = np.zeros((n, n, 4)); yy, xx = np.mgrid[:n, :n]
    for _ in range(1500):
        t_, r_ = rng.uniform(0, 6.283), rng.uniform(0, 1)**.55; cx, cy = 256+t_*0+math.cos(t_)*r_*205, 262+math.sin(t_)*r_*215*(1-.12*math.cos(t_)); s = rng.uniform(7, 17); y0, x0 = max(0, int(cy-s)), max(0, int(cx-s)); y1, x1 = int(cy+s)+1, int(cx+s)+1; g = ((xx[y0:y1, x0:x1]-cx)**2+((yy[y0:y1, x0:x1]-cy)*1.4)**2) < (s*.8)**2
        luz = (.45+.75*cy/n)*rng.uniform(.7, 1.15); a[y0:y1, x0:x1][g] = (.085*luz+.02, .17*luz+.03, .045*luz+.01, 1)
    a[..., 3][:40, 244:268] = 1; a[a[..., 3] == 0, :3] = (.07, .13, .04); return image("copa", a)


def boxes_equipes(M_):
    """Atras do muro das equipes, uma vaga a cada 12,2 m: carrinho de ferramentas, toldo, pneus empilhados e tanque de combustivel (genericos)."""
    mats = ("eq_a", "eq_b", "eq_c", "eq_d"); G = {m: ([], []) for m in (*mats, "white", "dark", "steel", "pneu_")}; L_ = N*DS
    for k in range(36):
        s = (3710+12.2*k) % L_; i = int(s/DS) % N
        if not np.any([a_ <= s <= b_ for a_, b_ in PITWALL]): continue
        z = float(h_at([i], min(EXT[i]+PIT_E+2.5, 29))[0]); c = lambda ds, l: xy(np.array([i]), EXT[i]+PIT_E+l)[0]+T[i]*ds; m = mats[k*7 % 4]
        box(*G[m], c(2.6, 3.4), T[i], 2.4, 1.1, z, z+1.55); box(*G["dark"], c(2.6, 2.83), T[i], 2.1, .06, z+.95, z+1.45); box(*G["white"], c(2.6, 3.2), T[i], 3.4, 2.4, z+2.75, z+2.85, .92)
        for a, d in ((-1.5, -1), (1.5, -1), (1.5, 1), (-1.5, 1)): box(*G["steel"], c(2.6+a, 3.2+d), T[i], .06, .06, z, z+2.75)
        box(*G[m], c(-3.2, 3.6), T[i], 1.3, 1.3, z+.5, z+2.6); box(*G["steel"], c(-3.2, 3.6), T[i], 1.4, 1.4, z, z+.5)
        for t_ in range(4): ang = np.linspace(0, 2*np.pi, 17)[:-1]; V, F = G["pneu_"]; cc = c(-.9+.75*(t_ % 2), 3.2+.75*(t_//2)); o = len(V); V.extend([(cc[0]+.335*math.cos(a), cc[1]+.335*math.sin(a), z+h) for h in (0, 1.0) for a in ang]); F.extend([(o+j, o+(j+1) % 16, o+16+(j+1) % 16, o+16+j) for j in range(16)]+[tuple(range(o+16, o+32))])
    for m, (V, F) in G.items():
        if V: mesh("equipe_"+m, V, F, M_[m])


def muros_internos(M_, surf):
    """Muros de concreto do lado de dentro (posicao do mapa, altura estimada em 1,0 m)."""
    V, F, U = [], [], []
    for q in json.load(open(os.path.join(R, "data/ims_muros.json"))):
        q = np.array(q)
        if len(q) < 3: continue
        t = np.gradient(q, axis=0); t /= np.hypot(*t.T)[:, None]; n = np.c_[-t[:, 1], t[:, 0]]; z = surf(q); z = np.convolve(np.pad(z, 3, "edge"), np.ones(7)/7, "valid"); s = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; pr = ((-.24, -.7), (-.21, 1.), (.21, 1.), (.24, -.7)); o_ = len(V)
        for j in range(len(q)): V.extend([(*(q[j]+n[j]*a), z[j]+h) for a, h in pr]); U.extend([(s[j]/12, v) for v in (0, .8, .95, 0)])
        for j in range(len(q)-1): F.extend([(o_+4*j+k, o_+4*j+k+1, o_+4*j+5+k, o_+4*j+4+k) for k in range(3)])
        e = o_+4*(len(q)-1); F += [(o_, o_+1, o_+2, o_+3), (e+3, e+2, e+1, e)]
    M_["muro_int"] = M_["wallpaint"].copy(); M_["muro_int"].name = "muro_int"; M_["muro_int"].use_backface_culling = False; mesh("muros_internos", V, F, M_["muro_int"], U)


def marcas_box(M_):
    """Pinturas do pit lane: linha de velocidade na entrada e na saida, vagas com contorno e linha de parada, numero da vaga no muro e zebrado antes do atenuador. Desenho das vagas estimado; passo de 12,2 m."""
    V, F, YV, YF = [], [], [], []; L_ = N*DS
    def tr(V, F, s0, s1, l0, l1, dz=.016):                       # retangulo no chao em coordenadas de pista
        n = max(2, int(abs(s1-s0)/2)+1); m = max(2, int(abs(l1-l0)/1.5)+1); o = len(V)
        for s in np.linspace(s0, s1, n):
            f = (s/DS) % N; i = int(f); w = f-i; j = (i+1) % N
            for q in np.linspace(0, 1, m): a, b_ = (np.r_[xy(np.array([x]), EXT[x]+l0+(l1-l0)*q)[0], h_at([x], EXT[x]+l0+(l1-l0)*q)] for x in (i, j)); p = a+(b_-a)*w; V.append((p[0], p[1], p[2]+dz))
        F.extend((o+a*m+c, o+(a+1)*m+c, o+(a+1)*m+c+1, o+a*m+c+1) for a in range(n-1) for c in range(m-1))
    beira = float(np.median((INT-EXT)[span(S, 3720, 4000)]))+WALL_T+.15
    for s in (3668, 262+L_): tr(V, F, s, s+.6, beira, PIT_E-.1); tr(YV, YF, s+.9, s+1.2, beira, PIT_E-.1)
    k = 0
    for q in range(33):
        s = 3710-6.1+12.2*q
        if not any(a_ <= (s+t) % L_ <= b_ for a_, b_ in PITWALL for t in (0,)) or not any(a_ <= (s+12.2) % L_ <= b_ for a_, b_ in PITWALL): continue
        k += 1; tr(V, F, s, s+.12, BOX_E-.1, PIT_E-.05); tr(V, F, s+12.08, s+12.2, BOX_E-.1, PIT_E-.05); tr(V, F, s, s+12.2, BOX_E-.1, BOX_E+.02)
        tr(YV, YF, s+8.6, s+8.75, BOX_E+.3, PIT_E-.4); tr(YV, YF, s+6.1, s+8.6, BOX_E+1.62, BOX_E+1.74)
        i = int(((s+6.1) % L_)/DS) % N; cu = bpy.data.curves.new(f"n{k}", "FONT"); cu.body = str(k); cu.size = .50; cu.align_x = "CENTER"; cu.align_y = "CENTER"; o = bpy.data.objects.new(f"vaga_{k}", cu); bpy.context.collection.objects.link(o); o.data.materials.append(M_["dark"])
        from mathutils import Matrix, Vector; c = xy(np.array([i]), EXT[i]+PIT_E-.03)[0]; n_ = Vector((-NN[i][0], -NN[i][1], 0)); u = Vector((0, 0, 1)); o.matrix_world = Matrix.Translation((c[0], c[1], float(h_at([i], EXT[i]+PIT_E-.1)[0])+.32)) @ Matrix((u.cross(n_), u, n_)).transposed().to_4x4()
    for j in range(9): s = 3657-3.2*j; tr(YV, YF, s-.5, s, float((INT-EXT)[int(s/DS)])+.25, float((INT-EXT)[int(s/DS)])+.25+max(.3, WALL_T*(1-j/9)))
    M_["amarela"] = mat("line_amarela", (.80, .52, .03), .6); mesh("box_brancas", V, F, M_["line"]); mesh("box_amarelas", YV, YF, M_["amarela"]); print("vagas", k)


LY_ = None
from entorno_ims import casa_fora


def buildings(M_):
    els = json.load(open(os.path.join(RAW, "osm.json"), encoding="utf-8"))["elements"]; ns = nb = 0
    SV, SF, SU, FV, FF = [], [], [], [], []; BV, BF, BU = [], [], []; FU = []
    for e in els:
        t = e.get("tags", {})
        if "building" not in t or e["type"] != "way" or len(e.get("geometry", [])) < 4: continue
        p = np.array([utm16(g["lat"], g["lon"]) for g in e["geometry"]][:-1])-ORG[:2]
        nm = t.get("name", ""); c = p.mean(0); d = np.hypot(*(P[:, :2]-c).T); near = d.min()
        if "Pagoda" in nm: pagoda(c, d.argmin(), M_); continue
        stand = any(w in nm for w in ("Stand", "Vista", "Terrace", "Paddock", "Penthouse")) and not any(w in nm for w in ("Food", "Conces", "Observer", "ADA", "Wheelchair")) and near < 110
        if stand:
            k = np.array([np.hypot(*(P[:, :2]-q).T).argmin() for q in p]); l = ((p-P[k, :2])*NN[k]).sum(1); s = k.astype(float); s[s < s[0]-N/2] += N; s[s > s[0]+N/2] -= N
            idx = np.arange(math.ceil(s.min()), math.floor(s.max())+1, 2); rows = []
            for i in idx:
                cr = [l[a]+(i-s[a])/(s[z]-s[a])*(l[z]-l[a]) for a in range(len(s)) for z in [(a+1) % len(s)] if (s[a] <= i) != (s[z] <= i)]
                if len(cr) >= 2 and max(cr)-min(cr) > 4: rows.append((i % N, min(cr, key=abs), max(cr, key=abs)))
            if len(rows) > 3:
                ns += 1; depth = np.median([abs(f-n) for _, n, f in rows]); top = min(3+.48*depth, 24); kstep = max(4, int(depth/2.4)); base = len(SV); nr = 2*kstep
                for a, (i, n_, f_) in enumerate(rows):
                    q0 = xy(np.array([i]), n_)[0]; q1 = xy(np.array([i]), f_)[0]; g = float(h_at([i], EXT[i] if n_ < 0 else min(n_, 29))[0])
                    for j in range(kstep):
                        z0 = g+1.8+(top-1.8)*(j/kstep)
                        for u, tv in ((j/kstep, 0), ((j+1)/kstep, .2)): SV.append((*(q0+(q1-q0)*u), z0+.1*tv)); SU.append((i*DS/32, (j+tv)/32))
                    gr = float(ground(*q1)); FV.extend([(*q0, g-1), (*q0, g+1.8), (*q1, g+top+.6), (*q1, gr-1)]); FU.extend([(i*DS/16, -.1), (i*DS/16, .18), (i*DS/16, (top+.6)/16), (i*DS/16, (gr-g-1)/16)])
                if any(w in nm for w in ("A Stand", "B Stand", "E Stand", "Stand C", "Paddock", "Penthouse")): cobertura(rows, top, M_, ns)
                f = grid_faces(len(rows), nr, False, rows[0][1] < 0); SF.extend(f+base)
                fb = len(FV)-4*len(rows)
                for a in range(len(rows)-1):
                    for x, y in ((0, 1), (2, 3)): q = (fb+4*a+x, fb+4*a+y, fb+4*a+4+y, fb+4*a+4+x); FF.extend([q, q[::-1]])
                for a in (0, len(rows)-1): q = tuple(fb+4*a+x for x in range(4)); FF.extend([q, q[::-1]])
                continue
        if near > 110 and abs(np.sum(p[:, 0]*np.roll(p[:, 1], -1)-np.roll(p[:, 0], -1)*p[:, 1]))/2 < 330 and casa_fora(c, P[::8, :2]): continue      # casa de bairro: entorno_ims.py
        if near < 12: continue                               # passarelas/erros sobre a pista
        try: H = float(t.get("height", "").replace("m", "") or 0)
        except ValueError: H = 0
        H = H or 3.4*float(t.get("building:levels", 0) or 0) or (3.4 if abs(np.sum(p[:, 0]*np.roll(p[:, 1], -1)-np.roll(p[:, 0], -1)*p[:, 1]))/2 < 450 else 9 if near < 200 else 6)
        if (area := np.sum(p[:, 0]*np.roll(p[:, 1], -1)-np.roll(p[:, 0], -1)*p[:, 1])) < 0: p = p[::-1]
        g = float(np.min(ground(p[:, 0], p[:, 1]))); base = len(BV); n = len(p); nb += 1; per = np.r_[0, np.cumsum(np.hypot(*(np.roll(p, -1, 0)-p).T))]
        for a in range(n):
            q = p[a], p[(a+1) % n]; o = len(BV); BV.extend([(*q[0], g-.5), (*q[1], g-.5), (*q[1], g+H), (*q[0], g+H)]); BF.append((o, o+1, o+2, o+3)); BU.extend([(per[a]/32, 0), (per[a+1]/32, 0), (per[a+1]/32, H/13.6), (per[a]/32, H/13.6)])
        o = len(BV); BV.extend([(*q, g+H) for q in p]); BF.append(tuple(range(o, o+n))); BU.extend([(.002, .002)]*n)
    mesh("stands", SV, SF, M_["crowd"], SU); mesh("stand_frame", FV, FF, M_["estrutura"], FU)
    me = bpy.data.meshes.new("buildings"); me.from_pydata([tuple(map(float, v)) for v in BV], [], BF); lay = me.uv_layers.new(name="UVMap"); li = np.empty(len(me.loops), "i4"); me.loops.foreach_get("vertex_index", li); lay.data.foreach_set("uv", np.asarray(BU, "f4")[li].ravel()); me.validate(); me.materials.append(M_["building"])
    bpy.context.collection.objects.link(bpy.data.objects.new("buildings", me)); print("arquibancadas", ns, "predios", nb)


def box(V, F, c, ax, sx, sy, z0, z1, top=1.):
    o = len(V); ay = np.array([-ax[1], ax[0]])
    for z, k in ((z0, 1.), (z1, top)):
        for a, d in ((-1, -1), (1, -1), (1, 1), (-1, 1)): V.append((*(c+ax*a*sx/2*k+ay*d*sy/2*k), z))
    F.extend([(o+3, o+2, o+1, o), (o+4, o+5, o+6, o+7)]+[(o+i, o+(i+1) % 4, o+4+(i+1) % 4, o+4+i) for i in range(4)])


def pagoda(c, i, M_):
    """Torre em pisos escalonados com beirais; altura ~47 m (153 pes)."""
    ax = T[i]; g = float(ground(*c)); G, GF, W, WF = [], [], [], []; z = g; sz = 24.
    for k in range(9):
        h = 6.2 if k == 0 else 4.3; box(G, GF, c, ax, sz*.86, sz*.62, z, z+h-.5); box(W, WF, c, ax, sz*1.12, sz*.86, z+h-.5, z+h, .97); z += h; sz *= .925 if k < 7 else .7
    box(W, WF, c, ax, .5, .5, z, g+47)
    mesh("pagoda_glass", G, GF, M_["glass"]); mesh("pagoda_frame", W, WF, M_["white"])


def cruza(name, a0, a1, l0, l1, dz, material, vao):
    """Faixa atravessada na pista (tijolos): de a0 a a1 metros em volta da estacao 0."""
    v, uv, fr = [], [], np.linspace(0, 1, vao)
    for s in np.linspace(a0, a1, 3):
        i, f = (N-1, 1+s/DS) if s < 0 else (0, s/DS); j = (i+1) % N
        for q in fr: A, B = (np.r_[xy(np.array([x]), l0[x]+(l1[x]-l0[x])*q)[0], h_at([x], l0[x]+(l1[x]-l0[x])*q)] for x in (i, j)); w = A+(B-A)*f; v.append((*w[:2], w[2]+dz)); uv.append((s/.914, q*(l1[0]-l0[0])/.82))
    mesh(name, v, grid_faces(3, vao, False), material, uv)


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True); tx = textures()
    ortho = strip.mosaic(); im = image("ortho", ortho, "jpg")
    M_ = {"asphalt": mat("asphalt", rough=.88, tex=tx["asphalt"]), "bricks": mat("bricks", rough=.8, tex=tx["bricks"]), "fence": mat("fence", rough=.5, metal=.6, tex=tx["fence"], alpha=True), "faixa": mat("faixa", rough=.9, tex=tx["asphalt"]),
          "crowd": mat("crowd", rough=.9, tex=tx["crowd"]), "ortho": mat("ortho", rough=.95, tex=im), "white": mat("white", (.82, .82, .82), .5), "line": mat("line", (.80, .80, .78), .6), "grass": mat("grass", (.1, .2, .04), .95), "dark": mat("dark", (.02, .02, .02), .9), "apron": mat("apron", rough=.9, tex=tx["asphalt"]), "curb": mat("curb", rough=.85, tex=tx["curb"]), "concrete2": mat("concrete2", (.50, .49, .46), .9), "safer": mat("safer", rough=.45, tex=tx["wall"]), "wallpaint": mat("wallpaint", rough=.6, tex=tx["wall"]), "kerb": mat("kerb", rough=.6, tex=tx["kerb"]), "yellow": mat("yellow", (.8, .55, .03), .6),
          "concrete": mat("concrete", (.45, .45, .44), .9), "building": mat("building", (.52, .51, .49), .85), "steel": mat("steel", (.4, .42, .44), .45, .8), "glass": mat("glass", (.05, .09, .12), .08, .5)}
    rng_ = np.random.default_rng(3); pr_, es_ = fachadas(rng_); M_["building"] = mat("building", rough=.7, tex=pr_); M_["estrutura"] = mat("estrutura", rough=.7, tex=es_); M_["leaf"] = mat("leaf", rough=.95, tex=copa(rng_), alpha=True); M_["tronco"] = mat("tronco", (.10, .07, .05), .95); M_["pneu_"] = mat("pneu_", (.018, .018, .02), .85)
    for n_, c_ in (("eq_a", (.75, .20, .03)), ("eq_b", (.04, .10, .32)), ("eq_c", (.62, .05, .05)), ("eq_d", (.08, .30, .16))): M_[n_] = mat(n_, c_, .35)
    # pista: do muro a linha branca; UV2 = (volta, distancia do muro / largura) para a borracha medida
    fr = np.linspace(0, 1, 33); ribbon("road", [EXT+(INT-EXT)*f for f in fr], 0, M_["asphalt"], (12, 12), v2=1-fr)
    g = np.r_[np.linspace(0, .12, 8), np.linspace(.12, 1, 38)[1:]]; ribbon("infield_strip", [INT+(29.5-INT)*f for f in g], 0, M_["faixa"], (12, 12))
    o = bpy.data.objects["infield_strip"].data; li = np.empty(len(o.loops), "i4"); o.loops.foreach_get("vertex_index", li); st = np.repeat(np.arange(N+1), len(g)); lt = np.stack([INT+(29.5-INT)*f for f in g], 1); lt = np.vstack([lt, lt[:1]]).ravel(); o.uv_layers.new(name="UV2").data.foreach_set("uv", np.c_[st/N, 1-(lt-4)/26][li].astype("f4").ravel())
    tinta = ~np.any([span(S, a_, b_) for a_, b_ in SEM_TINTA], 0)
    for r_, idx in enumerate(runs(tinta)): ribbon(f"line_in_{r_}", [INT-.075, INT+.075], .006, M_["line"], idx=idx)
    LIN = json.load(open(os.path.join(R, "data/ims_linhas.json"))); marcas_box(M_)
    for nm, p in {**AUX, **LIN}.items():                          # faixas pintadas da saida/entrada de box e da faixa de aquecimento
        p = np.array(p); idx = np.round(p[:, 0]/DS).astype(int) % N; l = np.zeros(N); l[idx] = p[:, 1] if nm in LIN else reta_local(p[:, 1], 28 if np.ptp(p[:, 1]) < 4 else 14); ribbon(f"line_{nm}", [l-.065, l+.065], .012, M_["line"], idx=idx)
    cruza("yard_of_bricks", -.457, .457, EXT, INT, .004, M_["bricks"], 33)
    # muro externo: SAFER (cinco tubos de aco de 203 mm, espuma e concreto atras) nas curvas; concreto no resto. EXT = face que o carro encontra
    rampa = np.convolve(np.pad(np.any([span(S, a_, b_) for a_, b_ in SAFER], 0).astype(float), 6, "wrap"), np.ones(13)/13, "valid"); sf = rampa > .04; at = lambda i, o: EXT[i]+o; at2 = lambda i, o: EXT[i]-SAFER_T*rampa[i]+o
    def tubes(i):
        q = [(at(i, -.02), -.10)]
        for k_ in range(5): z_ = -.03+.2035*k_; q += [(at(i, -.05), z_), (at(i, -.02), z_+.014), (at(i, -.02), z_+.190), (at(i, -.05), z_+.2035)]
        return q+[(at(i, -.223), .985), (at(i, -.223), .70)]
    profile("safer", tubes, sf, M_["safer"], (12, 1.1)); profile("safer_gap", lambda i: [(at(i, -.20), .93), (at2(i, -.03), .93)], sf, M_["dark"])
    profile("wall_out", lambda i: [(at2(i, -.02), -.25), (at2(i, -.05), 1.01), (at2(i, -.47), 1.01), (at2(i, -.50), -.3)], np.ones(N, bool), M_["wallpaint"], (12, 2))
    # cerca: postes a cada 6 m atras do muro, tela e cabos; topo inclinado para a pista (altura e inclinacao estimadas)
    pt_ = EXT-SAFER_T*rampa-.36
    for nm, (l0, z0, l1, z1), vv in (("fence", (0, 1.0, 0, 4.4), 1.6), ("fence_topo", (0, 4.4, .75, 5.2), 1.6)):
        p0, p1 = xy(np.arange(N), pt_+l0), xy(np.arange(N), pt_+l1); b_ = h_at(np.arange(N), pt_); v = np.stack([np.c_[p0, b_+z0], np.c_[p1, b_+z1]], 1); v = np.concatenate([v, v[:1]]).reshape(-1, 3); s = np.r_[S, N*DS]; uv = np.stack([np.c_[s/vv, np.full(N+1, z0/vv)], np.c_[s/vv, np.full(N+1, (z0+math.hypot(l1-l0, z1-z0))/vv)]], 1).reshape(-1, 2); mesh(nm, v, grid_faces(N+1, 2, False), M_["fence"], uv)
    for k_, (l0, z0) in enumerate(((0, 1.25), (0, 1.9), (0, 2.55), (0, 3.2), (0, 3.85), (0, 4.4), (.38, 4.8), (.75, 5.2))): profile(f"cabo_{k_}", lambda i, l0=l0, z0=z0: [(pt_[i]+l0, z0), (pt_[i]+l0+.012, z0+.012), (pt_[i]+l0, z0+.024), (pt_[i]+l0-.012, z0+.012), (pt_[i]+l0, z0)], np.ones(N, bool), M_["steel"], cap=False)
    pv, pf = [], []
    for i in range(0, N, 3):
        c_ = xy(np.array([i]), pt_[i]-.09)[0]; g_ = float(h_at([i], pt_[i])[0]); box(pv, pf, c_, T[i], .10, .15, g_-.1, g_+4.45); o_ = len(pv); d_ = xy(np.array([i]), pt_[i]+.75)[0]; w_ = T[i]*.05; u_ = NN[i]*.06
        for c0, z_ in ((c_, g_+4.40), (d_, g_+5.2)): pv.extend([(*(c0-w_-u_), z_), (*(c0+w_-u_), z_), (*(c0+w_+u_), z_), (*(c0-w_+u_), z_)])
        pf.extend([(o_+a_, o_+(a_+1) % 4, o_+4+(a_+1) % 4, o_+4+a_) for a_ in range(4)])
    mesh("fence_posts", pv, pf, M_["steel"])
    # reta dos boxes: muro, passarela das placas, segundo muro, pit lane, boxes de concreto e muro das equipes (tudo medido no laser)
    LY = Layout(P[:, :2], NN, DS, EXT, INT, ORG[:2]); mw = span(S, *MAINWALL); pl = span(S, *PITLANE); md = INT
    profile("pit_wall_a", lambda i: [(md[i], -.2), (md[i]+.02, 1.0), (md[i]+.42, 1.0), (md[i]+.44, -.15)], mw, M_["wallpaint"], (12, 2)); profile("pit_wall_b", lambda i: [(md[i]+WALL_T-.40, -.15), (md[i]+WALL_T-.38, .72), (md[i]+WALL_T-.02, .72), (md[i]+WALL_T, -.2)], mw, M_["wallpaint"], (12, 2))
    for r_, idx in enumerate(runs(mw)): ribbon(f"passarela_{r_}", [md+.42, md+WALL_T-.38], .015, M_["concrete2"], idx=idx)
    pt = EXT+PIT_E; pw = np.any([span(S, a_, b_) for a_, b_ in PITWALL], 0); profile("pit_wall", lambda i: [(pt[i], -.2), (pt[i]+.02, .60), (pt[i]+PIT_T-.02, .60), (pt[i]+PIT_T, -.2)], pw, M_["wallpaint"], (12, 2))
    for r_, idx in enumerate(runs(pl)): ribbon(f"pit_boxes_{r_}", [EXT+BOX_E+(PIT_E-BOX_E)*f for f in np.linspace(0, 1, 4)], .012, M_["concrete2"], (12, 12), idx)
    for r_, (a_, b_) in enumerate(KERBS):                         # zebras de concreto do oval, ranhuradas
        s_ = np.arange(a_, b_, .1125); i0 = (s_/DS).astype(int) % N; j0 = (i0+1) % N; f_ = (s_/DS % 1)[:, None]; end = np.clip(np.minimum(s_-a_, b_-s_)/.8, 0, 1); V = []
        for u in (0, .12, .35, .65, .88, 1.):
            q_ = [np.c_[xy(k3, INT[k3]+KERB0+KERB_W*u), h_at(k3, INT[k3]+KERB0+KERB_W*u)] for k3 in (i0, j0)]; v_ = q_[0]*(1-f_)+q_[1]*f_; e_ = min(1, min(u, 1-u)/.35); v_[:, 2] += .010+end*(KERB_H+KERB_RIB*2*np.sin(s_*2*np.pi/.45))*e_*e_*(3-2*e_); V.append(v_)
        mesh(f"oval_kerb_{r_}", np.stack(V, 1).reshape(-1, 3), grid_faces(len(s_), 6, False), M_["curb"], np.stack([np.repeat(s_[:, None]/3, 6, 1), np.repeat(np.linspace(0, .3, 6)[None], len(s_), 0)], -1).reshape(-1, 2), True)
    bx = np.flatnonzero(pw); V, F = [], []
    for i in bx[::3]: l_ = EXT[i]+(BOX_E+PIT_E)/2; box(V, F, xy(np.array([i]), l_)[0], T[i], .10, PIT_E-BOX_E-.1, float(h_at([i], l_)[0])-.05, float(h_at([i], l_)[0])+.026)
    i = int(MAINWALL[0]/DS); V, F = [], []
    for j in range(5): box(V, F, xy(np.array([i-1-j]), md[i]+WALL_T/2)[0], T[i], 1.7, 1.5-.08*j, float(h_at([i-1-j], md[i])[0])-.1, float(h_at([i-1-j], md[i])[0])+.95-.04*j)
    mesh("attenuator", V, F, M_["yellow"])
    # terreno 6 m, rebaixado sob o corredor da pista
    x = np.arange(bb[0]+3, bb[2]-3, 6.)-ORG[0]; y = np.arange(bb[1]+3, bb[3]-3, 6.)-ORG[1]; X, Y = np.meshgrid(x, y); H = ground(X, Y); q = np.c_[X.ravel(), Y.ravel()]
    k = np.concatenate([((q[a:a+4000, None]-P[None, ::2, :2])**2).sum(2).argmin(1)*2 for a in range(0, len(q), 4000)]); lat = ((q-P[k, :2])*NN[k]).sum(1); dist = np.hypot(*(q-P[k, :2]).T)
    H = H.ravel(); H0 = H.reshape(X.shape).copy(); H -= .05*((dist < 45) & (lat > 0)); H[(dist < 26) & (lat > EXT[k]-7) & (lat < 20)] -= 2.5   # a faixa da pista cobre ate 29,5 m
    def surf(p):
        k2, l2 = LY.near(p); r2 = np.hypot(*(p-P[k2, :2]).T); a_ = np.clip((p[:, 0]-x[0])/6, 0, len(x)-1.001); b_ = np.clip((p[:, 1]-y[0])/6, 0, len(y)-1.001); i_, j_ = a_.astype(int), b_.astype(int); a_, b_ = a_-i_, b_-j_
        z_ = np.where(a_+b_ < 1, H0[j_, i_]*(1-a_-b_)+H0[j_, i_+1]*a_+H0[j_+1, i_]*b_, H0[j_+1, i_+1]*(a_+b_-1)+H0[j_+1, i_]*(1-a_)+H0[j_, i_+1]*(1-b_)); near_ = (r2 < 30) & (l2 < 29.4) & (l2 > EXT[k2])
        return np.where(near_, h_at(k2, np.clip(l2, -12, 29.4)), z_)+np.where(near_, 0, .07)
    def keep(p, m=0.): k2, l2 = LY.near(p); return ~((np.hypot(*(p-P[k2, :2]).T) < 40) & (l2 < INT[k2]+m) & (l2 > -40))
    def fora(p, m=28.7): k2, l2 = LY.near(p); return ~((np.hypot(*(p-P[k2, :2]).T) < 45) & (l2 < m) & (l2 > -45))   # dentro do corredor quem manda e a faixa medida
    def pieces(p, ok): e = np.flatnonzero(np.diff(np.r_[0, ok.astype(int), 0])); return [p[a_:b_] for a_, b_ in zip(e[::2], e[1::2]) if b_-a_ > 3]
    for i_, (q_, w_) in LY.ways.items():
        if np.hypot(*(q_-P[:, :2].mean(0)).T).min() > 900: continue
        for j_, c_ in enumerate(pieces(q_, fora(q_))): drape(f"lane_{i_}_{j_}", c_, w_, M_["apron"], .014, surf)
        if w_ < 9: continue
        t_ = np.gradient(q_, axis=0); h_ = np.unwrap(np.arctan2(t_[:, 1], t_[:, 0])); kk = np.gradient(h_)/3.; kk = np.convolve(np.pad(kk, 3, "edge"), np.ones(7)/7, "valid")
        for sg in (1, -1):                                       # zebras azul-claro e branco: dentro da curva e na saida
            tight = kk*sg > 1/95; ex = np.zeros(len(q_), bool)
            for f_ in np.flatnonzero(np.diff((kk*-sg > 1/95).astype(int)) == -1): ex[f_:f_+9] = True
            for j_, c_ in enumerate(pieces(q_, (tight | ex) & fora(q_, 33.))): e0 = sg*w_/2; drape(f"kerb_{i_}_{sg}_{j_}", c_, [e0-.1, e0+sg*.55, e0+sg*1.2] if sg > 0 else [e0+sg*1.2, e0+sg*.55, e0+.1], M_["kerb"], np.tile([.03, .075, .05], len(c_)), surf)
    f = grid_faces(len(y), len(x), False, True); mesh("terrain", np.c_[q, H], f, M_["ortho"], ortho_uv(q[:, 0], q[:, 1]), True)
    # faixa externa entre o muro e o terreno
    e = [EXT-.7, EXT-4, EXT-9]; p = [np.c_[xy(np.arange(N), l), (h_at(np.arange(N), EXT-.7) if a == 0 else ground(*xy(np.arange(N), l).T))-(0, .0, .6)[a]] for a, l in enumerate(e)]
    v = np.stack(p, 1).reshape(-1, 3); mesh("outer_strip", v, grid_faces(N, 3, True, True), M_["ortho"], ortho_uv(v[:, 0], v[:, 1]), True)
    global LY_
    LY_ = LY; buildings(M_); boxes_equipes(M_); muros_internos(M_, surf); arvores(ortho, M_, surf)
    V, F = [], []; i = int(6/DS)                                 # palanque do diretor de largada
    for d_ in (-1.4, 1.4): box(V, F, xy(np.array([i]), EXT[i]-1.5)[0]+T[i]*d_, T[i], .15, .15, float(h_at([i], EXT[i])[0])-.5, float(h_at([i], EXT[i])[0])+6.5)
    mesh("palanque", V, F, M_["steel"])
    c = xy(np.array([N-40]), 33.)[0]; V, F = [], []; gz = float(ground(*c)); box(V, F, c, T[N-40], 3.2, 3.2, gz, gz+28); mesh("pylon", V, F, M_["glass"])
    out = os.path.join(R, "game/models/ims.glb"); bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", export_image_format="AUTO", export_apply=True)
    print("objetos", len(bpy.data.objects), "tris", sum(len(p.vertices)-2 for o in bpy.data.objects if o.type == "MESH" for p in o.data.polygons), "MB", os.path.getsize(out)/1e6)


main()
