"""Poe limpador de para-brisa em carro fechado, direto no .glb: mede o vidro_frente, apoia braco e palheta nele e grava o eixo de giro.
Nos: limpador_eixo_<amplitude em centesimos>_<alcance em cm> (pivo; y sai do vidro, -z sobe por ele), o filho limpador, que o jogo gira, e o filho limpador_base, parafusado na chapa. Medidas do limpador ESTIMADAS.
Uso: limpador.py carro.glb [raio, 0 = automatico] [deslocamento lateral do pivo] (Aldee 118: 0 -.16); no mc40.glb so acrescenta a base (rode de novo depois de tools/blender/mc40.py)"""
import json, struct, sys, numpy as np
from scipy.interpolate import LinearNDInterpolator, NearestNDInterpolator
unit = lambda v: v/np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
def tubo(P, r, n=8):
    P = np.array(P); d = unit(np.gradient(P, axis=0)); a = unit(np.cross(d, [0, 1., 0] if abs(d[:, 1]).max() < .95 else [1., 0, 0])); b = np.cross(a, d); t = np.linspace(0, 2*np.pi, n, endpoint=False); V = np.concatenate([p+r*(np.cos(t)[:, None]*u+np.sin(t)[:, None]*w) for p, u, w in zip(P, a, b)]); N = np.concatenate([np.cos(t)[:, None]*u+np.sin(t)[:, None]*w for u, w in zip(a, b)]); k = len(P)
    F = np.array([q for i in range(k-1) for j in range(n) for q in ((i*n+j, i*n+(j+1) % n, i*n+n+j), (i*n+(j+1) % n, i*n+n+(j+1) % n, i*n+n+j))]); q = V.copy(); f1, f2 = q[:n], q[-n:]; F = np.concatenate([F, [(k*n, k*n+i+1, k*n+i) for i in range(1, n-1)], [(k*n+n, k*n+n+i, k*n+n+i+1) for i in range(1, n-1)]]); V = np.concatenate([V, f1, f2]); N = np.concatenate([N, np.tile(-d[0], (n, 1)), np.tile(d[-1], (n, 1))])      # tampas com canto vivo
    g = np.cross(V[F[:, 1]]-V[F[:, 0]], V[F[:, 2]]-V[F[:, 0]]); m = (g*N[F].mean(1)).sum(1) < 0; F[m] = F[m][:, ::-1]; return V, N, F
def le(arq):
    b = open(arq, "rb").read(); n = struct.unpack("<I", b[12:16])[0]; j = json.loads(b[20:20+n]); B = b[28+n:]; return j, B[:j["buffers"][0]["byteLength"]]
def vetor(j, B, i):
    a = j["accessors"][i]; v = j["bufferViews"][a["bufferView"]]; t = {5126: "<f4", 5125: "<u4", 5123: "<u2"}[a["componentType"]]; k = 3 if a["type"] == "VEC3" else 1; return np.frombuffer(B, t, a["count"]*k, v.get("byteOffset", 0)+a.get("byteOffset", 0)).reshape(-1, k)
def casca(j, B, c, r=.25, vidro=False):      # triangulos da carroceria perto do ponto c
    T = []
    for x in j["nodes"]:
        if "mesh" not in x or "scale" in x or x["name"].startswith(("limpador", "wheel", "driver", "helmet", "luva", "manga", "ombro", "cinto")) or (x["name"].startswith("vidro") and "mol" not in x["name"] and not vidro): continue
        d = np.array(x.get("translation", [0, 0, 0]))
        for p in j["meshes"][x["mesh"]]["primitives"]:
            P = vetor(j, B, p["attributes"]["POSITION"])+d; t = P[vetor(j, B, p["indices"]).reshape(-1, 3)]; T.append(t[(np.linalg.norm(t.mean(1)-c, axis=1) < r)])
    return np.concatenate(T)
def topo_em(T, o, Y):      # altura (ao longo de Y, a partir de o) da primeira chapa vista de cima
    e1, e2 = T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]; h = np.cross(-Y, e2); q = (e1*h).sum(1); ok = abs(q) > 1e-12; f = np.where(ok, 1/np.where(ok, q, 1), 0); s = (o+Y*.12)-T[:, 0]; u = f*(s*h).sum(1); g = np.cross(s, e1); v = f*(g@-Y); w = f*(e2*g).sum(1); k = ok & (u >= -1e-6) & (v >= -1e-6) & (u+v <= 1+1e-6) & (w > 0) & (w < .20); return .12-w[k].min() if k.any() else np.nan
