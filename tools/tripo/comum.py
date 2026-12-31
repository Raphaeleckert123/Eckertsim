"""Pecas que todo carro do Tripo recebe depois da limpeza: rodas novas, piloto, volante, mostrador, pedais, vidro e espelho.
Coordenadas em metros (f, l, z) como em tools/blender/ir18.py. O volante, os bracos e o mostrador sao os do MRX (volante_mrx.py, cabine.py)."""
import math, os, sys
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path[:0] = [os.path.join(R, "tools/blender"), os.path.join(R, "tools/tripo")]
import bpy, numpy as np
import ir18 as I, painel as K, volante_mrx as VM, cabine as C, limpa as L
from ir18 import obj, tube, plate, lathe


def comeca(wb, frente):
    bpy.ops.wm.read_factory_settings(use_empty=True); I.WB = wb; I.A = wb*(1-frente); K.Y0[0] = I.A; I.MAT.clear(); m = I.mat; VM.materiais(); K.MAT = I.MAT
    m("rubber", (.018, .018, .019), .82); m("rim", (.020, .020, .022), .45, .3); m("rim_prata", (.42, .43, .45), .30, .85); m("metal", (.45, .46, .48), .32, .9); m("disc", (.20, .20, .21), .42, .8); m("dark", (.012, .012, .013), .7); m("carbon", (.016, .016, .018), .38, .1); m("caliper", (.45, .02, .02), .4)
    m("suit", (.020, .075, .36), .85); m("white", (.80, .80, .80), .25); m("visor", (.012, .014, .018), .08, .2); m("glass", (.30, .36, .40), .03, 0, 0, .16); m("accent", (.60, .02, .02), .4); m("red_light", (.55, .012, .012), .25); m("lampada", (.90, .92, .95), .12); m("cromo", (.75, .76, .78), .12, .95); m("display", (.02, .02, .025), .25); m("cinta", (.45, .012, .016), .8); m("cinza", (.10, .10, .105), .6)


def fita(nome, P, larg, mat, esp=.004):
    """Tira achatada: P = [(f, l, z)], largura no eixo l."""
    P = np.array(P, float); P = K.suave(P*1000, 8, False)/1000; d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; n = np.cross(d, [0, 1., 0]); n /= np.linalg.norm(n, axis=1)[:, None]; b = np.cross(n, d); V = []
    for p, q, c in zip(P, n, b): V += [tuple(p+c*larg/2*s+q*esp*u) for s, u in ((-1, 0), (1, 0), (1, 1), (-1, 1))]
    k = len(P); return obj(nome, V, [(i*4+j, i*4+(j+1) % 4, i*4+4+(j+1) % 4, i*4+4+j) for i in range(k-1) for j in range(4)]+[(0, 1, 2, 3), tuple(range(4*k-4, 4*k))], mat)


