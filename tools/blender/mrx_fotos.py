"""Renderiza o MRX pela camera calculada de cada foto (dados_mrx/cam.npy) para por o modelo por cima da foto. Uso: python mrx_fotos.py [foto ...] [--n 24]; saida em build/shots/mrx_<foto>.png"""
import math, os, sys
import bpy, numpy as np
from mathutils import Matrix, Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mrx, ir18 as I, mrx_cam as K
TAM = K.TAM; D = os.path.join(I.R, "build/shots")


def cena(n=24):
    v = bpy.data.objects["steering_rim"]; v.rotation_mode = "XYZ"; v.rotation_euler = (-math.radians(18), 0, 0)      # o jogo inclina a coluna
    sc = bpy.context.scene; w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; b = w.node_tree.nodes["Background"]; b.inputs[0].default_value = (.82, .88, .95, 1); b.inputs[1].default_value = .6
    s = bpy.data.lights.new("s", "SUN"); s.energy = 3.; s.angle = .05; so = bpy.data.objects.new("s", s); so.rotation_euler = (.5, .45, 0); sc.collection.objects.link(so); bpy.ops.mesh.primitive_plane_add(size=80); I.mat("ground", (.15, .15, .155), .85); bpy.context.object.data.materials.append(I.MAT["ground"])
    sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = n; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 5; sc.view_settings.view_transform = "Khronos PBR Neutral"; os.makedirs(D, exist_ok=True)
    c = bpy.data.cameras.new("c"); co = bpy.data.objects.new("c", c); sc.collection.objects.link(co); sc.camera = co; return sc, c, co


def foto(sc, c, co, n):
    W, H = TAM[n]; o, M, f, (cx, cy) = K.camera(n); ax = lambda v: Vector((-v[1], v[0], v[2])); p = ax(o)/1000; p.y += I.A
    R = Matrix((ax(M[0]), -ax(M[1]), -ax(M[2]))).transposed(); co.matrix_world = Matrix.Translation(p) @ R.to_4x4(); c.sensor_fit = "HORIZONTAL"; c.sensor_width = 36; c.lens = f*36/W; c.shift_x = (W/2-cx)/W; c.shift_y = (cy-H/2)/W; c.clip_end = 200
    sc.render.resolution_x, sc.render.resolution_y = W, H; sc.render.filepath = os.path.join(D, f"mrx_{n}.png"); bpy.ops.render.render(write_still=True)


def mascara(sc, c, co, n):
    """So a mancha do carro (fundo transparente), para mrx_compara.py."""
    bpy.data.objects["Plane"].hide_render = True; sc.render.film_transparent = True; sc.cycles.samples = 4; sc.cycles.use_denoising = False; sc.cycles.max_bounces = 0; foto(sc, c, co, n); os.replace(os.path.join(D, f"mrx_{n}.png"), os.path.join(D, f"mrx_{n}_mascara.png"))


def livre(sc, c, co, n, p, t, l, W=1500, H=844):
    for x in ("helmet", "headpad", "vidro_frente"): bpy.data.objects[x].hide_render = n == "olho"
    c.shift_x = c.shift_y = 0; c.sensor_width = 36; c.lens = l; co.matrix_world = Matrix.Translation(p) @ (Vector(t)-Vector(p)).to_track_quat("-Z", "Y").to_matrix().to_4x4(); sc.render.resolution_x, sc.render.resolution_y = W, H; sc.render.filepath = os.path.join(D, f"mrx_{n}.png"); bpy.ops.render.render(write_still=True)


LIVRES = {"olho": ((-.21, I.A-1.36, .80), (-.21, I.A-.75, .50), 24), "vol": ((-.55, I.A-1.55, 1.15), (-.21, I.A-.90, .47), 50), "cima": ((-.25, I.A-1.05, 2.3), (-.2, I.A-1.0, .4), 50), "rabo": ((-.35, -4.6, 1.75), (0, -1.6, .45), 36), "canto": ((-2.3, -3.7, 1.35), (-.35, -1.55, .45), 40), "zoom": ((-1.0, 3.6, 1.7), (-.3, 1.35, .45), 60), "q34": ((-3.6, 5.0, 1.9), (0, .1, .38), 45), "tras": ((-3.2, -5.4, 1.9), (0, -.1, .4), 48), "topo": ((0, -.01, 12), (0, 0, 0), 92), "lat": ((-14, -.1, .9), (0, -.1, .5), 100), "fr": ((0, 14, 1.2), (0, 0, .45), 170), "cab": ((-1.5, -1.6, 2.1), (-.1, .15, .5), 45)}
if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if not x.startswith("--") and not x.isdigit()]; N = int(sys.argv[sys.argv.index("--n")+1]) if "--n" in sys.argv else 24; mrx.build(); q = cena(N)
    if "--mascara" in sys.argv: [mascara(*q, n) for n in a or TAM]; sys.exit()
    for n in a or list(TAM): foto(*q, n) if n in TAM else livre(*q, n, *LIVRES[n])
