"""Entorno de Indianapolis: terreno de 7,2 km com foto NAIP, copa das arvores, casas, predios e o centro da cidade. Saida: game/pistas/ims/ims_longe.glb
Uso: blender -b --factory-startup -P tools/blender/entorno_ims.py"""
import bpy, os, struct, numpy as np
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); rng = np.random.default_rng(5)
b = open(os.path.join(R, "game/pistas/ims/ims.trk"), "rb").read(); N, M_ = struct.unpack("<ii", b[4:12]); ORG = np.array(struct.unpack("<3d", b[24:48])); P = np.frombuffer(b, "<f4", N*4, 80).reshape(N, 4)[:, :2].astype(float)
e = np.load(os.path.join(R, "data/ims_entorno.npz")); CX, CY, L = e["centro"]; Z = e["z"].astype(float)-ORG[2]; n = len(Z); PX = 2*L/n; O = np.array([CX, CY])-ORG[:2]; bb = e["bb"]-np.r_[ORG[:2], ORG[:2]]


def mat(nm, rgb, rough=.9, img=None):
    m = bpy.data.materials.new(nm); m.use_nodes = True; p = m.node_tree.nodes["Principled BSDF"]; p.inputs["Base Color"].default_value = (*rgb, 1); p.inputs["Roughness"].default_value = rough
    if img: t = m.node_tree.nodes.new("ShaderNodeTexImage"); t.image = img; m.node_tree.links.new(t.outputs[0], p.inputs["Base Color"])
    return m


def mesh(nm, v, f, m, uv=None, liso=False):
    me = bpy.data.meshes.new(nm); me.from_pydata(np.asarray(v, float).tolist(), [], [tuple(map(int, q)) for q in f]); me.update()
    if uv is not None: lay = me.uv_layers.new(name="UVMap"); li = np.empty(len(me.loops), "i4"); me.loops.foreach_get("vertex_index", li); lay.data.foreach_set("uv", np.asarray(uv, "f4")[li].ravel())
    if liso: me.shade_smooth()
    me.materials.append(m); bpy.context.collection.objects.link(bpy.data.objects.new(nm, me))


def z_em(q):
    u = np.clip((q-O+L)/PX-.5, 0, n-1.001); i = u.astype(int); w = u-i; return (Z[i[:, 1], i[:, 0]]*(1-w[:, 0])+Z[i[:, 1], i[:, 0]+1]*w[:, 0])*(1-w[:, 1])+(Z[i[:, 1]+1, i[:, 0]]*(1-w[:, 0])+Z[i[:, 1]+1, i[:, 0]+1]*w[:, 0])*w[:, 1]
