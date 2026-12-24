"""Le e escreve KN5 (modelo do Assetto Corsa). Um no = dict(tipo 1 vazio/2 malha, nome, filhos, M | v, i, mat ...)."""
import struct
import numpy as np
VT = np.dtype([("p", "<f4", 3), ("n", "<f4", 3), ("uv", "<f4", 2), ("t", "<f4", 3)])
def le(caminho):
    d = open(caminho, "rb").read(); o = [6]
    def g(f): r = struct.unpack_from("<"+f, d, o[0]); o[0] += struct.calcsize("<"+f); return r if len(r) > 1 else r[0]
    def s(): n = g("i"); o[0] += n; return d[o[0]-n:o[0]].decode("utf8", "replace")
    assert d[:6] == b"sc6969"; ver = g("i"); ver > 5 and g("i"); tex = []
    for _ in range(g("i")): g("i"); nome = s(); n = g("i"); tex.append((nome, d[o[0]:o[0]+n])); o[0] += n
    mats = []
    for _ in range(g("i")):
        m = dict(nome=s(), shader=s(), blend=g("B"), teste=g("B"), prof=g("i") if ver > 4 else 0); m["prop"] = {}
        for _ in range(g("i")): k = s(); m["prop"][k] = g("10f")
        m["tex"] = [(s(), g("i"), s()) for _ in range(g("i"))]; mats.append(m)
    def no():
        t = g("i"); x = dict(tipo=t, nome=s()); nf = g("i"); x["ativo"] = g("B")
        if t == 1: x["M"] = np.array(g("16f")).reshape(4, 4)
        else:
            x["sombra"], x["visivel"], x["transp"] = g("3B")
            if t == 3:
                for _ in range(g("i")): s(); o[0] += 64
            n = g("i"); tam = 76 if t == 3 else 44; x["nv"] = n
            if t == 2: x["v"] = np.frombuffer(d, VT, n, o[0])
            o[0] += n*tam; n = g("i"); x["i"] = np.frombuffer(d, "<u2", n, o[0]); o[0] += 2*n; x["mat"], x["camada"] = g("2i"); x["lod"] = g("2f")
            if t == 2: x["esfera"] = g("4f"); x["render"] = g("B")
        x["filhos"] = [no() for _ in range(nf)]; return x
    r = no(); return dict(ver=ver, tex=tex, mats=mats, raiz=r, sobra=len(d)-o[0])
def grava(caminho, tex, mats, raiz):
    b = bytearray(b"sc6969"); w = lambda f, *a: b.extend(struct.pack("<"+f, *a))
    def s(x): x = x.encode("utf8"); w("i", len(x)); b.extend(x)
    w("i", 5); w("i", len(tex))
    for nome, dado in tex: w("i", 1); s(nome); w("i", len(dado)); b.extend(dado)
    w("i", len(mats))
    for m in mats:
        s(m["nome"]); s(m["shader"]); w("2B", m.get("blend", 0), m.get("teste", 0)); w("i", m.get("prof", 0)); w("i", len(m["prop"]))
        for k, v in m["prop"].items(): s(k); v = [v] if np.isscalar(v) else list(v); a = [0.]*10; (a.__setitem__(0, v[0]) if len(v) == 1 else a.__setitem__(slice(3, 6), v)); w("10f", *a)
        w("i", len(m["tex"]))
        for k, slot, nome in m["tex"]: s(k); w("i", slot); s(nome)
    def no(x):
        w("i", x["tipo"]); s(x["nome"]); w("i", len(x.get("filhos", []))); w("B", 1)
        if x["tipo"] == 1: w("16f", *np.asarray(x["M"], float).ravel())
        else:
            v = x["v"]; assert len(v) < 65536; P = v["p"]; c = (P.min(0)+P.max(0))/2; w("3B", x.get("sombra", 1), 1, x.get("transp", 0)); w("i", len(v)); b.extend(v.tobytes()); i = np.asarray(x["i"], "<u2"); w("i", len(i)); b.extend(i.tobytes())
            w("2i", x["mat"], x.get("camada", 0)); w("2f", 0, 0); w("4f", *c, float(np.linalg.norm(P-c, axis=1).max())); w("B", 1)
        for f in x.get("filhos", []): no(f)
    no(raiz); open(caminho, "wb").write(b)
