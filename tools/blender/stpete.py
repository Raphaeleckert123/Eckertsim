"""Cenario de St. Petersburg -> game/models/stpete.glb. Medido: tracado e chao (foto aerea NAIP 30 cm, dominio publico), relevo 3DEP, predios (OSM, ODbL).
Estimado: altura dos predios sem etiqueta, arquibancadas, portico. Uso: blender -b --factory-startup -P tools/blender/stpete.py"""
import json, os, sys
os.environ["CENARIO"] = "stpete"; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from taruma import *
HWv = d["hw"]; GR = d["gr"]; CT = json.load(open(os.path.join(R, "data/stpete/curvas.json")))["curvas"]; RAW = os.path.join(R, "data/raw/stpete"); X0, Y0, LADO = 750., 100., 1200.       # foto: canto e tamanho, em metros locais
uvf = lambda p: np.c_[(p[:, 0]+ORG[0]-X0)/LADO, (p[:, 1]+ORG[1]-Y0)/LADO]


def foto():
    im = bpy.data.images.new("foto", 4000, 4000); px = np.ones((4000, 4000, 4), "f4")
    for i in range(4):
        for j in range(4):
            a = bpy.data.images.load(os.path.join(RAW, f"v_{i}_{j}.png")); b = np.empty(len(a.pixels), "f4"); a.pixels.foreach_get(b); px[j*1000:j*1000+1000, i*1000:i*1000+1000, :3] = b.reshape(1000, 1000, -1)[..., :3]
    c = px[..., :3]; c[:] = np.clip(c, 0, 1)**1.45*.80; im.pixels.foreach_set(px.ravel()); im.filepath_raw = os.path.join(R, "game/textures/stp_foto.jpg"); im.file_format = "JPEG"; im.save(); return im, c


def osm():
    from fetch_stpete import utm17, B as E
    e = json.load(open(os.path.join(RAW, "osm.json"), encoding="utf-8"))["elements"]
    for w in e:
        if w["type"] == "way" and "geometry" in w: yield np.array([np.subtract(utm17(p["lat"], p["lon"]), E[:2]) for p in w["geometry"]])-ORG[:2], w.get("tags", {})


def verge(name, lado, a, b, m, dz=0., mask=None, foto_=False, n=4):
    """Faixa entre dois afastamentos variaveis (medidos do eixo)."""
    f = np.linspace(0, 1, n); lt = [(a+(b-a)*x)*lado for x in (f if lado > 0 else f[::-1])]
    for r, idx in enumerate(runs(np.ones(N, bool) if mask is None else mask)):
        l = np.stack([x[idx] for x in lt], 1); i2 = np.repeat(idx[:, None], n, 1); xy = P[i2]+NN[i2]*l[..., None]; z = h_at(i2, l)+dz; p = xy.reshape(-1, 2); mesh(f"{name}_{r}", np.c_[p, z.ravel()], faces(len(idx), n), m, uvf(p) if foto_ else p/9, True)


# boxes: outra superficie (tools/geo/bake_stpete_box.py)
BX = np.load(os.path.join(R, "data/stpete/box.npz")); AB = d["aberto"]; SM = AB | d["so_box"]; PB, NB, ZB, OB = (BX[k] for k in ("P", "NN", "Z", "off")); INF = dict((a, float(b)) for a, b in (l.split() for l in open(os.path.join(R, "game/data/stpete.box")))); MB = len(PB); SB = np.arange(MB, dtype=float)
def zb(i, l): f = np.clip(np.asarray(l, float)-OB[0], 0, len(OB)-1.001); j = f.astype(int); f = f-j; return ZB[i, j]*(1-f)+ZB[i, j+1]*f
def tb(l): l = np.broadcast_to(l, MB); return PB+NB*l[:, None]
def fita_box(nome, lats, dz, m, mask=None, uv=12):
    idx = np.arange(MB) if mask is None else np.flatnonzero(mask); lats = [np.broadcast_to(l, MB)[idx] for l in lats]; k = len(lats); V = np.stack([np.c_[PB[idx]+NB[idx]*l[:, None], zb(idx, l)+dz] for l in lats], 1).reshape(-1, 3); mesh(nome, V, faces(len(idx), k), m, np.stack([np.c_[SB[idx]/uv, l/uv] for l in lats], 1).reshape(-1, 2), True)
def muro_box(nome, l, z0, z1, m, uv, mask):
    idx = np.flatnonzero(mask); l = np.broadcast_to(l, MB)[idx]; xy = PB[idx]+NB[idx]*l[:, None]; g = zb(idx, l); V = np.stack([np.c_[xy, g+z0], np.c_[xy, g+z1]], 1).reshape(-1, 3); f = faces(len(idx), 2); mesh(nome, V, np.vstack([f, f[:, ::-1]]), m, np.stack([np.c_[SB[idx]/uv[0], idx*0.], np.c_[SB[idx]/uv[0], idx*0+(z1-z0)/uv[1]]], 1).reshape(-1, 2))


