extends Node3D
## Vida no box de qualquer pista: cada vaga tem equipe e equipamento na cor do carro que para nela, e uma turma trabalha no carro parado.
## Lugares das vagas: sim.box_quadros(). Em cada quadro, x = afastamento da faixa de rolagem, -z = sentido da pista. Medidas do equipamento estimadas.
const TURMAS := 3                # carros atendidos ao mesmo tempo com gente animada (os mais perto da camera)
const VE := 420.0
const LUGAR := [[4.75, -2.9, 0], [4.70, 2.4, 0], [5.0, -0.6, 0], [4.8, 4.1, 0], [5.7, -4.6, 1], [6.9, 0.9, 0], [7.6, -1.9, 0]]      # [x, z, pose]; pose de publico.glb: 0 em pe, 1 filma, 3 sentado
const PODIO := [[6.35, -1.7], [6.35, -0.7], [6.35, 0.3]]
const RODA := [[-1, -1], [1, -1], [-1, 1], [1, 1]]
var main: Node3D
var quadros := []
var lado := 1.0
var cores := []                  # por vaga
var numeros := []
var turmas := []
var gente: MultiMeshInstance3D
var sentados: MultiMeshInstance3D
var tinto: MultiMeshInstance3D
var letras := []
var chave := ""
var t := 0.0
var parado := {}                 # carro -> segundos parado na vaga

func _ready() -> void:
	quadros = main.sim.box_quadros()
	if quadros.is_empty():
		return
	var b := {}
	for l in FileAccess.get_file_as_string("res://data/%s.box" % main.track).split("\n", false):
		var q := l.split(" ", false)
		if q.size() == 2:
			b[q[0]] = float(q[1])
	lado = 1.0 if b.get("lat_vaga", 0.0) < b.get("lat_via", 0.0) else -1.0
	_equipamento()
	var cena: Node3D = load("res://models/publico.glb").instantiate()
	gente = _povo(cena, "em_pe", quadros.size() * LUGAR.size())
	sentados = _povo(cena, "sentado", quadros.size() * PODIO.size())
	cena.free()
	for k in quadros.size():
		var l := Label3D.new()
		l.font_size = 96
		l.pixel_size = 0.0055
		l.outline_size = 0
		l.shaded = true
		l.visibility_range_end = 160.0
		add_child(l)
		l.transform = _no(k, Vector3(4.05, 2.62, -3.55), -PI / 2 * lado)
		l.double_sided = true
		letras.append(l)
	_pinta()

func _no(k: int, p: Vector3, gira := 0.0) -> Transform3D:
	var q: Transform3D = quadros[k]
	return Transform3D(q.basis * Basis(Vector3.UP, gira), q * Vector3(p.x * lado, p.y, p.z))

func _povo(cena: Node3D, pose: String, n: int) -> MultiMeshInstance3D:
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_custom_data = true
	mm.mesh = (cena.get_node(pose + "_0") as MeshInstance3D).mesh
	mm.instance_count = n
	var m := ShaderMaterial.new()
	m.shader = load("res://publico.gdshader")
	m.set_shader_parameter("equipe", true)
	m.set_shader_parameter("fim", VE)
	var no := MultiMeshInstance3D.new()
	no.multimesh = mm
	no.material_override = m
	add_child(no)
	return no

func _caixa(st: SurfaceTool, tam: Vector3, pos: Vector3, c: Color, gira := 0.0) -> void:
	var bm := BoxMesh.new()
	bm.size = tam
	_junta(st, bm, Transform3D(Basis(Vector3.RIGHT, gira), pos), c)

func _tubo(st: SurfaceTool, r: float, h: float, pos: Vector3, c: Color, eixo := Vector3.UP, lados := 16) -> void:
	var cm := CylinderMesh.new()
	cm.top_radius = r
	cm.bottom_radius = r
	cm.height = h
	cm.radial_segments = lados
	cm.rings = 0
	var b := Basis.IDENTITY if eixo == Vector3.UP else Basis(Vector3.BACK, PI / 2) if eixo == Vector3.RIGHT else Basis(Vector3.RIGHT, PI / 2)
	_junta(st, cm, Transform3D(b, pos), c)

