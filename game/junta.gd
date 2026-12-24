extends RefCounted
## Junta as pecas soltas de um modelo em uma malha por parte movel (cada peca solta custa processador em todo quadro).
static var _feitos := {}

## Copia do modelo com as pecas juntas. moveis: nomes das partes que continuam separadas.
static func modelo(caminho: String, moveis: Array) -> Node3D:
	if not _feitos.has(caminho):
		var raiz: Node3D = load(caminho).instantiate()
		_junta(raiz, moveis)
		var p := PackedScene.new()
		_dono(raiz, raiz)
		p.pack(raiz)
		raiz.free()
		_feitos[caminho] = p
	return _feitos[caminho].instantiate()

static func _dono(n: Node, raiz: Node) -> void:
	for x in n.get_children():
		x.owner = raiz
		x.scene_file_path = ""
		_dono(x, raiz)

static func _junta(raiz: Node3D, moveis: Array) -> void:
	raiz.scene_file_path = ""
	var ancoras: Array[Node3D] = [raiz]
	for nome in moveis:
		var a := raiz.find_child(nome, true, false) as Node3D
		if a:
			ancoras.append(a)
	var partes := {}                       # ancora -> material -> SurfaceTool
	var pecas := raiz.find_children("*", "MeshInstance3D", true, false)
	for m: MeshInstance3D in pecas:
		var a: Node3D = m
		var x := Transform3D()
		while not a in ancoras:
			x = a.transform * x
			a = a.get_parent()
		if not partes.has(a):
			partes[a] = {}
		for i in m.mesh.get_surface_count():
			var mat := m.mesh.surface_get_material(i)
			if not partes[a].has(mat):
				var st := SurfaceTool.new()
				st.begin(Mesh.PRIMITIVE_TRIANGLES)
				partes[a][mat] = st
			partes[a][mat].append_from(m.mesh, i, x)
	for m: MeshInstance3D in pecas:
		if not m in ancoras:
			m.mesh = null
	for a: Node3D in partes:
		var im := ImporterMesh.new()
		for mat: Material in partes[a]:
			im.add_surface(Mesh.PRIMITIVE_TRIANGLES, partes[a][mat].commit_to_arrays(), [], {}, mat)
		im.generate_lods(25.0, 60.0, [])
		var alvo := a as MeshInstance3D
		if alvo == null:
			alvo = MeshInstance3D.new()
			alvo.name = "junto"
			a.add_child(alvo)
		alvo.mesh = im.get_mesh()
	for m in pecas:                        # sobra so o que segura alguma parte movel
		if is_instance_valid(m) and not m in ancoras and not ancoras.any(func(a): return m.is_ancestor_of(a)):
			m.get_parent().remove_child(m)
			m.free()