def boxes(M):
    hr, hl, g0, g1, l0, l1 = BX["hr"], BX["hl"], INF["p_bico0"], INF["p_bico1"], INF["lim0"], INF["lim1"]; dentro = (SB > g0) & (SB < g1); area = (SB > l0+16) & (SB < l1-12); fr = np.linspace(-1, 1, 9)
    fita_box("box_piso_via", [np.clip(np.where(f < 0, hr, hl)*f+(BX["wr"]*-1*(f <= -1))+(.7*(f >= 1)), -hr-BX["wr"], np.maximum(-hr-BX["wr"], -BX["ml"]+.05)) for f in fr], .03, M["asphalt"])      # so ate a borda da pista: por cima dela faria emenda; fita_box("box_faixa_v", [-4.08, -3.95], .045, M["line"], dentro); fita_box("box_faixa_e", [3.6, 3.73], .045, M["line"], dentro)
    for i, x in enumerate((l0, l1)): fita_box(f"box_lim{i}", [-3.9, 3.6], .046, M["line"], (SB >= x) & (SB <= x+1))
    muro_box("box_muro_e", hl+.8, -.3, 1.02, M["muro"], (7.2, 1.32), dentro); muro_box("box_muro_e2", hl+1.2, -.3, 1.02, M["muro"], (7.2, 1.32), dentro); fita_box("box_muro_t", [hl+.8, hl+1.2], 1.02, M["muro"], dentro); muro_box("box_muro_d", -hr-BX["wr"], -.3, .95, M["muro"], (7.2, 1.32), dentro)
    V, F, EV, EF, TV, TF = [], [], [], [], [], []
    for k in range(int(INF["vagas"])):                               # vaga pintada, pit wall com carrinho, pneus e aparelho de reabastecimento
        a = int(round(INF["vaga0"]+INF["passo"]*k)); ax, nn = BX["T"][a], NB[a]; z = float(zb(a, -8.)); P0 = lambda u, l: PB[a]+ax*u+nn*l
        for u0, u1, a0, a1 in ((-3.3, 3.3, -8.35, -8.25), (-3.3, 3.3, -5.4, -5.3), (3.2, 3.32, -8.35, -5.3), (-6.8, -6.7, -9.8, -4.0)): o = len(V); V += [(*P0(u, l), z+.047) for u, l in ((u0, a0), (u1, a0), (u1, a1), (u0, a1))]; F.append((o, o+1, o+2, o+3))
        box(EV, EF, P0(1.2, -12.2), ax, 2.6, 1.1, z, z+1.75); box(EV, EF, P0(-2.6, -11.6), ax, .7, .7, z, z+2.3); box(EV, EF, P0(-2.6, -11.0), ax, .12, 1.5, z+2.2, z+2.3)
        for u in (3.6, 4.4): box(TV, TF, P0(u, -11.4), ax, .68, .68, z, z+1.45)
    mesh("vagas", V, F, M["line"]); mesh("box_equip", EV, EF, M["azul"]); mesh("box_pneus", TV, TF, M["dark"]); return area


def palmeiras(q, M):
    V, F, U, O, TV, TF = [], [], [], [], [], []; z = surf(q); n = 0
    for (x, y), h0 in zip(q, z):
        H = rng.uniform(8, 14); inc = rng.uniform(-.05, .05, 2)*H; t = len(TV)
        for i in range(4): f = i/3; w = .24-.08*f; TV += [(x+inc[0]*f*f+w*np.cos(b), y+inc[1]*f*f+w*np.sin(b), h0-.3+(H+.3)*f) for b in np.arange(6)*np.pi/3]
        for i in range(3): TF += [(t+6*i+j, t+6*i+(j+1) % 6, t+6*i+6+(j+1) % 6, t+6*i+6+j) for j in range(6)]
        c = np.array([x+inc[0], y+inc[1], h0+H])
        for k in range(15):                                          # folha arqueada em tres pedacos
            a = k*2.4+rng.uniform(-.2, .2); el = rng.uniform(-.25, .95); L_ = rng.uniform(2.3, 3.1); dr = np.array([np.cos(a), np.sin(a), 0]); sd = np.array([-np.sin(a), np.cos(a), 0]); p = c.copy(); pts = [p.copy()]
            for j in range(3): e = el-.75*j; p = p+(dr*np.cos(e)+np.array([0, 0, np.sin(e)]))*L_/3; pts.append(p.copy())
            for j, w in enumerate((.18, .62, .55, .08)): V += [tuple(pts[j]-sd*w-[0, 0, .18*w]), tuple(pts[j]+sd*w-[0, 0, .18*w])]; U += [(0, j/3), (1, j/3)]; O += [(dr[0]*.4, dr[1]*.4, .9)]*2
            F += [(n+2*j, n+2*j+1, n+2*j+3, n+2*j+2) for j in range(3)]; n += 8
    mesh("palmas", V, F, M["palma"], U, nrm=np.array(O)/np.linalg.norm(O, axis=1)[:, None]); mesh("palmas_tronco", TV, TF, M["trunk"], smooth=True)


