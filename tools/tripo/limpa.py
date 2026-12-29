"""Modelo do Tripo (glb, fbx ou obj) -> game/carros/<saida>/<saida>.glb pronto para o jogo. Guia: docs/tripo.md.
Uso: python tools/tripo/limpa.py carro.glb tools/tripo/carros/aldee118.json [--partes] [--saida arquivo.glb]
--partes: so lista as partes e grava uma imagem numerada em build/shots, para preencher "partes" e "vidro" na ficha."""
import json, math, os, sys
import bpy, bmesh, numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import malha as K
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
diz = lambda *a: print("LIMPA", *a, flush=True)


# ------------------------------------------------------------------ Blender <-> numpy
def entra(arq):
    bpy.ops.wm.read_factory_settings(use_empty=True); e = arq.lower().rsplit(".", 1)[-1]
    if e in ("glb", "gltf"): bpy.ops.import_scene.gltf(filepath=arq)
    elif e == "fbx": bpy.ops.import_scene.fbx(filepath=arq)
    elif e == "obj": bpy.ops.wm.obj_import(filepath=arq)
    else: sys.exit("formato nao aceito: use glb, fbx ou obj")
    ob = [o for o in bpy.data.objects if o.type == "MESH" and len(o.data.polygons)]
    for o in ob: o.data = o.data.copy(); o.data.transform(o.matrix_world); o.parent = None; o.matrix_world = Matrix.Identity(4); o.modifiers.clear()
    for o in list(bpy.data.objects):
        if o not in ob: bpy.data.objects.remove(o)
    return ob


def pts(o): v = np.empty(len(o.data.vertices)*3, "f4"); o.data.vertices.foreach_get("co", v); return v.reshape(-1, 3).astype(float)
def poe(o, V): o.data.vertices.foreach_set("co", V.astype("f4").ravel()); o.data.update()
def tri(o):
    me = o.data; me.calc_loop_triangles(); t = np.empty(len(me.loop_triangles)*3, "i4"); me.loop_triangles.foreach_get("vertices", t); p = np.empty(len(me.loop_triangles), "i4"); me.loop_triangles.foreach_get("polygon_index", p); return t.reshape(-1, 3), p
def n_tri(o): return sum(len(p.vertices)-2 for p in o.data.polygons)


def apaga(o, faces):
    """Apaga os poligonos marcados e os pontos que sobram."""
    if not faces.any(): return
    bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.faces[i] for i in np.where(faces)[0]], context="FACES"); bm.to_mesh(o.data); bm.free()


def separa(o, faces, nome):
    """Leva os poligonos marcados para um objeto novo."""
    q = o.copy(); q.data = o.data.copy(); q.name = nome; bpy.context.collection.objects.link(q); apaga(q, ~faces); apaga(o, faces); return q


def junta(ob, nome):
    ob = [o for o in ob if o]; bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in ob]; bpy.context.view_layer.objects.active = ob[0]
    if len(ob) > 1: bpy.ops.object.join()
    ob[0].name = nome; return ob[0]