def aneis(nome, S, mat, k=36):
    """Tronco: S = [(f, l, z, meia largura, meia espessura)], aneis perpendiculares ao caminho."""
    S = np.array(S, float); t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(S[:, :3], axis=0), axis=1))]; q = np.linspace(0, t[-1], 28); S = I.pchip(t, S, q); d = np.gradient(S[:, :3], axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; V = []
    for s, u in zip(S, d):
        n = np.cross(u, [0, 1., 0]); n /= np.linalg.norm(n)
        for a in np.linspace(0, 2*math.pi, k, endpoint=False): c, e = math.cos(a), math.sin(a); V.append(tuple(s[:3]+np.array([0, 1., 0])*s[3]*math.copysign(abs(c)**.8, c)+n*s[4]*math.copysign(abs(e)**.85, e)))
    m = len(S); return obj(nome, V, [(i*k+j, i*k+(j+1) % k, (i+1)*k+(j+1) % k, (i+1)*k+j) for i in range(m-1) for j in range(k)]+[tuple(range(k)), tuple(range(len(V)-k, len(V)))], mat)


def roda(tag, o, r, w, s, aro, estilo):
    """Pneu liso torneado, aro, disco e cubo. estilo 'furos': roda preta de disco com cinco janelas; 'raios': n raios duplos prateados."""
    h = w/2; k = 96; b = .024; a = aro; lado = [(a+(r-b-a)*u, h*(.955+.075*math.sin(math.pi*min(1, u*1.1)))) for u in np.linspace(0, 1, 7)]; sh = [(r-b+b*math.sin(x), h-b*.9+b*math.cos(x)) for x in np.linspace(.35, 1.45, 6)]; half = lado+sh; V, F = lathe(half+[(r, 0)]+[(q, -y) for q, y in half[::-1]], k, o, s); M = [0]*len(F)
    def add(v, f, m): n = len(V); V.extend(v); F.extend(tuple(x+n for x in q) for q in f); M.extend([m]*len(f))
    pol = lambda rr, x, y: (o[0]+rr*math.cos(x), o[1]+s*y, o[2]+rr*math.sin(x))
    add(*lathe([(.05, h*.02), (.135, h*.02), (.135, -h*.12), (.05, -h*.12)], 48, o, s), 3)
    if estilo == "furos":
        add(*lathe([(a, h*.93), (a+.003, h*.99), (a-.006, h*1.0), (a-.012, h*.95), (a-.013, h*.80)], k, o, s), 5); add(*lathe([(a-.013, h*.80), (a-.020, h*.62), (a-.030, h*.40), (a-.034, -h*.8), (a, -h*.9)], k, o, s), 1)
        re, ri = a-.026, .046; g = [ri, .062, .078, .083, .118, .123, re]; yy = lambda q: h*float(np.interp(q, [ri, .062, .085, .12, re], [.60, .60, .46, .44, .47])); n = 120; dentro = lambda j: (j % 24) in range(5, 19)
        for e in (0, -.006):                             # face e fundo
            v = [pol(q, 2*math.pi*j/n, yy(q)+e) for q in g for j in range(n)]; add(v, [(i*n+j, i*n+(j+1) % n, (i+1)*n+(j+1) % n, (i+1)*n+j) for i in range(len(g)-1) for j in range(n) if not (i in (3,) and dentro(j) or i in (2, 4) and (j % 24) in range(7, 17))], 1)
        for c in range(5):                               # parede das janelas
            Q = [(.083, 5), (.083, 7), (.078, 7), (.078, 17), (.083, 17), (.083, 19), (.118, 19), (.118, 17), (.123, 17), (.123, 7), (.118, 7), (.118, 5)]; v = [pol(q, 2*math.pi*(c*24+j)/n, yy(q)+e) for e in (0, -.014) for q, j in Q]; add(v, [(i, (i+1) % 12, 12+(i+1) % 12, 12+i) for i in range(12)], 1)
        for c in range(4): x = 2*math.pi*c/4+.4; p = (o[0]+.040*math.cos(x), o[1], o[2]+.040*math.sin(x)); add(*lathe([(0, h*.60+.012), (.0085, h*.60+.012), (.0095, h*.60+.002), (.0095, h*.60-.004)], 6, p, s), 2)
        add(*lathe([(0, h*.60+.022), (.018, h*.60+.022), (.024, h*.60+.016), (.026, h*.60), (ri+.002, h*.60)], 32, o, s), 1)
    elif isinstance(estilo, tuple) and estilo[0] == "y":       # raios finos que abrem em Y (roda de prototipo, porca central)
        add(*lathe([(a, h*.93), (a+.004, h*.99), (a-.004, h*1.0), (a-.009, h*.94), (a-.013, h*.70), (a-.022, h*.30), (a-.028, -h*.8), (a, -h*.9)], k, o, s), 5); add(*lathe([(0, h*.50), (.046, h*.50), (.054, h*.44), (.056, h*.20), (0, h*.20)], 40, o, s), 5); add(*lathe([(0, h*.66), (.021, h*.66), (.026, h*.60), (.027, h*.50)], 6, o, s), 6); add(*lathe([(0, h*.69), (.012, h*.69), (.014, h*.66)], 24, o, s), 1)
        P1 = estilo[1]; gr = estilo[2] if len(estilo) > 2 else 1.; passo = 2*math.pi/P1; meio = .44
        def raio_(c0, c1, r0, r1, w0, w1, y0, y1, m=6):
            v = []
            for u in np.linspace(0, 1, m):
                rr = r0+(r1-r0)*u; x = c0+(c1-c0)*u+.12; hw = (w0+(w1-w0)*u)*gr; yt = h*(y0+(y1-y0)*u**1.3); ca, sa = math.cos(x), math.sin(x)
                for q, y in ((-hw, yt-.020), (-hw*.6, yt), (hw*.6, yt), (hw, yt-.020)): v.append((o[0]+rr*ca-q*sa, o[1]+s*y, o[2]+rr*sa+q*ca))
            add(v, [(i*4+c, i*4+(c+1) % 4, i*4+4+(c+1) % 4, i*4+4+c) for i in range(m-1) for c in range(4)], 5)
        if len(estilo) > 3:                              # Y largo de forquilha rasa (roda de GT com porca grande): hastes vizinhas correm paralelas
            add(*lathe([(0, h*.60), (.070, h*.60), (.084, h*.56), (.088, h*.48), (.088, h*.25), (0, h*.25)], 48, o, s), 5); add(*lathe([(0, h*.66), (.034, h*.66), (.048, h*.65), (.052, h*.62), (.052, h*.58)], 40, o, s), 6); add(*lathe([(0, h*.70), (.013, h*.70), (.017, h*.66)], 24, o, s), 1)
            an = lambda r_: .10+(passo*.31-.10)*(r_-.115)/(a-.012-.115)
            for j in range(P1): [raio_(j*passo+e*an(.070), j*passo+e*an(a-.012), .070, a-.012, .0250, .0140, .56, .88) for e in (1, -1)]
            return obj("wheel_"+tag, V, F, ["rubber", "rim", "metal", "disc", "white", "rim_prata", "caliper"], M, origin=o)
        rm = .046+(a-.060)*meio
        for j in range(P1):
            x = j*passo; raio_(x, x, .044, rm+.006, .0105, .0085, .46, .56); [raio_(x, x+e*passo*.25, rm-.004, a-.012, .0068, .0056, .555, .86) for e in (1, -1)]
    else:
        P1 = 5 if not isinstance(estilo, tuple) else estilo[1]
        add(*lathe([(a, h*.93), (a+.003, h*.99), (a-.006, h*1.0), (a-.014, h*.93), (a-.018, h*.55), (a-.030, h*.25), (a-.034, -h*.8), (a, -h*.9)], k, o, s), 5); add(*lathe([(0, h*.62), (.020, h*.62), (.026, h*.56), (.030, h*.50), (.056, h*.48), (.062, h*.42), (.060, h*.22), (0, h*.22)], 40, o, s), 5); add(*lathe([(0, h*.66), (.017, h*.66), (.019, h*.61)], 28, o, s), 1)
        for j in range(P1):
            x = 2*math.pi*j/P1+.15; m = 7; v = []
            for u in np.linspace(0, 1, m):
                rr = .046+(a-.017-.046)*u; hw = .0125-.0045*u+.006*max(0, u-.8)/.2; y0 = h*(.48+.36*u**1.6); y1 = y0-.026+.008*u; ca, sa = math.cos(x), math.sin(x)
                for q, y in ((-hw, y1), (-hw*.75, y0), (hw*.75, y0), (hw, y1)): v.append((o[0]+rr*ca-q*sa, o[1]+s*y, o[2]+rr*sa+q*ca))
            add(v, [(i*4+c, i*4+(c+1) % 4, i*4+4+(c+1) % 4, i*4+4+c) for i in range(m-1) for c in range(4)], 5)
        for c in range(5): x = 2*math.pi*c/5; p = (o[0]+.044*math.cos(x), o[1], o[2]+.044*math.sin(x)); add(*lathe([(0, h*.52), (.007, h*.52), (.008, h*.47)], 6, p, s), 2)
    return obj("wheel_"+tag, V, F, ["rubber", "rim", "metal", "disc", "white", "rim_prata", "caliper"], M, origin=o)


def rodas(rf, rr, tf, tr, wf, wr, aro, estilo, li=.50):
    for t, o, r, w, s in (("FL", (0, tf/2, rf), rf, wf, 1), ("FR", (0, -tf/2, rf), rf, wf, -1), ("RL", (-I.WB, tr/2, rr), rr, wr, 1), ("RR", (-I.WB, -tr/2, rr), rr, wr, -1)):
        roda(t, o, r, w, s, aro, estilo); tube("cubo_"+t, [(o[0], s*li, r), (o[0], s*(abs(o[1])-w*.05), r)], .045, "dark", 14); plate("pinca_"+t, [(o[0]-.145, r-.05), (o[0]-.145, r+.06), (o[0]-.092, r+.05), (o[0]-.092, r-.04)], "l", *sorted((s*(abs(o[1])-.045), s*(abs(o[1])+.012))), "caliper", .005)


def piloto(o, quadril, ombro, cabeca, joelho, pe, dirz=1., cor="suit_az", apoio=None, vol="mrx"):
    """o: centro do volante. Os demais: (f, z) no plano do banco. Bracos e maos do MRX, que o jogo move."""
    l0 = o[1]; rim = VM.volante(o, vol); VM.mostrador((o[0]+.097, l0, o[2]+.052)); C.F0, C.Z0 = o[0]*1000, o[2]*1000
    C.OMB, C.COT = np.array([ombro[0]*1000+15, 172., ombro[1]*1000-25]), np.array([(ombro[0]*.42+o[0]*.58)*1000-45, 224., (min(o[2], ombro[1])-.115)*1000]); C.PUL = (160., -40., -66.); C.bracos(rim)
    for n in ("manga_L", "manga_R", "ante_L", "ante_R"): bpy.data.objects[n].location.x -= l0
    for n, q in (("luva_L", .5), ("luva_R", .5), ("manga_L", .5), ("manga_R", .5), ("ante_L", .5), ("ante_R", .5)): reduz(bpy.data.objects[n], q)
    T = lambda u: (quadril[0]*(1-u)+ombro[0]*u, l0, quadril[1]*(1-u)+ombro[1]*u); D = []
    D.append(aneis("p", [(*T(-.10), .150, .090), (*T(.10), .172, .112), (*T(.40), .160, .112), (*T(.72), .188, .122), (*T(.95), .196, .104), (*T(1.08), .120, .074), (*T(1.20), .064, .060), (*T(1.40), .058, .058)], cor))
    for s in (1, -1):
        Q = K.suave([(quadril[0]*1000+20, (l0+s*.088)*1000, quadril[1]*1000+10), ((quadril[0]+joelho[0])*500, (l0+s*.106)*1000, (quadril[1]+joelho[1])*500+28), (joelho[0]*1000, (l0+s*.112)*1000, joelho[1]*1000), ((joelho[0]+pe[0])*500, (l0+s*.100)*1000, (joelho[1]+pe[1])*500+18), (pe[0]*1000, (l0+s*.088)*1000, pe[1]*1000)], 14, False)/1000; u = np.linspace(0, 1, len(Q)); D.append(tube("perna", [tuple(q) for q in Q], np.interp(u, (0, .3, .5, .62, .85, 1), (.084, .078, .064, .060, .050, .044)), cor, 20)); D.append(tube("bota", [(pe[0]-.02, l0+s*.088, pe[1]), (pe[0]+.03, l0+s*.088, pe[1]), (pe[0]+.055, l0+s*.088, pe[1]+.05), (pe[0]+.065, l0+s*.088, pe[1]+.13)], [.048, .050, .044, .030], "dark", 16))
        u_ = np.array([ombro[0]-quadril[0], ombro[1]-quadril[1]]); u_ /= np.linalg.norm(u_); n = np.array([u_[1], -u_[0]]); n *= np.sign(n[0]); X = lambda t, e, l: (T(t)[0]+n[0]*e, l, T(t)[2]+n[1]*e); D.append(fita("cinto", [(ombro[0]-.10, l0+s*.085, ombro[1]+.045), (ombro[0]-.02, l0+s*.085, ombro[1]+.085), X(.90, .118, l0+s*.082), X(.70, .128, l0+s*.072), X(.42, .118, l0+s*.050), X(.16, .118, l0+s*.022)], .050, "cinta")); D.append(fita("cinto2", [X(.13, .118, l0+s*.02), X(.10, .110, l0+s*.10), X(.02, .06, l0+s*.168)], .045, "cinta"))
    D.append(tube("fivela", [X(.14, .112, l0), X(.14, .132, l0)], .030, "metal", 24)); junta("driver", D)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=44, ring_count=28, radius=1); h = bpy.context.object; h.name = "helmet"; h.scale = (.126, .152, .134); h.location = I.B3((cabeca[0], l0, cabeca[1])); h.data.materials.append(I.MAT["white"]); h.data.materials.append(I.MAT["visor"]); h.data.materials.append(I.MAT["dark"]); h.data.shade_smooth()
    for p in h.data.polygons: c = p.center; p.material_index = 1 if c.y > .30 and -.22 < c.z < .34 else 2 if c.z < -.80 else 0
    if apoio: plate("headpad", [(apoio[0], apoio[1]), (apoio[0]+.035, apoio[1]), (apoio[0]+.035, apoio[1]+.17), (apoio[0], apoio[1]+.17)], "l", l0-.11, l0+.11, "dark", .012)
    return rim


