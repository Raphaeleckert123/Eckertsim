"""Especies de arvore de Taruma -> game/pistas/taruma/arvores_tar.glb. Doze plantas (duas de cada porte), tres niveis de detalhe: <especie>_<0|1|2>. Porte estimado pelas onboards.
UV2.x = luz que chega na folha (miolo escuro), UV2.y = quanto balanca com o vento."""
import os, sys, bpy, numpy as np
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(R, "tools/blender"))
from taruma import mat, mesh
un = lambda v: v/np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


class Planta:
    def __init__(s): s.V, s.F, s.U, s.W, s.n, s.ramos = [], [], [], [], 0, []
    def tubo(s, p, r, lados, casca, sw):                      # galho: aneis ao longo da linha
        t = un(np.gradient(p, axis=0)); e = un(np.cross(t, (.31, .95, .07))); f = np.cross(t, e); b = np.linspace(0, 2*np.pi, lados+1); m = lados+1; v = p[:, None]+(e[:, None]*np.cos(b)[None, :, None]+f[:, None]*np.sin(b)[None, :, None])*r[:, None, None]; c = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
        u = np.stack([np.broadcast_to(casca*.5+.02+b/2/np.pi*.46, (len(p), m)), np.repeat(c[:, None]/3.2, m, 1)], -1); i = (np.arange(len(p)-1)[:, None]*m+np.arange(lados)).ravel()+s.n
        s.V.append(v.reshape(-1, 3)); s.U.append(u.reshape(-1, 2)); s.W.append(np.stack([np.ones((len(p), m)), np.repeat(sw[:, None], m, 1)], -1).reshape(-1, 2)); s.F.append(np.c_[i, i+1, i+m+1, i+m]); s.n += v.shape[0]*m


def linha(r, p0, d, L, k, sobe, torto):                       # caminho do galho: sobe (ou cai) e entorta
    p = [np.array(p0, float)]; d = un(np.array(d, float))
    for _ in range(k): d = un(d+r.normal(0, torto, 3)+(0, 0, sobe)); p.append(p[-1]+d*L/k)
    return np.array(p)


def planta(e, H, seed):
    """e: 0 eucalipto, 1 pinus, 2 copa larga, 3 arbusto."""
    r = np.random.default_rng(seed); T = Planta(); casca = 0 if e == 0 else 1; r0 = H*(.0135, .0125, .022, .018)[e]; pontas = []
    troncos = 1 if e < 3 else 5
    for q in range(troncos):
        d0 = (r.normal(0, .03), r.normal(0, .03), 1) if e < 3 else (*(np.array([np.cos(q*1.26), np.sin(q*1.26)])*r.uniform(.35, .7)), 1); alt = H*((.95, .97, .62)[e] if e < 3 else r.uniform(.6, .85)); k = 12 if e < 3 else 6; tr = linha(r, (0, 0, -.4), d0, alt+.4, k, .06, (.022, .012, .07, .1)[e]); fr = np.linspace(0, 1, k+1); rt = r0*(1-.86*fr)*(1 if e < 3 else .5)+(.5*r0*np.exp(-fr*k*1.1) if e < 3 else 0); T.tubo(tr, rt, 9 if e < 3 else 5, casca, .25*fr**2)
        nb = (17, 30, 15, 6)[e]; ini = (.46, .50, .36, .25)[e]
        for j in range(nb):
            f = ini+(1-ini)*((j+r.random())/nb)**(.9 if e != 1 else 1.); f = min(f, .985); x = f*k; i = int(x); p = tr[i]*(1-x+i)+tr[min(i+1, k)]*(x-i); a = j*2.4+r.normal(0, .35); g = (f-ini)/(1-ini)
            if e == 0: L = H*(.045+.185*np.sin(np.pi*(.16+.80*g))**1.2)*r.uniform(.6, 1.25); inc, sobe, tz = r.uniform(.5, 1.2)+.5*g, .05, .11
            elif e == 1: L = H*(.24*(1-g)**.75+.045)*r.uniform(.8, 1.15); inc, sobe, tz = r.uniform(.05, .45)+.5*g, .05, .06
            elif e == 2: L = H*(.40-.10*g)*r.uniform(.62, 1.2); inc, sobe, tz = r.uniform(.35, .9)+.8*g, .03, .13
            else: L = H*.42*r.uniform(.7, 1.2); inc, sobe, tz = r.uniform(.3, 1.), .02, .14
            rb = max(.012, r0*(.36 if e != 1 else .22)*(1-.5*g)); b = linha(r, p, (np.cos(a), np.sin(a), inc), L, 5, sobe, tz); fb = np.linspace(0, 1, 6); T.tubo(b, rb*(1-.8*fb), 5 if e != 1 else 4, casca, .25*f*f+.35*fb); pontas.append((b[-1], un(b[-1]-b[-2]), f, 1.))
            for m_ in range((4, 5, 6, 4)[e]):
                fs = r.uniform(.35, .95); y = fs*5; i2 = int(y); p2 = b[i2]*(1-y+i2)+b[min(i2+1, 5)]*(y-i2); db = un(b[min(i2+1, 5)]-b[i2]); d2 = un(db+un(np.cross(db, r.normal(0, 1, 3)))*r.uniform(.6, 1.1)); L2 = L*r.uniform(.22, .42); c = linha(r, p2, d2, L2, 3, .03, .12); T.tubo(c, rb*.38*(1-.7*np.linspace(0, 1, 4)), 3, casca, .25*f*f+.35*fs+.2*np.linspace(0, 1, 4)); pontas.append((c[-1], un(c[-1]-c[-2]), f, fs)); pontas.append((c[2], un(c[2]-c[1]), f, fs))
    A = np.array([q[0] for q in pontas]); return T, A, np.array([q[1] for q in pontas]), r