func _junta(st: SurfaceTool, m: Mesh, x: Transform3D, c: Color) -> void:
	var a := m.surface_get_arrays(0)
	for i: int in a[Mesh.ARRAY_INDEX]:
		st.set_color(c)
		st.set_normal(x.basis * a[Mesh.ARRAY_NORMAL][i])
		st.add_vertex(x * a[Mesh.ARRAY_VERTEX][i])

func _equipamento() -> void:
	var s := lado
	var P := func(x: float, y: float, z: float) -> Vector3: return Vector3(x * s, y, z)
	var cinza := Color(0.42, 0.43, 0.45)
	var preto := Color(0.02, 0.02, 0.022)
	var fixo := SurfaceTool.new()
	fixo.begin(Mesh.PRIMITIVE_TRIANGLES)
	var cor := SurfaceTool.new()
	cor.begin(Mesh.PRIMITIVE_TRIANGLES)
	# palanque do engenheiro: estrado, mesa, monitores e toldo
	_caixa(fixo, Vector3(1.7, 0.10, 3.6), P.call(6.35, 0.55, -0.7), cinza)
	for z in [-2.4, 1.0]:
		for x in [5.6, 7.1]:
			_tubo(fixo, 0.03, 2.75, P.call(x, 1.375, z), cinza, Vector3.UP, 8)
	_caixa(cor, Vector3(2.0, 0.07, 3.9), P.call(6.35, 2.78, -0.7), Color.WHITE)
	_caixa(cor, Vector3(0.04, 0.42, 3.9), P.call(5.36, 2.60, -0.7), Color.WHITE)
	_caixa(cor, Vector3(0.05, 0.75, 3.5), P.call(5.52, 0.95, -0.7), Color.WHITE)
	_caixa(fixo, Vector3(0.50, 0.04, 3.4), P.call(5.80, 1.36, -0.7), preto)
	for k in 4:
		_caixa(fixo, Vector3(0.05, 0.36, 0.62), P.call(5.68, 1.62, -1.95 + 0.83 * k), preto)
	# tanque de combustivel, carrinho de ferramentas, garrafas de ar, extintor
	_tubo(cor, 0.52, 1.35, P.call(5.5, 1.45, 3.1), Color.WHITE, Vector3.UP, 24)
	_tubo(fixo, 0.50, 0.12, P.call(5.5, 2.17, 3.1), cinza, Vector3.UP, 24)
	for a in [[5.15, 2.75], [5.85, 2.75], [5.15, 3.45], [5.85, 3.45]]:
		_tubo(fixo, 0.035, 0.8, P.call(a[0], 0.4, a[1]), cinza, Vector3.UP, 8)
	_caixa(cor, Vector3(0.62, 0.86, 1.25), P.call(6.0, 0.55, 4.6), Color.WHITE)
	_caixa(fixo, Vector3(0.66, 0.05, 1.29), P.call(6.0, 1.0, 4.6), preto)
	for y in [0.30, 0.50, 0.70]:
		_caixa(fixo, Vector3(0.64, 0.015, 1.27), P.call(6.0, y, 4.6), preto)
	for z in [-3.35, -3.60]:
		_tubo(fixo, 0.11, 1.35, P.call(5.0, 0.68, z), Color(0.10, 0.16, 0.30), Vector3.UP, 12)
	_tubo(fixo, 0.08, 0.5, P.call(4.55, 0.25, 1.35), Color(0.62, 0.02, 0.02), Vector3.UP, 12)
	# lanca com as mangueiras por cima da vaga e placa do numero
	_tubo(fixo, 0.045, 3.1, P.call(4.55, 1.55, -3.55), cinza, Vector3.UP, 10)
	_tubo(fixo, 0.03, 3.4, P.call(3.0, 3.05, -3.55), cinza, Vector3.RIGHT, 8)
	_tubo(fixo, 0.018, 2.4, P.call(1.5, 1.85, -3.55), preto, Vector3.UP, 6)
	_caixa(cor, Vector3(0.03, 0.62, 0.86), P.call(4.09, 2.62, -3.55), Color.WHITE)
	# pilhas de pneus
	for a in [[4.95, 5.3], [5.65, 5.6], [7.3, 3.2], [7.3, 3.95]]:
		for k in 4:
			_tubo(fixo, 0.335, 0.33, P.call(a[0], 0.17 + 0.35 * k, a[1]), preto, Vector3.UP, 20)
		_tubo(fixo, 0.19, 0.02, P.call(a[0], 1.40, a[1]), cinza, Vector3.UP, 14)
	var m := StandardMaterial3D.new()
	m.vertex_color_use_as_albedo = true
	m.roughness = 0.55
	var telas := SurfaceTool.new()
	telas.begin(Mesh.PRIMITIVE_TRIANGLES)
	for k in 4:
		_caixa(telas, Vector3(0.01, 0.31, 0.56), P.call(5.71, 1.62, -1.95 + 0.83 * k), Color(0.10, 0.32, 0.45) if k % 2 else Color(0.12, 0.38, 0.16))
	var mt := StandardMaterial3D.new()
	mt.vertex_color_use_as_albedo = true
	mt.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	_espalha(fixo.commit(), m)
	_espalha(telas.commit(), mt).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	tinto = _espalha(cor.commit(), m, true)