def uv_em(q): return np.asarray(q)[:, :2]/(2*L)-O/(2*L)+.5
def faces(m): i = np.arange((m-1)*m).reshape(m-1, m)[:, :-1].ravel(); return np.c_[i, i+1, i+m+1, i+m]
def perto(q): return np.concatenate([np.sqrt(((q[a:a+4000, None]-P[None, ::8])**2).sum(2).min(1)) for a in range(0, len(q), 4000)])
def dentro(q):
    d = np.zeros(len(q), bool); A = P[::20]
    for a, c in zip(A, np.roll(A, -1, 0)): cz = (a[1] > q[:, 1]) != (c[1] > q[:, 1]); d ^= cz & (q[:, 0] < (c[0]-a[0])*(q[:, 1]-a[1])/(c[1]-a[1]+1e-12)+a[0])
    return d


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True); im = bpy.data.images.load(os.path.join(R, "data/raw/ims_longe/foto.jpg")); foto = mat("longe", (1, 1, 1), .95, im)
    g = np.arange(n)*PX+PX/2-L; X, Y = np.meshgrid(g, g); q = np.c_[X.ravel(), Y.ravel()]+O; z = Z.ravel().copy(); em = lambda p, m: (p[:, 0] > bb[0]+m) & (p[:, 0] < bb[2]-m) & (p[:, 1] > bb[1]+m) & (p[:, 1] < bb[3]-m)
    z[em(q, -2)] -= .5; f = faces(n); f = f[~em(q, 24)[f].all(1)]; mesh("terreno_longe", np.c_[q, z], f, foto, uv_em(q), True)
    # chao ate o horizonte
    i = np.r_[np.arange(n), np.arange(n)*n+n-1, n*n-1-np.arange(n), (n-1-np.arange(n))*n]; a = np.c_[q[i], z[i]]; c = np.c_[(q[i]-O)*4.2+O, np.full(len(i), z[i].mean()-6)]; k = len(i); mesh("horizonte", np.r_[a, c], [(j+k, (j+1) % k+k, (j+1) % k, j) for j in range(k)], mat("horizonte", (.075, .10, .055)), None, True)
    # copa continua, medida na foto
    a = np.asarray(rng.random((64, 64))); a = sum(np.kron(rng.random((256//k, 256//k)), np.ones((k, k)))*w for k, w in ((4, .3), (8, .4), (16, .3))); px = np.ones((256, 256, 4), "f4"); px[..., :3] = (a[..., None]**1.6*1.7+.12)*np.array([.17, .24, .10]); t_ = bpy.data.images.new("copa", 256, 256); t_.pixels.foreach_set(px.ravel()); t_.pack(); mc = mat("copa", (1, 1, 1), 1., t_)
    F0 = e["mato"]/255.; LIM = 1500.
    for nm, C in (("perto", F0), ("longe", F0.reshape(500, 2, 500, 2).mean((1, 3)))):
        m = len(C); h = 2*L/m; g = np.arange(m)*h+h/2-L; X, Y = np.meshgrid(g, g); q = np.c_[X.ravel(), Y.ravel()]+O; r = np.full(len(q), 9e3); k = np.hypot(*(q-O).T) < 2700; r[k] = perto(q[k]); t = (C.ravel() > .5) & (r > 165) & ~dentro(q); f = faces(m); rf = r[f].min(1); f = f[t[f].any(1) & (rf > 150) & ((rf < LIM) if nm == "perto" else (rf >= LIM))]
        q = q+rng.uniform(-.32*h, .32*h, q.shape); zc = z_em(q); zc = np.where(t, zc+rng.uniform(6.5, 14.5, len(q)), zc-1.); u, i = np.unique(f, return_inverse=True); mesh("copa_"+nm, np.c_[q, zc][u], i.reshape(-1, 4), mc, q[u]/31, True)
    # casas: paredes claras e telhado de duas aguas com a cor da propria foto
    K = e["casas"].astype(float); o = K[:, :2]+O; z0 = z_em(o); V, F, U, TV, TF = [[], [], []], [[], [], []], [], [], []
    for (x, y), (_, _, l, w, ang, alt), zz in zip(o, K, z0):
        ax = np.array([np.cos(ang), np.sin(ang)]); ay = np.array([-ax[1], ax[0]]); c = rng.integers(0, 3); o_ = len(V[c]); cq = [(x+ax[0]*a*l/2+ay[0]*s*w/2, y+ax[1]*a*l/2+ay[1]*s*w/2) for a, s in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; t = alt+min(2.6, w*.24)
        V[c] += [(*p, zz-1) for p in cq]+[(*p, zz+alt) for p in cq]+[(x-ax[0]*l/2, y-ax[1]*l/2, zz+t-.2), (x+ax[0]*l/2, y+ax[1]*l/2, zz+t-.2)]; F[c] += [(o_+a, o_+(a+1) % 4, o_+4+(a+1) % 4, o_+4+a) for a in range(4)]+[(o_+7, o_+4, o_+8), (o_+5, o_+6, o_+9)]
        o_ = len(TV); TV += [(x+ax[0]*a*(l/2+.4)+ay[0]*s*(w/2+.5), y+ax[1]*a*(l/2+.4)+ay[1]*s*(w/2+.5), zz+k_) for a, s, k_ in ((-1, -1, alt), (1, -1, alt), (1, 0, t), (-1, 0, t), (1, 1, alt), (-1, 1, alt))]; TF += [(o_, o_+1, o_+2, o_+3), (o_+3, o_+2, o_+4, o_+5)]
    for c, rgb in enumerate(((.62, .60, .55), (.42, .36, .30), (.30, .15, .11))): mesh(f"casas_{c}", V[c], F[c], mat(f"parede_{c}", rgb))
    mesh("telhados", TV, TF, foto, uv_em(np.array(TV)))
    # predios pelo contorno do mapa; os do centro ficam alem da foto
    V, F, TV, TF, AV, AF = [], [], [], [], [], []; j = 0
    for k, alt in zip(e["np"], e["alt"]):
        p = e["pontos"][j:j+k].astype(float)+O; j += k; fora = np.abs(p-O).max() > L-20; zz = z_em(p).min(); A, G = (AV, AF) if alt > 25 else (V, F); o_ = len(A); A += [(*a, zz-2) for a in p]+[(*a, zz+alt) for a in p]; G += [(o_+a, o_+(a+1) % k, o_+k+(a+1) % k, o_+k+a) for a in range(k)]
        if fora: G.append(tuple(range(o_+k, o_+2*k)))
        else: o_ = len(TV); TV += [(*a, zz+alt) for a in p]; TF.append(tuple(range(o_, o_+k)))
    mesh("predios", V, F, mat("predio", (.46, .44, .41), .8)); mesh("altos", AV, AF, mat("alto", (.24, .27, .31), .35)); mesh("lajes", TV, TF, foto, uv_em(np.array(TV)))
    out = os.path.join(R, "game/pistas/ims/ims_longe.glb"); bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", export_image_format="AUTO", export_apply=True)
    print("ENTORNO casas", len(K), "predios", len(e["alt"]), "tris", sum(len(p.vertices)-2 for o in bpy.data.objects for p in o.data.polygons), "MB", round(os.path.getsize(out)/1e6, 1))


main()
