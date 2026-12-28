"""Cenario de Long Beach -> game/pistas/longbeach/longbeach.glb. Medido: tracado e chao (foto NAIP 30 cm, dominio publico), relevo e nivel da agua (3DEP), predios, pontes e passarelas (OSM, ODbL).
Estimado: altura dos predios sem etiqueta, das pontes e das arquibancadas, barreiras de pneu, tendas e lotacao. Uso: blender -b --factory-startup -P tools/blender/longbeach.py"""
import json, os, sys
os.environ["CENARIO"] = "longbeach"; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from boxe import *
from pintura import pavimento, pinta
BL = np.nan_to_num(d["boxlat"], nan=99.); CJ = json.load(open(os.path.join(R, "data/longbeach/curvas.json"))); CHAF = (1396.2, 2724.8)      # centro do chafariz na foto
RAW = os.path.join(R, "data/raw/longbeach"); LX, LY, ESC, FW, FH = 1780., 1320., 5932/1780, 5932, 4400; GR = d["gr"]; CT = json.load(open(os.path.join(R, "data/longbeach/curvas.json")))["curvas"]; PORTO, LAGOA = .40-ORG[2], 2.09-ORG[2]
uvf = lambda p: np.c_[(p[:, 0]+ORG[0])/LX, (p[:, 1]+ORG[1])/LY]; loc = lambda x, y: np.array([x/ESC-ORG[0], (FH-y)/ESC-ORG[1]])


def foto():
    a = bpy.data.images.load(os.path.join(RAW, "foto.png")); w, h = a.size; b = np.empty(w*h*a.channels, "f4"); a.pixels.foreach_get(b); c = b.reshape(h, w, -1)[..., :3]; assert (w, h) == (FW, FH), (w, h)
    c = np.clip(c, 0, 1)**1.45*.80; im = bpy.data.images.new("foto", w, h); im.pixels.foreach_set(np.dstack([c, np.ones((h, w), "f4")]).ravel()); im.filepath_raw = os.path.join(R, "game/pistas/longbeach/texturas/lbc_foto.jpg"); im.file_format = "JPEG"; im.save(); return im, c


def verge(name, lado, a, b, m, dz=0., mask=None, foto_=False, n=4):
    f = np.linspace(0, 1, n); lt = [(a+(b-a)*x)*lado for x in (f if lado > 0 else f[::-1])]
    for r, idx in enumerate(runs(np.ones(N, bool) if mask is None else mask)): l = np.stack([x[idx] for x in lt], 1); i2 = np.repeat(idx[:, None], n, 1); xy = P[i2]+NN[i2]*l[..., None]; p = xy.reshape(-1, 2); mesh(f"{name}_{r}", np.c_[p, (h_at(i2, l)+dz).ravel()], faces(len(idx), n), m, uvf(p) if foto_ else p/9, True)


def osm():
    from foto_pista import vias
    return [(np.asarray(g, float)-ORG[:2], tg) for tg, g in vias("longbeach")[0]]


def perto_box(q):
    k = np.concatenate([((q[a:a+3000, None]-PB[None])**2).sum(2).argmin(1) for a in range(0, len(q), 3000)]); return np.hypot(*(q-PB[k]).T), k


def dentro(q, g): x, y = q.T; a, b = g, np.roll(g, 1, 0); return (np.sum([((b_[1] > y) != (a_[1] > y)) & (x < (b_[0]-a_[0])*(y-a_[1])/(b_[1]-a_[1]+1e-9)+a_[0]) for a_, b_ in zip(a, b)], 0) % 2) == 1


def ponte(nome, c, w, M, vao=5.3, grade=True):
    """Tabuleiro reto por cima da pista, com guarda-corpo e pilares so onde nao ha pista."""
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(c, axis=0).T))]; u = np.linspace(0, s[-1], max(3, int(s[-1]/6)+1)); q = np.c_[np.interp(u, s, c[:, 0]), np.interp(u, s, c[:, 1])]; k, l, r = near(q); sobre = r < np.where(l > 0, WL[k], WR[k])+w/2+1; z = (surf(q[sobre]).max() if sobre.any() else surf(q).max())+vao
    V, F, GV, GF, PV, PF = [], [], [], [], [], []
    for a, b in zip(q[:-1], q[1:]): t = (b-a)/np.hypot(*(b-a)); n_ = np.array([-t[1], t[0]]); g = np.hypot(*(b-a)); box(V, F, (a+b)/2, t, g+.1, w, z, z+.9); [box(GV, GF, (a+b)/2+n_*e*(w/2-.1), t, g, .06, z+.9, z+2.1) for e in (-1, 1)]
    for i in range(0, len(q), 3):
        t = q[min(i+1, len(q)-1)]-q[max(i-1, 0)]; t /= np.hypot(*t); n_ = np.array([-t[1], t[0]])
        for e in (-.36, .36):
            p = q[i]+n_*e*w; k, l, r = near(p[None])
            if r[0] > (WL if l[0] > 0 else WR)[k[0]]+1.6: box(PV, PF, p, t, .9, .9, float(surf(p[None])[0])-1, z+.05)
    mesh(nome, V, F, M["cru"]); grade and mesh(nome+"_guarda", GV, GF, M["steel"]); PV and mesh(nome+"_pilar", PV, PF, M["cru"])