func _espalha(malha: Mesh, m: Material, tinge := false) -> MultiMeshInstance3D:
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = tinge
	mm.mesh = malha
	mm.instance_count = quadros.size()
	for k in quadros.size():
		mm.set_instance_transform(k, quadros[k])
	var no := MultiMeshInstance3D.new()
	no.multimesh = mm
	no.material_override = m
	no.visibility_range_end = 1200.0
	add_child(no)
	return no

func _pinta() -> void:                 # cor e numero de cada vaga: do carro que para nela
	var e: PackedFloat32Array = main.sim.box_estado()
	var n := quadros.size()
	cores.resize(n)
	numeros.resize(n)
	for k in n:
		cores[k] = Color.from_hsv(fposmod(k * 0.381, 1.0), [0.85, 0.75, 0.10][k % 3], [0.55, 0.30, 0.80][k % 3])
		numeros[k] = ""
	for i in e.size() / 3:
		if i < main.race_cols.size():
			cores[int(e[i * 3])] = main.race_cols[i]
			numeros[int(e[i * 3])] = str(main.race_nums[i])
	var r := RandomNumberGenerator.new()
	r.seed = 11
	for k in n:
		var c: Color = cores[k]
		tinto.multimesh.set_instance_color(k, c)
		letras[k].text = numeros[k]
		letras[k].modulate = Color.BLACK if c.get_luminance() > 0.45 else Color.WHITE
		var cl := c.srgb_to_linear()
		for j in LUGAR.size():
			var a: Array = LUGAR[j]
			var olha := r.randf_range(-0.7, 0.7) + (PI if j == 5 else 0.0)
			gente.multimesh.set_instance_transform(k * LUGAR.size() + j, _no(k, Vector3(a[0] + r.randf_range(-0.15, 0.3), 0, a[1] + r.randf_range(-0.35, 0.35)), PI / 2 * lado + olha))
			gente.multimesh.set_instance_custom_data(k * LUGAR.size() + j, Color(cl.r, cl.g, cl.b, r.randf()))
		for j in PODIO.size():
			sentados.multimesh.set_instance_transform(k * PODIO.size() + j, _no(k, Vector3(PODIO[j][0], 0.62, PODIO[j][1]), PI / 2 * lado))
			sentados.multimesh.set_instance_custom_data(k * PODIO.size() + j, Color(cl.r, cl.g, cl.b, r.randf()))

