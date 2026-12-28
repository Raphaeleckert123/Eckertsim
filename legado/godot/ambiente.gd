extends RefCounted
## Vida em volta de Taruma: carros do publico, barracas, churrasqueiras, bandeiras e som de gente e de mato.
## Posicoes em data/ambiente_tar.bin (tools/blender/taruma.py), modelos em models/ambiente.glb, sons de tools/make_ambiente.py.
const TIPOS := ["hatch", "seda", "picape", "barraca", "churrasqueira", "mesa", "mastro", "barco", "veleiro", "aviao", "tenda"]
const CASCOS := [Color(0.82, 0.83, 0.83), Color(0.82, 0.83, 0.83), Color(0.78, 0.78, 0.74), Color(0.80, 0.81, 0.82), Color(0.82, 0.83, 0.83), Color(0.76, 0.77, 0.78), Color(0.82, 0.83, 0.83), Color(0.05, 0.10, 0.24)]
const TENDAS := [Color(0.86, 0.86, 0.84), Color(0.86, 0.86, 0.84), Color(0.86, 0.86, 0.84), Color(0.10, 0.24, 0.50)]
const CARROS := [Color(0.80, 0.80, 0.80), Color(0.05, 0.05, 0.055), Color(0.42, 0.43, 0.45), Color(0.45, 0.03, 0.03), Color(0.05, 0.10, 0.28), Color(0.62, 0.63, 0.64), Color(0.20, 0.21, 0.23), Color(0.80, 0.80, 0.80)]
const LONAS := [Color(0.85, 0.85, 0.82), Color(0.10, 0.22, 0.55), Color(0.60, 0.07, 0.06), Color(0.05, 0.32, 0.14), Color(0.80, 0.55, 0.05)]
const PANOS := [Color(0.02, 0.35, 0.12), Color(0.65, 0.05, 0.04), Color(0.80, 0.62, 0.04), Color(0.85, 0.85, 0.85)]

static func monta(main: Node3D) -> void:
	var d := FileAccess.get_file_as_bytes("res://data/ambiente_%s.bin" % main.RUAS.get(main.track, "tar")).to_float32_array()
	if d.is_empty():
		return
	var cena: Node3D = load("res://models/ambiente.glb").instantiate()
	var raiz := Node3D.new()
	raiz.name = "Ambiente"
	main.add_child(raiz)
	var por := {}
	var meio := Vector3.ZERO
	for i in range(0, d.size(), 6):
		var k := int(d[i + 4])
		if not por.has(k):
			por[k] = []
		por[k].append(i)
		meio += Vector3(d[i], d[i + 1], d[i + 2]) / (d.size() / 6.0)
	for k in por:
		var l: Array = por[k]
		var malha: Mesh = (cena.find_child(TIPOS[k], true, false) as MeshInstance3D).mesh
		for s in malha.get_surface_count():
			var m: StandardMaterial3D = malha.surface_get_material(s)
			m.vertex_color_use_as_albedo = m.resource_name in ["tinta", "lona"]
			if m.vertex_color_use_as_albedo:
				m.albedo_color = Color.WHITE
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.use_colors = true
		mm.mesh = malha
		mm.instance_count = l.size()
		for j in l.size():
			var i: int = l[j]
			var p := Vector3(d[i], d[i + 1], d[i + 2])
			var tam := 0.78 + 0.5 * fposmod(d[i + 5] * 13.0, 1.0) if k in [7, 8] else 1.0
			mm.set_instance_transform(j, Transform3D(Basis(Vector3.UP, d[i + 3]).scaled(Vector3.ONE * tam), p))
			var cores: Array = CARROS if k < 3 else CASCOS if k in [7, 8, 9] else TENDAS if k == 10 else LONAS
			mm.set_instance_color(j, cores[int(d[i + 5] * cores.size()) % cores.size()])
			if k == 6:
				_pano(raiz, p, PANOS[j % PANOS.size()])
		var n := MultiMeshInstance3D.new()
		n.multimesh = mm
		raiz.add_child(n)
	cena.free()
	if DisplayServer.get_name() != "headless" and main.track == "stpete":
		for a in [[2600.0, 20.0], [2850.0, 20.0], [620.0, -20.0], [1690.0, -20.0], [1500.0, -20.0]]:
			_som(raiz, "publico", main.sim.track_point(a[0], a[1]) + Vector3.UP * 4.0, 0.0, 34.0)
	elif DisplayServer.get_name() != "headless" and main.track == "longbeach":
		for a in [[3000.0, 20.0], [120.0, 20.0], [1040.0, 20.0], [2380.0, -20.0], [2620.0, 20.0]]:
			_som(raiz, "publico", main.sim.track_point(a[0], a[1]) + Vector3.UP * 4.0, 0.0, 34.0)
	elif DisplayServer.get_name() != "headless":
		_som(raiz, "publico", meio + Vector3.UP * 3.0, -4.0, 30.0)
		_som(raiz, "publico", main.sim.track_point(20.0, -23.0) + Vector3.UP * 4.0, 0.0, 34.0)
		_som(raiz, "publico", main.sim.track_point(1760.0, 40.0) + Vector3.UP * 4.0, -3.0, 28.0)
		for s in [420.0, 1220.0, 1560.0, 2060.0, 2400.0, 2640.0]:
			_som(raiz, "mato", main.sim.track_point(s, -34.0) + Vector3.UP * 5.0, -10.0, 30.0)

static func _pano(raiz: Node3D, p: Vector3, cor: Color) -> void:
	var q := QuadMesh.new()
	q.size = Vector2(1.8, 1.2)
	q.center_offset = Vector3(0.9, 0.0, 0.0)
	q.subdivide_width = 10
	q.subdivide_depth = 4
	var m := ShaderMaterial.new()
	m.shader = load("res://bandeira.gdshader")
	m.set_shader_parameter("cor", Vector3(cor.r, cor.g, cor.b))
	var n := MeshInstance3D.new()
	n.mesh = q
	n.material_override = m
	n.position = p + Vector3.UP * 5.3
	n.rotation.y = 0.6
	n.visibility_range_end = 700.0
	raiz.add_child(n)

static func _som(raiz: Node3D, nome: String, p: Vector3, db: float, alcance: float) -> void:
	var a := AudioStreamPlayer3D.new()
	var w: AudioStreamWAV = load("res://sons/%s.wav" % nome).duplicate()
	w.loop_mode = AudioStreamWAV.LOOP_FORWARD
	w.loop_end = int(w.get_length() * w.mix_rate)
	a.stream = w
	a.volume_db = db
	a.unit_size = alcance
	a.max_distance = 420.0
	a.position = p
	raiz.add_child(a)
	a.play(fposmod(p.x * 0.37, w.get_length()))
