"""Arvores de verdade para o motor: a copa inteira (folha por folha) vira raminhos fotografados, mais tronco leve e 8 vistas para longe.
Fontes: Poly Haven CC0 (build/polyhaven/arvores) e eucalipto gerado aqui. Saida em game/vegetacao: <nome>.arv, _cor.png, _nor.png, _icor.png, _inor.png.
Uso: arvores_reais.py [nomes]"""
import json, os, struct, sys, numpy as np
from PIL import Image
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); O, S = os.environ.get("ARVORES", os.path.join(R, "build/polyhaven/arvores")), os.path.join(R, "game/vegetacao"); os.makedirs(S, exist_ok=True)
lin = lambda a: np.where(a <= .04045, a/12.92, ((a+.055)/1.055)**2.4).astype("f4"); srgb = lambda a: np.where(a <= .0031308, a*12.92, 1.055*np.maximum(a, 1e-7)**(1/2.4)-.055)
unit = lambda v: v/np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
T, SS = 128, 2                          # ponto por raminho; amostras por lado
def gltf(pasta, malha=0):
    """Partes da malha: (material, pontos, uv, indices, textura linear)"""
    b = os.path.join(O, pasta); j = json.load(open(os.path.join(b, pasta+".gltf"))); B = [np.fromfile(os.path.join(b, x["uri"]), "u1") for x in j["buffers"]]; r = []
    def ac(i):
        a = j["accessors"][i]; v = j["bufferViews"][a["bufferView"]]; t = {5126: "f4", 5125: "u4", 5123: "u2"}[a["componentType"]]; k = {"SCALAR": 1, "VEC2": 2, "VEC3": 3}[a["type"]]; o = v.get("byteOffset", 0)+a.get("byteOffset", 0); return B[v["buffer"]][o:o+a["count"]*k*int(t[1])].view(t).reshape(-1, k)
    for p in j["meshes"][malha]["primitives"]:
        m = j["materials"][p["material"]]; im = j["images"][j["textures"][m["pbrMetallicRoughness"]["baseColorTexture"]["index"]]["source"]]["uri"]; tx = np.asarray(Image.open(os.path.join(b, im)).convert("RGB"), "f4")/255; rec = m["name"].endswith(("leaves", "twig")); tx = np.dstack([lin(tx), tx.max(2) > .10 if rec else np.ones(tx.shape[:2])]).astype("f4")      # o JPG perdeu a transparencia: o fundo preto e o recorte da folha
        r.append((m["name"], ac(p["attributes"]["POSITION"]).astype("f4"), ac(p["attributes"]["TEXCOORD_0"]).astype("f4"), ac(p["indices"]).reshape(-1, 3).astype("i8"), tx))
    return r