func atualiza(dt: float) -> void:
	if quadros.is_empty():
		return
	t += dt
	var e: PackedFloat32Array = main.sim.box_estado()
	var c := "%d" % (e.size() / 3)
	for i in e.size() / 3:
		c += ",%d" % int(e[i * 3])
	c += str(main.race_nums.slice(0, 3))
	if c != chave:
		chave = c
		_pinta()
	var olho: Vector3 = main.get_viewport().get_camera_3d().global_position
	var lista := []
	for i in e.size() / 3:
		if i == 0 and main.track == "ims":
			continue                    # a equipe do jogador em Indianapolis e a de equipe.gd
		var x: Transform3D = main.car.global_transform if i == 0 else main.rivals[i - 1].node.global_transform
		var k := int(e[i * 3])
		var rel: Vector3 = (quadros[k] as Transform3D).affine_inverse() * x.origin
		var serve: bool = int(e[i * 3 + 1]) == 3 or (i == 0 and absf(rel.x) < 1.3 and absf(rel.z) < 2.5 and main.tele.speed < 0.6)
		if serve:
			parado[i] = parado.get(i, 0.0) + dt
		else:
			parado.erase(i)
		var perto := olho.distance_to(x.origin)
		if (serve or int(e[i * 3 + 1]) in [2, 4]) and absf(rel.z) < 60.0 and perto < 170.0:
			lista.append([perto, i, k, x, e[i * 3 + 2] if int(e[i * 3 + 1]) == 3 else 0.5, serve])
	lista.sort_custom(func(a: Array, b: Array) -> bool: return a[0] < b[0])
	for j in TURMAS:
		if j < lista.size():
			if j >= turmas.size():
				turmas.append(_turma())
			_trabalha(turmas[j], lista[j], dt)
		elif j < turmas.size():
			for g in turmas[j].g:
				g.node.visible = false
				if g.pneu:
					g.pneu.visible = false

func _turma() -> Dictionary:
	var l := []
	for j in 6:
		var g: Dictionary = main.equipe._gente(Color.WHITE, Color(0.06, 0.06, 0.07))
		g.pneu = null
		if j < 4:
			g.pneu = main.equipe._pneu()
			main.equipe.add_child(g.pneu)
		l.append(g)
	return {"g": l, "vaga": -1}

func _trabalha(tu: Dictionary, a: Array, dt: float) -> void:
	var eq: Node3D = main.equipe
	var k: int = a[2]
	var x: Transform3D = a[3]
	var chao := Transform3D(x.basis, Vector3(x.origin.x, quadros[k].origin.y, x.origin.z))
	var novo: bool = tu.vaga != k
	if novo:
		tu.vaga = k
		for g in tu.g:
			for m: MeshInstance3D in g.node.find_children("*", "MeshInstance3D", true, false):
				for i in m.mesh.get_surface_count():
					var mt: StandardMaterial3D = m.mesh.surface_get_material(i)
					if mt and mt.resource_name == "macacao":
						m.set_surface_override_material(i, eq._cor(mt, cores[k]))
	var p: float = a[4]
	for j in 6:
		var g: Dictionary = tu.g[j]
		var espera := _no(k, Vector3(3.35, 0, [-2.3, -3.2, 1.6, 2.6, 0.4, 3.4][j])).origin
		var alvo := espera
		if a[5] and p < 0.9:
			if j < 4:
				var r: Vector3 = main.wheel_rest[j]
				alvo = chao * Vector3(r.x + signf(r.x) * 0.95, 0, r.z)
			elif j == 4:
				alvo = chao * Vector3(1.45 * lado, 0, 0.55)
			else:
				alvo = chao * Vector3(-0.75, 0, 3.0)
		g.node.visible = true
		if novo:
			g.node.position = alvo
		var chegou: bool = eq._vai(g, alvo, dt, 4.6)
		if g.pneu:
			g.pneu.visible = true
		if not chegou:
			if g.pneu:
				eq._leva(g)
			continue
		if a[5] and p < 0.9:
			if j < 4:
				var r: Vector3 = main.wheel_rest[j]
				eq._olha(g, chao * Vector3(r.x, 0, r.z))
				eq._pose(g, eq.AGACHA, eq.CURVA, 0.18 + 0.14 * sin(t * 5.0 + j))
				g.pneu.global_transform = chao * Transform3D(Basis.IDENTITY, Vector3(r.x + signf(r.x) * 0.62, 0.17, r.z + (0.78 if j < 2 else -0.78)))
			elif j == 4:
				eq._olha(g, chao * Vector3(0, 0, 0.55))
				eq._pose(g, eq.SEGURA, eq.CURVA, 0.45)
			else:
				eq._olha(g, chao * Vector3(0, 0, 2.2))
				eq._pose(g, eq.CURVA, eq.AGACHA, 0.3)
		else:
			eq._olha(g, g.node.position - (quadros[k] as Transform3D).basis.x * lado)
			eq._pose(g, eq.SEGURA if j < 4 else eq.PARADO)
			if g.pneu:
				eq._leva(g)
