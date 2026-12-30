"""Sigma P1 G5 no 121 da Tech Force (Gaucho de Endurance, 2025): V8 Chevrolet 6.8 -> game/carros/sigma_v8/sigma_v8.glb. Origem de cada numero: docs/sigma_v8.md.
Mesma carroceria do no 12 (sigma.py, que este arquivo so importa). Muda o que as fotos mostram: asa traseira em dois pescocos com placas altas presas na rabeta, aletas do bico, venezianas dos para-lamas, lamina de carbono, rodas pretas de dez raios, pintura e motor.
Eixos: f a frente do eixo dianteiro, l para a esquerda, z do chao para cima."""
import math, os
import bpy, numpy as np
import sigma as SG, ir18 as I, mc40 as M, surf
from ir18 import loft, foil, tube, plate, obj, mat


def materiais():
    M.materiais(2026, "sigma_v8"); base = M.materiais; M.materiais = lambda *a: None                      # sigma.materiais chama M.materiais com a pintura do 12
    try: SG.materiais()
    finally: M.materiais = base
    mat("paint", (.0080, .0232, .342), .22, 0, 1.); mat("roda_p", (.012, .012, .013), .34, .5); mat("inox", (.60, .61, .63), .24, .95); mat("veneziana", (.16, .165, .175), .30, .7)


def tira(*nomes):
    for o in [o for o in bpy.data.objects if o.name.startswith(nomes)]: bpy.data.objects.remove(o)


def lamina():
    """Lamina de carbono, sem os filetes, e as aletas largas que nascem no pe do para-lama e sobem para tras."""
    tira("fil_a", "fil_b"); o = bpy.data.objects["lamina"]
    for k in range(len(o.data.materials)): o.data.materials[k] = I.MAT["carbon"]
    dentro = np.array([(744, 600, 190), (736, 690, 190), (706, 790, 194), (640, 868, 204), (540, 925, 220), (430, 955, 242), (330, 968, 268), (250, 970, 292)], float); fora = np.array([(948, 600, 158), (950, 720, 160), (938, 850, 164), (900, 945, 170), (800, 988, 182), (640, 996, 206), (450, 994, 246), (255, 985, 296)], float)
    A, B = surf.curve(dentro, 40)/1000, surf.curve(fora, 40)/1000
    for s, t in ((1, "L"), (-1, "R")):
        U = np.linspace(0, 1, 7); G = [a*(1-u)+b*u-[0, 0, .012*math.sin(math.pi*u)]+[0, 0, .016*u**6] for a, b in zip(A, B) for u in U]; n, m = 40, 7
        V = [(f, s*l, z+d) for d in (0, -.004) for f, l, z in G]; k = n*m; F = [(i*m+j, i*m+j+1, (i+1)*m+j+1, (i+1)*m+j) for i in range(n-1) for j in range(m-1)]; F += [tuple(q+k for q in f[::-1]) for f in F]; R = [i*m for i in range(n)]+[(n-1)*m+j for j in range(1, m)]+[i*m+m-1 for i in range(n-2, -1, -1)]+[j for j in range(m-2, 0, -1)]; F += [(R[i], R[(i+1) % len(R)], k+R[(i+1) % len(R)], k+R[i]) for i in range(len(R))]
        o = obj("aleta_"+t, V, F, "carbon"); bpy.context.view_layer.objects.active = o; bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode="OBJECT")
        plate("aleta_p"+t, [(.905, .088), (.880, .172), (.660, .208), (.560, .206), (.600, .070)], "l", *sorted((s*.990, s*.994)), "carbon", 0)
        for f, l in ((.900, .66), (.880, .86)): tube(f"aleta_t{t}{l}", [(f, s*l, .100), (f, s*l, .168)], .004, "inox", 8)