def malha(j, B, ps, nome):      # junta as pecas e devolve o numero da malha
    V = np.concatenate([a[0] for a in ps]).astype("<f4"); N = np.concatenate([a[1] for a in ps]).astype("<f4"); o = np.cumsum([0]+[len(a[0]) for a in ps]); I = np.concatenate([a[2]+k for a, k in zip(ps, o)]).astype("<u4"); B += b"\0"*(-len(B) % 4); bv = []
    for d, t in ((V, 34962), (N, 34962), (np.zeros((len(V), 2), "<f4"), 34962), (I, 34963)): bv.append(len(j["bufferViews"])); j["bufferViews"].append(dict(buffer=0, byteOffset=len(B), byteLength=d.nbytes, target=t)); B += d.tobytes()
    a0 = len(j["accessors"]); j["accessors"] += [dict(bufferView=bv[0], componentType=5126, count=len(V), type="VEC3", min=V.min(0).tolist(), max=V.max(0).tolist()), dict(bufferView=bv[1], componentType=5126, count=len(V), type="VEC3"), dict(bufferView=bv[2], componentType=5126, count=len(V), type="VEC2"), dict(bufferView=bv[3], componentType=5125, count=I.size, type="SCALAR")]
    m = next(i for i, x in enumerate(j["materials"]) if x["name"] == "dark"); j["meshes"].append(dict(name=nome, primitives=[dict(attributes=dict(POSITION=a0, NORMAL=a0+1, TEXCOORD_0=a0+2), indices=a0+3, material=m)])); return len(j["meshes"])-1, B
def topo_sapata(alt): return max(alt(.042*r*np.cos(x), .022*r*np.sin(x)) for r in (0, .5, 1) for x in np.linspace(0, 2*np.pi, 16))
def suporte(alt, h):      # base parafusada, plana em cima e com saia ate a chapa: alt(x, z) = altura da chapa no quadro do pivo; h = altura do eixo
    n = 28; an = np.linspace(0, 2*np.pi, n, endpoint=False); plano = topo_sapata(alt); aneis = []      # sapata oval de 84 x 44 mm
    for r, d in ((1, None), (1, .0035), (.93, .005), (.55, .005), (.0, .005)): aneis.append([(.042*r*np.cos(x), plano+d if d is not None else min(alt(.042*np.cos(x), .022*np.sin(x))-.006, plano), .022*r*np.sin(x)) for x in an])
    V = np.concatenate(aneis); F = np.array([q for i in range(4) for k in range(n) for q in ((i*n+k, i*n+(k+1) % n, i*n+n+k), (i*n+(k+1) % n, i*n+n+(k+1) % n, i*n+n+k))]); fora = V-np.array([0, -.03, 0]); g = np.cross(V[F[:, 1]]-V[F[:, 0]], V[F[:, 2]]-V[F[:, 0]]); m = (g*fora[F].mean(1)).sum(1) < 0; F[m] = F[m][:, ::-1]; g[m] *= -1; N = np.zeros_like(V); [np.add.at(N, F[:, k], g) for k in range(3)]; ps = [(V, unit(N), F)]
    a = plano+.004; reto = lambda y0, y1, r, k=16, x=0: tubo([(x, y0, 0), (x, (y0+y1)/2, 0), (x, y1, 0)], r, k); ps += [reto(a, a+.012, .0165), reto(a, h-.004, .0115), reto(h-.010, h-.004, .0145)]      # colar, coluna e arruela
    for x in (-.031, .031): y = plano+.004; ps += [reto(y, y+.0075, .0072, 18, x), reto(y+.004, y+.0125, .0048, 6, x)]      # arruela e parafuso sextavado
    return ps
def grava(arq, j, B):
    j["buffers"][0]["byteLength"] = len(B); s = json.dumps(j, separators=(",", ":")).encode(); s += b" "*(-len(s) % 4); B += b"\0"*(-len(B) % 4); open(arq, "wb").write(struct.pack("<4sII", b"glTF", 2, 28+len(s)+len(B))+struct.pack("<I4s", len(s), b"JSON")+s+struct.pack("<I4s", len(B), b"BIN\0")+B)
def chapa(j, B, piv, X, Y, S):      # S = para onde z local aponta
    T = casca(j, B, piv, vidro=True); c = topo_em(T, piv, Y)      # com vidro: no Aldee 118 a aba dele cobre a base do capo
    assert not np.isnan(c), "sem chapa sob o pivo"
    def alt(x, z):
        v = topo_em(T, piv+X*x+S*z, Y); return c if np.isnan(v) or abs(v-c) > .030 else v
    return alt
def quat(M):
    K = np.array([[M[0, 0]-M[1, 1]-M[2, 2], 0, 0, 0], [M[0, 1]+M[1, 0], M[1, 1]-M[0, 0]-M[2, 2], 0, 0], [M[0, 2]+M[2, 0], M[1, 2]+M[2, 1], M[2, 2]-M[0, 0]-M[1, 1], 0], [M[2, 1]-M[1, 2], M[0, 2]-M[2, 0], M[1, 0]-M[0, 1], M[0, 0]+M[1, 1]+M[2, 2]]])/3; return np.linalg.eigh(K)[1][:, -1]