def vida(M, C3, GP, rp):
    """Barcos, avioes, carros, tendas, bandeiras e agua. Lugar dos barcos, avioes e patios: medido na foto aerea; tendas e lotacao: estimadas."""
    AM = []; loc = lambda x, y: np.array([X0+x*LADO/1400-ORG[0], Y0+LADO-y*LADO/1400-ORG[1]]); claro = C3.mean(2)
    def poe(p, giro, kind, dz=0., z=None): AM.append((p[0], (float(surf(np.array([p]))[0]) if z is None else z)+dz, -p[1], giro, kind, rp.random()))
    nivel = float(np.median(ground(*np.array([loc(900, 480), loc(850, 560), loc(950, 420), loc(450, 600)]).T))); print("nivel da agua", round(nivel, 2))
    def brilho(p): i, j = ((np.asarray(p)+ORG[:2]-[X0, Y0])/.3).astype(int); return float(claro[max(j-5, 0):j+6, max(i-5, 0):i+6].mean()) if 5 < i < 3994 and 5 < j < 3994 else 0.
    nb = 0
    for v_, c, a, b, off in [(1, x, 522, 742, 6.) for x in (495, 545, 609, 687, 769)]+[(1, 445, 128, 178, 5.5), (1, 494, 128, 180, 5.5), (1, 396, 192, 272, 5.5), (1, 455, 200, 280, 6.), (1, 523, 196, 280, 6.5), (1, 641, 250, 328, 5.5), (0, 77, 442, 528, 5.5), (0, 57, 582, 742, 6.), (0, 117, 554, 734, 5.5)]:
        for w in np.arange(a, b, 5.1):
            for s in (-1, 1):
                p0 = loc(c, w) if v_ else loc(w, c); p = p0+(np.array([s*off, 0]) if v_ else np.array([0, s*off]))
                if brilho(p) < .20: continue
                f = np.array([s, 0.]) if v_ else np.array([0., s]); f = -f if rp.random() < .35 else f; poe(p, np.arctan2(-f[0], f[1])+rp.normal(0, .03), 8 if rp.random() < .42 else 7, 0, nivel); nb += 1
    for x, y, g in [(705+13*i, 1137, .1) for i in range(8)]+[(735, 1103, 1.2), (762, 1093, 1.2), (790, 1093, 1.2)]+[(296+9.5*i, 1142-4.5*i, 2.6) for i in range(6)]+[(212, 1163, 0), (228, 1163, 0), (243, 1161, 0), (178, 1192, .4), (222, 1216, 2.1), (236, 1212, 2.1), (248, 1206, 2.1), (283, 1238, 2.1), (297, 1236, 2.1), (226, 1322, .3), (330, 1350, 1.), (346, 1364, 1.), (398, 1340, 1.6), (420, 1365, 1.6), (500, 1345, .2)]:
        p = loc(x, y); k, l, r = near(p[None]); (r[0] > (WL if l[0] > 0 else WR)[k[0]]+7) and poe(p, g, 9)
    dentro = lambda q, g: np.array([sum(((g[i-1, 1] > y_) != (g[i, 1] > y_)) and x_ < (g[i-1, 0]-g[i, 0])*(y_-g[i, 1])/(g[i-1, 1]-g[i, 1]+1e-9)+g[i, 0] for i in range(len(g))) % 2 == 1 for x_, y_ in q])
    W_ = [(g, t) for g, t in osm()]; predio = [g for g, t in W_ if "building" in t and len(g) > 3]; livre = lambda q: ~np.any([dentro(q, g) for g in predio if np.hypot(*(g.mean(0)-q.mean(0))) < 260], 0); nc = 0
    PATIOS = (((157, 408), (222, 408), (222, 522), (157, 522)), ((236, 412), (300, 412), (300, 494), (236, 494)), ((262, 1000), (360, 952), (390, 1005), (385, 1034), (275, 1034)), ((160, 850), (200, 838), (232, 905), (176, 945)), ((384, 432), (458, 432), (458, 476), (384, 476)), ((44, 900), (105, 900), (105, 950), (44, 950)))
    for g in PATIOS:                                                  # estacionamentos marcados na foto: vagas em pares de filas, no sentido do lado maior
        g = np.array([loc(*x) for x in g+g[:1]]); e = np.diff(g, axis=0); ax = e[np.hypot(*e.T).argmax()]; ax = ax/np.hypot(*ax); ay = np.array([-ax[1], ax[0]]); u, v = (g-g[0])@ax, (g-g[0])@ay
        uu, vv = np.meshgrid(np.arange(u.min()+3, u.max()-2, 2.8), [x+y for x in np.arange(v.min()+4, v.max()-3, 16.5) for y in (0, 5.4)]); q = g[0]+uu.ravel()[:, None]*ax+vv.ravel()[:, None]*ay
        if not len(q): continue
        k, l, r = near(q); q = q[dentro(q, g) & (r > np.where(l > 0, WL[k], WR[k])+5) & (r < 420) & (rp.random(len(q)) < .62)]
        if not len(q): continue
        for p in q[livre(q)]: poe(p, np.arctan2(-ay[0], ay[1])+(np.pi if rp.random() < .5 else 0)+rp.normal(0, .03), int(rp.choice((0, 1, 1, 2)))); nc += 1
    nt = 0
    for s in np.arange(5, L, 9.):                                     # tendas e bandeiras atras dos muros, onde ha espaco livre
        i = int(s/DS) % N
        for sg, wm in ((1, WL), (-1, WR)):
            if sg < 0 and SM[i]: continue
            bloco = np.sin(s*.021+sg)+np.sin(s*.0083)
            if bloco < .35: continue
            p = P[i]+NN[i]*sg*(wm[i]+11+rp.uniform(0, 5)); k, l, r = near(p[None]); z = float(surf(p[None])[0])
            if r[0] < (WL if l[0] > 0 else WR)[k[0]]+8 or z < nivel+.5 or not livre(p[None])[0] or np.min(np.hypot(*(np.array([(a_[0], -a_[2]) for a_ in GP]) - p).T)) < 7: continue
            poe(p, float(np.arctan2(-T[i][0], T[i][1])), 10); nt += 1
            if nt % 3 == 0: poe(P[i]+NN[i]*sg*(wm[i]+3.2), 0., 6)
            for _ in range(int(rp.integers(1, 6))):                  # gente em volta das tendas e encostada na cerca
                c = p+rp.normal(0, 3.2, 2) if rp.random() < .5 else P[i]+NN[i]*sg*(wm[i]+rp.uniform(1.6, 2.6))+T[i]*rp.normal(0, 3); d_ = P[i]-c+rp.normal(0, 4, 2); k, l, r = near(c[None])
                if r[0] > (WL if l[0] > 0 else WR)[k[0]]+1.3: GP.append((c[0], float(surf(c[None])[0]), -c[1], np.arctan2(-d_[0], d_[1]), int(rp.choice((0, 1, 2), p=(.65, .2, .15))), rp.random()))
    np.array(AM, "<f4").tofile(os.path.join(R, "game/data/ambiente_stp.bin")); np.array(GP, "<f4").tofile(os.path.join(R, "game/data/publico_stp.bin")); print("barcos", nb, "carros", nc, "tendas", nt, "publico", len(GP))
    x = np.arange(X0+1.5, X0+LADO-1, 4.)-ORG[0]; y = np.arange(Y0+1.5, Y0+LADO-1, 4.)-ORG[1]; Xg, Yg = np.meshgrid(x, y); q = np.c_[Xg.ravel(), Yg.ravel()]; k, l, r = near(q); ag = ((ground(*q.T) < nivel+.12) & (r > np.where(l > 0, WL[k], WR[k])+1.5)).reshape(len(y), len(x))
    f = faces(len(y), len(x))[:, ::-1]; cel = (ag[:-1, :-1] | ag[1:, :-1] | ag[:-1, 1:] | ag[1:, 1:]).ravel()      # passa por baixo da margem: quem desenha a beira e o relevo
    mesh("agua_marina", np.c_[q, np.full(len(q), nivel+.10)], f[cel], M["agua"], uvf(q)); print("agua: celulas", int(cel.sum()))


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True); n = 1024; a = np.zeros((n, n))
    for f, amp in ((450, 1), (60, .5), (5, .5)): r = np.hypot(np.fft.fftfreq(n)[:, None], np.fft.rfftfreq(n)[None])*n; x = np.fft.irfft2(np.fft.rfft2(rng.standard_normal((n, n)))*np.exp(-(r/f)**2), (n, n)); a += amp*x/x.std()
    a = .265+.022*a; asp = image("stp_asphalt", np.dstack([a*1.03, a, a*.97])); rw = np.zeros((16, 64, 3)); rw[:, :32] = (.62, .035, .03); rw[:, 32:] = (.76, .75, .72); rw = np.kron(rw, np.ones((8, 8, 1))); rw *= 1-.35*np.clip(rng.random((128, 512, 1))*1.6-.7, 0, 1)
    mu = np.ones((128, 512, 3))*(.70, .69, .66); mu *= (.93+.07*rng.random((128, 512, 1))); mu[:, 250:254] *= .45; mu[:, 508:] *= .45; mu[:14] *= .72                         # bloco de concreto de ~3,6 m
    fx = np.ones((128, 512, 3))*(.78, .06, .05); fx[:, 256:] = (.88, .87, .84); fx[:, 250:254] *= .5; fx[:, 508:] *= .5; fx[:16] *= .7
    def fachada(par, vid, x0, x1, y0, y1, varanda, div):               # modulo de 4,2 x 3,4 m em 128 pontos; quatro por quatro para nao repetir igual
        f = np.ones((512, 512, 3))*par; f *= (1-.10*np.clip(B.smooth2(rng.standard_normal((512, 512)), 9.)*9, 0, 1))[..., None]; g_ = np.linspace(0, 1, 128)[:, None, None]
        for a in range(4):
            for b in range(4):
                m = f[a*128:a*128+128, b*128:b*128+128]; v = np.array(vid)*(.55+.9*g_)*rng.uniform(.75, 1.3); v = np.broadcast_to(v, (128, 128, 3)).copy(); ct = rng.random()
                if ct < .45: v[int(y1-(y1-y0)*rng.uniform(.25, .9)):y1] = np.array((.62, .58, .50))*rng.uniform(.45, .9)
                m[y0:y1, x0:x1] = v[y0:y1, x0:x1]
                for d_ in range(1, div): x_ = x0+(x1-x0)*d_//div; m[y0:y1, x_-2:x_+2] = np.array(par)*.55
                m[y0-5:y0, x0-3:x1+3] *= 1.12; m[y1:y1+4, x0-2:x1+2] *= .55; m[:5] *= .72
                if varanda: m[4:16] = np.array(par)*.92; m[16:44, 4:124] = m[16:44, 4:124]*.55+np.array((.35, .42, .45))*.45; m[y1-10:y1] *= .55
        return np.clip(f, 0, 1)
    FAC = (fachada((.80, .77, .71), (.10, .16, .20), 18, 110, 36, 104, False, 2), fachada((.60, .34, .24), (.08, .11, .14), 34, 94, 34, 98, False, 2), fachada((.62, .68, .72), (.16, .27, .34), 4, 124, 14, 122, False, 3), fachada((.88, .84, .76), (.12, .20, .25), 10, 118, 16, 110, True, 3)); fa = FAC[0]
    xx, yy = np.meshgrid(np.arange(256), np.arange(256)); fw = ((xx+yy) % 32 < 2) | ((xx-yy) % 32 < 2) | (yy % 128 < 4) | (xx < 5); fe = np.zeros((256, 256, 4)); fe[..., :3] = .50; fe[..., 3] = fw*.85
    lf = np.zeros((256, 256, 4)); lf[..., :3] = (.13, .20, .07); yy, xx = np.mgrid[:256, :256]
    for _ in range(1100): q_ = 108*np.sqrt(rng.random()); b = rng.uniform(0, 6.28); cx, cy = 128+q_*np.cos(b), 128+q_*np.sin(b); m = ((xx-cx)/rng.uniform(3, 6))**2+((yy-cy)/rng.uniform(2, 4))**2 < 1; lf[m] = (*(np.array((.15, .24, .08))*rng.uniform(.6, 1.5)), 1)
    pm = np.zeros((128, 128, 4)); yy, xx = np.mgrid[:128, :128]; pm[..., :3] = (.17, .25, .08); pm[..., 3] = ((np.abs(xx-63.5) < 3) | (((yy*1.0+np.abs(xx-63.5)*.8) % 11) < 6.5)); pm[..., :3] *= (.8+.4*rng.random((128, 1, 1)))
    im, C3 = foto(); cr = bpy.data.images.load(os.path.join(R, "game/models/ims_crowd.png"))
    M = {"asphalt": mat("asphalt", rough=.88, tex=asp), "apron": mat("apron", (.9, .9, .9), .9, tex=asp), "foto": mat("foto", rough=.95, tex=im), "kerb": mat("kerb", rough=.6, tex=image("stp_kerb", rw)), "muro": mat("muro", rough=.85, tex=image("stp_muro", mu)), "faixa_muro": mat("faixa_muro", rough=.6, tex=image("stp_faixa", fx)),
         "fachada": mat("fachada", rough=.6, tex=image("stp_fachada", fa)), "teto": mat("teto", (.24, .235, .225), .9), "fence": mat("fence", rough=.6, tex=image("stp_fence", fe), alpha=True), "steel": mat("steel", (.45, .46, .48), .45, .6), "line": mat("line", (.86, .86, .84), .6), "amarela": mat("line_amarela", (.50, .31, .035), .7),
         "leaf": mat("leaf", rough=.9, tex=image("stp_folha", lf), alpha=True), "trunk": mat("trunk", (.22, .16, .11), .95), "crowd": mat("crowd", rough=.9, tex=cr), "azul": mat("azul", (.13, .34, .55), .5), "palma": mat("leaf", rough=.8, tex=image("stp_palma", pm), alpha=True), "vidro": mat("vidro", (.10, .20, .26), .08, .3), "cru": mat("cru", (.55, .54, .51), .85), "grass": mat("grass", (.2, .3, .1), .95), "agua": mat("agua", (.015, .06, .07), .08), "alum": mat("alum", (.27, .275, .28), .55, .3), "dark": mat("dark", (.03, .03, .035), .5)}
    fr = np.linspace(-1, 1, 13); ribbon("road", [HWv*f for f in fr], 0, M["asphalt"], (12, 12), line=True)
    kl, kr = KB[:, 1] > .003, KB[:, 0] > .003; u = np.array([0, .1, .2, .35, .5, .65, .8, .9, 1]); sm = lambda x: np.clip(x, 0, 1)**2*(3-2*np.clip(x, 0, 1)); pf = sm(u/.35)*sm((1-u)/.35)
    for e, sg in ((0, -1), (1, 1)): o = u if sg > 0 else u[::-1]; ribbon(f"kerb{e}", [sg*(HWv+KB[:, 2+e]*x) for x in o], KB[:, e:e+1]*pf[None]+.012, M["kerb"], (4, 4), KB[:, e] > .003)
    verge("ap_l", 1, HWv, HWv+GL, M["apron"], .004); verge("ap_r", -1, HWv, HWv+GR, M["apron"], .004); grl = HWv+GL < WL-.3; grr = HWv+GR < WR-.3; verge("gr_l", 1, np.minimum(HWv+GL, WL), WL, M["grass"], .0, grl); verge("gr_r", -1, np.minimum(HWv+GR, WR), WR, M["grass"], .0, grr)
    # muros de concreto e alambrado dos dois lados; vermelho e branco por fora das curvas
    cur = np.zeros((N, 2), bool); LADO_C = {"T1": 1, "T2": 0, "T3": 1, "T4": 1, "T5": 0, "T7": 1, "T8": 1, "T9": 1, "T10": 0, "T11": 1, "T12": 0, "T13": 1, "T14": 1}
    for c, e in LADO_C.items(): dd = (S-CT[c]+L/2) % L-L/2; cur[(dd > -28) & (dd < 30), e] = True
    # Barreiras de pneu na frente do muro de fora: T2 e T4 citadas em analises da pista; as outras pelo recuo, no ponto onde o carro chega reto (E)
    ty = np.zeros((64, 256, 3)); yy, xx = np.mgrid[:64, :256]; ty[:] = (.045, .045, .05); ty[:, 128:] = (.70, .70, .68); ty *= (.45+.55*np.abs(np.sin(xx/32*np.pi)))[..., None]*(.55+.45*np.abs(np.sin(yy/16*np.pi)))[..., None]; M["pneus"] = mat("pneus", rough=.9, tex=image("stp_pneus", ty))
    for c, e, a_, b_ in B.PNEUS:
        x_ = (S-CT[c]+L/2) % L-L/2; m_ = (x_ > a_) & (x_ < b_); sg = 1 if e else -1; W_ = WL if e else WR; f_ = sg*(W_-.75); wall(f"pneu_{c}", f_, -.05, .98, M["pneus"], (4, 1), m_); ribbon(f"pneut_{c}", sorted([f_, sg*(W_-.02)], key=lambda v: v[0]), .98, M["pneus"], (4, 2), m_)
        for i in (np.flatnonzero(m_)[0], np.flatnonzero(m_)[-1]): V, F = [], []; box(V, F, P[i]+NN[i]*sg*(W_[i]-.38), T[i], .5, .74, float(h_at(np.array([i]), np.array([sg*W_[i]]))[0])-.05, float(h_at(np.array([i]), np.array([sg*W_[i]]))[0])+.98); mesh(f"pneuf_{c}{i}", V, F, M["dark"])
    for e, sg, W_ in ((0, -1, WR), (1, 1, WL)):
        for nm, mk, mt in (("m", ~cur[:, e], "muro"), ("v", cur[:, e], "faixa_muro")):
            m2 = np.any([np.roll(mk, o) for o in (0, 1)], 0) & (True if e else ~SM); wall(f"{nm}{e}", sg*W_, -.3, 1.02, M[mt], (7.2, 1.32), m2); wall(f"{nm}c{e}", sg*(W_+.6), -.3, 1.02, M[mt], (7.2, 1.32), m2); ribbon(f"{nm}t{e}", sorted([sg*W_, sg*(W_+.6)], key=lambda v: v[0]), 1.02, M["muro"], mask=m2)
        wall(f"al{e}", sg*(W_+.35), 1.0, 4.2, M["fence"], (1.4, 1.4), None if e else ~SM); V, F = [], []
        for i in range(0, N, 4):
            if not e and SM[i]: continue
            c = P[i]+NN[i]*sg*(W_[i]+.38); z = float(h_at(np.array([i]), np.array([sg*W_[i]]))[0]); box(V, F, c, T[i], .07, .07, z, z+4.25)
        mesh(f"postes{e}", V, F, M["steel"])
    # chao com a foto aerea: grade de 3 m (12 m longe), abaixada sob a pista; de perto do muro ate 7 m para fora, faixa casada com a pista
    verge("cal_l", 1, WL+.5, np.minimum(WL+7, np.minimum(35.5, FAR[:, 1])), M["foto"], .0, foto_=True); verge("cal_r", -1, WR+.5, np.maximum(WR+.5, np.minimum(WR+7, np.minimum(35.5, FAR[:, 0]))), M["foto"], .0, mask=~SM, foto_=True)
    x = np.arange(X0+1.5, X0+LADO-1, 3.)-ORG[0]; y = np.arange(Y0+1.5, Y0+LADO-1, 3.)-ORG[1]; Xg, Yg = np.meshgrid(x, y); q = np.c_[Xg.ravel(), Yg.ravel()]; k, lat, r = near(q); lim = np.where(lat > 0, WL[k], WR[k]); z = np.where(r < 35.5, h_at(k, np.clip(lat, -35.9, 35.9)), ground(*q.T)); z -= np.where(r < lim+3.5, .45, np.where(r < lim+7, .10, 0)); ib = np.concatenate([((q[a_:a_+4000, None]-PB[None, ::3])**2).sum(2).argmin(1)*3 for a_ in range(0, len(q), 4000)]); lb = ((q-PB[ib])*NB[ib]).sum(1); perto = (np.hypot(*(q-PB[ib]).T) < 24) & (lb > -BX["hr"][ib]-4) & (lb < 8); z = np.where(perto, np.minimum(z, zb(ib, lb)-.4), z); mesh("chao", np.c_[q, z], faces(len(y), len(x))[:, ::-1], M["foto"], uvf(q), True)
    zc = float(np.median(z)); o = 9000.; a0, a1, b0, b1 = X0-ORG[0]+1.5, X0+LADO-ORG[0]-1.5, Y0-ORG[1]+1.5, Y0+LADO-ORG[1]-1.5; V = [(-o, -o, zc-2), (o, -o, zc-2), (o, o, zc-2), (-o, o, zc-2)]; mesh("mar", V, [(0, 1, 2, 3)], M["agua"]); mesh("cidade", [(-o, -o, zc-.6), (a0+2, -o, zc-.6), (a0+2, o, zc-.6), (-o, o, zc-.6), (a0, -o, zc-.6), (a1+500, -o, zc-.6), (a1+500, b0+2, zc-.6), (a0, b0+2, zc-.6)], [(0, 1, 2, 3), (4, 5, 6, 7)], M["teto"])
    # predios: contorno do OSM, altura por etiqueta ou andares; sem etiqueta, pela area
    TONS = ((1, 1, 1), (.80, .62, .50), (.72, .78, .82), (.95, .86, .70)); PR = [([], [], []) for _ in TONS]; RV, RF = [], []; nb = 0
    def tipo(tg, ar, k): h_ = float("".join(c for c in str(tg.get("height", 0)) if c in "0123456789.") or 0); return (2, 3)[k % 2] if h_ > 34 or tg.get("building") in ("hotel", "apartments") else 0 if abs(ar) > 3000 else (0, 1, 3)[k % 3]
    for g, tg in osm():
        if "building" not in tg or len(g) < 4: continue
        p = g[:-1] if np.allclose(g[0], g[-1]) else g; ar = .5*np.sum(p[:, 0]*np.roll(p[:, 1], -1)-np.roll(p[:, 0], -1)*p[:, 1]); p = p if ar > 0 else p[::-1]; m = len(p); V, F, U = PR[tipo(tg, ar, int(abs(p[0]).sum()))]
        kk, la, rr = near(np.linspace(p, np.roll(p, -1, 0), 6).reshape(-1, 2)); lm = np.where(la > 0, WL[kk], WR[kk])
        if (rr < lm+1).any() or np.hypot(*p.mean(0)) > 1500: continue
        num = lambda s: float("".join(c for c in str(s).split(";")[0] if c in "0123456789.") or 0); h = num(tg.get("height", 0)) or num(tg.get("building:levels", 0))*3.4 or (5 if abs(ar) < 400 else 9 if abs(ar) < 1500 else 13); z = surf(p).min()-.5; H = np.round(h/3.4)*3.4; s = np.r_[0, np.cumsum(np.hypot(*(np.roll(p, -1, 0)-p).T))]/4.2
        for i in range(m): j = (i+1) % m; o_ = len(V); V += [(*p[i], z), (*p[j], z), (*p[j], z+h+.5), (*p[i], z+h+.5)]; U += [(s[i]/4, 0), (s[i+1]/4, 0), (s[i+1]/4, H/13.6), (s[i]/4, H/13.6)]; F.append((o_, o_+1, o_+2, o_+3))
        DAL = "Dal" in tg.get("name", "") and "Museum" in tg.get("name", "")
        if DAL:                                                      # museu Dali: caixa de concreto liso com a bolha de vidro
            del V[-4*m:], U[-4*m:], F[-m:]; dz_ = p.mean(0); DV, DF = [], []
            for i in range(m): j = (i+1) % m; o2 = len(DV); DV += [(*p[i], z), (*p[j], z), (*p[j], z+18), (*p[i], z+18)]; DF.append((o2, o2+1, o2+2, o2+3))
            mesh("dali", DV, DF, M["cru"]); h = 17.5; k0 = near(dz_[None])[0][0]; dir_ = (P[k0]-dz_)/np.hypot(*(P[k0]-dz_)); al_ = ((p-dz_)@dir_).max(); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=1, location=(*(dz_+dir_*(al_-3)), z+9.5)); b_ = bpy.context.object; b_.name = "dali_vidro"; b_.scale = (9, 9, 12); b_.data.materials.append(M["vidro"])
        o_ = len(RV); RV += [(*v, z+h+.5) for v in p]; RF.append(list(range(o_, o_+m))); nb += 1
    for i, (V, F, U) in enumerate(PR): mesh(f"predios{i}", V, F, mat(f"fachada{i}", rough=.6, tex=image(f"stp_fachada{i}", FAC[i])), U)
    me = bpy.data.meshes.new("tetos"); me.from_pydata([tuple(map(float, v)) for v in RV], [], RF); me.materials.append(M["teto"]); bpy.context.collection.objects.link(bpy.data.objects.new("tetos", me))
    # predio azul dos boxes (contorno medido na foto) e arquibancadas
    lc = lambda px, py: np.array([750+px*.3-ORG[0], 1300-py*.3-ORG[1]]); c = [lc(*p) for p in ((1285, 3015), (1335, 3090), (1955, 2770), (1900, 2700))]; z = float(surf(np.array(c)).mean()); V, F = [], []; ax = (c[2]-c[1])/np.hypot(*(c[2]-c[1])); lg = np.hypot(*(c[2]-c[1])); ct = sum(c)/4
    for i in np.arange(-lg/2+2, lg/2, 9.): [box(V, F, ct+ax*i+np.array([-ax[1], ax[0]])*w, ax, .35, .35, z-.5, z+7) for w in (-11.5, 11.5)]
    mesh("box_col", V, F, M["steel"]); V, F = [], []; box(V, F, ct, ax, lg, 25, z+7, z+7.5); mesh("box_teto", V, F, M["azul"]); V, F = [], []; box(V, F, ct, ax, lg, 23, z+3.3, z+3.6); mesh("box_piso", V, F, M["teto"])
    def arq(nome, s0, s1, sg, gap=3., base=None):
        idx = np.arange(int(s0/DS), int(s1/DS)) % N; W_ = WL if sg > 0 else WR; V, F, U = [], [], []; nd = 11
        for a_ in range(nd):
            w0 = (W_[idx].max() if base is None else base)+gap; l0, l1 = w0+a_*.85, w0+(a_+1)*.85; zb = h_at(idx, np.full(len(idx), sg*min(27., l0)))+1.2+a_*.42; o_ = len(V)
            for i, zz in zip(idx, zb): p0, p1 = P[i]+NN[i]*sg*l0, P[i]+NN[i]*sg*l1; V += [(*p0, zz-.42), (*p0, zz), (*p1, zz)]
            m = len(idx); ss_ = np.arange(m)*DS; U += [v for q_ in ss_ for v in ((q_/12, a_*.09), (q_/12, a_*.09+.05), (q_/12, a_*.09+.09))]
            for i in range(m-1): b = o_+i*3; f = [(b, b+3, b+4, b+1), (b+1, b+4, b+5, b+2)]; F += f if sg < 0 else [t_[::-1] for t_ in f]
        # publico sentado de verdade em cada degrau, blocos mais cheios e mais vazios; estrutura metalica atras (lotacao sorteada)
        for a_ in range(nd):
            l0 = (W_[idx].max() if base is None else base)+gap+a_*.85; gr_ = rp.random(60); u_ = .8
            while u_ < len(idx)*DS-1:
                q_ = int(u_/DS)
                if (u_ % 14) > 1.3 and rp.random() < .22+.62*gr_[int(u_/14)*3 % 60]: sn = rp.random() < .72; p_ = P[idx[q_]]+NN[idx[q_]]*sg*(l0+(.12 if sn else .5)); d_ = P[idx[q_]]-p_; GP.append((*p_[:1], float(V[(a_*len(idx)+q_)*3+1][2])-(.40 if sn else 0), -p_[1], np.arctan2(-d_[0], d_[1])+rp.normal(0, .22), int(rp.choice((3, 4))) if sn else int(rp.choice((0, 1, 2), p=(.45, .2, .35))), rp.random()))
                u_ += rp.uniform(.66, 1.1)
        BV, BF = [], []; lt_ = (W_[idx].max() if base is None else base)+gap+nd*.85
        for i in range(0, len(idx), 3):
            zt_ = V[((nd-1)*len(idx)+i)*3+1][2]; q0 = P[idx[i]]+NN[idx[i]]*sg*(lt_+.05); zg = float(surf(q0[None])[0]); box(BV, BF, q0, T[idx[i]], .10, .10, zg-.5, zt_+1.1)
            for f_ in (.25, .5, .75): q1 = P[idx[i]]+NN[idx[i]]*sg*(lt_-nd*.85*f_); box(BV, BF, q1, T[idx[i]], .08, .08, zg-.5, zt_-.42*nd*f_-.45)
        mesh(nome+"_ferro", BV, BF, M["steel"]); mesh(nome, V, F, M["alum"], U)
    GP = []; rp = np.random.default_rng(31)
    c_ = CT; arq("arq_reta", L-420, L-300, -1, base=57.); arq("arq_reta2", L-120, L+60, -1, base=57.);      # atras da pista de box
    arq("arq_t4", c_["T4"]-120, c_["T4"]-35, -1); arq("arq_t10", c_["T10"]+45, c_["T10"]+170, -1); arq("arq_t9", c_["T9"]+260, c_["T9"]+330, -1)
    # arvores onde a foto mostra copa (verde escuro)
    g8 = C3[:4000, :4000].reshape(500, 8, 500, 8, 3).mean((1, 3)); g8 = (g8/.8)**(1/1.45); lum = g8.mean(2); veg = (g8[..., 1] > g8[..., 0]*1.02) & (g8[..., 1] > g8[..., 2]*1.12) & (lum > .12) & (lum < .36); jj, ii = np.nonzero(veg); q = np.c_[X0+(ii+.5)*2.4, Y0+(jj+.5)*2.4]-ORG[:2]; q = q[ground(*q.T) > .45]; q = q[rng.permutation(len(q))]; k, lat, r = near(q); lim = np.where(lat > 0, WL[k], WR[k]); q = q[(r > lim+3.2)]; keep = []
    cell = {}
    for p in q:
        c = tuple((p//6.5).astype(int))
        if any(np.hypot(*(p-o_)) < 6.5 for dx in (-1, 0, 1) for dy in (-1, 0, 1) for o_ in cell.get((c[0]+dx, c[1]+dy), [])): continue
        cell.setdefault(c, []).append(p); keep.append(p)
        if len(keep) >= 1500: break
    q = np.array(keep); pal = rng.random(len(q)) < np.where(near(q)[2] < 60, .7, .35); palmeiras(q[pal], M); q = q[~pal]; boxes(M); z = surf(q); V, F, U, O, TV, TF = [], [], [], [], [], []
    for (x, y), h0 in ():
        H = rng.uniform(6, 11); m = 9; a = rng.uniform(0, 6.28, m); rr = H*.28*np.sqrt(rng.random(m)); cen = np.c_[x+rr*np.cos(a), y+rr*np.sin(a), h0+H*rng.uniform(.5, .9, m)]; sz = H*.26; yaw = rng.uniform(0, 3.14, m); e1 = np.c_[np.cos(yaw), np.sin(yaw), rng.uniform(-.3, .3, m)]*sz; e2 = np.c_[rng.uniform(-.5, .5, (m, 2)), np.ones(m)]*sz*.8
        v = np.stack([cen-e1-e2, cen+e1-e2, cen+e1+e2, cen-e1+e2], 1).reshape(-1, 3); o_ = v-[x, y, h0+H*.45]; O.append(o_/np.linalg.norm(o_, axis=1)[:, None]); V.append(v); U.append(np.tile([(0, 0), (1, 0), (1, 1), (0, 1)], (m, 1))); t = len(TV); TV += [(x+w*np.cos(b), y+w*np.sin(b), h0+zz) for zz, w in ((-.4, .2), (H*.7, .1)) for b in (0, 1.57, 3.14, 4.71)]; TF += [(t+i, t+(i+1) % 4, t+4+(i+1) % 4, t+4+i) for i in range(4)]
    np.c_[q[:, 0], z, -q[:, 1], rng.uniform(0, 6.28, len(q)), rng.uniform(.62, 1.05, len(q)), rng.choice((3, 4), len(q))].astype("<f4").tofile(os.path.join(R, "game/data/mato_stp.bin"))      # copas: mesmas plantas modeladas de Taruma
    vida(M, C3, GP, rp)
    # pinturas: linhas da pista do aeroporto, amarela dupla das ruas, chegada, grid; portico
    ye = np.zeros(N, bool)
    for a_, b_ in ((c_["T3"]+25, c_["T4"]-22), (c_["T9"]+25, c_["T10"]-25)): ye |= (S > a_) & (S < b_)
    for l in (-.18, .07): ribbon("amarela%d" % (l > 0), [np.full(N, l), np.full(N, l+.11)], .010, M["amarela"], mask=ye)
    # pinturas da pista 7/25, medidas em foto retificada: u = metros ao longo (0 na cabeceira), v = metros do eixo dela
    o0 = np.array([750+1035*.3, 1300-3440*.3])-ORG[:2]; du = np.array([1, .516]); du /= np.hypot(*du); dv = np.array([-du[1], du[0]]); PV, PF = [], []
    def poli(q4):                                                    # quadrilatero (u, v) dividido para acompanhar o chao
        a_, b_, c4, d4 = (np.array(x_, float) for x_ in q4); nu = max(2, int(max(abs(b_-a_).max(), abs(c4-d4).max())/3)+1); f_ = np.linspace(0, 1, nu)[:, None]; e0, e1 = a_+(b_-a_)*f_, d4+(c4-d4)*f_
        g_ = np.stack([e0, e1], 1).reshape(-1, 2); w_ = o0+du*g_[:, :1]+dv*(g_[:, 1:]-.45-.0027*g_[:, :1]); o_ = len(PV); PV.extend(np.c_[w_, surf(w_)+.014].tolist())
        for i in range(nu-1): t_ = (o_+2*i, o_+2*i+2, o_+2*i+3, o_+2*i+1); p_ = [np.array(PV[k_][:2]) for k_ in t_]; cz = np.cross(np.r_[p_[1]-p_[0], 0], np.r_[p_[2]-p_[0], 0])[2]; PF.append(t_ if cz > 0 else t_[::-1])
    ret = lambda u0, u1, v0, v1: poli(((u0, v0), (u1, v0), (u1, v1), (u0, v1)))
    for v_ in (-10.85, 10.85): ret(-150, 760, v_-.45, v_+.45)
    ret(-26.8, -23.8, -10.8, 10.8); [ret(-20.6, 25, s_*v_-.9, s_*v_+.9) for v_ in (2.6, 5.9, 9.2) for s_ in (-1, 1)]
    ret(52.4, 55.6, -3.2, 3.4); poli(((37.4, 2.7), (55.6, -2.0), (54.0, -3.2), (37.4, 1.2)))
    for a_, b_ in [(67.8+61*i, 104.3+61*i) for i in range(6)]+[(425.4, 449.6)]+[(466+61*i, 502.5+61*i) for i in range(5)]: ret(a_, b_, -.5, .5)
    for u_, v_ in ((-42, 7.6), (-42, 0), (-42, -7.7), (-65, 0)): [poli(((u_, v_+s_*1.9), (u_+13, v_+s_*.35), (u_+13, v_-s_*.35), (u_, v_+s_*1.1))) for s_ in (-1, 1)]
    ret(-87.8, -64, -.35, .35); mesh("pista_aviao", PV, PF, M["line"]); V, F = [], []; w0 = float(HWv[0])
    def patch(s, l0, l1, w): i = int(s/DS) % N; c = lambda l, u: (*(P[i]+NN[i]*l+T[i]*u), float(h_at(np.array([i]), np.array([l]))[0])+.013); o_ = len(V); V.extend([c(l0, 0), c(l0, w), c(l1, w), c(l1, 0)]); F.append((o_, o_+1, o_+2, o_+3))
    for a_ in np.arange(-w0+.3, w0-.4, 1.): patch(0, a_, min(a_+1, w0-.3), .6)
    for i in range(27): c = -2.6 if i % 2 else 2.6; s = L-8-i*8; patch(s, c-1.1, c+1.1, .14); patch(s-1.2, c-1.1, c-.98, 1.2); patch(s-1.2, c+.98, c+1.1, 1.2)
    mesh("paint", V, F, M["line"]); V, F, D, E_ = [], [], [], []; z0 = float(h_at(np.array([0]), np.array([0.]))[0]); wl, wr = float(WL[0])+.9, float(WR[0])+.9
    for l in (-wr, wl): box(V, F, P[0]+NN[0]*l, T[0], .5, .5, z0-1, z0+7.4)
    box(V, F, P[0]+NN[0]*(wl-wr)/2, T[0], .6, wl+wr, z0+7., z0+7.5); box(D, E_, P[0]-T[0]*.4, T[0], .2, 16, z0+5.7, z0+7.9); mesh("gantry", V, F, M["steel"]); mesh("gantry_sign", D, E_, M["dark"])
    out = os.path.join(R, "game/models/stpete.glb"); bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", export_apply=True, export_image_format="AUTO"); print("STPETE predios", nb, "arvores", len(q), "tris", sum(len(p.vertices)-2 for o in bpy.data.objects for p in o.data.polygons), "MB", round(os.path.getsize(out)/1e6, 1))


main()
