"""Bandeira quadriculada -> game/pistas/comum/quadriculada.glb. Oito quadros do pano ondulando (nos f0 a f7), mastro em cada um; o jogo mostra um por vez."""
import bpy, math, os
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
bpy.ops.wm.read_factory_settings(use_empty=True)
def mat(n, c):
    m = bpy.data.materials.new(n); m.use_nodes = True; b = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED"); b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Roughness"].default_value = .8; m.use_backface_culling = False; return m
M = [mat("pano_branco", (.85, .85, .85)), mat("pano_preto", (.012, .012, .012)), mat("mastro", (.35, .22, .1))]
W, H, CX, CY, S = 1.25, 1.0, 10, 8, 3
for f in range(8):
    V, F, G = [], [], []; nx, ny = CX * S, CY * S; ph = f / 8 * 2 * math.pi
    for lado in (0, 1):
        o = len(V)
        for j in range(ny + 1):
            for i in range(nx + 1):
                u, v = i / nx, j / ny; a = u ** .8; V.append((u * W * .94, .13 * a * math.sin(7.5 * u - ph + 1.1 * v) + .04 * a * math.sin(15 * u - 2 * ph) + .002 * lado, 1.5 + v * H - .16 * a * a + .05 * a * math.sin(5 * u - ph)))
        for j in range(ny):
            for i in range(nx):
                q = [o + j * (nx + 1) + i, o + j * (nx + 1) + i + 1, o + (j + 1) * (nx + 1) + i + 1, o + (j + 1) * (nx + 1) + i]; F.append(q if lado == 0 else q[::-1]); G.append((i // S + j // S) % 2)
    o = len(V)
    for z in (0, 2.56):
        for k in range(8): V.append((.016 * math.cos(k * math.pi / 4) - .016, .016 * math.sin(k * math.pi / 4), z))
    for k in range(8): F.append([o + k, o + (k + 1) % 8, o + 8 + (k + 1) % 8, o + 8 + k]); G.append(2)
    me = bpy.data.meshes.new(f"f{f}"); me.from_pydata(V, [], F); [me.materials.append(m) for m in M]; me.polygons.foreach_set("material_index", G); me.polygons.foreach_set("use_smooth", [g < 2 for g in G]); me.update(); bpy.context.collection.objects.link(bpy.data.objects.new(f"f{f}", me))
bpy.ops.export_scene.gltf(filepath=os.path.join(R, "game/pistas/comum/quadriculada.glb"), export_format="GLB", export_yup=True); print("feito")