def junta(nome, D): return K.junta_obj(nome, D)


def reduz(b, q):
    md = b.modifiers.new("d", "DECIMATE"); md.ratio = q; me = bpy.data.meshes.new_from_object(b.evaluated_get(bpy.context.evaluated_depsgraph_get())); b.modifiers.clear(); b.data = me; [me.attributes.remove(me.attributes[x]) for x in ("custom_normal",) if x in me.attributes]; me.shade_smooth()


def pedais(f, l, z):
    for k, (x, w) in enumerate(((-.095, .034), (0, .034), (.085, .030))): plate(f"pedal_{k}", [(f, z), (f+.012, z), (f+.048, z+.12), (f+.036, z+.12)], "l", l-x-w, l-x+w, "aluminio", .003); tube(f"pedal_h{k}", [(f+.020, l-x, z+.05), (f+.055, l-x, z-.06)], .008, "metal", 10)


def alavanca(f, l, z):
    tube("cambio_b", [(f, l, z-.02), (f, l, z+.018)], [.045, .034], "borracha", 24); tube("cambio_h", [(f, l, z), (f-.015, l, z+.10), (f-.035, l, z+.19)], .008, "metal", 12); bpy.ops.mesh.primitive_uv_sphere_add(segments=22, ring_count=14, radius=.024); b = bpy.context.object; b.name = "cambio_bola"; b.location = I.B3((f-.038, l, z+.205)); b.data.materials.append(I.MAT["preto"]); b.data.shade_smooth()