# ------------------------------------------------------------------ passos
def endireita(ob, ficha):
    """Comprimento no eixo f, bico para a frente, eixo dianteiro em f = 0, chao em z = 0, tamanho pelo entre-eixos. Trabalha em mm (f, l, z)."""
    V = [pts(o) for o in ob]; T = np.concatenate(V); lx, ly = np.ptp(T[:, 0]), np.ptp(T[:, 1]); M = (lambda P: P[:, [0, 1, 2]].copy()) if lx > ly else (lambda P: np.c_[P[:, 1], -P[:, 0], P[:, 2]]); V = [M(v) for v in V]; F = []; o_ = 0
    for o, v in zip(ob, V): F.append(tri(o)[0]+o_); o_ += len(v)
    np.random.seed(0); P = K.trimesh.Trimesh(np.concatenate(V), np.concatenate(F), process=False).sample(2500000); fr = ficha["frente"]
    if fr == "auto":                                     # o bico e a ponta mais baixa: compara a altura do quinto da frente com a do quinto de tras
        a, b = np.percentile(P[:, 0], [20, 80]); vira = np.percentile(P[P[:, 0] > b, 2], 97) > np.percentile(P[P[:, 0] < a, 2], 97); diz("frente automatica:", "virei o carro" if vira else "mantida", "(confira na imagem)")
    else: vira = fr.startswith("-")
    S = np.array([-1, -1, 1.]) if vira else np.ones(3); V = [v*S for v in V]; P = P*S; comp = np.ptp(P[:, 0]); r = K.acha_rodas(P, comp)
    if r is None: sys.exit("nao achei os quatro pneus encostando no chao: confira se o carro veio em pe e com as rodas")
    k = ficha["entre_eixos"]/(r[0][0]-r[1][0]); z0 = np.percentile(P[:, 2], .02); lado = P[(abs(P[:, 0]-r[1][0]) < r[1][1]) | (abs(P[:, 0]-r[0][0]) < r[0][1])]; l0 = (np.percentile(lado[:, 1], .1)+np.percentile(lado[:, 1], 99.9))/2; diz(f"escala x{k:.4g}; raio dos pneus {r[0][1]*k:.0f} e {r[1][1]*k:.0f} mm; comprimento total {comp*k:.0f} mm")
    for o, v in zip(ob, V): poe(o, (v-[r[0][0], l0, z0])*k)
    return [r[0][1]*k, r[1][1]*k], (P-[r[0][0], l0, z0])*k


def solda(ob):
    for o in ob:
        bm = bmesh.new(); bm.from_mesh(o.data); n = len(bm.verts); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.05); bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=.02); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS"); diz(f"{o.name}: {n} pontos -> {len(bm.verts)} soldados"); bm.to_mesh(o.data); bm.free()
        if o.data.attributes.get("custom_normal"): o.data.attributes.remove(o.data.attributes["custom_normal"])


def soltos(ob, lim=40.):
    """Ilhas menores que lim mm, longe de tudo que e grande: farelo da geracao. Olha todas as partes juntas, porque o farelo pode vir como parte inteira."""
    D = [(o, pts(o), *tri(o)) for o in ob]; s = np.cumsum([0]+[len(d[1]) for d in D]); V = np.concatenate([d[1] for d in D]); mata, c = K.farelo(V, np.concatenate([d[2]+a for d, a in zip(D, s)]), lim)
    for (o, _, F, pol), a in zip(D, s):
        f = np.zeros(len(o.data.polygons), bool); f[pol] = mata[c[F[:, 0]+a]]; apaga(o, f)
        if f.all(): ob.remove(o); bpy.data.objects.remove(o)
    return int(mata.sum())


def esconde(ob, vidro, olho):
    """Tira o que nunca aparece (parede dupla, miolo) e vira para fora as faces trocadas."""
    for o in ob:                                         # primeiro cada ilha fica coerente
        bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()
    D = [(o, pts(o), *tri(o)) for o in ob]; V = np.concatenate([d[1] for d in D]); s = np.cumsum([0]+[len(d[1]) for d in D]); F = np.concatenate([d[2]+a for d, a in zip(D, s)]); tapa = np.concatenate([np.full(len(d[2]), d[0] not in vidro) for d in D]); fr, tr = K.vista(V, F, tapa, olho, 48); i = 0; mortas = viradas = 0
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    for o, v, f, pol in D:
        a, b = fr[i:i+len(f)], tr[i:i+len(f)]; i += len(f); n = len(v); _, c = connected_components(coo_matrix((np.ones(len(f)*2), (np.r_[f[:, 0], f[:, 1]], np.r_[f[:, 1], f[:, 2]])), (n, n)), False); w = np.zeros(c.max()+1); A = np.linalg.norm(np.cross(v[f[:, 1]]-v[f[:, 0]], v[f[:, 2]]-v[f[:, 0]]), axis=1); np.add.at(w, c[f[:, 0]], (a-b)*A); vira = w[c[f[:, 0]]] < 0
        ve = (a+b) > 0; vp = np.zeros(n, bool); vp[f[ve].ravel()] = True; ve |= vp[f].any(1); some = np.ones(len(o.data.polygons), bool); some[pol[ve]] = False; gira = np.zeros(len(o.data.polygons), bool); gira[pol[vira]] = True; mortas += some.sum(); viradas += (gira & ~some).sum(); bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table(); [bm.faces[k].normal_flip() for k in np.where(gira)[0]]; bm.to_mesh(o.data); bm.free(); apaga(o, some)
    diz(f"{mortas} faces escondidas apagadas, {viradas} viradas para fora")