def base_mc40(arq):      # o MC40 ja tem braco e palheta proprios (giro no jogo.cpp): so ganha a base
    j, B = le(arq); assert not any(x["name"] == "limpador_base" for x in j["nodes"]), "ja tem"; piv = np.array([-.10, .765, -1.027]); Y = unit(np.array([0, .898, -.441])); S = np.array([0, -.441, -.898]); X = np.cross(Y, S); alt = chapa(j, B, piv, X, Y, S); e = max(topo_sapata(alt)+.018, .004); k, B = malha(j, B, suporte(alt, e)+[tubo([(0, e-.012, 0), (0, e, 0), (0, e+.010, 0)], .013, 16), tubo([(0, e+.008, 0), (0, e+.012, 0), (0, e+.016, 0)], .0075, 6)], "limpador_base"); j["nodes"].append(dict(name="limpador_base", mesh=k, translation=piv.tolist(), rotation=quat(np.stack([X, Y, S], 1)).tolist())); j["scenes"][j.get("scene", 0)]["nodes"].append(len(j["nodes"])-1); grava(arq, j, B); print("mc40 base, chapa a", round(float(alt(0, 0)), 4))
def poe(arq, raio=0, lado=0):
    j, B = le(arq); assert not any(x["name"].startswith("limpador") for x in j["nodes"]), "ja tem"
    x = next(x for x in j["nodes"] if x["name"] == "vidro_frente"); p = [p["attributes"] for p in j["meshes"][x["mesh"]]["primitives"]]; P = np.concatenate([vetor(j, B, q["POSITION"]) for q in p])+np.array(x.get("translation", [0, 0, 0])); N = np.concatenate([vetor(j, B, q["NORMAL"]) for q in p]); k = (N[:, 2] < -.2) & (N[:, 1] > 0); P, N = P[k], N[k]
    c = P[abs(P[:, 0]-lado) < .12]; ordem = c[:, 2].argsort(); pe, topo = c[ordem[:5]].mean(0), c[ordem[-5:]].mean(0); pe[0] = topo[0] = lado; U = unit(np.array([0, *(topo-pe)[1:]])); Y = np.array([0, -U[2], U[1]]); Y *= np.sign(Y[1]); X = np.array([1., 0, 0]); H = float((topo-pe)@U); F0 = -.034; R = raio or min(.90*H, .48)-F0      # pivo na chapa, 34 mm abaixo do vidro
    f = P-pe; q = np.stack([f@X, f@U], 1); h = f@Y; li, ne = LinearNDInterpolator(q, h), NearestNDInterpolator(q, h); alt = lambda a, r: (lambda v, w: w if np.isnan(v) else v)(float(li(r*np.sin(a), F0+r*np.cos(a))), float(ne(r*np.sin(a), F0+r*np.cos(a))))
    sy = np.linspace(.02, H-.02, 12); sx = [abs(q[abs(q[:, 1]-v) < .04, 0]+lado).max() for v in sy]; amp = 1.20
    while amp > .5 and (F0+R*.36*np.cos(amp) < .004 or abs(R*np.sin(amp))+abs(lado) > np.interp(F0+R*np.cos(amp), sy, sx)-.02 or abs(alt(amp, R*.6)-alt(0, R*.6)) > .06): amp -= .03
    p0 = pe+U*F0; Xl = np.cross(Y, -U); ch = chapa(j, B, p0, Xl, Y, -U); eixo = max(topo_sapata(ch)+.026, max(alt(a, r) for a in (-amp, 0, amp) for r in (.05, .10))+.004); piv = p0+Y*eixo; rs = np.linspace(R*.36, R, 14); L = lambda r, d: np.array([0, alt(0, r)-eixo+d, -r]); sobe = max(0, max(alt(a, r)-alt(0, r) for a in np.linspace(-amp, amp, 13) for r in rs))      # nunca entra no vidro nas pontas do curso
    ps = [tubo([(0, -.004, 0), (0, .006, 0), (0, .014, 0)], .0135, 16), tubo([(0, .012, 0), (0, .016, 0), (0, .020, 0)], .0075, 6), tubo([(0, .006, .012), (0, .008, -.03), *[tuple(L(r, sobe+.024)) for r in np.linspace(.11, R*.68, 6)]], .0055), tubo([tuple(L(R*.68, sobe+.024)), tuple(L(R*.68, sobe+.016)), tuple(L(R*.68, sobe+.008))], .0062), tubo([tuple(L(r, sobe+.006)) for r in rs], .0050), tubo([tuple(L(r, sobe+.014)) for r in rs[1:-1]], .0032)]
    mb, B = malha(j, B, suporte(lambda x, z: ch(x, z)-eixo, 0.), "limpador_base"); ml, B = malha(j, B, ps, "limpador"); k = len(j["nodes"]); j["nodes"] += [dict(name="limpador_eixo_%d_%d" % (round(amp*100), round(R*100)), translation=piv.tolist(), rotation=quat(np.stack([Xl, Y, -U], 1)).tolist(), children=[k+1, k+2]), dict(name="limpador", mesh=ml), dict(name="limpador_base", mesh=mb)]; j["scenes"][j.get("scene", 0)]["nodes"].append(k); grava(arq, j, B)
    print(arq.replace("\\", "/").split("/")[-1], "raio %.2f amplitude %.2f folga %.3f eixo %.3f chapa %.3f" % (R, amp, sobe, eixo, ch(0, 0)))
if __name__ == "__main__": base_mc40(sys.argv[1]) if "mc40" in sys.argv[1] else poe(sys.argv[1], *map(float, sys.argv[2:]))