def chaves(f, l0, l1, z0, z1):
    """Placa de aluminio na face do painel, virada para tras: chave geral, partida, cinco alavancas e duas luzes. Sem textos."""
    plate("chaves_placa", [(f, z0), (f+.012, z0), (f+.012, z1), (f, z1)], "l", l0, l1, "aluminio", .002); w = l1-l0; zc = (z0+z1)/2
    P = lambda x, z, r, a, m, k=20: tube("chv", [(f+.004, l1-x*w, z), (f-a, l1-x*w, z)], r, m, k)
    P(.12, zc, .021, .006, "metal", 28); P(.12, zc, .0155, .026, "b_red", 24); plate("chv_t", [(f-.040, zc-.016), (f-.024, zc-.016), (f-.024, zc+.016), (f-.040, zc+.016)], "l", l1-.12*w-.0045, l1-.12*w+.0045, "b_red", .002)
    for j in range(5): x = .33+j*.115; P(x, zc-.006, .0075, .006, "metal", 6); tube("chv_a", [(f-.004, l1-x*w, zc-.006), (f-.022, l1-x*w, zc+.004)], [.0028, .0042], "metal", 10); P(x, zc+.026, .0042, .004, ("b_green", "b_red", "b_yellow", "b_blue", "b_green")[j], 14)
    P(.93, zc, .014, .010, "b_green", 24)


def espelho(lado, c, n, w, h):
    """Placa do espelho (mirror_glass_L/R): c centro, n para onde aponta."""
    n = np.array(n, float); n /= np.linalg.norm(n); a = np.cross([0, 0, 1.], n); a /= np.linalg.norm(a); b = np.cross(n, a); c = np.array(c); q = K.rnd([(-w/2, -h/2), (w/2, -h/2), (w/2, h/2), (-w/2, h/2)], min(w, h)*.18, 5); V = [tuple(c+a*x+b*y+n*e) for e in (.004, 0) for x, y in q]; k = len(q); return obj("mirror_glass_"+lado, V, [tuple(range(k)), tuple(range(k, 2*k))]+[(i, (i+1) % k, k+(i+1) % k, k+i) for i in range(k)], "metal", smooth=False)