def tapa_furos(ob, lim):
    t = 0
    for o in ob:
        bm = bmesh.new(); bm.from_mesh(o.data); e = {x for x in bm.edges if x.is_boundary}
        while e:
            p = [e.pop()]; laco = [p[0]]
            while p:
                for v in p.pop().verts:
                    for x in v.link_edges:
                        if x in e: e.discard(x); p.append(x); laco.append(x)
            if sum(x.calc_length() for x in laco) < lim: t += bool(bmesh.ops.holes_fill(bm, edges=laco, sides=0)["faces"])
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4]); bm.to_mesh(o.data); bm.free()
    diz(t, "furos pequenos tapados")


def simetriza(ob, tol):
    """Leva cada ponto para o meio do caminho ate o lado espelhado, so onde os dois lados diferem menos que tol mm: tira a ondulacao da geracao e deixa em paz o que e mesmo diferente (tomada de ar, volante). A pintura nao muda."""
    V = np.concatenate([pts(o) for o in ob]); F = []; s = 0
    for o in ob: F.append(tri(o)[0]+s); s += len(o.data.vertices)
    B = BVHTree.FromPolygons((V*[1, -1, 1]).tolist(), np.concatenate(F).tolist()[:: 1]); m = []
    N = np.concatenate([np.array([v.normal[:] for v in o.data.vertices]) for o in ob]); D = np.zeros_like(V)
    for i, v in enumerate(V):
        p, n, _, d = B.find_nearest(v, tol)
        if p is not None and -(n[0]*N[i, 0]+n[1]*N[i, 1]+n[2]*N[i, 2]) > .7: D[i] = (np.array(p)-v)*.5; m.append(d)          # o espelho inverte o sentido da normal
    s = 0
    for o in ob: n = len(o.data.vertices); poe(o, V[s:s+n]+D[s:s+n]); s += n
    diz(f"simetria: {len(m)*100//len(V)}% dos pontos ajustados, desvio medio {np.mean(m) if m else 0:.1f} mm")


def rodas(ob, raios, ficha):
    """Corta as quatro rodas num cilindro em volta de cada eixo, arredonda a banda e poe a origem no centro."""
    WB = ficha["entre_eixos"]; rd = {}
    for nome, (eixo, s) in K.RODAS.items():
        f0, r, larg = -WB*eixo, raios[eixo], ficha["largura_pneu"][eixo]; pedacos = []; fora = 0
        for o in ob:
            V = pts(o); q = np.hypot(V[:, 0]-f0, V[:, 2]-r); k = (q < r*.97) & (V[:, 1]*s > 300)
            if k.any(): fora = max(fora, np.percentile(V[k, 1]*s, 99.5))
        for o in list(ob):
            papel = ficha["partes"].get(o.name.split(".")[0], ""); V = pts(o); q = np.hypot(V[:, 0]-f0, V[:, 2]-r); dentro = (q < r*1.025) & (V[:, 1]*s > fora-larg-15) & (V[:, 1]*s < fora+25); pf = np.array([dentro[list(p.vertices)].all() for p in o.data.polygons], bool) if papel != "roda_"+nome else np.ones(len(o.data.polygons), bool)
            if not pf.any(): continue
            if pf.all(): ob.remove(o); pedacos.append(o)
            else: pedacos.append(separa(o, pf, "p"))
        if not pedacos: sys.exit(f"nao achei a roda {nome}")
        w = junta(pedacos, "wheel_"+nome); V = pts(w)-[f0, 0, r]; q = np.hypot(V[:, 0], V[:, 2]); R_ = np.percentile(q, 99); c = (V[:, 1].min()+V[:, 1].max())/2; b = np.round((V[:, 1]-c)/12).astype(int); banda = q > .93*R_
        for x in np.unique(b[banda]): k = banda & (b == x) & (q > .97*np.median(q[banda & (b == x)])); e = np.median(q[k]); V[k, 0] *= e/q[k]; V[k, 2] *= e/q[k]
        poe(w, V-[0, c, 0]); w["centro"] = (f0, c, float(R_)); rd[nome] = w; diz(f"wheel_{nome}: {n_tri(w)} triangulos, raio {R_:.0f}, largura {np.ptp(V[:, 1]):.0f}, l {c:.0f}")
    m = ficha["roda_modelo"]
    if m:                                                # as quatro iguais a melhor
        for nome, (e, s) in K.RODAS.items():
            if nome == m: continue
            a, w = rd[m], rd[nome]; q = a.data.copy(); V = np.empty(len(q.vertices)*3, "f4"); q.vertices.foreach_get("co", V); V = V.reshape(-1, 3); k = w["centro"][2]/a["centro"][2]; V = V*[k, np.ptp(pts(w)[:, 1])/np.ptp(V[:, 1]), k]
            if s != K.RODAS[m][1]: V = V*[-1, -1, 1]     # gira meia volta: nao espelha, os escritos continuam lidos
            q.vertices.foreach_set("co", V.astype("f4").ravel()); w.data = q
    return rd


