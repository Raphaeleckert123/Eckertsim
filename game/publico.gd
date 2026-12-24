extends RefCounted
## Publico de Taruma: posicoes escritas por tools/blender/taruma.py, cinco poses e dois niveis de detalhe.
const POSES := ["em_pe", "filma", "torce", "sentado", "sentada"]
const LADO := 60.0
const TROCA := 60.0
const LONGE := 1100.0

static func senta(pai: Node3D, lugar := "tar") -> int:
	var d := FileAccess.get_file_as_bytes("res://data/publico_%s.bin" % lugar).to_float32_array()
	var cena: Node3D = load("res://models/publico.glb").instantiate()
	var mats := []
	for nv in 2:
		var m := ShaderMaterial.new()
		m.shader = load("res://publico.gdshader")
		m.set_shader_parameter("ini", 0.0 if nv == 0 else TROCA)
		m.set_shader_parameter("fim", TROCA if nv == 0 else 0.0)
		mats.append(m)
	var grupos := {}
	for i in range(0, d.size(), 6):
		var c := Vector3i(floori(d[i] / LADO), floori(d[i + 2] / LADO), int(d[i + 4]))
		if not grupos.has(c):
			grupos[c] = []
		grupos[c].append(i)
	var raiz := Node3D.new()
	raiz.name = "Publico"
	pai.add_child(raiz)
	for c in grupos:
		var l: Array = grupos[c]
		var centro := Vector3((c.x + 0.5) * LADO, d[l[0] + 1], (c.y + 0.5) * LADO)
		for nv in 2:
			var mm := MultiMesh.new()
			mm.transform_format = MultiMesh.TRANSFORM_3D
			mm.use_custom_data = true
			mm.mesh = (cena.get_node("%s_%d" % [POSES[c.z], nv]) as MeshInstance3D).mesh
			mm.instance_count = l.size()
			for k in l.size():
				var i: int = l[k]
				var r := d[i + 5]
				var esc := 0.93 + 0.12 * fposmod(r * 31.7, 1.0)
				mm.set_instance_transform(k, Transform3D(Basis(Vector3.UP, d[i + 3]).scaled(Vector3.ONE * esc), Vector3(d[i], d[i + 1], d[i + 2]) - centro))
				mm.set_instance_custom_data(k, Color(r, fposmod(r * 7.3, 1.0), fposmod(r * 53.1, 1.0), 1.0 if c.z == 2 else 0.0))
			var n := MultiMeshInstance3D.new()
			n.multimesh = mm
			n.position = centro
			n.material_override = mats[nv]
			n.visibility_range_begin = 0.0 if nv == 0 else TROCA - 45.0
			n.visibility_range_end = TROCA + 45.0 if nv == 0 else LONGE
			n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if nv == 0 else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			raiz.add_child(n)
	cena.free()
	return d.size() / 6