def corpo(V, F, cor, mats, alvo, nome="carroceria", plana=False):
    """Malha limpa em mm (f, l, z) ja cortada por cor (tintas.corta). mats: nome do material de cada cor. Reduz sem mexer na linha entre duas cores e devolve a normal da malha cheia. plana: normal pesada pela area das faces, melhor quando a malha tem chapas grandes junto de frisos finos."""
    me = bpy.data.meshes.new(nome); me.from_pydata(V.tolist(), [], F.tolist()); [me.materials.append(I.MAT[m]) for m in mats]; me.polygons.foreach_set("material_index", np.asarray(cor, "i4")); o = bpy.data.objects.new(nome, me); bpy.context.collection.objects.link(o); L.solda([o])
    bm = L.bmesh.new(); bm.from_mesh(o.data); g = [v.index for v in bm.verts if len({f.material_index for f in v.link_faces}) > 1]; bm.free(); vg = o.vertex_groups.new(name="linha"); vg.add(range(len(o.data.vertices)), 1., "REPLACE"); vg.add(g, 0., "REPLACE"); print("linha entre cores:", len(g), "pontos"); C_ = L.alivia(o, alvo, "linha"); 
    if plana: o.data.attributes.get("custom_normal") and o.data.attributes.remove(o.data.attributes["custom_normal"]); o.data.shade_smooth(); o.data.set_sharp_from_angle(angle=math.radians(32)); w = o.modifiers.new("w", "WEIGHTED_NORMAL"); w.keep_sharp = True; w.weight = 60; w.mode = "FACE_AREA"; bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier="w"); C_ = np.array([c.vector[:] for c in o.data.corner_normals])
    o.vertex_groups.clear(); o.data.attributes.get("custom_normal") and o.data.attributes.remove(o.data.attributes["custom_normal"]); L.final(o, I.A, C_); return o


def placa(nome, alvo, c, w, h, img, eixo=(0, 0, -1), cima=(-1, 0, 0), alt=.0012, n=24):
    """Adesivo com desenho (numero): grade projetada na carroceria ao longo de eixo (sem alvo: plana em c). c centro (f, l, z) m; cima: para onde aponta o topo do desenho."""
    from mathutils.bvhtree import BVHTree
    from mathutils import Vector
    B = alvo and BVHTree.FromObject(alvo, bpy.context.evaluated_depsgraph_get()); e, u = np.array(eixo, float), np.array(cima, float); e /= np.linalg.norm(e); u -= e*(u@e); u /= np.linalg.norm(u); r = np.cross(e, u); c = np.array(c, float); V, UV, ok = [], [], []; giro = lambda p: Vector((-p[1], p[0], p[2])); off = Vector((0, I.A, 0)); m = max(4, int(n*h/w))
    for j in range(m+1):
        for i in range(n+1):
            x, y = i/n, j/m; p = giro(c+r*w*(x-.5)+u*h*(y-.5))+off; q, nn, _, _ = B.ray_cast(p-giro(e)*.25, giro(e), .6) if B else (p, -giro(e), 0, 0); ok.append(q is not None); V.append(q+(nn if nn.dot(giro(e)) < 0 else -nn)*alt if q else p); UV.append((x, y))
    F = [(j*(n+1)+i, j*(n+1)+i+1, (j+1)*(n+1)+i+1, (j+1)*(n+1)+i) for j in range(m) for i in range(n)]; F = [f for f in F if all(ok[k] for k in f)]; me = bpy.data.meshes.new(nome); me.from_pydata([tuple(v) for v in V], [], F); uv = me.uv_layers.new(name="UVMap").data
    for l in me.loops: uv[l.index].uv = UV[l.vertex_index]
    if nome not in I.MAT: I.mat(nome, (1, 1, 1), .3, 0, 0.); t = I.MAT[nome].node_tree; x = t.nodes.new("ShaderNodeTexImage"); x.image = bpy.data.images.load(img); t.links.new(x.outputs[0], t.nodes["Principled BSDF"].inputs["Base Color"])
    me.materials.append(I.MAT[nome]); me.shade_smooth(); o = bpy.data.objects.new(nome, me); bpy.context.collection.objects.link(o)
    if len(me.polygons) and me.polygons[0].normal.dot(giro(e)) > 0: me.flip_normals()
    return o


def grava(saida):
    ob = [o for o in bpy.data.objects if o.type == "MESH" and o.parent is None and not o.name.startswith(I.SOLTOS+("mirror_glass", "wheel_display", "carroceria", "vidro"))]
    for o in ob:                                         # aplica chanfro e quina antes de juntar
        if o.modifiers: me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data = me
    c = K.junta_obj("cabine", ob); u = c.data.uv_layers.get("UVMap"); 
    if u: u.active = u.active_render = True              # sem isso o glTF sai com texCoord -1 e o numero some
    bpy.ops.export_scene.gltf(filepath=saida, export_format="GLB", export_apply=True, export_image_format="AUTO", export_yup=True); print("GRAVADO", saida, round(os.path.getsize(saida)/1e6, 1), "MB", {o.name: L.n_tri(o) for o in bpy.data.objects if o.type == "MESH"})


def poco(tag, f, r, li, le, R, chao=.06):
    """Caixa de roda por dentro: meio cilindro e parede, para tapar o vao que sobra quando a roda do Tripo sai."""
    s = 1 if tag[1] == "L" else -1; q = np.linspace(-.75, math.pi+.75, 48); V = [(f+R*(math.cos(x) if math.sin(x) > 0 else math.copysign(1, math.cos(x))), s*y, max(chao, r+R*math.sin(x))) for y in (li, le) for x in q]; n = len(q); return obj("poco_"+tag, V+[(f, s*li, r)], [(i, i+1, n+i+1, n+i) for i in range(n-1)]+[(i, i+1, 2*n) for i in range(n-1)], "dark")


