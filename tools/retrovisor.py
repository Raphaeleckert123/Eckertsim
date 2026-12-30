"""Retrovisores: troca a chapinha plana de cada `mirror_glass_*` por um espelho modelado no contorno da capa daquele carro.
Mede a capa com raios lancados do lado do piloto; vidro recuado e levemente convexo, moldura preta de bordo redondo.
uso: python tools/retrovisor.py [--mede folha.png] arquivo.glb ...   (rodar depois de exportar o carro; repetir nao muda nada)"""
import json, struct, sys, math
import numpy as np
COMP = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}; NUM = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}


class Glb:
    def __init__(s, arq):
        b = open(arq, "rb").read(); n = struct.unpack("<I", b[12:16])[0]; s.arq = arq; s.j = json.loads(b[20:20+n]); s.bin = bytearray(b[28+n:])

    def le(s, i):
        a = s.j["accessors"][i]; v = s.j["bufferViews"][a["bufferView"]]; t = COMP[a["componentType"]]; k = NUM[a["type"]]; o = v.get("byteOffset", 0)+a.get("byteOffset", 0); p = v.get("byteStride", 0) or k*np.dtype(t).itemsize
        c = np.frombuffer(bytes(s.bin[o:o+p*(a["count"]-1)+k*np.dtype(t).itemsize]), np.uint8); idx = np.arange(a["count"])[:, None]*p+np.arange(k*np.dtype(t).itemsize)
        return c[idx].copy().view(t).reshape(a["count"], k)

    def poe(s, m, tipo, alvo):
        while len(s.bin) % 4: s.bin.append(0)
        m = np.ascontiguousarray(m); s.j["bufferViews"].append({"buffer": 0, "byteOffset": len(s.bin), "byteLength": m.nbytes, "target": alvo}); s.bin += m.tobytes()
        a = {"bufferView": len(s.j["bufferViews"])-1, "componentType": 5126 if m.dtype == np.float32 else 5125, "count": len(m), "type": tipo}
        if tipo == "VEC3": a["min"] = m.min(0).tolist(); a["max"] = m.max(0).tolist()
        s.j["accessors"].append(a); return len(s.j["accessors"])-1

    def malha(s, nome, V, N, F, mat):
        at = {"POSITION": s.poe(V.astype(np.float32), "VEC3", 34962), "NORMAL": s.poe(N.astype(np.float32), "VEC3", 34962), "TEXCOORD_0": s.poe(np.zeros((len(V), 2), np.float32), "VEC2", 34962)}
        s.j["meshes"].append({"name": nome, "primitives": [{"attributes": at, "indices": s.poe(np.asarray(F, np.uint32).reshape(-1, 1), "SCALAR", 34963), "material": mat}]}); return len(s.j["meshes"])-1

    def grava(s):
        while len(s.bin) % 4: s.bin.append(0)
        s.j["buffers"][0]["byteLength"] = len(s.bin); t = json.dumps(s.j, separators=(",", ":"), ensure_ascii=False).encode(); t += b" "*(-len(t) % 4)
        open(s.arq, "wb").write(struct.pack("<4sII", b"glTF", 2, 28+len(t)+len(s.bin))+struct.pack("<I4s", len(t), b"JSON")+t+struct.pack("<I4s", len(s.bin), b"BIN\0")+bytes(s.bin))

    def mundo(s):
        M = {}
        def anda(i, P):
            n = s.j["nodes"][i]; L = np.eye(4)
            if "matrix" in n: L = np.array(n["matrix"], float).reshape(4, 4).T
            else:
                x, y, z, w = n.get("rotation", (0, 0, 0, 1)); R = np.array([[1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)], [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)], [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)]]); L[:3, :3] = R*np.array(n.get("scale", (1, 1, 1))); L[:3, 3] = n.get("translation", (0, 0, 0))
            M[i] = P@L
            for f in n.get("children", ()): anda(f, M[i])
        for i in s.j["scenes"][s.j.get("scene", 0)]["nodes"]: anda(i, np.eye(4))
        return M