def chaf_z(): a = np.arange(24)*np.pi/12; return float(np.median(surf(loc(*CHAF)+9.*np.c_[np.cos(a), np.sin(a)])))      # o relevo inclui a estatua: vale o piso em volta


def enfeites(M, JD):
    """Chafariz e canteiro da curva 3, faixas dos muros, paineis, porticos, linha de saida do box e roda-gigante. Lugar das cores pela onboard de 2026; nomes inventados."""
    lado = lambda a, b, sg: sorted([sg*a, sg*b], key=lambda v: v[0]); w = WR; dn = lambda a, b: (S > a) & (S < b)
    m = JD; wall("cant_pedra", -(w-.02), -.3, .22, M["pedra"], (2, 1), m); ribbon("cant_topo", [-(w+.45), -(w-.02)], .22, M["pedra"], mask=m); wall("cant_v1", -(w+.40), .1, .78, M["cerca"], (1, 1), m); ribbon("cant_v2", [-(w+1.35), -(w+.40)], .78, M["cerca"], mask=m); wall("cant_v3", -(w+1.35), .1, .78, M["cerca"], (1, 1), m)
    rf = np.random.default_rng(8); cores = (("flor_b", [], []), ("flor_r", [], []))
    for i in np.flatnonzero(m):                                        # flores em tufos: brancas junto da cerca viva, roxas atras
        for k in range(7):
            a = rf.uniform(.6, 2.6); j = int(a > 1.5); c = P[i]-NN[i]*(w[i]+a)+T[i]*rf.uniform(-.5, .5); z = float(h_at(np.array([i]), np.array([-(w[i]+a)]))[0]); h = (.92 if a < 1.35 else .55)+rf.uniform(-.06, .08); g = rf.uniform(0, 1.5); box(cores[j][1], cores[j][2], c, np.array([np.cos(g), np.sin(g)]), rf.uniform(.12, .3), rf.uniform(.12, .3), z+h-.2, z+h)
    [mesh(n_, V, F, M[n_]) for n_, V, F in cores]
    c0 = loc(*CHAF); z0 = chaf_z(); an = np.linspace(0, 2*np.pi, 49); cs = np.c_[np.cos(an), np.sin(an)]
    def anel(nome, r0, r1, z, mt): mesh(nome, np.stack([np.c_[c0+cs*r0, np.full(49, z)], np.c_[c0+cs*r1, np.full(49, z)]], 1).reshape(-1, 3), faces(49, 2)[:, ::-1], M[mt], np.stack([np.c_[an*3, an*0], np.c_[an*3, an*0+1]], 1).reshape(-1, 2))
    def cano(nome, r, za, zb_, mt): f = faces(49, 2); mesh(nome, np.stack([np.c_[c0+cs*r, np.full(49, za)], np.c_[c0+cs*r, np.full(49, zb_)]], 1).reshape(-1, 3), np.vstack([f, f[:, ::-1]]), M[mt])
    V, F, V2, F2 = [], [], [], []
    for a in range(40):                                                # piso xadrez em volta (foto aerea)
        for b in range(4): r0, r1, a0, a1 = 5.4+b*.6, 6.0+b*.6, a*np.pi/20, (a+1)*np.pi/20; v, f = (V, F) if (a+b) % 2 else (V2, F2); o = len(v); v += [(*(c0+r_*np.array([np.cos(q), np.sin(q)])), z0+.16) for r_, q in ((r0, a0), (r1, a0), (r1, a1), (r0, a1))]; f.append((o, o+1, o+2, o+3))
    mesh("xadrez_e", V, F, M["dark"]); mesh("xadrez_c", V2, F2, M["muro"]); anel("cant_borda", 7.8, 8.6, z0+.18, "pedra"); cano("pisc_fora", 5.4, z0-.3, z0+.62, "pedra"); cano("pisc_dentro", 5.0, z0, z0+.62, "pedra"); anel("pisc_topo", 5.0, 5.4, z0+.62, "pedra"); anel("pisc_agua", .01, 5.0, z0+.45, "piscina")
    V, F = [], []
    for k in range(13):                                                # jatos: um alto no meio, doze em volta
        a = k*np.pi/6; c = c0+(0 if k == 12 else 3.6)*np.array([np.cos(a), np.sin(a)]); H = 4.2 if k == 12 else 1.9; o = len(V); m_ = 6; prof = [(.11, 0), (.09, .4), (.07, .75), (.03, 1.)]
        for r_, h in prof: V += [(c[0]+r_*np.cos(b), c[1]+r_*np.sin(b), z0+.45+H*h) for b in np.arange(m_)*np.pi/3]
        for i in range(len(prof)-1): F += [(o+i*m_+j, o+i*m_+(j+1) % m_, o+(i+1)*m_+(j+1) % m_, o+(i+1)*m_+j) for j in range(m_)]
    mesh("jatos", V, F, M["jato"], smooth=True); V, F = [], []
    for k in range(3):                                                 # tres golfinhos saltando (estatuas, forma estimada)
        a = k*2.094+.4; u = np.array([np.cos(a), np.sin(a)]); t_ = np.array([-u[1], u[0]]); o = len(V); th = np.linspace(-.25, 2.5, 15); rr = .34*np.sin(np.linspace(.12, 3.05, 15))**.7+.02; m_ = 8
        for q, r_ in zip(th, rr):
            c = c0+u*2.1+t_*(-1.15*np.cos(q)); z = z0+1.05+1.5*np.sin(q); d1 = np.array([*(t_*1.15*np.sin(q)), 1.5*np.cos(q)]); d1 /= np.linalg.norm(d1); e1 = np.array([*u, 0]); e2 = np.cross(d1, e1)
            V += [tuple(np.array([*c, z])+r_*(e1*np.cos(b)+e2*np.sin(b))) for b in np.arange(m_)*2*np.pi/m_]
        for i in range(14): F += [(o+i*m_+j, o+i*m_+(j+1) % m_, o+(i+1)*m_+(j+1) % m_, o+(i+1)*m_+j) for j in range(m_)]
        for i, b, h, l in ((7, 1, .5, .35), (14, 0, .12, .6)): c = np.array(V[o+i*m_]); n1 = len(V); d_ = np.array([*t_, 0]); up = np.array([0, 0, 1.]); V += [tuple(c-d_*l), tuple(c+d_*l), tuple(c+up*h+d_*.1)]; V += [tuple(c+up*h-d_*.05)]; F += [(n1, n1+1, n1+2, n1+3), (n1+3, n1+2, n1+1, n1)]
    mesh("golfinhos", V, F, M["bronze"], smooth=True)
    FX = ((330, 474, 1, "preta"), (370, 474, -1, "preta"), (474, 566, 1, "vermelha"), (474, CT["T3"]-56, -1, "vermelha"), (566, 700, 1, "vermelha"), (CT["T3"]+24, 700, -1, "vermelha"), (700, 742, 1, "preta"), (700, 790, -1, "preta"), (742, 838, 1, "azul"), (838, 890, 1, "vermelha"), (820, 890, -1, "clara"), (890, 1040, 1, "roxa"), (1180, 1300, -1, "clara"), (1240, 1345, 1, "laranja"), (1300, 1440, -1, "laranja"), (1560, 1606, 1, "preta"), (1590, 1650, -1, "verde"), (2130, 2215, 1, "azul"), (2215, 2300, 1, "preta"), (2200, 2262, -1, "verde"), (2262, 2330, -1, "verde"), (2350, 2470, 1, "clara"), (2380, 2470, -1, "azul"), (2470, 2512, 1, "vermelha"), (2512, 2548, -1, "amarela"), (2505, 2640, 1, "preta"), (2820, 2960, 1, "azul"), (3080, L-2, 1, "preta"))
    for i, (a, b, sg, c) in enumerate(FX): W_ = WL if sg > 0 else WR; wall(f"faixa{i}", sg*(W_-.02), .06, .96, M["fx_"+c], (16*sg, .9), dn(a, b) & (True if sg > 0 else ~(AB | JD)))
    for i, (a, b, sg, c) in enumerate(((CT["T3"]-34, CT["T3"]-6, 1, "azul"), (CT["T3"]-6, CT["T3"]+22, 1, "vermelha"), (CT["T4"]-12, CT["T4"]+14, -1, "preta"), (CT["T1"]+28, CT["T1"]+62, -1, "preta"), (CT["T9"]+14, CT["T9"]+60, 1, "preta"), (CT["T10"]-16, CT["T10"]+20, 1, "vermelha"), (CT["T11"]-8, CT["T11"]+8, -1, "amarela"))):
        W_ = WL if sg > 0 else WR; wall(f"painel{i}", sg*(W_+.30), 1.05, 3.1, M["fx_"+c], (24*sg, 2.05), dn(a, b))      # lona alta presa no alambrado
    for i, (s, c, v) in enumerate(((CT["T1"]+66, "verde", 5.6), (1012, "clara", 6.2), (1400, "laranja", 6.), (2085, "azul", 5.8), (2790, "preta", 6.2))):      # porticos por cima da pista
        k = int(s/DS); a, b = WL[k]+1.1, WR[k]+1.1; z = float(h_at(np.array([k]), np.array([0.]))[0]); V, F = [], []; [box(V, F, P[k]+NN[k]*l, T[k], .5, .5, z-1, z+v+1.7) for l in (-b, a)]; box(V, F, P[k]+NN[k]*(a-b)/2, T[k], .5, a+b, z+v, z+v+1.7); mesh(f"portico{i}", V, F, M["steel"])
        for e in (-1, 1): p0, p1 = (P[k]+NN[k]*l+T[k]*e*.28 for l in ((a, -b) if e < 0 else (-b, a))); lg = a+b; mesh(f"portico_f{i}{e}", [(*p0, z+v+.1), (*p1, z+v+.1), (*p1, z+v+1.6), (*p0, z+v+1.6)], [(0, 1, 2, 3)], M["fx_"+c], [(.02, 0), (.02+lg/22, 0), (.02+lg/22, 1), (.02, 1)])
    m = dn(168, CT["T1"]-24); ribbon("linha_box", [-(HW-2.9), -(HW-3.15)], .012, M["laranja"], mask=m)      # separa quem sai do box ate a freada da curva 1
    q = loc(1640, 2170); z = float(surf(q[None])[0]); ax = P[int(330/DS)]-q; ax /= np.hypot(*ax); e_ = np.array([-ax[1], ax[0]]); V, F, V2, F2 = [], [], [], []; R_, zc = 19., z+22.5      # roda-gigante do Pike: lugar pela onboard, tamanho estimado
    pt = lambda a, r_, o_: np.array([*(q+e_*r_*np.cos(a)+ax*o_), zc+r_*np.sin(a)])
    def barra(v, f, p0, p1, g):
        d_ = p1-p0; d_ = d_/np.linalg.norm(d_); u = np.cross(d_, (*ax, .01)); u /= np.linalg.norm(u); w_ = np.cross(d_, u); o = len(v); v += [tuple(p+(u*a+w_*b)*g/2) for p in (p0, p1) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; f += [(o+i, o+(i+1) % 4, o+4+(i+1) % 4, o+4+i) for i in range(4)]
    for k in range(24):
        a, b = k*np.pi/12, (k+1)*np.pi/12
        for o_ in (-1., 1.): barra(V, F, pt(a, R_, o_), pt(b, R_, o_), .22); barra(V, F, pt(a, R_*.8, o_), pt(b, R_*.8, o_), .14); barra(V, F, pt(a, .8, o_), pt(a, R_, o_), .12)
        c = pt(a, R_+.2, 0); box(V2, F2, c[:2], ax, 1.5, 1.5, c[2]-1.9, c[2]-.3)
    for o_ in (-2.2, 2.2): [barra(V, F, np.array([*(q+e_*x_+ax*o_*1.6), z-1]), np.array([*(q+ax*o_*.6), zc]), .6) for x_ in (-9, 9)]
    mesh("roda_gigante", V, F, M["muro"]); mesh("roda_cabines", V2, F2, M["azul"])


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True); n = 1024; a = np.zeros((n, n)); rp = np.random.default_rng(31); GP, AM = [], []
    for f, amp in ((450, 1), (60, .5), (5, .5)): r = np.hypot(np.fft.fftfreq(n)[:, None], np.fft.rfftfreq(n)[None])*n; x = np.fft.irfft2(np.fft.rfft2(rng.standard_normal((n, n)))*np.exp(-(r/f)**2), (n, n)); a += amp*x/x.std()
    a = .265+.022*a; rw = np.zeros((128, 512, 3)); rw[:, :128] = (.62, .035, .03); rw[:, 128:256] = rw[:, 384:] = (.76, .75, .72); rw[:, 256:384] = (.03, .10, .46); rw *= 1-.35*np.clip(rng.random((128, 512, 1))*1.6-.7, 0, 1); mu = np.ones((128, 512, 3))*(.70, .69, .66); mu *= .93+.07*rng.random((128, 512, 1)); mu[:, 250:254] *= .45; mu[:, 508:] *= .45; mu[:14] *= .72
    xx, yy = np.meshgrid(np.arange(256), np.arange(256)); fe = np.zeros((256, 256, 4)); fe[..., :3] = .50; fe[..., 3] = (((xx+yy) % 32 < 2) | ((xx-yy) % 32 < 2) | (yy % 128 < 4) | (xx < 5))*.85; yy, xx = np.mgrid[:128, :128]; pm = np.zeros((128, 128, 4)); pm[..., :3] = (.17, .25, .08); pm[..., 3] = (np.abs(xx-63.5) < 3) | (((yy+np.abs(xx-63.5)*.8) % 11) < 6.5); pm[..., :3] *= .8+.4*rng.random((128, 1, 1))
    yy, xx = np.mgrid[:64, :256]; ty = np.zeros((64, 256, 3)); ty[:] = (.045, .045, .05); ty[:, 128:] = (.70, .70, .68); ty *= (.45+.55*np.abs(np.sin(xx/32*np.pi)))[..., None]*(.55+.45*np.abs(np.sin(yy/16*np.pi)))[..., None]
    FAC = (fachada((.80, .77, .71), (.10, .16, .20), 18, 110, 36, 104, False, 2), fachada((.66, .52, .40), (.08, .11, .14), 34, 94, 34, 98, False, 2), fachada((.62, .68, .72), (.16, .27, .34), 4, 124, 14, 122, False, 3), fachada((.88, .84, .76), (.12, .20, .25), 10, 118, 16, 110, True, 3)); im, C3 = foto()
    M = {"asphalt": mat("asphalt", rough=.88, tex=image("lbc_asphalt", np.dstack([a*1.03, a, a*.97]))), "foto": mat("foto", rough=.95, tex=im), "kerb": mat("kerb", rough=.6, tex=image("lbc_kerb", rw)), "muro": mat("muro", rough=.85, tex=image("lbc_muro", mu)), "teto": mat("teto", (.40, .39, .37), .9), "fence": mat("fence", rough=.6, tex=image("lbc_fence", fe), alpha=True), "steel": mat("steel", (.45, .46, .48), .45, .6), "line": mat("line", (.86, .86, .84), .6), "amarela": mat("line_amarela", (.50, .31, .035), .7), "trunk": mat("trunk", (.22, .16, .11), .95),
         "palma": mat("leaf", rough=.8, tex=image("lbc_palma", pm), alpha=True), "cru": mat("cru", (.55, .54, .51), .85), "agua": mat("agua", (.015, .06, .07), .08), "alum": mat("alum", (.27, .275, .28), .55, .3), "dark": mat("dark", (.03, .03, .035), .5), "pneus": mat("pneus", rough=.9, tex=image("lbc_pneus", ty)), "apron": mat("apron", (.9, .9, .9), .9), "azul": mat("azul", (.05, .11, .30), .5), "verm": mat("verm", (.55, .03, .03), .6), "laranja": mat("line_laranja", (.75, .16, .02), .6), "pedra": mat("pedra", (.46, .38, .30), .9), "cerca": mat("cerca_viva", rough=.95, tex=image("lbc_cerca", np.array((.050, .105, .030))*(.35+1.5*rng.random((128, 128, 1))**1.6)*(.8+.4*rng.random((128, 128, 3))))), "flor_b": mat("flor_b", (.80, .80, .74), .9), "flor_r": mat("flor_r", (.22, .06, .42), .9), "piscina": mat("piscina", (.02, .30, .55), .08), "bronze": mat("bronze", (.10, .17, .19), .35, .6), "jato": mat("jato", (.85, .92, .96), .3)}
    M.update({"fx_"+c: mat("fx_"+c, rough=.55, tex=bpy.data.images.load(os.path.join(R, "game/pistas/comum/texturas", f"faixa_{c}.png"))) for c in ("preta", "vermelha", "azul", "roxa", "laranja", "verde", "clara", "amarela")})
    JD = (S > CT["T3"]-56) & (S < CT["T3"]+24)                         # por dentro do chafariz nao ha muro: pedra, cerca viva e flores (onboard de 2026)
    M["apron"] = mat("apron", rough=.9, tex=bpy.data.images["lbc_asphalt"]); vz = rng.random((256, 256, 1)); vz = .55+.45*np.clip((vz+np.roll(vz, 1, 0)+np.roll(vz, 1, 1)+np.roll(vz, 2, 1))/4*2.2-.35, 0, 1)      # tinta gasta
    M["asf_escuro"] = mat("asf_escuro", rough=.9, tex=bpy.data.images["lbc_asphalt"]); M["concreto_rua"] = mat("concreto_rua", rough=.9, tex=bpy.data.images["lbc_asphalt"]); M["tinta_branca"] = mat("tinta_branca", rough=.7, tex=image("lbc_tinta_b", vz*(.60, .60, .57))); M["tinta_amarela"] = mat("tinta_amarela", rough=.7, tex=image("lbc_tinta_a", vz*(.55, .31, .03)))
    pavimento(M, HW); print("pintura, vertices:", pinta(M, HW))
    u = np.array([0, .1, .2, .35, .5, .65, .8, .9, 1]); sm = lambda x: np.clip(x, 0, 1)**2*(3-2*np.clip(x, 0, 1)); pf = sm(u/.35)*sm((1-u)/.35)
    for e, sg in ((0, -1), (1, 1)): o = u if sg > 0 else u[::-1]; ribbon(f"kerb{e}", [sg*(HW+KB[:, 2+e]*x) for x in o], KB[:, e:e+1]*pf[None]+.012, M["kerb"], (10.4, 4), KB[:, e] > .003); ribbon(f"kerbb{e}", sorted([sg*(HW-.02), sg*(HW+.12)], key=lambda v: v[0]), .02, M["verm"], (4, 4), KB[:, e] > .003)
    verge("ap_l", 1, HW, WL, M["apron"], .004); verge("ap_r", -1, HW, WR, M["apron"], .004)
    for c, e, a_, b_ in CJ["pneus"]:                                   # mesmos lugares da fisica (bake_longbeach)
        W_ = WL if e else WR; x_ = (S-CT[c]+L/2) % L-L/2; m_ = (x_ > a_) & (x_ < b_) & (W_-HW > 1.); sg = 1 if e else -1; f_ = sg*(W_-.75)
        if m_.sum() > 3: wall(f"pneu_{c}", f_, -.05, .98, M["pneus"], (4, 1), m_); ribbon(f"pneut_{c}", sorted([f_, sg*(W_-.02)], key=lambda v: v[0]), .98, M["pneus"], (4, 2), m_)
    for e, sg, W_ in ((0, -1, WR), (1, 1, WL)):
        mk = np.ones(N, bool) if e else ~(AB | JD)
        wall(f"m{e}", sg*W_, -.3, 1.02, M["muro"], (7.2, 1.32), mk); wall(f"mc{e}", sg*(W_+.6), -.3, 1.02, M["muro"], (7.2, 1.32), mk); ribbon(f"mt{e}", sorted([sg*W_, sg*(W_+.6)], key=lambda v: v[0]), 1.02, M["muro"], mask=mk); wall(f"al{e}", sg*(W_+.35), 1., 4.2, M["fence"], (1.4, 1.4), mk); V, F = [], []
        for i in range(0, N, 4):
            if mk[i]: z = float(h_at(np.array([i]), np.array([sg*W_[i]]))[0]); box(V, F, P[i]+NN[i]*sg*(W_[i]+.38), T[i], .07, .07, z, z+4.25)
        mesh(f"postes{e}", V, F, M["steel"])
    boxes(M); enfeites(M, JD)
    verge("cal_l", 1, WL+.5, np.maximum(WL+.5, np.minimum(WL+7, np.minimum(35.5, FAR[:, 1]))), M["foto"], foto_=True); verge("cal_r", -1, WR+.5, np.maximum(WR+.5, np.minimum(np.minimum(WR+7, BL-4.9), np.minimum(35.5, FAR[:, 0]))), M["foto"], mask=~AB & ~JD, foto_=True)
    x = np.arange(1.5, LX-1, 3.)-ORG[0]; y = np.arange(1.5, LY-1, 3.)-ORG[1]; Xg, Yg = np.meshgrid(x, y); q = np.c_[Xg.ravel(), Yg.ravel()]; k, lat, r = near(q); lim = np.where(lat > 0, WL[k], WR[k]); g0 = ground(*q.T); z = np.where(r < 35.5, h_at(k, np.clip(lat, -35.9, 35.9)), g0); z -= np.where(r < lim+3.5, .45, np.where(r < lim+7, .10, 0)); db, ib = perto_box(q); z = np.where(db < 14, np.minimum(z, zb(ib, 0*db)-.5), z); z = np.where(np.hypot(*(q-loc(*CHAF)).T) < 10.5, np.minimum(z, chaf_z()-.05), z)
    px, py = (q[:, 0]+ORG[0])*ESC, FH-(q[:, 1]+ORG[1])*ESC; tl = (px > 2540) & (px < 3900) & (py > 2580) & (py < 3060); fora = r > lim+2; ag = np.where(tl, abs(g0-LAGOA) < .12, abs(g0-PORTO) < .15) & fora; nv = np.where(tl, LAGOA, PORTO); z = np.where(ag, nv-1.2, z); mesh("chao", np.c_[q, z], faces(len(y), len(x))[:, ::-1], M["foto"], uvf(q), True); A = ag.reshape(len(y), len(x)); TL = tl.reshape(A.shape)
    for nome, m_, h in (("porto", A & ~TL, PORTO), ("lagoa", A & TL, LAGOA)): cel = (m_[:-1, :-1] | m_[1:, :-1] | m_[:-1, 1:] | m_[1:, 1:]).ravel(); mesh("agua_"+nome, np.c_[q, np.full(len(q), h)], faces(len(y), len(x))[:, ::-1][cel], M["agua"], uvf(q)); print("agua", nome, int(cel.sum()))
    o = 9000.; a0, a1, b0, b1 = x[0], x[-1], y[0], y[-1]; zc = float(np.median(z)); mesh("mar", [(-o, -o, PORTO-.02), (o, -o, PORTO-.02), (o, b0+1, PORTO-.02), (-o, b0+1, PORTO-.02)], [(0, 1, 2, 3)], M["agua"]); mesh("cidade", [(-o, b1-1, zc-.5), (o, b1-1, zc-.5), (o, o, zc-.5), (-o, o, zc-.5), (-o, b0, zc-.6), (a0+1, b0, zc-.6), (a0+1, b1, zc-.6), (-o, b1, zc-.6), (a1-1, b0, zc-.6), (o, b0, zc-.6), (o, b1, zc-.6), (a1-1, b1, zc-.6)], [(0, 1, 2, 3), (4, 5, 6, 7), (8, 9, 10, 11)], M["teto"])
    # predios: contorno do OSM, altura por etiqueta ou andares; sem etiqueta, pela area
    PR = [([], [], []) for _ in range(4)]; RV, RF, PRED = [], [], []; nb = pul = 0; num = lambda s: float("".join(c for c in str(s).split(";")[0] if c in "0123456789.") or 0); W_ = osm(); arena = loc(3780, 2356)
    for g, tg in W_:
        if "building" not in tg or len(g) < 4: continue
        p = g[:-1] if np.allclose(g[0], g[-1]) else g; ar = .5*np.sum(p[:, 0]*np.roll(p[:, 1], -1)-np.roll(p[:, 0], -1)*p[:, 1]); p = p if ar > 0 else p[::-1]; m = len(p); kk, la, rr = near(np.linspace(p, np.roll(p, -1, 0), 6).reshape(-1, 2))
        if (rr < np.where(la > 0, WL[kk], WR[kk])+1).any() or perto_box(p)[0].min() < 12: pul += 1; continue
        e_ar = dentro(arena[None], p)[0]; h = 24. if e_ar else 15. if "Convention Center" in tg.get("name", "") and abs(ar) > 9000 else num(tg.get("height", 0)) or num(tg.get("building:levels", 0))*3.4 or (5 if abs(ar) < 400 else 9 if abs(ar) < 1500 else 13); kd = int(abs(p[0]).sum()); ti = 0 if e_ar or (abs(ar) > 3000 and h < 34) else (2, 3)[kd % 2] if h > 34 or tg["building"] in ("hotel", "apartments") else (0, 1, 3)[kd % 3]
        V, F, U = PR[ti]; z = surf(p).min()-.5; H = np.round(h/3.4)*3.4; s = np.r_[0, np.cumsum(np.hypot(*(np.roll(p, -1, 0)-p).T))]/4.2; PRED.append(p); nb += 1
        for i in range(m): j = (i+1) % m; o_ = len(V); V += [(*p[i], z), (*p[j], z), (*p[j], z+h+.5), (*p[i], z+h+.5)]; U += [(s[i]/4, 0), (s[i+1]/4, 0), (s[i+1]/4, H/13.6), (s[i]/4, H/13.6)]; F.append((o_, o_+1, o_+2, o_+3))
        o_ = len(RV); RV += [(*v, z+h+.5) for v in p]; RF.append(list(range(o_, o_+m)))
    for i, (V, F, U) in enumerate(PR): V and mesh(f"predios{i}", V, F, mat(f"fachada{i}", rough=.6, tex=image(f"lbc_fachada{i}", FAC[i])), U)
    me = bpy.data.meshes.new("tetos"); me.from_pydata([tuple(map(float, v)) for v in RV], [], RF); me.materials.append(M["teto"]); bpy.context.collection.objects.link(bpy.data.objects.new("tetos", me))
    # passarelas do OSM que cruzam a pista e a laje do centro de convencoes sobre a Seaside Way
    ponte("passarela_box", np.array([P[int(3095/DS)]+NN[int(3095/DS)]*16, P[int(3095/DS)]-NN[int(3095/DS)]*36]), 4, M, 6.); ponte("prom_n", np.array([loc(2756, 1600), loc(2755, 1790)]), 11, M); ponte("prom_s", np.array([loc(2752, 2500), loc(2740, 3040)]), 11, M); ponte("pike", np.array([loc(1710, 2465), loc(1850, 2130)]), 8, M); ponte("laje", np.array([loc(3335, 1705), loc(3570, 1705)]), 48, M, 5.0, False)
    for nm, a_, b_, sg in (("reta", L-330, L-60, 1), ("reta2", 40, 210, 1), ("t5", CT["T5"]+90, CT["T5"]+190, 1), ("t9", CT["T9"]+45, CT["T9"]+110, 1), ("t10", CT["T10"]-35, CT["T10"]+30, -1), ("t11", CT["T11"]+45, CT["T11"]+170, 1)): arq("arq_"+nm, a_, b_, sg, M, GP, rp)
    # arvores: copa escura na foto; perto da pista quase todas sao palmeiras
    g8 = C3.reshape(FH//8, 8, -1, 3)[:, :, :FW//8*8].reshape(FH//8, 8, FW//8, 8, 3).mean((1, 3)); g8 = (g8/.8)**(1/1.45); lum = g8.mean(2); veg = (g8[..., 1] > g8[..., 0]*1.02) & (g8[..., 1] > g8[..., 2]*1.10) & (lum > .12) & (lum < .38); jj, ii = np.nonzero(veg); q = np.c_[(ii+.5)*8/ESC, (jj+.5)*8/ESC]-ORG[:2]; q = q[ground(*q.T) > PORTO+.4]; q = q[rng.permutation(len(q))]; k, lat, r = near(q); q = q[(r > np.where(lat > 0, WL[k], WR[k])+3.2) & (r < 420) & (perto_box(q)[0] > 13) & (np.hypot(*(q-loc(*CHAF)).T) > 11)]; cell, keep = {}, []
    for p in q:
        c = tuple((p//7).astype(int))
        if any(np.hypot(*(p-o_)) < 7 for dx in (-1, 0, 1) for dy in (-1, 0, 1) for o_ in cell.get((c[0]+dx, c[1]+dy), [])): continue
        cell.setdefault(c, []).append(p); keep.append(p)
        if len(keep) >= 900: break
    q = np.array(keep); q = q[~np.any([dentro(q, g) for g in PRED], 0)]; pal = rng.random(len(q)) < np.where(near(q)[2] < 70, .8, .4); cm = np.array([P[i]-NN[i]*(WR[i]+BL[i]-4.8)/2 for i in range(0, N, int(11/DS)) if BL[i] < 60 and BL[i]-4.8-WR[i] > 2.4]); palmeiras(np.vstack([q[pal], cm]), M)      # palmeiras do canteiro entre a pista e o box; np_ = int(pal.sum()); q = q[~pal]; z = surf(q); np.c_[q[:, 0], z, -q[:, 1], rng.uniform(0, 6.28, len(q)), rng.uniform(.62, 1.05, len(q)), rng.choice((3, 4), len(q))].astype("<f4").tofile(os.path.join(R, "game/pistas/longbeach/mato_lbc.bin"))
    # barcos onde a foto mostra casco claro na agua; giro pelo comprimento da mancha
    cl = C3.mean(2); nbr = 0; ocup = []
    for yy_ in np.arange(8, LY-8, 6.):
        for xx_ in np.arange(8, LX-8, 6.):
            i, j = int(xx_*ESC), int(yy_*ESC); p = np.array([xx_, yy_])-ORG[:2]
            if abs(float(ground(p[0], p[1]))-PORTO) > .15 or cl[j-14:j+15, i-14:i+15].mean() < .20: continue
            w_ = cl[j-14:j+15, i-14:i+15]; b_, a_ = np.nonzero(w_ > max(.34, w_.mean()))
            if len(a_) < 60: continue
            c = p+np.array([a_.mean()-14, b_.mean()-14])/ESC
            if any(np.hypot(*(c-o_)) < 5.5 for o_ in ocup) or near(c[None])[2][0] > 520: continue
            ev, vec = np.linalg.eigh(np.cov(np.c_[a_, b_].T)); f = (np.array([.84, .54]) if i > 3900 and FH-j > 2800 else vec[:, 1])*(1 if rp.random() < .5 else -1); ocup.append(c); AM.append((c[0], PORTO, -c[1], np.arctan2(-f[0], f[1]), 8 if rp.random() < .5 else 7, rp.random())); nbr += 1
    nt = 0
    for s in np.arange(5, L, 9.):                                      # tendas, bandeiras e gente encostada na cerca
        i = int(s/DS) % N
        for sg, wm in ((1, WL), (-1, WR)):
            if np.sin(s*.021+sg)+np.sin(s*.0083) < .15: continue
            livre = lambda c, f: (lambda k, l, r: r[0] > (WL if l[0] > 0 else WR)[k[0]]+f)(*near(c[None])) and not any(dentro(c[None], g)[0] for g in PRED) and float(ground(c[0], c[1])) > PORTO+.5 and abs(float(ground(c[0], c[1]))-LAGOA) > .12 and perto_box(c[None])[0][0] > 12.5 and np.hypot(*(c-loc(*CHAF))) > 11 and (not GP or np.min(np.hypot(*(np.array([(a_[0], -a_[2]) for a_ in GP])-c).T)) > .5)
            p = P[i]+NN[i]*sg*(wm[i]+11+rp.uniform(0, 5))
            if livre(p, 8) and (not GP or np.min(np.hypot(*(np.array([(a_[0], -a_[2]) for a_ in GP])-p).T)) > 6): AM.append((p[0], float(surf(p[None])[0]), -p[1], float(np.arctan2(-T[i][0], T[i][1])), 10, rp.random())); nt += 1
            if int(s/9) % 5 == 0: c = P[i]+NN[i]*sg*(wm[i]+3.2); livre(c, 2) and AM.append((c[0], float(surf(c[None])[0]), -c[1], 0., 6, rp.random()))
            for _ in range(int(rp.integers(1, 6))):
                c = P[i]+NN[i]*sg*(wm[i]+rp.uniform(1.6, 2.8))+T[i]*rp.normal(0, 3); d_ = P[i]-c+rp.normal(0, 4, 2)
                if livre(c, 1.3): GP.append((c[0], float(surf(c[None])[0]), -c[1], np.arctan2(-d_[0], d_[1]), int(rp.choice((0, 1, 2), p=(.65, .2, .15))), rp.random()))
    np.array(AM, "<f4").tofile(os.path.join(R, "game/pistas/longbeach/ambiente_lbc.bin")); np.array(GP, "<f4").tofile(os.path.join(R, "game/pistas/longbeach/publico_lbc.bin"))
    V, F, D, E_ = [], [], [], []; z0 = float(h_at(np.array([0]), np.array([0.]))[0]); ribbon("chegada", [np.full(N, f*(HW[0]-.3)) for f in np.linspace(-1, 1, 7)], .012, M["line"], mask=S < 2.1); wl, wr = float(WL[0])+.9, float(WR[0])+.9; [box(V, F, P[0]+NN[0]*l, T[0], .5, .5, z0-1, z0+7.4) for l in (-wr, wl)]; box(V, F, P[0]+NN[0]*(wl-wr)/2, T[0], .6, wl+wr, z0+7., z0+7.5); box(D, E_, P[0]-T[0]*.4, T[0], .2, 13, z0+5.7, z0+7.9); mesh("gantry", V, F, M["steel"]); mesh("gantry_sign", D, E_, M["dark"])
    out = os.path.join(R, "game/pistas/longbeach/longbeach.glb"); bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", export_apply=True, export_image_format="AUTO"); print("LONGBEACH predios", nb, "fora", pul, "palmeiras", int(pal.sum()), "arvores", len(q), "barcos", nbr, "tendas", nt, "publico", len(GP), "tris", sum(len(p.vertices)-2 for o in bpy.data.objects for p in o.data.polygons), "MB", round(os.path.getsize(out)/1e6, 1))


main()
