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


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True); n = 1024; a = np.zeros((n, n))
    for f, amp in ((450, 1), (60, .5), (5, .5)): r = np.hypot(np.fft.fftfreq(n)[:, None], np.fft.rfftfreq(n)[None])*n; x = np.fft.irfft2(np.fft.rfft2(rng.standard_normal((n, n)))*np.exp(-(r/f)**2), (n, n)); a += amp*x/x.std()
    a = .265+.022*a; asp = image("stp_asphalt", np.dstack([a*1.03, a, a*.97])); rw = np.zeros((16, 64, 3)); rw[:, :32] = (.62, .035, .03); rw[:, 32:] = (.76, .75, .72); rw = np.kron(rw, np.ones((8, 8, 1))); rw *= 1-.35*np.clip(rng.random((128, 512, 1))*1.6-.7, 0, 1)
    mu = np.ones((128, 512, 3))*(.70, .69, .66); mu *= (.93+.07*rng.random((128, 512, 1))); mu[:, 250:254] *= .45; mu[:, 508:] *= .45; mu[:14] *= .72                         # bloco de concreto de ~3,6 m
    fx = np.ones((128, 512, 3))*(.78, .06, .05); fx[:, 256:] = (.88, .87, .84); fx[:, 250:254] *= .5; fx[:, 508:] *= .5; fx[:16] *= .7
    fa = np.ones((128, 128, 3))*(.80, .77, .71); fa[34:100, 18:110] = (.10, .16, .20); fa[34:100, 62:66] = (.72, .70, .66); fa[:6] *= .86
    xx, yy = np.meshgrid(np.arange(256), np.arange(256)); fw = ((xx+yy) % 32 < 2) | ((xx-yy) % 32 < 2) | (yy % 128 < 4) | (xx < 5); fe = np.zeros((256, 256, 4)); fe[..., :3] = .50; fe[..., 3] = fw*.85
    lf = np.zeros((256, 256, 4)); lf[..., :3] = (.13, .20, .07); yy, xx = np.mgrid[:256, :256]
    for _ in range(1100): q_ = 108*np.sqrt(rng.random()); b = rng.uniform(0, 6.28); cx, cy = 128+q_*np.cos(b), 128+q_*np.sin(b); m = ((xx-cx)/rng.uniform(3, 6))**2+((yy-cy)/rng.uniform(2, 4))**2 < 1; lf[m] = (*(np.array((.15, .24, .08))*rng.uniform(.6, 1.5)), 1)
    pm = np.zeros((128, 128, 4)); yy, xx = np.mgrid[:128, :128]; pm[..., :3] = (.17, .25, .08); pm[..., 3] = ((np.abs(xx-63.5) < 3) | (((yy*1.0+np.abs(xx-63.5)*.8) % 11) < 6.5)); pm[..., :3] *= (.8+.4*rng.random((128, 1, 1)))
    im, C3 = foto(); cr = bpy.data.images.load(os.path.join(R, "game/models/ims_crowd.png"))
    M = {"asphalt": mat("asphalt", rough=.88, tex=asp), "apron": mat("apron", (.9, .9, .9), .9, tex=asp), "foto": mat("foto", rough=.95, tex=im), "kerb": mat("kerb", rough=.6, tex=image("stp_kerb", rw)), "muro": mat("muro", rough=.85, tex=image("stp_muro", mu)), "faixa_muro": mat("faixa_muro", rough=.6, tex=image("stp_faixa", fx)),
         "fachada": mat("fachada", rough=.6, tex=image("stp_fachada", fa)), "teto": mat("teto", (.36, .355, .34), .9), "fence": mat("fence", rough=.6, tex=image("stp_fence", fe), alpha=True), "steel": mat("steel", (.45, .46, .48), .45, .6), "line": mat("line", (.86, .86, .84), .6), "amarela": mat("line_amarela", (.75, .50, .05), .6),
         "leaf": mat("leaf", rough=.9, tex=image("stp_folha", lf), alpha=True), "trunk": mat("trunk", (.22, .16, .11), .95), "crowd": mat("crowd", rough=.9, tex=cr), "azul": mat("azul", (.13, .34, .55), .5), "palma": mat("leaf", rough=.8, tex=image("stp_palma", pm), alpha=True), "vidro": mat("vidro", (.10, .20, .26), .08, .3), "cru": mat("cru", (.55, .54, .51), .85), "grass": mat("grass", (.2, .3, .1), .95), "agua": mat("agua", (.015, .06, .07), .08), "dark": mat("dark", (.03, .03, .035), .5)}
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
    for g, tg in osm():
        if "building" not in tg or len(g) < 4: continue
        p = g[:-1] if np.allclose(g[0], g[-1]) else g; ar = .5*np.sum(p[:, 0]*np.roll(p[:, 1], -1)-np.roll(p[:, 0], -1)*p[:, 1]); p = p if ar > 0 else p[::-1]; m = len(p); V, F, U = PR[int(abs(p[0]).sum()) % len(TONS)]
        kk, la, rr = near(np.linspace(p, np.roll(p, -1, 0), 6).reshape(-1, 2)); lm = np.where(la > 0, WL[kk], WR[kk])
        if (rr < lm+1).any() or np.hypot(*p.mean(0)) > 1500: continue
        num = lambda s: float("".join(c for c in str(s).split(";")[0] if c in "0123456789.") or 0); h = num(tg.get("height", 0)) or num(tg.get("building:levels", 0))*3.4 or (5 if abs(ar) < 400 else 9 if abs(ar) < 1500 else 13); z = surf(p).min()-.5; H = np.round(h/3.4)*3.4; s = np.r_[0, np.cumsum(np.hypot(*(np.roll(p, -1, 0)-p).T))]/4.2
        for i in range(m): j = (i+1) % m; o_ = len(V); V += [(*p[i], z), (*p[j], z), (*p[j], z+h+.5), (*p[i], z+h+.5)]; U += [(s[i], 0), (s[i+1], 0), (s[i+1], H/3.4), (s[i], H/3.4)]; F.append((o_, o_+1, o_+2, o_+3))
        DAL = "Dal" in tg.get("name", "") and "Museum" in tg.get("name", "")
        if DAL:                                                      # museu Dali: caixa de concreto liso com a bolha de vidro
            del V[-4*m:], U[-4*m:], F[-m:]; dz_ = p.mean(0); DV, DF = [], []
            for i in range(m): j = (i+1) % m; o2 = len(DV); DV += [(*p[i], z), (*p[j], z), (*p[j], z+18), (*p[i], z+18)]; DF.append((o2, o2+1, o2+2, o2+3))
            mesh("dali", DV, DF, M["cru"]); h = 17.5; k0 = near(dz_[None])[0][0]; dir_ = (P[k0]-dz_)/np.hypot(*(P[k0]-dz_)); al_ = ((p-dz_)@dir_).max(); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=1, location=(*(dz_+dir_*(al_-3)), z+9.5)); b_ = bpy.context.object; b_.name = "dali_vidro"; b_.scale = (9, 9, 12); b_.data.materials.append(M["vidro"])
        o_ = len(RV); RV += [(*v, z+h+.5) for v in p]; RF.append(list(range(o_, o_+m))); nb += 1
    for i, (V, F, U) in enumerate(PR): mesh(f"predios{i}", V, F, mat(f"fachada{i}", rough=.6, tex=image(f"stp_fachada{i}", fa*np.array(TONS[i]))), U)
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
        mesh(nome, V, F, M["crowd"], U)
    c_ = CT; arq("arq_reta", L-420, L-300, -1, base=57.); arq("arq_reta2", L-120, L+60, -1, base=57.);      # atras da pista de box
    arq("arq_t4", c_["T4"]-120, c_["T4"]-35, -1); arq("arq_t10", c_["T10"]+45, c_["T10"]+170, -1); arq("arq_t9", c_["T9"]+260, c_["T9"]+330, -1)
    # arvores onde a foto mostra copa (verde escuro)
    g8 = C3[:4000, :4000].reshape(500, 8, 500, 8, 3).mean((1, 3)); g8 = (g8/.8)**(1/1.45); lum = g8.mean(2); veg = (g8[..., 1] > g8[..., 0]*1.02) & (g8[..., 1] > g8[..., 2]*1.12) & (lum > .12) & (lum < .36); jj, ii = np.nonzero(veg); q = np.c_[X0+(ii+.5)*2.4, Y0+(jj+.5)*2.4]-ORG[:2]; q = q[rng.permutation(len(q))]; k, lat, r = near(q); lim = np.where(lat > 0, WL[k], WR[k]); q = q[(r > lim+3.2)]; keep = []
    cell = {}
    for p in q:
        c = tuple((p//6.5).astype(int))
        if any(np.hypot(*(p-o_)) < 6.5 for dx in (-1, 0, 1) for dy in (-1, 0, 1) for o_ in cell.get((c[0]+dx, c[1]+dy), [])): continue
        cell.setdefault(c, []).append(p); keep.append(p)
        if len(keep) >= 1500: break
    q = np.array(keep); pal = rng.random(len(q)) < np.where(near(q)[2] < 60, .7, .35); palmeiras(q[pal], M); q = q[~pal]; boxes(M); z = surf(q); V, F, U, O, TV, TF = [], [], [], [], [], []
    for (x, y), h0 in zip(q, z):
        H = rng.uniform(6, 11); m = 9; a = rng.uniform(0, 6.28, m); rr = H*.28*np.sqrt(rng.random(m)); cen = np.c_[x+rr*np.cos(a), y+rr*np.sin(a), h0+H*rng.uniform(.5, .9, m)]; sz = H*.26; yaw = rng.uniform(0, 3.14, m); e1 = np.c_[np.cos(yaw), np.sin(yaw), rng.uniform(-.3, .3, m)]*sz; e2 = np.c_[rng.uniform(-.5, .5, (m, 2)), np.ones(m)]*sz*.8
        v = np.stack([cen-e1-e2, cen+e1-e2, cen+e1+e2, cen-e1+e2], 1).reshape(-1, 3); o_ = v-[x, y, h0+H*.45]; O.append(o_/np.linalg.norm(o_, axis=1)[:, None]); V.append(v); U.append(np.tile([(0, 0), (1, 0), (1, 1), (0, 1)], (m, 1))); t = len(TV); TV += [(x+w*np.cos(b), y+w*np.sin(b), h0+zz) for zz, w in ((-.4, .2), (H*.7, .1)) for b in (0, 1.57, 3.14, 4.71)]; TF += [(t+i, t+(i+1) % 4, t+4+(i+1) % 4, t+4+i) for i in range(4)]
    v = np.vstack(V); mesh("trees", v, np.arange(len(v)).reshape(-1, 4), M["leaf"], np.vstack(U), nrm=np.vstack(O)); mesh("trunks", TV, TF, M["trunk"], smooth=True)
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
