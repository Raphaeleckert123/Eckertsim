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
    im, C3 = foto(); cr = bpy.data.images.load(os.path.join(R, "game/models/ims_crowd.png"))
    M = {"asphalt": mat("asphalt", rough=.88, tex=asp), "apron": mat("apron", (.9, .9, .9), .9, tex=asp), "foto": mat("foto", rough=.95, tex=im), "kerb": mat("kerb", rough=.6, tex=image("stp_kerb", rw)), "muro": mat("muro", rough=.85, tex=image("stp_muro", mu)), "faixa_muro": mat("faixa_muro", rough=.6, tex=image("stp_faixa", fx)),
         "fachada": mat("fachada", rough=.6, tex=image("stp_fachada", fa)), "teto": mat("teto", (.36, .355, .34), .9), "fence": mat("fence", rough=.6, tex=image("stp_fence", fe), alpha=True), "steel": mat("steel", (.45, .46, .48), .45, .6), "line": mat("line", (.86, .86, .84), .6), "amarela": mat("line_amarela", (.75, .50, .05), .6),
         "leaf": mat("leaf", rough=.9, tex=image("stp_folha", lf), alpha=True), "trunk": mat("trunk", (.22, .16, .11), .95), "crowd": mat("crowd", rough=.9, tex=cr), "azul": mat("azul", (.13, .34, .55), .5), "grass": mat("grass", (.2, .3, .1), .95), "agua": mat("agua", (.015, .06, .07), .08), "dark": mat("dark", (.03, .03, .035), .5)}
    fr = np.linspace(-1, 1, 13); ribbon("road", [HWv*f for f in fr], 0, M["asphalt"], (12, 12), line=True)
    kl, kr = KB[:, 1] > .003, KB[:, 0] > .003; u = np.array([0, .1, .2, .35, .5, .65, .8, .9, 1]); sm = lambda x: np.clip(x, 0, 1)**2*(3-2*np.clip(x, 0, 1)); pf = sm(u/.35)*sm((1-u)/.35)
    for e, sg in ((0, -1), (1, 1)): o = u if sg > 0 else u[::-1]; ribbon(f"kerb{e}", [sg*(HWv+KB[:, 2+e]*x) for x in o], KB[:, e:e+1]*pf[None]+.012, M["kerb"], (4, 4), KB[:, e] > .003)
    verge("ap_l", 1, HWv, HWv+GL, M["apron"], .004); verge("ap_r", -1, HWv, HWv+GR, M["apron"], .004); grl = HWv+GL < WL-.3; grr = HWv+GR < WR-.3; verge("gr_l", 1, np.minimum(HWv+GL, WL), WL, M["grass"], .0, grl); verge("gr_r", -1, np.minimum(HWv+GR, WR), WR, M["grass"], .0, grr)
    # muros de concreto e alambrado dos dois lados; vermelho e branco por fora das curvas
    cur = np.zeros((N, 2), bool); LADO_C = {"T1": 1, "T2": 0, "T3": 1, "T4": 1, "T5": 0, "T7": 1, "T8": 1, "T9": 1, "T10": 0, "T11": 1, "T12": 0, "T13": 1, "T14": 1}
    for c, e in LADO_C.items(): dd = (S-CT[c]+L/2) % L-L/2; cur[(dd > -28) & (dd < 30), e] = True
    for e, sg, W_ in ((0, -1, WR), (1, 1, WL)):
        for nm, mk, mt in (("m", ~cur[:, e], "muro"), ("v", cur[:, e], "faixa_muro")):
            m2 = np.any([np.roll(mk, o) for o in (0, 1)], 0); wall(f"{nm}{e}", sg*W_, -.3, 1.02, M[mt], (7.2, 1.32), m2); wall(f"{nm}c{e}", sg*(W_+.6), -.3, 1.02, M[mt], (7.2, 1.32), m2); ribbon(f"{nm}t{e}", sorted([sg*W_, sg*(W_+.6)], key=lambda v: v[0]), 1.02, M["muro"], mask=m2)
        wall(f"al{e}", sg*(W_+.35), 1.0, 4.2, M["fence"], (1.4, 1.4)); V, F = [], []
        for i in range(0, N, 4): c = P[i]+NN[i]*sg*(W_[i]+.38); z = float(h_at(np.array([i]), np.array([sg*W_[i]]))[0]); box(V, F, c, T[i], .07, .07, z, z+4.25)
        mesh(f"postes{e}", V, F, M["steel"])
    # chao com a foto aerea: grade de 3 m (12 m longe), abaixada sob a pista; de perto do muro ate 7 m para fora, faixa casada com a pista
    verge("cal_l", 1, WL+.5, np.minimum(WL+7, np.minimum(27.5, FAR[:, 1])), M["foto"], .0, foto_=True); verge("cal_r", -1, WR+.5, np.minimum(WR+7, np.minimum(27.5, FAR[:, 0])), M["foto"], .0, foto_=True)
    x = np.arange(X0+1.5, X0+LADO-1, 3.)-ORG[0]; y = np.arange(Y0+1.5, Y0+LADO-1, 3.)-ORG[1]; Xg, Yg = np.meshgrid(x, y); q = np.c_[Xg.ravel(), Yg.ravel()]; k, lat, r = near(q); lim = np.where(lat > 0, WL[k], WR[k]); z = np.where(r < 27.5, h_at(k, np.clip(lat, -27.9, 27.9)), ground(*q.T)); z -= np.where(r < lim+3.5, .45, np.where(r < lim+7, .10, 0)); mesh("chao", np.c_[q, z], faces(len(y), len(x))[:, ::-1], M["foto"], uvf(q), True)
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
        o_ = len(RV); RV += [(*v, z+h+.5) for v in p]; RF.append(list(range(o_, o_+m))); nb += 1
    for i, (V, F, U) in enumerate(PR): mesh(f"predios{i}", V, F, mat(f"fachada{i}", rough=.6, tex=image(f"stp_fachada{i}", fa*np.array(TONS[i]))), U)
    me = bpy.data.meshes.new("tetos"); me.from_pydata([tuple(map(float, v)) for v in RV], [], RF); me.materials.append(M["teto"]); bpy.context.collection.objects.link(bpy.data.objects.new("tetos", me))
    # predio azul dos boxes (contorno medido na foto) e arquibancadas
    lc = lambda px, py: np.array([750+px*.3-ORG[0], 1300-py*.3-ORG[1]]); c = [lc(*p) for p in ((1285, 3015), (1335, 3090), (1955, 2770), (1900, 2700))]; z = float(surf(np.array(c)).mean()); V, F = [], []; ax = (c[2]-c[1])/np.hypot(*(c[2]-c[1])); lg = np.hypot(*(c[2]-c[1])); ct = sum(c)/4
    for i in np.arange(-lg/2+2, lg/2, 9.): [box(V, F, ct+ax*i+np.array([-ax[1], ax[0]])*w, ax, .35, .35, z-.5, z+7) for w in (-11.5, 11.5)]
    mesh("box_col", V, F, M["steel"]); V, F = [], []; box(V, F, ct, ax, lg, 25, z+7, z+7.5); mesh("box_teto", V, F, M["azul"]); V, F = [], []; box(V, F, ct, ax, lg, 23, z+3.3, z+3.6); mesh("box_piso", V, F, M["teto"])
    def arq(nome, s0, s1, sg, gap=3.):
        idx = np.arange(int(s0/DS), int(s1/DS)) % N; W_ = WL if sg > 0 else WR; V, F, U = [], [], []; nd = 11
        for a_ in range(nd):
            l0, l1 = W_[idx].max()+gap+a_*.85, W_[idx].max()+gap+(a_+1)*.85; zb = h_at(idx, np.full(len(idx), sg*min(27., l0)))+1.2+a_*.42; o_ = len(V)
            for i, zz in zip(idx, zb): p0, p1 = P[i]+NN[i]*sg*l0, P[i]+NN[i]*sg*l1; V += [(*p0, zz-.42), (*p0, zz), (*p1, zz)]
            m = len(idx); ss_ = np.arange(m)*DS; U += [v for q_ in ss_ for v in ((q_/12, a_*.09), (q_/12, a_*.09+.05), (q_/12, a_*.09+.09))]
            for i in range(m-1): b = o_+i*3; f = [(b, b+3, b+4, b+1), (b+1, b+4, b+5, b+2)]; F += f if sg < 0 else [t_[::-1] for t_ in f]
        mesh(nome, V, F, M["crowd"], U)
    c_ = CT; arq("arq_reta", L-420, L-300, -1); arq("arq_reta2", L-120, L+60, -1); arq("arq_t4", c_["T4"]-120, c_["T4"]-35, -1); arq("arq_t10", c_["T10"]+45, c_["T10"]+170, -1); arq("arq_t9", c_["T9"]+260, c_["T9"]+330, -1)
    # arvores onde a foto mostra copa (verde escuro)
    g8 = C3[:4000, :4000].reshape(500, 8, 500, 8, 3).mean((1, 3)); g8 = (g8/.8)**(1/1.45); lum = g8.mean(2); veg = (g8[..., 1] > g8[..., 0]*1.02) & (g8[..., 1] > g8[..., 2]*1.12) & (lum > .12) & (lum < .36); jj, ii = np.nonzero(veg); q = np.c_[X0+(ii+.5)*2.4, Y0+(jj+.5)*2.4]-ORG[:2]; q = q[rng.permutation(len(q))]; k, lat, r = near(q); lim = np.where(lat > 0, WL[k], WR[k]); q = q[(r > lim+3.2)]; keep = []
    cell = {}
    for p in q:
        c = tuple((p//6.5).astype(int))
        if any(np.hypot(*(p-o_)) < 6.5 for dx in (-1, 0, 1) for dy in (-1, 0, 1) for o_ in cell.get((c[0]+dx, c[1]+dy), [])): continue
        cell.setdefault(c, []).append(p); keep.append(p)
        if len(keep) >= 1500: break
    q = np.array(keep); z = surf(q); V, F, U, O, TV, TF = [], [], [], [], [], []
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