def venezianas():
    """Quatro laminas em cada saida de ar do para-lama dianteiro (fotos de cima e de lado)."""
    for s, t in ((1, "L"), (-1, "R")):
        for i in range(5):
            f = .138-i*.064; C = [(f+.004, .634), (f-.020, .650), (f-.052, .667), (f-.066, .670), (f-.066, .666), (f-.050, .662), (f-.018, .645), (f+.006, .630)]
            V = [(a, s*l, b-(.020*max(0, (l-.80)/.075)**2 if l > .80 else 0)) for l in np.linspace(.690, .874, 8) for a, b in C]; n = 8; F = [(j*n+k, j*n+(k+1) % n, (j+1)*n+(k+1) % n, (j+1)*n+k) for j in range(7) for k in range(n)]+[tuple(range(n))[::-1], tuple(range(7*n, 8*n))]; o = obj(f"venez_{t}{i}", V, F, "veneziana", smooth=False)
            bpy.context.view_layer.objects.active = o; bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode="OBJECT")


# asa: placa lateral e pescoco (f, z), lidos na foto de lado e na de cima da 1a etapa de 2025
PLACA = [(-3.265, .085), (-3.600, .070), (-3.625, .250), (-3.665, .370), (-3.760, .530), (-3.890, .690), (-4.030, .835), (-4.085, .905), (-4.082, .945), (-4.050, .960), (-3.900, .955), (-3.560, .915), (-3.535, .890), (-3.528, .740), (-3.505, .600), (-3.440, .440), (-3.360, .330), (-3.265, .270)]
PESCOCO = [(-3.030, .470), (-3.255, .900), (-3.300, .962), (-3.370, .996), (-3.470, 1.010), (-3.620, 1.006), (-3.790, .985), (-3.880, .955), (-3.880, .925), (-3.760, .905), (-3.560, .900), (-3.470, .880), (-3.405, .830), (-3.330, .690), (-3.200, .470)]


def asa():
    tira("rw_"); l = np.linspace(0, .984, 28); m = lambda a, b: a+(b-a)*np.clip((l-.10)/.55, 0, 1)**2*(3-2*np.clip((l-.10)/.55, 0, 1))
    z1, f1 = m(.842, .868), m(-3.560, -3.590); foil("rw_main", list(zip(l, f1, z1, np.full(28, .300), np.full(28, 7.))), "carbon", .11, 22)
    z2, f2 = m(.884, .910), m(-3.850, -3.880); foil("rw_flap", list(zip(l, f2, z2, np.full(28, .190), np.full(28, 21.))), "carbon", .10, 20)
    for s, t in ((1, "L"), (-1, "R")):
        plate("rw_end_"+t, PLACA, "l", *sorted((s*.9855, s*.9915)), "carbon", .0015)
        for i, (f, z) in enumerate(((-3.33, .13), (-3.33, .27), (-3.55, .13), (-3.60, .87), (-3.72, .90), (-3.95, .92))): SG_paraf(f"rw_p{t}{i}", f, s, .9915, z)
        plate("rw_pilar_"+t, PESCOCO, "l", *sorted((s*.136, s*.144)), "inox", .0015)
        # janela escura no alto do pescoco e a presilha que segura o flap
        V = [(-3.500+.100*math.cos(a), .953+.024*math.sin(a)) for a in np.linspace(0, 2*math.pi, 24, endpoint=False)]; plate("rw_janela_"+t, V, "l", *sorted((s*.1335, s*.1465)), "dark", 0)
        tube("rw_presilha_"+t, [(-3.850, s*.140, .955), (-3.930, s*.140, .985), (-4.000, s*.140, 1.012)], [.011, .013, .010], "inox", 12)


def SG_paraf(nome, f, s, l, z):
    a = np.linspace(0, 2*math.pi, 10, endpoint=False); V = [(f+.0085*math.cos(x), s*(l+d), z+.0085*math.sin(x)) for d in (0, .003) for x in a]; F = [tuple(range(10, 20)) if s < 0 else tuple(range(10, 20))[::-1]]+[(i, (i+1) % 10, 10+(i+1) % 10, 10+i)[::-s] for i in range(10)]; obj(nome, V, F, "inox", smooth=False)