def pontos(P, UV, F, tx, passo, rng, teto=9_000_000):
    """Amostras na superficie: posicao, normal, cor. Densidade de 1,6 ponto por 'passo' ao quadrado."""
    a, b, c = P[F[:, 0]], P[F[:, 1]], P[F[:, 2]]; n = np.cross(b-a, c-a); ar = np.linalg.norm(n, axis=1)/2; q = ar/passo**2*1.6; q *= min(1, teto/max(q.sum(), 1)); k = np.floor(q+rng.random(len(q))).astype("i8"); i = np.repeat(np.arange(len(F)), k)
    u = rng.random((len(i), 2)).astype("f4"); f = u.sum(1) > 1; u[f] = 1-u[f]; w = np.column_stack([1-u.sum(1), u]); p = (a[i]*w[:, :1]+b[i]*w[:, 1:2]+c[i]*w[:, 2:]).astype("f4"); N = unit(n)[i].astype("f4")
    # ancora: cada folha solta fica inteira num raminho so; galho comprido e cortado com borda irregular
    nc, cp = connected_components(coo_matrix((np.ones(len(F)*2, "i1"), (np.r_[F[:, 0], F[:, 1]], np.r_[F[:, 1], F[:, 2]])), (len(P), len(P))), False); q = np.bincount(cp); ce = np.stack([np.bincount(cp, P[:, e])/q for e in range(3)], 1); ra = np.zeros(nc); np.maximum.at(ra, cp, np.linalg.norm(P-ce[cp], axis=1)); k = cp[F[i, 0]]; A = np.where((ra[k] < .32)[:, None], ce[k], p+.10*np.sin(p[:, [1, 2, 0]]*9+1.3)+.05*np.sin(p[:, [2, 0, 1]]*23)).astype("f4")
    if tx.ndim == 1: C = np.broadcast_to(tx, p.shape).astype("f4")
    else: t = (UV[F[i, 0]]*w[:, :1]+UV[F[i, 1]]*w[:, 1:2]+UV[F[i, 2]]*w[:, 2:])%1; h, l = tx.shape[:2]; C = tx[np.minimum((t[:, 1]*h).astype(int), h-1), np.minimum((t[:, 0]*l).astype(int), l-1)]
    if C.shape[1] == 4: k = C[:, 3] > .5; p, N, C, A = p[k], N[k], C[k, :3], A[k]
    return p, N, C, A
def carimba(idx, prof, N, C, n, lado):
    """Fica o ponto mais a frente em cada casa; devolve cor, normal e cobertura ja reduzidas."""
    m = lado*SS; o = np.lexsort((prof, idx)); i = idx[o]; u = np.r_[i[1:] != i[:-1], True]; o = o[u]; i = i[u]; c = np.zeros((n*m*m, 3), "f4"); g = np.zeros((n*m*m, 3), "f4"); a = np.zeros(n*m*m, "f4"); c[i] = C[o]; g[i] = N[o]; a[i] = 1
    red = lambda x: x.reshape(n, lado, SS, lado, SS, -1).sum((2, 4)); A = red(a); d = np.maximum(A, 1e-6); return red(c)/d, red(g)/d, A[..., 0]/SS**2
def folha(c, g, a, col):
    """Junta os quadros numa folha; onde nao ha nada, cor e normal medias do quadro (senao a borda escurece)."""
    n, l = a.shape[:2]; lin_ = -(-n//col); w = a.reshape(n, -1); s = np.maximum(w.sum(1), 1e-6)[:, None]; mc = (c.reshape(n, -1, 3)*w[..., None]).sum(1)/s; mg = (g.reshape(n, -1, 3)*w[..., None]).sum(1)/s; v = a[..., None] <= 0; c = np.where(v, mc[:, None, None], c); g = unit(np.where(v, mg[:, None, None], g)+1e-6)
    def m(x): r = np.zeros((lin_*col, l, l, x.shape[-1]), "f4"); r[:n] = x; return r.reshape(lin_, col, l, l, -1).swapaxes(1, 2).reshape(lin_*l, col*l, -1)
    q = lambda x: (np.clip(x, 0, 1)*255+.5).astype("u1"); return q(np.dstack([srgb(m(c)), m(a[..., None])])), q(m(g)*.5+.5), lin_
def reduz(P, UV, F, alvo):
    """Tronco leve: junta pontos em casas cada vez maiores ate caber em 'alvo' triangulos."""
    h = .01
    while True:
        k = np.floor(P/h).astype("i8"); _, i, inv = np.unique(np.column_stack([k, np.floor(UV*3)]), axis=0, return_index=True, return_inverse=True); f = inv.reshape(-1)[F]; f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]; f = f[np.unique(np.sort(f, 1), axis=0, return_index=True)[1]] if len(f) else f
        if len(f) <= alvo: return P[i], UV[i], f
        h *= 1.18