def alivia(o, alvo, grupo=""):
    """Reduz para 'alvo' triangulos e devolve o brilho da malha cheia: o jogo nao le mapa de normais, entao a normal vai no proprio ponto."""
    n = n_tri(o); me = o.data; me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(40)); V0, (F0, _) = pts(o), tri(o); B = BVHTree.FromPolygons(V0.tolist(), F0.tolist()); N0 = np.array([v.normal[:] for v in me.vertices])
    if n > alvo: m = o.modifiers.new("d", "DECIMATE"); m.ratio = alvo/n; m.use_collapse_triangulate = True; m.vertex_group = grupo; m.vertex_group_factor = 100. if grupo else 1.; bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier="d")
    me = o.data; me.set_sharp_from_angle(angle=math.radians(40)); C = np.array([c.vector[:] for c in me.corner_normals]); V = pts(o); D = []; S = {}; L = np.empty(len(me.loops), "i4"); me.loops.foreach_get("vertex_index", L)
    for i, p in enumerate(V):
        q, _, f, d = B.find_nearest(p); D.append(d); a = F0[f]; w = np.array([1/(np.linalg.norm(V0[k]-np.array(q))+1e-3) for k in a]); S[i] = (N0[a]*w[:, None]).sum(0)
    H = np.array([S[i] for i in L]) if len(L) else C; H /= np.maximum(np.linalg.norm(H, axis=1, keepdims=True), 1e-9); k = (H*C).sum(1) > .82; C[k] = H[k]; D = np.array(D); d95 = np.percentile(D, 95) if len(D) else 0; diz(f"{o.name}: {n} -> {n_tri(o)} triangulos, 95% dos pontos a menos de {d95:.2f} mm da malha cheia"); return C