def dez_raios(a):
    """Roda de dez raios finos (foto dos boxes, abril de 2025). Mesma saida de sigma.estrela."""
    from shapely.geometry import LineString, Point
    from shapely.ops import unary_union
    from mathutils import Vector as Vt; from mathutils.geometry import delaunay_2d_cdt
    pol = lambda r, x: (r*math.cos(x), r*math.sin(x)); fora = Point(0, 0).buffer(a-.012, 48); pc = [Point(0, 0).buffer(.056, 24)]
    for j in range(10): x = 2*math.pi*j/10+math.pi/2; pc.append(LineString([pol(.04, x), pol(.12, x)]).buffer(.0095)); pc.append(LineString([pol(.11, x), pol(a, x)]).buffer(.0078))
    f = unary_union(pc+[fora.difference(Point(0, 0).buffer(a-.024, 48))]); f = f.buffer(.008).buffer(-.008).intersection(fora).simplify(.0004).segmentize(.02); P = {}; idx = lambda c: P.setdefault((round(c[0], 6), round(c[1], 6)), len(P)); E = []
    for r in [list(r.coords)[:-1] for r in (f.exterior, *f.interiors)]: q = [idx(c) for c in r]; E += list(zip(q, q[1:]+q[:1]))
    v, e, t, *_ = delaunay_2d_cdt([Vt(c) for c in P], E, [], 0, 1e-7); assert len(v) == len(P); return [tuple(c) for c in v], [tuple(q) for q in t if f.contains(Point(*(sum((v[i] for i in q), Vt((0, 0)))/3)))], E


def rodas():
    guarda, prata = SG.estrela, I.MAT["prata"]; SG.estrela, I.MAT["prata"] = dez_raios, I.MAT["roda_p"]
    try: SG.rodas()
    finally: SG.estrela, I.MAT["prata"] = guarda, prata


def mecanica():
    """V8 aspirado no lugar do quatro cilindros turbo. Nenhuma foto mostra o cofre nem o escape: posicao e forma estimadas."""
    SG.mecanica(); tira("motor", "tampa_val", "escape", "turbo")
    loft("motor", [(-1.78, -.17, .17, .16, .44, 5, .25), (-2.34, -.17, .17, .16, .44, 5, .25)], 8, 32, "rim"); loft("pleno", [(-1.84, -.105, .105, .500, .585, 5, .1), (-2.28, -.105, .105, .500, .575, 5, .1)], 8, 32, "tampao"); tube("borboleta", [(-1.86, 0, .545), (-1.77, 0, .560)], .046, "metal", 28)
    for s, t in ((1, "E"), (-1, "D")):
        loft("cabecote_"+t, [(-1.80, .130, .300, .380, .492, 5, 0), (-2.32, .130, .300, .380, .492, 5, 0)], 6, 28, "tampao", side=s)
        for i in range(4): f = -1.87-i*.125; tube(f"admissao_{t}{i}", [(f, s*.085, .555), (f, s*.135, .545), (f, s*.175, .490)], .021, "metal", 14); tube(f"coletor_{t}{i}", [(f, s*.295, .400), (f-.03, s*.365, .385), (f-.10, s*.385, .335), (-2.45, s*.385, .300)], .021, "titanio", 14)
        tube("escape_"+t, [(-2.42, s*.385, .300), (-2.75, s*.390, .300), (-3.20, s*.395, .315), (-3.530, s*.395, .330)], .038, "titanio", 28); tube("escape_b"+t, [(-3.500, s*.395, .3285), (-3.532, s*.395, .3302)], .033, "dark", 24)


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True); materiais(); mat("display", (.02, .02, .025), .25); import volante_sigma as VS; VS.materiais()
    S = SG.carenagem(); SG.tomada(); SG.aero(S); SG.traseira(S); lamina(); venezianas(); asa(); mecanica(); rodas(); SG.cabine(); return S


if __name__ == "__main__":
    build(); d = os.path.join(I.R, "game/carros/sigma_v8"); os.makedirs(d, exist_ok=True); bpy.ops.export_scene.gltf(filepath=os.path.join(d, "sigma_v8.glb"), export_format="GLB", export_apply=True); print("glb", os.path.getsize(os.path.join(d, "sigma_v8.glb")))
