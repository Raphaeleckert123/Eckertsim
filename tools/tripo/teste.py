"""Prova limpa.py e confere.py sem gastar credito do Tripo: monta um carro de mentira, estraga de proposito, limpa e confere. Uso: python tools/tripo/teste.py [pasta]"""
import json, math, os, subprocess, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI); D = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(AQUI, "../../build/tripo_teste")); os.makedirs(D, exist_ok=True)


def faz(arq, bico=1., partes=False, defeitos=True):
    """Carro de mentira com as medidas da ficha do Aldee; bico: estica so a frente. Sai como o Tripo entrega: unidade solta, bico em +x, no centro da caixa."""
    import bpy, bmesh
    bpy.ops.wm.read_factory_settings(use_empty=True); rng = np.random.default_rng(7); n, m = 240, 160; f = np.linspace(-2945, 906, n); top = np.interp(f, [-2945, -2700, -2250, -1750, -950, -250, 500, 906], [700, 753, 760, 1130, 1130, 810, 640, 480]); f = np.where(f > 0, f*bico, f); V = []
    for i in range(n):
        h = top[i]; w = 860*min(1, .80+.2*math.sin(math.pi*min(1, i/n*3))*1.0+.2*(1-abs(i/n-.5)*2)); w = min(w, 860); a = np.linspace(0, 2*math.pi, m, endpoint=False); y = np.sign(np.cos(a))*abs(np.cos(a))**.45*w; z = 110+(h-110)*(np.sign(np.sin(a))*abs(np.sin(a))**.45+1)/2; y = np.where(z > 760, y*(1-(z-760)/1500), y); V.append(np.c_[np.full(m, f[i]), y, z])
    G = np.array(V); idx = np.arange(n*m).reshape(n, m); F = [(idx[i, j], idx[i, (j+1) % m], idx[i+1, (j+1) % m], idx[i+1, j]) for i in range(n-1) for j in range(m)]; arco = lambda p, c: np.hypot(p[0]-c, p[2]-270) < 315 and abs(p[1]) > 560; P = G.reshape(-1, 3)
    F = [q for q in F if not any(all(arco(P[k], c) for k in q) for c in (0, -2350))]; F += [tuple(idx[0]), tuple(idx[-1][::-1])]; pec = [("corpo", P, F)]
    for c in (0, -2350):
        for s in (1, -1):
            a = np.linspace(0, 2*math.pi, 72, endpoint=False); pr = [(20, 60), (170, 60), (180, 105), (215, 118), (262, 105), (270, 60), (270, -60), (262, -105), (215, -118), (170, -105), (20, -100)]; W = np.array([(c+r*math.cos(t), s*(735+h), 270+r*math.sin(t)) for r, h in pr for t in a]); q = [(i*72+j, i*72+(j+1) % 72, (i+1)*72+(j+1) % 72, (i+1)*72+j) for i in range(len(pr)-1) for j in range(72)]; pec.append((f"roda{c}{s}", W, q))
    if defeitos:
        pec[0] = ("corpo", pec[0][1]+rng.normal(0, 1.2, P.shape)*[0, 1, 1], pec[0][2]); dentro = P*[.94, .90, .88]+[-60, 0, 60]; pec.append(("parede_dupla", dentro, [q for q in F if len(q) == 4]))
        for k in range(12): c = np.array([rng.uniform(-2500, 600), rng.uniform(-900, 900), rng.uniform(1300, 1700)]); pec.append((f"farelo{k}", c+rng.normal(0, 6, (4, 3)), [(0, 1, 2), (0, 2, 3), (0, 3, 1), (1, 3, 2)]))
        tiras = set(rng.integers(3000, 30000, 25).tolist()); q0 = pec[0]; pec[0] = (q0[0], q0[1], [q for i, q in enumerate(q0[2]) if i not in tiras])
    todos = np.concatenate([p[1] for p in pec]); c = (todos.min(0)+todos.max(0))/2; k = 1/np.ptp(todos[:, 0]); obs = []
    im = bpy.data.images.new("cor", 512, 512); y, x = np.mgrid[0:512, 0:512]; q = np.ones((512, 512, 4), "f4"); q[..., :3] = np.where(((x//32+y//32) % 2 == 0)[..., None], (.02, .04, .25), (.05, .09, .40)); im.pixels.foreach_set(q.ravel()); im.pack(); mt = bpy.data.materials.new("tripo_mat"); mt.use_nodes = True; t = mt.node_tree.nodes.new("ShaderNodeTexImage"); t.image = im; mt.node_tree.links.new(t.outputs[0], mt.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
    for nome, v, fc in pec:
        me = bpy.data.meshes.new(nome); me.from_pydata(((v-c)*k*[1, 1, 1]).tolist(), [], [tuple(map(int, w)) for w in fc]); me.materials.append(mt); u = me.uv_layers.new(name="UVMap").data; w = (v-todos.min(0))/np.ptp(todos[:, 0]); me.update()
        for l in me.loops: u[l.index].uv = (w[l.vertex_index][0], w[l.vertex_index][2]*.5+(.5 if w[l.vertex_index][1] > .22 else 0))
        o = bpy.data.objects.new(nome, me); bpy.context.collection.objects.link(o); obs.append(o)
        if defeitos and nome == "corpo":
            bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); [bm.faces[i].normal_flip() for i in range(0, len(bm.faces)//3)]; bm.to_mesh(me); bm.free()
    if not partes: [o.select_set(True) for o in obs]; bpy.context.view_layer.objects.active = obs[0]; bpy.ops.object.join()
    bpy.ops.export_scene.gltf(filepath=arq, export_format="GLB")


if __name__ == "__main__":
    if "--faz" in sys.argv: faz(sys.argv[3], float(sys.argv[4]), sys.argv[5] == "1"); sys.exit()
    py, ficha = sys.executable, os.path.join(AQUI, "carros/aldee118.json"); casos = {"inteiro": (1., "0"), "partes": (1., "1"), "bico_curto": (.80, "0")}; g = lambda *a: subprocess.Popen([py, *a], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    p = [g(__file__, D, "--faz", os.path.join(D, n+"_bruto.glb"), str(b), k) for n, (b, k) in casos.items()]; [q.wait() for q in p]; p = {n: g(os.path.join(AQUI, "limpa.py"), os.path.join(D, n+"_bruto.glb"), ficha, "--saida", os.path.join(D, n+".glb")) for n in casos}; ok = True
    for n, q in p.items(): print("=====", n); print("\n".join(l for l in q.communicate()[0].splitlines() if l.startswith(("LIMPA", "Traceback", "  File", "Error")) or "Error" in l))
    for n in casos:
        r = subprocess.run([py, os.path.join(AQUI, "confere.py"), os.path.join(D, n+".glb"), ficha], capture_output=True, text=True); print("=====", n); print(r.stdout[-3600:], r.stderr[-800:]); esp = n != "bico_curto"; certo = (r.returncode == 0) == esp and (esp or "FALHA | medida: ponta do bico" in r.stdout); ok &= certo; print(">>", n, "como esperado" if certo else "DIFERENTE DO ESPERADO")
    print("\nTESTE", "OK" if ok else "COM ERRO"); sys.exit(not ok)