def materiais(ficha, vidro):
    """Um material por imagem de cor. O jogo le cor, metal, aspereza e verniz; normal, metal e aspereza em mapa sao descartados, entao entram como media."""
    lim = ficha["textura"]
    for i, m in enumerate([m for m in bpy.data.materials if m.users]):
        if not m.node_tree: continue
        p = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if p is None: continue
        def media(e, pad):
            if not p.inputs[e].is_linked: return p.inputs[e].default_value
            n, canal = p.inputs[e].links[0].from_node, 0
            if n.type in ("SEPARATE_COLOR", "SEPRGB"): canal = {"Red": 0, "Green": 1, "Blue": 2}.get(p.inputs[e].links[0].from_socket.name, 0); n = n.inputs[0].links[0].from_node if n.inputs[0].is_linked else n
            if n.type != "TEX_IMAGE" or not n.image: return pad
            a = np.empty(len(n.image.pixels), "f4"); n.image.pixels.foreach_get(a); return float(np.median(a[canal::4]))
        me, ru = media("Metallic", 0.), media("Roughness", .5); cor = p.inputs["Base Color"].links[0].from_node if p.inputs["Base Color"].is_linked else None
        for e in ("Metallic", "Roughness", "Normal", "Alpha", "Emission Color"):
            for k in list(p.inputs[e].links): m.node_tree.links.remove(k)
        p.inputs["Metallic"].default_value = me; p.inputs["Roughness"].default_value = max(ru, .2); p.inputs["Alpha"].default_value = 1
        if cor is not None and cor.type == "TEX_IMAGE" and cor.image:
            im = cor.image; w, h = im.size
            if max(w, h) > lim: im.scale(int(w*lim/max(w, h)), int(h*lim/max(w, h)))
        elif cor is not None: diz("aviso:", m.name, "tem cor montada por nos, sem imagem direta")
        m.name = "livery" if i == 0 else f"tripo_{i}"     # livery: verniz do jogo; nao usar "paint", que o jogo troca pela pintura dos rivais da Indy
        diz(f"material {m.name}: metal {me:.2f}, aspereza {ru:.2f}")
    if vidro: g = novo_mat("glass", (.30, .36, .40), .03, alfa=.16); [(o.data.materials.clear(), o.data.materials.append(g)) for o in vidro]


def novo_mat(n, c, asp, metal=0., alfa=1.):
    m = bpy.data.materials.new(n); m.use_nodes = True; p = m.node_tree.nodes["Principled BSDF"].inputs; p["Base Color"].default_value = (*c, 1); p["Roughness"].default_value = asp; p["Metallic"].default_value = metal; p["Alpha"].default_value = alfa
    if alfa < 1: m.surface_render_method = "BLENDED"
    return m


def volante(v):
    """Volante redondo de tres raios (no steering_rim). O jogo gira no eixo Z do no e poe a inclinacao de 18 graus."""
    r, t = v["raio"], 15.; a = np.linspace(0, 2*np.pi, 64, endpoint=False); b = np.linspace(0, 2*np.pi, 12, endpoint=False); V = [(t*math.sin(y), (r+t*math.cos(y))*math.cos(x), (r+t*math.cos(y))*math.sin(x)) for x in a for y in b]; F = [(i*12+j, i*12+(j+1) % 12, ((i+1) % 64)*12+(j+1) % 12, ((i+1) % 64)*12+j) for i in range(64) for j in range(12)]
    for x in (0, math.pi, 1.5*math.pi):
        c, s, o = math.cos(x), math.sin(x), len(V)
        for d in (28, r-6): V += [(e, d*c-q*s, d*s+q*c) for e, q in ((3, 12), (-3, 12), (-3, -12), (3, -12))]
        F += [(o+i, o+(i+1) % 4, o+4+(i+1) % 4, o+4+i) for i in range(4)]
    o = len(V); V += [(8, 40*math.cos(x), 40*math.sin(x)) for x in b]+[(-8, 40*math.cos(x), 40*math.sin(x)) for x in b]; F += [tuple(range(o, o+12)), tuple(range(o+23, o+11, -1))]+[(o+i, o+12+i, o+12+(i+1) % 12, o+(i+1) % 12) for i in range(12)]
    me = bpy.data.meshes.new("steering_rim"); me.from_pydata(V, [], F); me.materials.append(novo_mat("borracha", (.012, .012, .013), .6)); me.shade_smooth(); q = bpy.data.objects.new("steering_rim", me); bpy.context.collection.objects.link(q); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); q["centro"] = tuple(v["centro"]); return q


def final(o, A, C=None):
    """mm (f, l, z) -> metros do jogo, com a origem do no no centro da peca."""
    o.data.transform(Matrix(((0, -.001, 0, 0), (.001, 0, 0, 0), (0, 0, .001, 0), (0, 0, 0, 1))))
    if C is not None: me = o.data; N = np.stack([-C[:, 1], C[:, 0], C[:, 2]], 1).astype("f4"); me.shade_smooth(); me.attributes.new("custom_normal", "FLOAT_VECTOR", "CORNER").data.foreach_set("vector", N.ravel()); me.update()
    if "centro" in o: f, l, z = o["centro"]; o.location = (-l/1000, f/1000+A, z/1000)
    else: o.data.transform(Matrix.Translation((0, A, 0)))