def vidro(nome, V, F, origem, dire, passo, abertura, grau, folga=2, dentro=.007, mat="glass"):
    """Vidro numa abertura da carroceria. Raios de uma grade (origem + a*passo + b*passo) na direcao dire; abertura(p, d) diz se o raio passou pelo buraco. A superficie segue a lataria em volta (polinomio de grau dado) e entra folga casas por baixo da moldura.
    V em mm (f, l, z); origem: cantos (o, u, v, nu, nv) em mm. Devolve o objeto."""
    import trimesh; from scipy.ndimage import binary_dilation, label
    o, u, v, nu, nv = origem; u, v, dire = [np.array(x, float) for x in (u, v, dire)]; dire /= np.linalg.norm(dire); a, b = np.meshgrid(np.arange(nu), np.arange(nv), indexing="ij"); O = np.array(o, float)+a[..., None]*passo*u+b[..., None]*passo*v; R = trimesh.ray.ray_pyembree.RayMeshIntersector(trimesh.Trimesh(V, F, process=False)); loc, ir, _ = R.intersects_location(O.reshape(-1, 3), np.broadcast_to(dire, (nu*nv, 3)), multiple_hits=False); D = np.full(nu*nv, 1e9); D[ir] = ((loc-O.reshape(-1, 3)[ir])*dire).sum(1); D = D.reshape(nu, nv); M = abertura(O, D); lb, n = label(M); M = lb == 1+np.argmax(np.bincount(lb[M])[1:]) if n else M
    anel = binary_dilation(M, iterations=4) & ~binary_dilation(M, iterations=1); x, y = a/nu-.5, b/nv-.5; X = lambda k: np.stack([x[k]**i*y[k]**j for i in range(grau+1) for j in range(grau+1-i)], 1); w = np.ones(anel.sum())
    for _ in range(12): c = np.linalg.lstsq(X(anel)*w[:, None], D[anel]*w, rcond=None)[0]; r = D[anel]-X(anel)@c; w = 1/(1+(r/4)**2)
    print(nome, "abertura", M.sum()*passo**2/1e6, "m2; borda a", np.percentile(abs(r), [50, 90]).round(1), "mm da superficie"); G = binary_dilation(M, iterations=folga); S = np.zeros_like(D); k = np.ones_like(M); S[k] = X(k)@c; P = O+(S+dentro*1000)[..., None]*dire; i = -np.ones(M.shape, int); i[G] = np.arange(G.sum()); Q = P[G]; Fz = [(i[p, q], i[p+1, q], i[p+1, q+1], i[p, q+1]) for p in range(nu-1) for q in range(nv-1) if G[p, q] and G[p+1, q] and G[p+1, q+1] and G[p, q+1]]
    ob = obj(nome, [tuple(p/1000) for p in Q], Fz, mat); reduz(ob, .25); return ob


def friso(nome, V, F, vista, meia, larg=26., alt=3., mat="friso", n=260, grau=4):
    """Borracha do para-brisa: tira de largura constante deitada sobre a lataria em volta do vidro; esconde a borda irregular da abertura. vista = (canto no meio do carro, direita, cima) em mm; meia = contorno de meio carro (x, y), espelhado."""
    import trimesh, surf; from scipy.ndimage import gaussian_filter1d
    o, e, u = [np.asarray(x, float) for x in vista]; e, u = e/np.linalg.norm(e), u/np.linalg.norm(u); w = np.cross(e, u); m = np.array(meia, float); m = np.r_[m, m[-2:0:-1]*[-1, 1]]; z = np.r_[m, m[:1]]; t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(z, axis=0), axis=1))]; s = np.linspace(0, t[-1], n, endpoint=False); Q = np.stack([np.interp(s, t, z[:, i]) for i in (0, 1)], 1); Q = gaussian_filter1d(Q, 2.2, axis=0, mode="wrap")
    R = trimesh.ray.ray_pyembree.RayMeshIntersector(trimesh.Trimesh(V, F, process=False)); O = o+Q[:, :1]*e+Q[:, 1:]*u+w*700; lo, ir, _ = R.intersects_location(O, np.broadcast_to(-w, O.shape), multiple_hits=False); D = np.full(n, np.nan); D[ir] = (lo-o)@w; ok = ~np.isnan(D); x, y = Q[:, 0]/700, Q[:, 1]/700
    X = lambda x, y: np.stack([x**(2*i)*y**j for i in range(3) for j in range(3) if 2*i+j <= grau], 1); p = np.where(ok, 1., 0.); A = X(x, y)
    for _ in range(25): c = np.linalg.lstsq(A[ok]*p[ok, None], D[ok]*p[ok], rcond=None)[0]; r = np.where(ok, D-A@c, 1e9); p = 1/(1+(r/5)**2)
    d = A@c+np.where(abs(r) < 16, r, 0); d = gaussian_filter1d(d, 3, mode="wrap"); print(nome, "encosta em", int((abs(r) < 16).sum()), "de", n); h = 1e-3; gx, gy = [(X(x+a, y+b)@c-X(x-a, y-b)@c)/(2*h*700) for a, b in ((h, 0), (0, h))]; N = surf.unit(w-gx[:, None]*e-gy[:, None]*u); P = o+Q[:, :1]*e+Q[:, 1:]*u+d[:, None]*w; T = surf.unit(np.roll(P, -1, 0)-np.roll(P, 1, 0)); S = np.cross(N, T)
    B = [(-.5, -9.), (-.5, alt*.5), (-.40, alt), (.40, alt), (.5, alt*.5), (.5, -9.)]; K = len(B); W = np.concatenate([P+S*larg*a+N*b for a, b in B])/1000; q = obj(nome, W, [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for j in range(K-1) for i in range(n)], mat)
    k = sum(-w[1]*f.normal.x+w[0]*f.normal.y+w[2]*f.normal.z for f in q.data.polygons); k < 0 and q.data.flip_normals(); return q


