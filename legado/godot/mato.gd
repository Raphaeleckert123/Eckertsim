extends RefCounted
## Planta as arvores de Taruma: posicoes medidas (data/mato_tar.bin), especies modeladas e tres niveis de detalhe por talhao.
const NOMES := [["euc_a", "euc_c"], ["euc_b", "euc_d"], ["pinus", "pinus_b"], ["copa_a", "copa_c"], ["copa_b", "copa_d"], ["arbusto", "arbusto_b"]]      # duas plantas de cada porte, alternadas por talhao
const LADO := 120.0
const LONGE := [150.0, 420.0]      # troca de detalhe (m), feita arvore por arvore no shader
const FOLGA := 88.0                 # meia diagonal do talhao: ninguem some antes da propria troca

static func planta(pai: Node3D, lugar := "tar") -> void:
	var d := FileAccess.get_file_as_bytes("res://data/mato_%s.bin" % lugar).to_float32_array()
	if d.is_empty():
		return
	var cena: Node3D = load("res://models/arvores_tar.glb").instantiate()
	var folha := ShaderMaterial.new()
	folha.shader = load("res://folha.gdshader")
	folha.set_shader_parameter("tex", load("res://textures/tar_folhas.png"))
	folha.set_shader_parameter("tex_n", load("res://textures/tar_folhas_n.png"))
	var casca := ShaderMaterial.new()
	casca.shader = load("res://casca.gdshader")
	casca.set_shader_parameter("tex", load("res://textures/tar_casca.png"))
	var mats := []
	for nv in 3:
		var par := {}
		for m: ShaderMaterial in [folha, casca]:
			var c: ShaderMaterial = m.duplicate()
			c.set_shader_parameter("ini", 0.0 if nv == 0 else LONGE[nv - 1])
			c.set_shader_parameter("fim", 0.0 if nv == 2 else LONGE[nv])
			par["f" if m == folha else "c"] = c
		mats.append(par)
	var talhao := {}
	for i in range(0, d.size(), 6):
		var c := Vector3i(floori(d[i] / LADO), floori(d[i + 2] / LADO), int(d[i + 5]))
		if not talhao.has(c):
			talhao[c] = []
		talhao[c].append(Transform3D(Basis(Vector3.UP, d[i + 3]).scaled(Vector3.ONE * d[i + 4]), Vector3(d[i], d[i + 1], d[i + 2])))
	var raiz := Node3D.new()
	raiz.name = "Mato"
	pai.add_child(raiz)
	var malhas := {}
	for c in talhao:
		var l: Array = talhao[c]
		var centro := Vector3.ZERO
		for x: Transform3D in l:
			centro += x.origin / l.size()
		var par := posmod(c.x * 7 + c.y * 3 + (c.x * c.y >> 1), 2)
		for nv in 3:
			var ch := Vector3i(c.z, nv, par)
			if not malhas.has(ch):
				malhas[ch] = _malha(cena, NOMES[c.z][par], nv, mats[nv])
			var malha: ArrayMesh = malhas[ch]
			if malha == null:
				continue
			var mm := MultiMesh.new()
			mm.transform_format = MultiMesh.TRANSFORM_3D
			mm.mesh = malha
			mm.instance_count = l.size()
			for k in l.size():
				mm.set_instance_transform(k, Transform3D(l[k].basis, l[k].origin - centro))
			var n := MultiMeshInstance3D.new()
			n.multimesh = mm
			n.position = centro
			n.visibility_range_begin = 0.0 if nv == 0 else maxf(0.0, LONGE[nv - 1] * 0.8 - FOLGA)
			n.visibility_range_end = 0.0 if nv == 2 else LONGE[nv] * 1.15 + FOLGA
			n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if nv < 2 else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			raiz.add_child(n)
	cena.free()

# Folha e casca na mesma malha: metade dos objetos na cena.
static func _malha(cena: Node3D, nome: String, nv: int, mats: Dictionary) -> ArrayMesh:
	var r := ArrayMesh.new()
	for parte in ["f", "c"]:
		var o := cena.get_node_or_null("%s_%d_%s" % [nome, nv, parte]) as MeshInstance3D
		if o:
			for s in o.mesh.get_surface_count():
				r.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, o.mesh.surface_get_arrays(s))
				r.surface_set_material(r.get_surface_count() - 1, mats[parte])
	return r if r.get_surface_count() > 0 else null
