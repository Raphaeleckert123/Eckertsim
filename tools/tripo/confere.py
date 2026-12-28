"""Diz passa ou falha, item por item, de um carro .glb contra o que o motor do jogo exige e contra as medidas reais da ficha. Nao precisa do Blender.
Uso: python tools/tripo/confere.py game/carros/aldee118/aldee118.glb tools/tripo/carros/aldee118.json   (sai com codigo 1 se algo falhar)"""
import os, struct, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import malha as K


def confere(arq, ficha):
    g = K.Glb(arq); j = g.j; L = []; A = ficha["entre_eixos"]*(1-ficha["frente_peso"])/1000
    def diz(ok, item, txt): L.append((None if ok is None else bool(ok), item, txt))          # bool: numpy.False_ nao e False; ok: True passa, False falha, None aviso
    # arquivo
    ext = [e for e in j.get("extensionsRequired", []) if "draco" in e or "meshopt" in e or "webp" in e or "basisu" in e or "quantization" in e]; diz(not ext, "arquivo sem compressao", "o motor nao abre " + ", ".join(ext) if ext else "ok")
    ruim = []; lado = 0
    for i in j.get("images", []):
        if "bufferView" not in i: ruim.append("imagem fora do arquivo"); continue
        v = j["bufferViews"][i["bufferView"]]; b = g.bin[v.get("byteOffset", 0):v.get("byteOffset", 0)+v["byteLength"]]
        if b[:4] == b"\x89PNG": lado = max(lado, *struct.unpack(">II", b[16:24]))
        elif b[:2] == b"\xff\xd8":
            k = 2
            while k < len(b)-9:
                if b[k+1] in (0xC0, 0xC1, 0xC2): lado = max(lado, *struct.unpack(">HH", b[k+5:k+9])); break
                k += 2+struct.unpack(">H", b[k+2:k+4])[0]
        else: ruim.append("formato que nao e PNG nem JPEG")
    diz(not ruim, "imagens dentro do arquivo", ", ".join(ruim) or f"{len(j.get('images', []))} imagens"); diz(lado <= 4096, "tamanho da textura", f"maior lado {lado}")
    nos = dict((n, i) for i, n in g.nos()); falta = ["wheel_"+r for r in K.RODAS if "wheel_"+r not in nos]; diz(not falta, "quatro rodas separadas", "faltam " + ", ".join(falta) if falta else "ok")
    M = {n: g.malha(i, A) for n, i in nos.items()}; nt = {n: len(m[1]) for n, m in M.items()}; tot = sum(nt.values()); diz(tot <= 260000, "triangulos no total", f"{tot} (MRX 139 mil, MC40 179 mil)")
    if falta: return L
    diz(max(nt["wheel_"+r] for r in K.RODAS) <= 15000, "triangulos por roda", ", ".join(str(nt["wheel_"+r]) for r in K.RODAS))
    # rodas: lugar, chao, redondas, origem no centro
    C = {}; raio = {}; tort = []
    for r, (e, s) in K.RODAS.items():
        o = g.matriz(nos["wheel_"+r])[:3, 3]; c = np.array([-o[2]-A, -o[0], o[1]])*1000; V = M["wheel_"+r][0]; q = np.hypot(V[:, 0]-c[0], V[:, 2]-c[2]); a = np.arctan2(V[:, 2]-c[2], V[:, 0]-c[0]); R = np.array([q[(a >= x) & (a < x+np.pi/9)].max(initial=0) for x in np.arange(-np.pi, np.pi-1e-6, np.pi/9)]); C[r] = c; raio[r] = float(np.median(R)); tort.append(np.ptp(R))
    wb = np.mean([C["FL"][0]-C["RL"][0], C["FR"][0]-C["RR"][0]]); diz(abs(wb-ficha["entre_eixos"]) < 15 and C["FL"][0] > C["RL"][0], "entre-eixos e bico para a frente", f"{wb:.0f} mm, ficha {ficha['entre_eixos']}")
    diz(C["FL"][1] > 300 and C["FR"][1] < -300, "lado esquerdo e direito certos", f"FL em l {C['FL'][1]:.0f}, FR em {C['FR'][1]:.0f}"); d = max(abs(C[a][1]+C[b][1]) for a, b in (("FL", "FR"), ("RL", "RR"))); diz(d < 20, "rodas centradas no carro", f"diferenca de {d:.0f} mm entre os lados")
    ch = max(abs(M["wheel_"+r][0][:, 2].min()) for r in K.RODAS); diz(ch < 8, "pneus no chao", f"maior folga {ch:.1f} mm"); diz(max(tort) < 10, "rodas redondas", f"maior variacao do raio {max(tort):.1f} mm")
    # medidas reais
    corpo = [n for n in M if not n.startswith(("wheel_", "steering_rim"))]; P = np.concatenate([K.trimesh.Trimesh(*M[n][:2], process=False).sample(max(200, 800000*nt[n]//max(1, sum(nt[c] for c in corpo)))) for n in corpo])
    for nome, v, alvo, tol, org in K.mede(P, ficha["regua"], list(raio.values())): diz(v is not None and abs(v-alvo) <= abs(alvo)*tol, "medida: "+nome, "nada nessa caixa" if v is None else f"{v:.0f} mm, real {alvo} (tolerancia {tol*100:.0f}%, erro {(v-alvo)/abs(alvo)*100:+.1f}%)")
    # malha
    nomes = [m.get("name", "").split(".")[0] for m in j.get("materials", [])]; vid = [i for i, m in enumerate(j.get("materials", [])) if m.get("alphaMode") == "BLEND"]; V, F, T, N, o = [], [], [], [], 0
    for n in corpo+["wheel_"+r for r in K.RODAS]: v, f, k, u, nn = M[n]; V.append(v); F.append(f+o); T.append(~np.isin(k, vid)); N.append(nn); o += len(v)
    V, F, T, N = map(np.concatenate, (V, F, T, N)); ar = np.linalg.norm(np.cross(V[F[:, 1]]-V[F[:, 0]], V[F[:, 2]]-V[F[:, 0]]), axis=1)/2; fr, tr = K.vista(V, F, T, ficha["olho"], 48); esc = (fr+tr) == 0; w = ar.sum(); diz(True if ar[esc].sum()/w < .05 else None, "sem miolo escondido", f"{ar[esc].sum()/w*100:.1f}% da area nunca aparece: so pesa")
    cor = ~esc; Nf = N[F].sum(1); g_ = np.cross(V[F[:, 1]]-V[F[:, 0]], V[F[:, 2]]-V[F[:, 0]]); lado_ = np.where((g_*Nf).sum(1) > 0, 1, -1); certo = np.where(lado_ > 0, fr, tr) >= np.where(lado_ > 0, tr, fr); diz(ar[cor & certo].sum()/max(ar[cor].sum(), 1e-9) > .95, "normais para fora", f"{ar[cor & certo].sum()/max(ar[cor].sum(), 1e-9)*100:.1f}% da area visivel")
    U = np.unique(np.round(V, 2), axis=0, return_inverse=True)[1].ravel()[F]; bom = (U[:, 0] != U[:, 1]) & (U[:, 1] != U[:, 2]) & (U[:, 0] != U[:, 2]); diz((~bom).mean() < .005, "sem triangulo degenerado", f"{(~bom).sum()}"); E = np.sort(np.concatenate([U[bom][:, [0, 1]], U[bom][:, [1, 2]], U[bom][:, [2, 0]]]), 1); ue, ct = np.unique(E, axis=0, return_counts=True); X = np.zeros((U.max()+1, 3)); X[U.ravel()] = V[F.ravel()]; ab = ue[ct == 1]; Lb = np.linalg.norm(X[ab[:, 0]]-X[ab[:, 1]], axis=1).sum()/1000
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    n = len(X); c = connected_components(coo_matrix((np.ones(len(ab)), (ab[:, 0], ab[:, 1])), (n, n)), False)[1] if len(ab) else np.zeros(n, int); s = np.bincount(c[ab[:, 0]], np.linalg.norm(X[ab[:, 0]]-X[ab[:, 1]], axis=1)) if len(ab) else np.zeros(1); pq = int(((s > 0) & (s < ficha["furo"])).sum()); diz(pq < 10, "sem furos pequenos", f"{pq} abaixo de {ficha['furo']} mm de contorno; {Lb:.1f} m de borda aberta no total")
    far = int(K.farelo(X, U[bom])[0].sum()); diz(far == 0, "sem pedaco voando", f"{far}")
    a, b = K.assimetria(V, F); diz(a < 6, "simetria dos lados", f"mediana {a:.1f} mm, 90% abaixo de {b:.0f}")
    # o que o motor procura pelo nome
    pin = [i for i, x in enumerate(nomes) if x == "paint" and "baseColorTexture" in j["materials"][i].get("pbrMetallicRoughness", {})]; diz(not pin, "material com nome livre", "'paint' com textura seria trocado pela pintura da Indy nos rivais" if pin else "ok"); uv = all(np.isfinite(M[n][3]).all() for n in corpo if any("baseColorTexture" in j["materials"][k].get("pbrMetallicRoughness", {}) for k in np.unique(M[n][2]) if k < len(j.get("materials", [])))); diz(uv, "pintura com mapa (UV)", "ok" if uv else "ha peca com textura e sem UV")
    diz("steering_rim" in nos or None, "volante separado", "ok" if "steering_rim" in nos else "sem o no steering_rim o volante nao gira"); diz(bool(vid) or None, "vidro separado", "ok" if vid else "sem vidro a camera de dentro fica cega"); diz(("helmet" in nos) or None, "piloto", "ok" if "helmet" in nos else "sem capacete"); diz(any(x.startswith("mirror_glass") for x in nos) or None, "retrovisor com reflexo", "ok" if any(x.startswith("mirror_glass") for x in nos) else "sem os nos mirror_glass_L e mirror_glass_R")
    return L


if __name__ == "__main__":
    L = confere(sys.argv[1], K.le_ficha(sys.argv[2]))
    for ok, i, t in L: print({True: "PASSA", False: "FALHA", None: "AVISO"}[ok], "|", i, "|", t)
    f = sum(o is False for o, _, _ in L); print(f"\n{'REPROVADO' if f else 'APROVADO'}: {sum(o is True for o, _, _ in L)} passam, {f} falham, {sum(o is None for o, _, _ in L)} avisos"); sys.exit(bool(f))