def folhas(A, D, r, e, n, tam):
    """n ramos de folha nas pontas. A normal mistura a copa inteira com a moita de cada ponta: a luz separa uma moita da outra."""
    k = r.permutation(np.resize(np.arange(len(A)), n)); p = A[k]+r.normal(0, tam*.15, (n, 3)); d = un(D[k]+r.normal(0, .55, (n, 3))+(0, 0, (-.15, .25, .15, .2)[e])); w = un(np.cross(d, r.normal(0, 1, (n, 3)))); z = tam*r.uniform(.72, 1.25, n)[:, None]
    nz = un(np.cross(w, d)); c0, c1 = A.min(0), A.max(0); cen = (c0+c1)/2; raio = (c1-c0)/2+tam*.6; cant = [(-1, 0), (1, 0), (1, 1), (-1, 1)]; v = np.stack([p-d*z*.22+w*z*.5*a+d*z*b for a, b in cant], 1); rel = (v-cen)/raio; f = np.linalg.norm(rel, axis=-1)
    moita = un(v-(A[k]-D[k]*tam*.35)[:, None]+(0, 0, tam*.10)); luz = np.clip(.22+.52*f**1.5+.16*rel[..., 2]+.20*moita[..., 2], .12, 1)
    nn = un(un(rel*(1, 1, .8)+(0, 0, .22))*.62+moita*.55+nz[:, None]*np.sign((nz*(p-cen)).sum(1))[:, None, None]*.30); esp, lin_ = r.choice((-1, 1), n), r.integers(0, 2, n)
    U = np.stack([np.stack([e*.25+.25*((a*esp+1)/2*.99+.005), lin_*.5+.5*(b*.99+.005)], -1) for a, b in cant], 1); alt = np.clip(v[..., 2]/max(c1[2], 1), 0, 1); return v.reshape(-1, 3), np.arange(4*n).reshape(-1, 4), U.reshape(-1, 2), np.stack([luz, .25*alt**2+np.array([.35, .35, .7, .7])[None]*alt], -1).reshape(-1, 2), nn.reshape(-1, 3)


bpy.ops.wm.read_factory_settings(use_empty=True); im = lambda n: bpy.data.images.load(os.path.join(R, "game/pistas/taruma/texturas", n)); MF, MC = mat("folha_tar"), mat("casca_tar"); tot = {}
for nome, e, H, s in (("euc_a", 0, 25, 1), ("euc_b", 0, 19, 2), ("pinus", 1, 17, 3), ("copa_a", 2, 11, 4), ("copa_b", 2, 8, 5), ("arbusto", 3, 3.2, 6), ("euc_c", 0, 24, 11), ("euc_d", 0, 20, 12), ("pinus_b", 1, 16, 13), ("copa_c", 2, 11.5, 14), ("copa_d", 2, 7.5, 15), ("arbusto_b", 3, 2.7, 16)):
    T, A, D, r = planta(e, H, s); t = H*(.088, .092, .150, .34)[e]
    for nv, (n, k) in enumerate((((620, 760, 820, 200)[e], 1.), ((190, 220, 230, 64)[e], 1.62), ((36, 40, 42, 14)[e], 3.2))):
        v, f, u, w, nn = folhas(A, D, r, e, n, t*k); mesh(f"{nome}_{nv}_f", v, f, MF, u, uv2=w, nrm=nn); fim = (len(T.V), 1+(0 if e == 3 else (17, 30, 15)[e]), 1)[nv]
        if nv == 0: P_ = list(range(len(T.V)))
        elif nv == 1: P_ = [i for i, x in enumerate(T.V) if len(x) >= 24]
        else: P_ = [0] if e < 3 else []
        if P_:
            o, V, F = 0, [], []
            for i in P_: V.append(T.V[i]); F.append(T.F[i]-T.F[i].min()+o); o += len(T.V[i])
            mesh(f"{nome}_{nv}_c", np.vstack(V), np.vstack(F), MC, np.vstack([T.U[i] for i in P_]), True, np.vstack([T.W[i] for i in P_]))
        tot[f"{nome}_{nv}"] = 2*(n+(sum(len(x) for x in F) if P_ else 0))
for o_ in list(bpy.data.objects):      # tronco e galhos: a casca pesava mais que a copa
    if o_.type == "MESH" and o_.name.endswith("_c"): d_ = o_.modifiers.new("d", "DECIMATE"); d_.ratio = {"0": .42, "1": .36, "2": .22}[o_.name[-3]]
print(tot); bpy.ops.export_scene.gltf(filepath=os.path.join(R, "game/pistas/taruma/arvores_tar.glb"), export_format="GLB", export_apply=True)
