"""Ramos de folha modelados (cada folha e uma malha curva) e fotografados de cima -> game/pistas/taruma/texturas/tar_folhas.png (cor) e tar_folhas_n.png (relevo).
Colunas: eucalipto, pinus, copa larga, arbusto. Linhas: duas variantes. O galho nasce embaixo, no meio."""
import os, sys, bpy, numpy as np
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); Q = 1024; lin = lambda c: np.where(c <= .04045, c/12.92, ((c+.055)/1.055)**2.4)
un = lambda v: v/np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
COR = np.array([(104, 116, 78), (62, 80, 44), (74, 98, 42), (92, 108, 52)])/255.; VELHA = np.array([(140, 112, 62), (110, 88, 48), (128, 120, 46), (134, 126, 60)])/255.


def ramo(e, sem):
    r = np.random.default_rng(100*e+sem); P = []; Vt, Ft, Ct, nt = [], [], [], 0
    def galho(p, a, L, niv):                                                  # caminho no plano da foto, com um pouco de fundo
        nonlocal nt
        k = 14; c = [np.array(p, float)]; z = r.normal(0, .25)
        for _ in range(k): a += r.normal(0, .075); z += r.normal(0, .06); c.append(c[-1]+np.array([np.cos(a), np.sin(a), z*.5])*L/k)
        c = np.array(c); t = un(np.gradient(c, axis=0)); P.extend((c[i], t[i], niv, i/k) for i in range(2 if niv else 5, k+1)); w = (.0075, .0042, .0024)[niv]*(1-.7*np.linspace(0, 1, k+1))
        s = np.c_[-t[:, 1], t[:, 0], 0*w]; v = np.stack([c-s*w[:, None], c+[0, 0, 1]*w[:, None], c+s*w[:, None]], 1).reshape(-1, 3); i = np.arange(k)*3+nt
        for o in (0, 1): Ft.append(np.c_[i+o, i+o+1, i+o+4, i+o+3])
        Vt.append(v); Ct.append(np.tile((.30, .22, .15), (len(v), 1))*r.uniform(.8, 1.15)); nt += len(v)
        if niv < 2:
            for j in range(3, k, 2 if niv == 0 else 3): galho(c[j], a*.3+np.arctan2(t[j, 1], t[j, 0])*.7+r.choice((-1, 1))*r.uniform(.45, 1.0), L*(.50 if niv == 0 else .46)*(1.12-j/k*.62), niv+1)
    galho((.5, .0, 0), np.pi/2, .76, 0); P = [q for q in P if q[2] > 0 or q[3] > .45]; n = (900, 9000, 1500, 1700)[e]
    k = r.integers(0, len(P), n); p0 = np.array([P[i][0] for i in k]); t0 = np.array([P[i][1] for i in k])
    if e == 1:                                                                # agulhas em tufo, abrindo do galho
        d = un(t0*r.uniform(.5, 1.3, (n, 1))+r.normal(0, .55, (n, 3))); L = r.uniform(.07, .125, n); W = np.full(n, .0013); dob = np.zeros(n); cai = .012
    elif e == 0: d = un(t0*.35+np.c_[r.normal(0, .45, n), -r.uniform(.2, 1.1, n), r.normal(.1, .4, n)]); L = r.uniform(.075, .125, n); W = L*r.uniform(.075, .105, n); dob = r.uniform(-.2, .5, n); cai = .02      # foice, pendurada
    else: s_ = np.stack([-t0[:, 1], t0[:, 0], 0*t0[:, 0]], 1); d = un(t0*.7+s_*r.choice((-1, 1), (n, 1))*r.uniform(.4, 1.2, (n, 1))+r.normal(0, .3, (n, 3))); L = r.uniform(.045, .078, n)*(1 if e == 2 else .82); W = L*r.uniform(.22, .30, n); dob = r.uniform(.1, .7, n); cai = .010
    nz = un(np.c_[r.normal(0, .55, (n, 2)), np.ones(n)]); s = un(np.cross(d, nz)); nz = np.cross(s, d); u = np.linspace(0, 1, 7); perf = np.sin(np.pi*np.clip(u, .02, 1)**(.8 if e else .7))**.9; perf[-1] = .02
    curva = (.18*r.normal(0, 1, n) if e == 0 else np.zeros(n))[:, None]*(u-u*u)*L[:, None]; p0 = p0+r.normal(0, .006, (n, 3))+np.c_[np.zeros((n, 2)), r.uniform(-.03, .05, n)]
    eixo = p0[:, None]+d[:, None]*(u*L[:, None])[..., None]+s[:, None]*curva[..., None]-np.array([0, 0, 1])*(cai*u*u)[None, :, None]; me = perf[None]*W[:, None]
    v = np.stack([eixo-s[:, None]*me[..., None]+nz[:, None]*(me*dob[:, None])[..., None], eixo, eixo+s[:, None]*me[..., None]+nz[:, None]*(me*dob[:, None])[..., None]], 2).reshape(-1, 3)
    a = (np.arange(n)[:, None]*21+np.arange(6)*3).ravel()+nt; F = np.vstack(Ft+[np.c_[a, a+1, a+4, a+3], np.c_[a+1, a+2, a+5, a+4]]); c = COR[e]*(1+r.normal(0, .13, (n, 1))+r.normal(0, .045, (n, 3))); q = r.random(n) < (.045 if e != 1 else .03); c[q] = VELHA[e]*r.uniform(.7, 1.1, (q.sum(), 1))
    novo = np.clip((p0[:, 1]-.55)/.4, 0, 1)[:, None]*r.random((n, 1)); c = c*(1+.28*novo*(1.1, 1., .7)); c = np.repeat(c, 21, 0).reshape(n, 7, 3, 3); c[:, :, 1] *= 1.13; V = np.vstack(Vt+[v]); C = np.vstack(Ct+[c.reshape(-1, 3)])
    e0, e1 = np.quantile(V[:, 0], (.004, .996)); V[:, 0] = .5+(V[:, 0]-.5-(e0+e1-1)/2*np.clip(V[:, 1]/.3, 0, 1))*min(.94/(e1-e0), 1.45); V[:, 1] *= .97/np.quantile(V[:, 1], .998)      # enche o quadro; o pe do galho fica no meio
    m = .012; V[:, 0] = np.clip(V[:, 0], m, 1-m); V[:, 1] = np.minimum(V[:, 1], 1-m); return V, F, lin(np.clip(C, 0, 1))


bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; M = bpy.data.materials.new("m"); M.use_nodes = True; T = M.node_tree; T.nodes.clear(); N = T.nodes.new; lk = T.links.new
at = N("ShaderNodeVertexColor"); at.layer_name = "cor"; ao = N("ShaderNodeAmbientOcclusion"); ao.inputs["Distance"].default_value = .10; ao.samples = 8; mr = N("ShaderNodeMapRange"); mr.inputs["To Min"].default_value = .34; lk(ao.outputs["AO"], mr.inputs["Value"]); mu = N("ShaderNodeVectorMath"); mu.operation = "SCALE"; lk(at.outputs["Color"], mu.inputs[0]); lk(mr.outputs[0], mu.inputs["Scale"])
ge = N("ShaderNodeNewGeometry"); ma = N("ShaderNodeVectorMath"); ma.operation = "MULTIPLY_ADD"; lk(ge.outputs["Normal"], ma.inputs[0]); ma.inputs[1].default_value = ma.inputs[2].default_value = (.5, .5, .5); em = N("ShaderNodeEmission"); ou = N("ShaderNodeOutputMaterial"); lk(em.outputs[0], ou.inputs[0])
for e in range(4):
    for j in range(2):
        V, F, C = ramo(e, j); me = bpy.data.meshes.new("r"); me.from_pydata(V.tolist(), [], F.tolist()); me.shade_smooth(); a = me.color_attributes.new("cor", "FLOAT_COLOR", "POINT"); a.data.foreach_set("color", np.c_[C, np.ones(len(C))].astype("f4").ravel()); me.materials.append(M); o = bpy.data.objects.new("r", me); o.location = (e*3., j*3., 0); sc.collection.objects.link(o)      # longe um do outro: a sombra de um nao pega no outro
sc.render.engine = "CYCLES"; sc.cycles.samples = 16; sc.cycles.use_denoising = False; sc.cycles.max_bounces = 0; sc.render.film_transparent = True; sc.render.resolution_x = sc.render.resolution_y = Q; sc.render.image_settings.color_mode = "RGBA"; ca = bpy.data.cameras.new("c"); ca.type = "ORTHO"; ca.ortho_scale = 1.; co = bpy.data.objects.new("c", ca); sc.collection.objects.link(co); sc.camera = co
def foto(e, j):
    co.location = (e*3+.5, j*3+.5, 3); sc.render.image_settings.file_format = "OPEN_EXR"; f = os.path.join(R, "build/tmp/ramo.exr"); sc.render.filepath = f; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(f); a = np.empty(Q*Q*4, "f4"); im.pixels.foreach_get(a); bpy.data.images.remove(im); return a.reshape(Q, Q, 4)      # linha 0 embaixo, cor ja multiplicada pelo recorte
def enche(rgb, al, fundo):                                                    # cor das folhas espalhada no vazio: a borda nao escurece de longe
    n = rgb*1.; w = al*1.; out = rgb/np.maximum(al, 1e-4); falta = al < .5
    for d_ in (1, 2, 4, 8, 16, 32):
        for ax in (0, 1): n = n+np.roll(n, d_, ax)+np.roll(n, -d_, ax); w = w+np.roll(w, d_, ax)+np.roll(w, -d_, ax)
        ok = falta & (w > .05); out = np.where(ok, n/np.maximum(w, 1e-4), out); falta &= ~ok
    return np.where(falta, fundo, out)
A = np.zeros((2*Q, 4*Q, 4), "f4"); B = np.zeros((2*Q, 4*Q, 3), "f4")
for passo in (0, 1):
    lk((mu if passo == 0 else ma).outputs[0], em.inputs["Color"])
    for e in range(4):
        for j in range(2):
            a = foto(e, j); al = a[..., 3:]; s = (slice(j*Q, (j+1)*Q), slice(e*Q, (e+1)*Q))
            if passo == 0: c = enche(a[..., :3], al, a[..., :3].sum((0, 1))/al.sum()); A[s] = np.dstack([np.where(c <= .0031308, c*12.92, 1.055*np.maximum(c, 1e-6)**(1/2.4)-.055), al]); print("ramo", e, j, "cobre %.0f%%" % (al.mean()*100), flush=True)
            else: B[s] = enche(a[..., :3], al, np.array((.5, .5, 1.)))
A[:, [0, 1, -1, -2], 3] = 0
def grava(n, a):
    a = np.dstack([a, np.ones(a.shape[:2], "f4")]) if a.shape[2] == 3 else a; im = bpy.data.images.new(n, a.shape[1], a.shape[0], alpha=True); im.colorspace_settings.name = "Non-Color"; im.alpha_mode = "CHANNEL_PACKED"; im.pixels.foreach_set(np.clip(a, 0, 1).astype("f4").ravel()); im.filepath_raw = os.path.join(R, "game/pistas/taruma/texturas", n+".png"); im.file_format = "PNG"; im.save()
grava("tar_folhas", A); grava("tar_folhas_n", B)