def letreiro(nome, alvo, texto, c, h, eixo, cima, mat, fonte="/usr/share/fonts/opentype/inter/InterDisplay-BoldItalic.otf", alt=.0014, passo=.018):
    """Letra recortada de adesivo: contorno da propria fonte, deitado na carroceria. c centro (f, l, z) m, h altura m, eixo para onde o adesivo olha ao contrario."""
    import bmesh; from mathutils.bvhtree import BVHTree; from mathutils import Vector
    k = bpy.data.curves.new(nome, "FONT"); k.body = texto; k.font = bpy.data.fonts.load(fonte, check_existing=True); k.resolution_u = 6; q = bpy.data.objects.new(nome+"_", k); bpy.context.collection.objects.link(q); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(q.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(q)
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.triangulate(bm, faces=bm.faces); xy = np.array([v.co[:2] for v in bm.verts]); a, b = xy.min(0), xy.max(0); s = h/(b[1]-a[1])
    for v in bm.verts: v.co = ((v.co.x-(a[0]+b[0])/2)*s, (v.co.y-(a[1]+b[1])/2)*s, 0)
    for _ in range(5):
        E_ = [x for x in bm.edges if x.calc_length() > passo]
        if not E_: break
        bmesh.ops.subdivide_edges(bm, edges=E_, cuts=1); bmesh.ops.triangulate(bm, faces=bm.faces)
    B = alvo and BVHTree.FromObject(alvo, bpy.context.evaluated_depsgraph_get()); e, u = np.array(eixo, float), np.array(cima, float); e /= np.linalg.norm(e); u -= e*(u@e); u /= np.linalg.norm(u); r = np.cross(e, u); c = np.array(c, float); giro = lambda p: Vector((-p[1], p[0], p[2])); off = Vector((0, I.A, 0)); ruim = []
    for v in bm.verts:
        p = giro(c+r*v.co.x+u*v.co.y)+off; q, nn, _, _ = B.ray_cast(p-giro(e)*.25, giro(e), .6) if B else (p, -giro(e), 0, 0)
        if q is None: ruim.append(v); continue
        v.co = q+(nn if nn.dot(giro(e)) < 0 else -nn)*alt
    if ruim: bmesh.ops.delete(bm, geom=ruim, context="VERTS")
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); g = giro(e); [f.normal_flip() for f in bm.faces if f.normal.dot(g) > 0]; bm.to_mesh(me); bm.free(); me.materials.clear(); me.materials.append(I.MAT[mat]); me.shade_smooth(); o = bpy.data.objects.new(nome, me); bpy.context.collection.objects.link(o); return o


def chao(V, F, f, l, de=.60, raio=.06):
    """Altura (m) do que ha embaixo do ponto (f, l), para apoiar uma peca: o mais alto em volta."""
    import trimesh; R = trimesh.ray.ray_pyembree.RayMeshIntersector(trimesh.Trimesh(V, F, process=False)); O = np.array([((f+a)*1000, (l+b)*1000, de*1000) for a in (-raio, 0, raio) for b in (-.14, -.07, 0, .07, .14)]); lo, ir, _ = R.intersects_location(O, np.broadcast_to([0, 0, -1.], O.shape), multiple_hits=False); z = np.median(lo[:, 2])/1000; print("chao", f, l, z.round(3), (lo[:, 2].min()/1000).round(3), (lo[:, 2].max()/1000).round(3)); return float(z)


def chapas(g):
    """Vidros novos do g.npz (lataria.janela): a chapa em 'glass', com espessura vista de dentro, e o aro escuro por cima."""
    for k in [k[:-2] for k in g.files if k.endswith("_v") and k[:-2]+"_m" in g.files]:
        V, F, m = g[k+"_v"]/1000, g[k+"_f"], g[k+"_m"]
        for nome, q, mat in (("vidro_"+k, m == 0, "farol_capa" if k.startswith("farol") and "farol_capa" in I.MAT else "glass"), ("aro_"+k, m == 1, "friso")):
            u, i = np.unique(F[q], return_inverse=True); i = i.reshape(-1, 3); P = [tuple(p) for p in V[u]]; T_ = [tuple(t) for t in i.tolist()]
            if mat == "friso": n = len(P); T_ += [tuple(x+n for x in t[::-1]) for t in T_]; P += [tuple(p) for p in V[u]*[1, 1, 1]-_dentro(V, F)[u]*.006]
            obj(nome, P, T_, mat)


def _dentro(V, F): n = np.cross(V[F[:, 1]]-V[F[:, 0]], V[F[:, 2]]-V[F[:, 0]]); N = np.zeros_like(V); [np.add.at(N, F[:, i], n) for i in range(3)]; return N/np.maximum(np.linalg.norm(N, axis=1), 1e-12)[:, None]