def partes(ob):
    """Tabela das partes e imagem numerada (tres vistas), para dar papel a cada uma na ficha."""
    from PIL import Image, ImageDraw
    im = Image.new("RGB", (1500, 1300), "white"); g = ImageDraw.Draw(im); T = np.concatenate([pts(o) for o in ob]); lo, hi = T.min(0), T.max(0); k = 1400/(hi-lo)[0]; rng = np.random.default_rng(3)
    for i, o in enumerate(sorted(ob, key=lambda o: -np.ptp(pts(o), axis=0).prod())):
        V = pts(o); a, b = V.min(0), V.max(0); print(f"{o.name:28s} f {a[0]:6.0f}..{b[0]:6.0f}  l {a[1]:6.0f}..{b[1]:6.0f}  z {a[2]:5.0f}..{b[2]:5.0f}  {n_tri(o)} tri"); cor = tuple(int(x) for x in rng.integers(40, 210, 3)); P = V[rng.integers(0, len(V), min(len(V), 9000))]
        for (e, y0) in ((2, 520), (1, 980)):
            Y = lambda p: y0-(p[..., e]-(lo[e] if e == 2 else 0))*k; X = lambda p: 50+(hi[0]-p[..., 0])*k
            for x, y in zip(X(P), Y(P)): g.point((x, y), cor)
            c = (a+b)/2; g.text((X(c), Y(c)), o.name, "black")
    d = os.path.join(R, "build/shots"); os.makedirs(d, exist_ok=True); p = os.path.join(d, "tripo_partes.png"); im.save(p); diz("imagem em", p)


def limpa(arq, ficha, saida):
    WB = ficha["entre_eixos"]; A = WB*(1-ficha["frente_peso"])/1000; ob = entra(arq); raios, P = endireita(ob, ficha); solda(ob); ob = [o for o in ob if len(o.data.polygons)]
    for o in list(ob):
        if ficha["partes"].get(o.name.split(".")[0]) == "tira": ob.remove(o); bpy.data.objects.remove(o)
    diz(soltos(ob), "ilhas soltas apagadas"); vd = [o for o in ob if o.name.split(".")[0] in ficha["vidro"]]; esconde(ob, vd, ficha["olho"]); tapa_furos([o for o in ob if o not in vd], ficha["furo"])
    if ficha["simetria"]: simetriza([o for o in ob if o not in vd], ficha["simetria"])
    resto = [o for o in ob if o not in vd and ficha["partes"].get(o.name.split(".")[0]) != "volante"]; vol = [o for o in ob if ficha["partes"].get(o.name.split(".")[0]) == "volante"]; rd = rodas(resto, raios, ficha); materiais(ficha, vd); diz(soltos(resto), "sobras de corte apagadas"); corpo = junta(resto, "carroceria"); pecas = [(corpo, ficha["triangulos"])]+[(w, ficha["triangulos_roda"]) for w in rd.values()]
    if vol: v = junta(vol, "steering_rim"); V = pts(v); c = (V.min(0)+V.max(0))/2; poe(v, V-c); v["centro"] = tuple(c); pecas.append((v, 14000))
    elif ficha["volante"]: v = volante(ficha["volante"]); final(v, A)
    if vd: pecas.append((junta(vd, "vidro"), 6000))
    for o, n in pecas: final(o, A, alivia(o, n))
    os.makedirs(os.path.dirname(os.path.abspath(saida)), exist_ok=True); bpy.ops.export_scene.gltf(filepath=saida, export_format="GLB", export_apply=True, export_image_format="AUTO", export_yup=True); diz("gravado", saida, round(os.path.getsize(saida)/1e6, 1), "MB"); return raios


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if not x.startswith("--")]; ficha = K.le_ficha(a[1]); saida = sys.argv[sys.argv.index("--saida")+1] if "--saida" in sys.argv else os.path.join(R, "game/carros", ficha["saida"], ficha["saida"]+".glb")
    if "--partes" in sys.argv: ob = entra(a[0]); endireita(ob, ficha); partes(ob)
    else: limpa(a[0], ficha, saida)