def base(V, F):
    """Centro, normal (para o piloto, +z atras), eixos e meias medidas da chapinha."""
    P = V[F]; n = np.cross(P[:, 1]-P[:, 0], P[:, 2]-P[:, 0]); ar = np.linalg.norm(n, axis=1); k = np.argmax(ar); d = n/np.maximum(ar[:, None], 1e-12); jun = np.abs(d@d[k]) > .98; n = d[k]*(1 if d[k][2] > 0 else -1)
    f = P[jun & (ar > ar[k]*.5)].reshape(-1, 3); q = f@n; f = f[q > q.max()-.0004]; c = (f.min(0)+f.max(0))/2; u = np.cross([0, 1, 0], n); u /= np.linalg.norm(u); v = np.cross(n, u)
    return c, n, u, v, np.abs((f-c)@u).max(), np.abs((f-c)@v).max()


def raios(T, c, n, u, v, X, Y, longe=.05):
    """Profundidade (m, + para o piloto) do primeiro toque de cada raio que vem do piloto."""
    L = np.stack([(T-c)@u, (T-c)@v, (T-c)@n], -1); r = max(X.max(), Y.max()); ok = (L[..., 0].min(1) < r) & (L[..., 0].max(1) > -r) & (L[..., 1].min(1) < r) & (L[..., 1].max(1) > -r) & (L[..., 2].min(1) < longe) & (L[..., 2].max(1) > -.12)
    H = np.full(X.shape, -9.)
    for a, b, d in L[ok]:
        D = (b[0]-a[0])*(d[1]-a[1])-(b[1]-a[1])*(d[0]-a[0])
        if abs(D) < 1e-12: continue
        x0, x1 = np.searchsorted(X[0], (min(a[0], b[0], d[0]), max(a[0], b[0], d[0]))); y0, y1 = np.searchsorted(Y[:, 0], (min(a[1], b[1], d[1]), max(a[1], b[1], d[1])))
        if x0 == x1 or y0 == y1: continue
        x, y = X[y0:y1, x0:x1], Y[y0:y1, x0:x1]; s = ((x-a[0])*(d[1]-a[1])-(y-a[1])*(d[0]-a[0]))/D; t = ((b[0]-a[0])*(y-a[1])-(b[1]-a[1])*(x-a[0]))/D; z = a[2]+s*(b[2]-a[2])+t*(d[2]-a[2]); m = (s >= -1e-6) & (t >= -1e-6) & (s+t <= 1+1e-6) & (z < longe)
        S = H[y0:y1, x0:x1]; S[m] = np.maximum(S[m], z[m])
    return H


def triangulos(g, fora):
    M = g.mundo(); T = []
    for i, m in M.items():
        n = g.j["nodes"][i]
        if "mesh" not in n or n.get("name", "").startswith(fora): continue
        for p in g.j["meshes"][n["mesh"]]["primitives"]:
            V = g.le(p["attributes"]["POSITION"]).astype(float)@m[:3, :3].T+m[:3, 3]; F = g.le(p["indices"]).reshape(-1, 3) if "indices" in p else np.arange(len(V)).reshape(-1, 3); T.append(V[F])
    return np.concatenate(T)