def normais(P, F): n = np.cross(P[F[:, 1]]-P[F[:, 0]], P[F[:, 2]]-P[F[:, 0]]); r = np.zeros_like(P); [np.add.at(r, F[:, k], n) for k in range(3)]; return unit(r)
def monta(nome, copa, tronco, casca, h_alvo, semente=1, cards=1000, tr=5000):
    """copa: [(P, UV, F, tx)] que vira raminho; tronco: (P, UV, F); casca: textura do tronco; h_alvo: altura final (m)"""
    rng = np.random.default_rng(semente); alto = max(p[0][:, 1].max() for p in copa); k = h_alvo/alto; copa = [(p*k, u, f, t) for p, u, f, t in copa]; tp, tu, tf = tronco; tp = tp*k
    todos = np.concatenate([p[::7] for p, *_ in copa]); mi, ma = todos.min(0), todos.max(0); ce = (mi+ma)/2; ce[1] = mi[1]*.55+ma[1]*.45; h = float((np.prod(ma-mi)*.35/(cards/2))**(1/3))
    while True:                         # maior detalhe que cabe na folha
        c = np.floor((todos-mi)/h).astype(int); u, q = np.unique(c, axis=0, return_counts=True); n = (q >= max(3, q.mean()*.04)).sum()
        if n*2 <= cards: break
        h *= 1.05
    px = h*1.55/T/SS; am = [pontos(*c_, px, rng, 14_000_000//len(copa)) for c_ in copa]; p, N, C, A = (np.concatenate([a[i] for a in am]) for i in range(4))
    # luz no miolo: quanto da copa ha do ponto para fora, contado em casas de meio metro
    g = max(.35, h*.45); dim = np.ceil((ma-mi)/g).astype(int)+3; q = np.floor((p-mi)/g).astype(int)+1; q = np.clip(q, 0, dim-1); den = np.zeros(dim, "f4"); np.add.at(den, tuple(q.T), 1); den = np.minimum(den/np.percentile(den[den > 0], 60), 1.5); oc = np.zeros_like(den)
    for d in np.array([(0, 1, 0), (1, 1, 0), (-1, 1, 0), (0, 1, 1), (0, 1, -1), (1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1)]): s = np.zeros_like(den); [np.add(s, np.roll(den, tuple(-d*e), (0, 1, 2)), out=s) for e in range(1, 6)]; oc += np.exp(-.55*s)/9
    C = C*(.42+.68*np.clip(oc[tuple(q.T)][:, None]*1.5, 0, 1)); fora = unit((p-ce)/np.array([1, 1.1, 1])); N = np.where(((N*fora).sum(1) < 0)[:, None], -N, N); N = unit(N*.55+fora*.6+np.array([0, .15, 0]))
    cel = np.floor((A-mi)/h).astype("i8"); cel = np.clip(cel, 0, 999); ch = cel[:, 0]*1_000_000+cel[:, 1]*1000+cel[:, 2]; u, inv, q = np.unique(ch, return_inverse=True, return_counts=True); bom = np.flatnonzero(q >= q.mean()*.04); bom = bom[np.argsort(-q[bom])][:cards//2]; novo = np.full(len(u), -1); novo[bom] = np.arange(len(bom)); cid = novo[inv]; ok = cid >= 0; P_, N_, C_, cid = p[ok], N[ok], C[ok], cid[ok]; nc = len(bom)
    cen = np.stack([np.bincount(cid, P_[:, i], nc)/np.bincount(cid, minlength=nc) for i in range(3)], 1).astype("f4"); az = np.arctan2(cen[:, 0]-ce[0], cen[:, 2]-ce[2])+rng.uniform(-.7, .7, nc); inc = rng.uniform(-.35, .5, nc); L = h*1.55; I, D, NN, CC, Q = [], [], [], [], []
    for v in range(2):                  # dois raminhos por casa, quase em cruz
        a = az+v*(np.pi/2+rng.uniform(-.3, .3, nc)); fr = np.stack([np.sin(a)*np.cos(inc), np.sin(inc), np.cos(a)*np.cos(inc)], 1); di = np.stack([np.cos(a), 0*a, -np.sin(a)], 1); ci = np.cross(fr, di); r = P_-cen[cid]; m = T*SS
        x = np.floor(((r*di[cid]).sum(1)/L+.5)*m).astype("i8"); y = np.floor((.5-(r*ci[cid]).sum(1)/L)*m).astype("i8"); d = (r*fr[cid]).sum(1); k_ = (x >= 1) & (x < m-1) & (y >= 1) & (y < m-1); I.append((cid[k_]+v*nc)*m*m+y[k_]*m+x[k_]); D.append(d[k_]); NN.append(N_[k_]); CC.append(C_[k_])
        Q.append(np.stack([cen-di*L/2-ci*L/2, cen+di*L/2-ci*L/2, cen+di*L/2+ci*L/2, cen-di*L/2+ci*L/2], 1))
    col = 32; c, g_, a = carimba(np.concatenate(I), np.concatenate(D), np.concatenate(NN), np.concatenate(CC), 2*nc, T); fc, fn, li = folha(c, g_, a, col); Q = np.concatenate(Q); i = np.arange(2*nc); x0, y0 = (i%col)/col, (i//col)/li; e = .5/T
    uv = np.stack([np.stack([x0+e/col, y0+(1-e)/li], 1), np.stack([x0+(1-e)/col, y0+(1-e)/li], 1), np.stack([x0+(1-e)/col, y0+e/li], 1), np.stack([x0+e/col, y0+e/li], 1)], 1); vp = Q.reshape(-1, 3); vn = unit(vp-ce); vf = (i[:, None, None]*4+np.array([[0, 1, 2], [0, 2, 3]])).reshape(-1, 3)
    # longe: 8 vistas em volta, tronco junto
    a_, b_, c_, _ = pontos(tp, tu, tf, casca, max(px*2, .012), rng, 2_000_000); alt = (np.floor((a_-mi)/g).astype(int)+1); dn = ((alt >= 0) & (alt < dim)).all(1); f_ = np.ones(len(a_), "f4"); f_[dn] = .42+.68*np.clip(oc[tuple(alt[dn].T)]*1.5, 0, 1); p2, n2, c2 = np.concatenate([p[::2], a_]), np.concatenate([N[::2], b_]), np.concatenate([C[::2], c_*f_[:, None]]); W = 512; lado = float(max(ma[1]*1.02, 2.04*np.abs(p2[:, [0, 2]]).max())); I, D, m = [], [], W*SS
    for v in range(8): a = v*np.pi/4; x = np.floor((p2[:, 0]*np.cos(a)-p2[:, 2]*np.sin(a))/lado*m+m/2).astype("i8"); y = np.floor((1-p2[:, 1]/lado)*m).astype("i8"); d = p2[:, 0]*np.sin(a)+p2[:, 2]*np.cos(a); k_ = (x >= 0) & (x < m) & (y >= 0) & (y < m); I.append(np.where(k_, v*m*m+y*m+x, -1)); D.append(d)
    I = np.concatenate(I); k_ = I >= 0; ic, ig, ia = carimba(I[k_], np.concatenate(D)[k_], np.tile(n2, (8, 1))[k_], np.tile(c2, (8, 1))[k_], 8, W); ec, en, _ = folha(ic, ig, ia, 4)
    tp, tu, tf = reduz(tp, tu, tf, tr); tn = normais(tp, tf)
    with open(os.path.join(S, nome+".arv"), "wb") as f:      # magico, altura, lado da vista, depois tronco e copa: n, m, vertices (8 f4), indices (u4)
        f.write(struct.pack("<4sff", b"ARV1", h_alvo, lado))
        for P, N0, U, F in ((tp, tn, tu, tf), (vp, vn, uv.reshape(-1, 2), vf)): f.write(struct.pack("<II", len(P), F.size)); f.write(np.column_stack([P, N0, U]).astype("<f4").tobytes()); f.write(F.astype("<u4").tobytes())
    for s, i in (("cor", fc), ("nor", fn), ("icor", ec), ("inor", en)): Image.fromarray(i).save(os.path.join(S, f"{nome}_{s}.png"), compress_level=3)
    Image.fromarray((np.clip(srgb(casca), 0, 1)*255+.5).astype("u1")).save(os.path.join(S, nome+"_casca.png"), compress_level=3); print(f"{nome}: {len(p)/1e6:.1f} M pontos, {2*nc} raminhos de {h:.2f} m, tronco {len(tf)}, folha {fc.shape[1]}x{fc.shape[0]}", flush=True)
def tubo(cam, rai, lados):
    """Galho: caminho (n x 3) com raio por ponto."""
    t = unit(np.gradient(cam, axis=0)); r = unit(np.cross(t, np.where(np.abs(t[:, 1:2]) > .9, [[1., 0, 0]], [[0, 1., 0]]))); b = np.cross(t, r); a = np.linspace(0, 2*np.pi, lados+1); n = len(cam); P = cam[:, None]+(r[:, None]*np.cos(a)[None, :, None]+b[:, None]*np.sin(a)[None, :, None])*rai[:, None, None]; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(cam, axis=0), axis=1))]
    uv = np.stack(np.broadcast_arrays(a[None]/(2*np.pi), s[:, None]/4), -1); i = (np.arange(n-1)[:, None]*(lados+1)+np.arange(lados)[None]).ravel(); F = np.concatenate([np.stack([i, i+lados+1, i+1], 1), np.stack([i+1, i+lados+1, i+lados+2], 1)]); return P.reshape(-1, 3), uv.reshape(-1, 2), F
def junta(L): o = np.cumsum([0]+[len(x[0]) for x in L]); return np.concatenate([x[0] for x in L]).astype("f4"), np.concatenate([x[1] for x in L]).astype("f4"), np.concatenate([x[2]+k for x, k in zip(L, o)])
def eucalipto(semente, H=24.):
    """Eucalipto de borda (E): tronco claro e reto, galhos que sobem, copa aberta em tufos, folha em lanca de 10 a 18 cm pendurada."""
    rng = np.random.default_rng(semente); grosso, fino, pontas = [], [], []
    def galho(p, d, L, r, nivel):
        n = 14 if nivel == 0 else 8; cam = [p]; d = unit(d)
        for i in range(n): d = unit(d+rng.normal(0, .028 if nivel == 0 else .13, 3)+np.array([0, .05 if nivel < 2 else -.05, 0])); cam.append(cam[-1]+d*L/n)
        cam = np.array(cam); f = np.linspace(0, 1, n+1); rai = r*(1-f*(.86 if nivel == 0 else .8)); rai = rai+(r*.45*np.exp(-f*22) if nivel == 0 else 0); (grosso if nivel < 2 else fino).append(tubo(cam, rai, 14 if nivel == 0 else 7 if nivel == 1 else 4))
        if nivel == 3: pontas.append(cam[2:]); return
        m = [rng.integers(17, 23), rng.integers(5, 8), rng.integers(4, 7)][nivel]
        for t in np.sort(rng.uniform([.36, .35, .25][nivel], 1, m)):
            j = min(int(t*n), n-1); q = cam[j]+(cam[j+1]-cam[j])*(t*n-j); e = unit(cam[j+1]-cam[j]); a = rng.uniform(0, 2*np.pi); w = unit(np.cross(e, [.3, .1, 1.])); w = w*np.cos(a)+np.cross(e, w)*np.sin(a); ab = rng.uniform(.6, 1.05) if nivel else rng.uniform(.65, 1.0)
            galho(q, e*np.cos(ab)+w*np.sin(ab), L*[rng.uniform(.17, .27)*(1.25-.65*t), rng.uniform(.34, .52), rng.uniform(.4, .62)][nivel], max(.004, rai[j]*[.42, .5, .5][nivel]), nivel+1)
    galho(np.zeros(3), np.array([rng.normal(0, .03), 1, rng.normal(0, .03)]), H, .27, 0); c = np.concatenate(pontas); q = rng.integers(0, len(c), 150_000); b = c[q]+rng.normal(0, .035, (len(q), 3)); m = len(q)
    L = rng.uniform(.10, .18, m); W = L*rng.uniform(.13, .19, m); a = rng.uniform(0, 2*np.pi, m); cai = rng.uniform(.25, 1.25, m); d = np.stack([np.cos(a)*np.cos(cai), -np.sin(cai), np.sin(a)*np.cos(cai)], 1); s = unit(np.cross(d, rng.normal(0, 1, (m, 3)))); g = np.array([0, -1., 0]); f = np.array([0, .3, .65, 1]); w = np.array([.12, 1, .72, 0]); P = []
    for t, k in zip(f, w): cx = b+d*(L*t)[:, None]+g*(L*.30*t*t)[:, None]; P += [cx-s*(W*k/2)[:, None], cx+s*(W*k/2)[:, None]]
    P = np.stack(P, 1).reshape(-1, 3).astype("f4"); F = np.array([[0, 1, 2], [1, 3, 2], [2, 3, 4], [3, 5, 4], [4, 5, 6]]); F = (np.arange(m)[:, None, None]*8+F).reshape(-1, 3); x = rng.random(m); tom = np.where(x[:, None] < .06, [[.20, .125, .05]], np.where(x[:, None] < .4, [[.082, .120, .036]], [[.048, .086, .028]]))*rng.uniform(.75, 1.25, (m, 1)); pal = np.zeros((256, 256, 3), "f4"); pal[:] = tom[:65536].reshape(256, 256, 3)
    k = np.arange(m)%65536; UV = np.repeat(np.stack([(k%256+.5)/256, (k//256+.5)/256], 1), 8, 0).astype("f4"); y, x = np.mgrid[0:1024, 0:512]/np.array([1024, 512])[:, None, None]; r = np.zeros((1024, 512), "f4")
    for o in range(1, 7): fx, fy = 2**o, max(1, 2**(o-2)); z = rng.random((fy, fx)); Z = np.asarray(Image.fromarray(np.tile(z, (3, 3)).astype("f4")).resize((512*3, 1024*3), Image.BICUBIC))[1024:2048, 512:1024]; r += Z*.62**o
    r = (r-r.min())/(r.max()-r.min()); s_ = lambda v, a, b: np.clip((v-a)/(b-a), 0, 1); casca = np.array([.40, .37, .31])*(1-s_(r, .5, .62)[..., None])+np.array([.22, .165, .115])*s_(r, .5, .62)[..., None]; casca = (casca*(.8+.4*r[..., None])).astype("f4"); G = junta(grosso); fi = junta(fino); return [(P, UV, F, pal), (*fi, np.array([.15, .10, .065], "f4"))], G, casca
def cria(n):
    if n.startswith("euc"): c, t, k = eucalipto(ord(n[-1])); return monta(n, c, t, k, {"a": 24, "b": 21, "c": 18, "d": 26}[n[-1]], tr=6000)
    pasta, m, alt = {"pinus": ("pine_sapling_medium", 0, 19), "pinus_b": ("pine_sapling_medium", 1, 16), "copa_a": ("jacaranda_tree", 0, 12.5), "copa_b": ("tree_small_02", 0, 8.5), "arbusto": ("island_tree_02", 0, 4.2)}[n]; P = gltf(pasta, m); g = [p for p in P if p[0].endswith(("trunk", "bark", "island_tree_02"))][0]
    monta(n, [p[1:] for p in P if p is not g], g[1:4], g[4][..., :3], alt)
if __name__ == "__main__":
    for n in sys.argv[1:]: cria(n)