def farol(g, nome, lampadas, fundo=.055, raio=.055, miolo=.86):
    """Farol atras da capa transparente (chapa nome do g.npz): fundo preto e canecas. lampadas = [(|l|, z)] em m, na vista de frente; vale para os dois lados pelo sinal da chapa."""
    V, F = g[nome+"_v"]/1000, g[nome+"_f"]; s = np.sign(V[:, 1].mean()); n = -_dentro(V, F); m = n.mean(0); m /= np.linalg.norm(m)
    E = np.sort(np.r_[F[:, :2], F[:, 1:], F[:, [2, 0]]], 1); u, c = np.unique(E, axis=0, return_counts=True); u = u[c == 1]; W = V+m*fundo; k = len(V)
    obj("farol_fundo_"+nome, [tuple(p) for p in np.r_[V+m*.004, W]], [tuple(t+k) for t in F]+[(a, b, b+k, a+k) for a, b in u]+[(b, a, a+k, b+k) for a, b in u], "dark", smooth=False)
    for i, (l, z) in enumerate(lampadas):
        q = np.argmin((abs(V[:, 1])-l)**2+(V[:, 2]-z)**2); p = V[q]; b = p+[-fundo, 0, 0]; a = p+[-.016, 0, 0]
        tube("farol_copo", [tuple(b), tuple(a)], [raio*.72, raio], "cromo", 28); tube("farol_l%d" % i, [tuple(a+[-.004, 0, 0]), tuple(a+[.004, 0, 0])], [raio*miolo, raio*miolo*.93], "lampada", 28)


def barra_led(g, nome, a, b, meia=.011, fundo=.030):
    """Barra de luz deitada atras da capa do farol: de a ate b = (|l|, z) em m."""
    V = g[nome+"_v"]/1000; s = np.sign(V[:, 1].mean()); P = []
    for u in np.linspace(0, 1, 9):
        l, z = a[0]+(b[0]-a[0])*u, a[1]+(b[1]-a[1])*u; q = np.argsort((abs(V[:, 1])-l)**2+(V[:, 2]-z)**2)[:4]; P.append((V[q, 0].mean()-fundo, s*l, z))
    P = np.array(P); n = len(P); W = np.concatenate([P+[0, 0, -meia], P+[0, 0, meia], P+[-.012, 0, meia], P+[-.012, 0, -meia]]); F = [(j*n+i, j*n+i+1, ((j+1) % 4)*n+i+1, ((j+1) % 4)*n+i) for j in range(4) for i in range(n-1)]; obj("farol_barra", [tuple(p) for p in W], [t if s < 0 else t[::-1] for t in F], "lampada", smooth=False)


def escala(antes, k, desce=0.):
    """Leva para a escala nova (k = f, l, z) tudo que foi criado depois da lista antes (nomes): cabine e piloto medidos na escala antiga."""
    from mathutils import Vector
    e = Vector((k[1], k[0], k[2])); O = Vector((0, I.A, 0)); d = Vector((0, 0, -desce)); m = lambda a: Vector((a.x*e.x, a.y*e.y, a.z*e.z)); feito = set(); bpy.context.view_layer.update()
    for o in [o for o in bpy.data.objects if o.name not in antes and o.parent is None and o.type == "MESH"]:
        if o.data in feito: o.data = o.data.copy()
        feito.add(o.data); solto = o.location.length > 1e-6; novo = m(o.location-O)+O+d; [setattr(v, "co", m(v.co)) for v in o.data.vertices]
        if solto: o.location = novo
        else: o.data.transform(__import__("mathutils").Matrix.Translation(novo))


def retrovisor(s, c, base, w=.150, h=.066, prof=.075, mat="escuro"):
    """Espelho externo limpo: caixa arredondada, haste fina e vidro virado para tras. s: 1 esquerdo, -1 direito; c, base = (f, |l|, z)."""
    P = lambda f, l, z: (c[0]+f, s*(c[1]+l), c[2]+z); V = []; q = K.rnd([(-w/2, -h/2), (w/2, -h/2), (w/2, h/2), (-w/2, h/2)], h*.32, 6); A = [(0, 1.), (prof*.45, .97), (prof*.8, .80), (prof, .52)]
    for f, e in A: V += [P(f, x*e, y*e) for x, y in q]
    n = len(q); F = [(i*n+j, i*n+(j+1) % n, (i+1)*n+(j+1) % n, (i+1)*n+j) for i in range(len(A)-1) for j in range(n)]+[tuple(range(n))[::-1], tuple(range(len(V)-n, len(V)))]; F = F if s > 0 else [f[::-1] for f in F]
    obj("retrovisor", V, F, mat); tube("retrovisor_h", [P(prof*.4, -.01, -h*.35), P(prof*.3, -.03, -h*.9), (base[0], s*base[1], base[2]-.02)], [.007, .008, .011], mat, 12); espelho("L" if s > 0 else "R", (c[0]-.003, s*c[1], c[2]), (-1, -s*.12, .03), w*.88, h*.80)


def aerofolio(nome, a, b, meia, esp, mat, curva=.045, n=26):
    """Asa reta de ponta a ponta, perfil invertido (barriga para baixo): a, b = bordo de ataque e de fuga (f, z)."""
    a, b = np.array(a), np.array(b); c = b-a; L = np.linalg.norm(c); u = c/L; v = np.array([-u[1], u[0]]); v = v*np.sign(v[1]); x = (1-np.cos(np.linspace(0, np.pi, n)))/2; y = 5*esp*(.2969*np.sqrt(x)-.126*x-.3516*x**2+.2843*x**3-.1015*x**4); f = -4*curva*L*x*(1-x); P = [a+u*L*q+v*(g+h) for q, g, h in zip(x, f, y)]+[a+u*L*q+v*(g-h) for q, g, h in list(zip(x, f, y))[::-1][1:-1]]; k = len(P); V = [(p[0], s*meia, p[1]) for s in (-1, 1) for p in P]
    o = obj(nome, V, [(i, (i+1) % k, k+(i+1) % k, k+i) for i in range(k)]+[tuple(range(k))[::-1], tuple(range(k, 2*k))], mat); me = o.data; me.set_sharp_from_angle(angle=.7); import bmesh; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); return o