if __name__ == "__main__" and "--mede" in sys.argv:
    from PIL import Image, ImageDraw
    sai = sys.argv[sys.argv.index("--mede")+1]; arqs = [a for a in sys.argv[1:] if a.endswith(".glb")]; fo = Image.new("RGB", (1200, 330*((len(arqs)+1)//2)), "white")
    for k, a in enumerate(arqs):
        g = Glb(a); M = g.mundo(); T = triangulos(g, ("mirror_glass", "mirror_frame"))
        for e, i in enumerate([i for i in M if g.j["nodes"][i].get("name", "").startswith("mirror_glass")]):
            p = g.j["meshes"][g.j["nodes"][i]["mesh"]]["primitives"][0]; m = M[i]; V = g.le(p["attributes"]["POSITION"])@m[:3, :3].T+m[:3, 3]; c, n, u, v, hu, hv = base(V, g.le(p["indices"]).reshape(-1, 3))
            X, Y = np.meshgrid(np.linspace(-.14, .14, 280), np.linspace(-.14, .14, 280)); H = raios(T, c, n, u, v, X, Y); q = np.clip((H+.06)/.08, 0, 1); im = np.uint8(np.stack([255*q, 255*q, 255*(H > -8)], -1))[::-1]; z = Image.fromarray(im); d = ImageDraw.Draw(z); s = 1000
            d.rectangle((140-hu*s, 140-hv*s, 140+hu*s, 140+hv*s), outline=(255, 0, 0)); x0 = (k % 2)*600+e*290+5; fo.paste(z, (x0, k//2*330+20)); ImageDraw.Draw(fo).text((x0, k//2*330+4), f"{a.split('/')[-1]} {g.j['nodes'][i]['name'][-1]} n={np.round(n, 2)} centro {H[140, 140]*1000:.0f} mm", fill="black")
    fo.save(sai)


def contorno(H, X, Y):
    """Silhueta da capa em volta do vidro, sem bracos: (centro, angulos, raios)."""
    from scipy import ndimage as nd
    p = X[0, 1]-X[0, 0]; disco = lambda r: (lambda k: np.add(*(x*x for x in np.mgrid[-k:k+1, -k:k+1])) <= k*k)(int(round(r/p))); m0 = nd.binary_fill_holes((H > -.028) & (H < .02)); col = m0[:, len(X)//2]; meio = len(Y)//2; assert col[meio], "sem capa atras do vidro"
    alt = (np.argmin(col[meio:])+np.argmin(col[meio::-1]))*p      # altura da capa: braco e tudo que for mais fino que metade dela
    m = nd.binary_opening(m0, disco(alt*.27)); m = nd.binary_dilation(m, disco(alt*.06)) & m0; r, _ = nd.label(m); q = r[meio, len(X)//2]; assert q, "capa pequena demais"
    m = r == q; c = np.array([(X[m].min()+X[m].max())/2, (Y[m].min()+Y[m].max())/2]); A = np.linspace(0, 2*np.pi, 96, endpoint=False); R = []
    for t in A:
        d = np.arange(0, .16, p/2); i = np.clip(((c[1]+d*math.sin(t)-Y[0, 0])/p).round().astype(int), 0, len(Y)-1); j = np.clip(((c[0]+d*math.cos(t)-X[0, 0])/p).round().astype(int), 0, X.shape[1]-1); f = ~m[i, j]; R.append(d[np.argmax(f)] if f.any() else d[-1])
    R = nd.gaussian_filter1d(np.array(R), 1.3, mode="wrap"); return c, A, R


def dentro(P, d):
    """Recua o contorno fechado P (n,2) d metros para dentro."""
    t = np.roll(P, -1, 0)-np.roll(P, 1, 0); t /= np.linalg.norm(t, axis=1)[:, None]; return P+np.stack([-t[:, 1], t[:, 0]], 1)*d


def liso(V, F):
    N = np.zeros_like(V); f = np.cross(V[F[:, 1]]-V[F[:, 0]], V[F[:, 2]]-V[F[:, 0]])
    for k in range(3): np.add.at(N, F[:, k], f)
    return N/np.maximum(np.linalg.norm(N, axis=1), 1e-12)[:, None]


def faz(arq):
    g = Glb(arq); M = g.mundo(); T = triangulos(g, ("mirror_glass", "mirror_frame")); nos = [i for i in M if g.j["nodes"][i].get("name", "").startswith("mirror_glass")]; feito = 0
    if any(n.get("name", "").startswith("mirror_frame") for n in g.j["nodes"]): return "ja tem"
    mat = None; inv = lambda m, P: (P-m[:3, 3])@np.linalg.inv(m[:3, :3]).T; txt = []
    for i in nos:
        p = g.j["meshes"][g.j["nodes"][i]["mesh"]]["primitives"][0]; m = M[i]; V = g.le(p["attributes"]["POSITION"])@m[:3, :3].T+m[:3, 3]; c, n, u, v, hu, hv = base(V, g.le(p["indices"]).reshape(-1, 3)); e = np.linspace(-.15, .15, 601); X, Y = np.meshgrid(e, e); H = raios(T, c, n, u, v, X, Y, .015)
        o, A, R = contorno(H, X, Y); P = o+np.stack([np.cos(A), np.sin(A)], 1)*R[:, None]; pega = lambda q: H[np.clip(((q[:, 1]+.15)/.0005).round().astype(int), 0, 600), np.clip(((q[:, 0]+.15)/.0005).round().astype(int), 0, 600)]
        # plano do fundo da capa, longe da borda
        W = np.concatenate([o+(dentro(P, .016)-o)*k for k in np.linspace(.1, 1, 12)]); z = pega(W); B = np.c_[np.ones(len(W)), W]; s = np.linalg.lstsq(B, z, rcond=None)[0]
        for _ in range(4): r = np.abs(z-B@s); w = r < max(.0008, 1.5*np.median(r)); s = np.linalg.lstsq(B[w], z[w], rcond=None)[0]
        plano = lambda q: s[0]+q@s[1:]; D = np.arange(.0012, .0165, .0006); ok = [np.percentile(np.abs(pega(dentro(P, d))-plano(dentro(P, d))), 80) < .0022 for d in D]; k = len(D)
        while k > 0 and ok[k-1]: k -= 1
        d0 = float(D[min(k, len(D)-1)])
        if d0 > .012:      # capa funda com braco grosso: vale o rebaixo onde o vidro assenta, ate o labio
            G = s[0]+s[1]*X+s[2]*Y; o, A, R = contorno(np.where(np.abs(H-G) < .0030, 0., -9.), X, Y); P = o+np.stack([np.cos(A), np.sin(A)], 1)*R[:, None]; d0 = .0004
        q = dentro(P, d0+.006); W = np.concatenate([o+(q-o)*k for k in np.linspace(.05, 1, 16)]); sobe = float(np.clip(np.percentile(pega(W)-plano(W), 97), 0, .006))
        em = lambda q, h: c+np.outer(q[:, 0], u)+np.outer(q[:, 1], v)+np.outer(plano(q)+sobe+h, n)
        # moldura: labio arredondado; a parede de fora desce para dentro da capa
        perfil = [(0, -.007), (0, .0010), (.0006, .0024), (.0018, .0034), (.0032, .0036), (.0044, .0030), (.0052, .0019), (.0054, .0006)]; K = len(A); an = np.concatenate([em(dentro(P, d0+a), h) for a, h in perfil]); f = [(a*K+b, a*K+(b+1) % K, (a+1)*K+(b+1) % K, (a+1)*K+b) for a in range(len(perfil)-1) for b in range(K)]; f = np.array([t for a, b, cc, d in f for t in ((a, b, cc), (a, cc, d))])
        ce = em(o[None], .0)[0]; nn = liso(an, f); a0 = 3*K
        if (nn[a0:a0+K]@n).mean() < 0: f = f[:, ::-1]; nn = -nn
        # vidro: aneis ate o centro, 1,5 mm de curvatura
        q = dentro(P, d0+.0050); S = np.linspace(1, 0, 9)[:-1]; vi = np.concatenate([em(o+(q-o)*k, .0009+.0015*(1-k*k)) for k in S]+[em(o[None], .0024)]); L = len(S); fv = [t for a in range(L-1) for b in range(K) for t in ((a*K+b, a*K+(b+1) % K, (a+1)*K+(b+1) % K), (a*K+b, (a+1)*K+(b+1) % K, (a+1)*K+b))]+[((L-1)*K+b, (L-1)*K+(b+1) % K, L*K) for b in range(K)]; fv = np.array(fv); nv = liso(vi, fv)
        if (nv@n).mean() < 0: fv = fv[:, ::-1]; nv = -nv
        if mat is None: g.j["materials"].append({"name": "moldura", "pbrMetallicRoughness": {"baseColorFactor": [.012, .012, .013, 1], "metallicFactor": 0, "roughnessFactor": .42}}); mat = len(g.j["materials"])-1
        J = m[:3, :3]; nl = lambda N: (lambda x: x/np.linalg.norm(x, axis=1)[:, None])(N@J); no = g.j["nodes"][i]; lado = no["name"].split("_")[-1]; no["mesh"] = g.malha(no["name"], inv(m, vi), nl(nv), fv, p["material"]); novo = {k: x for k, x in no.items() if k in ("translation", "rotation", "scale", "matrix")}; novo.update(name="mirror_frame_"+lado, mesh=g.malha("mirror_frame_"+lado, inv(m, an), nl(nn), f, mat)); g.j["nodes"].append(novo); z = len(g.j["nodes"])-1
        pai = next((x for x in g.j["nodes"] if i in x.get("children", ())), None); (pai["children"] if pai else g.j["scenes"][g.j.get("scene", 0)]["nodes"]).append(z); t = q.max(0)-q.min(0); txt.append(f"{lado} vidro {t[0]*1000:.0f}x{t[1]*1000:.0f} mm (era {hu*2000:.0f}x{hv*2000:.0f}), borda a {d0*1000:.1f}, sobe {sobe*1000:.1f}")
    if nos: g.grava()
    return "; ".join(txt) or "sem espelho"


if __name__ == "__main__" and "--mede" not in sys.argv:
    for a in sys.argv[1:]: print(a.replace("\\", "/").split("/")[-1], "|", faz(a))
