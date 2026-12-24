extends Node3D
# Gente e carros de servico: pace car, resgate, ambulancias, fiscais com bandeira, socorristas e equipe de box.
# Quem decide onde cada veiculo esta e a direcao de prova (race.h); aqui so aparecem e se mexem.
const KIND := ["pace", "resgate", "ambulancia"]
const TINTA := [Color(0.05, 0.16, 0.42), Color(0.88, 0.88, 0.88), Color(0.92, 0.92, 0.92)]
const FAIXA := [Color(0.95, 0.95, 0.95), Color(0.95, 0.42, 0.03), Color(0.85, 0.07, 0.06)]
const POSTOS := [150.0, 420.0, 700.0, 1080.0, 1330.0, 1640.0, 1960.0, 2280.0, 2480.0, 2740.0, 3090.0, 3350.0]
const BOX_S := 3904.6           # box do jogador
const BOX_LAT := 18.6           # meio do carro parado
const VIA := 14.0               # faixa de rolagem do pit lane
const TROCA := 8.4              # duracao da parada (s), estimada
var main: Node3D
var pessoa: PackedScene
var carros := []                # {node, wheels, kind, luz, gente}
var fiscais := []
var time_ := []                 # equipe de box
var parada := -1.0              # segundos desde que o carro parou no box
var feita := false
var t := 0.0
var torre := []
var led: ShaderMaterial
var torre_t := 0.0
var amarelo_em := 0.0

func _ready() -> void:
	pessoa = load("res://models/pessoa.glb")
	if main.track != "ims":
		_postos()
		return
	for s in POSTOS:
		var f := _gente(Color(0.93, 0.93, 0.90), Color(0.9, 0.9, 0.9))
		var dentro: float = 24.0 if s < 280.0 else main.sim.inner_wall(s) + 1.3
		_por(f, s, dentro, -PI / 2)
		fiscais.append(f)
	var dir := _gente(Color(0.95, 0.95, 0.95), Color(0.1, 0.1, 0.12))     # diretor de largada, no palanque da linha
	_por(dir, 6.0, -8.3, PI / 2, 5.6)
	dir.bandeira = _bandeira(dir)
	fiscais.append(dir)
	var pal := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = Vector3(1.8, 0.12, 3.2)
	pal.mesh = bm
	pal.transform = dir.node.transform.translated_local(Vector3(0, -0.06, 0)).rotated_local(Vector3.UP, PI / 2)
	add_child(pal)
	_leds()
	var topo: Transform3D = _quadro(main.sim.track_length() - 80.0, 33.0)      # torre de posicoes: 16 linhas em cada face larga
	for f in 2:
		var l := Label3D.new()
		l.pixel_size = 0.011
		l.font_size = 128
		l.outline_size = 0
		l.modulate = Color(1.0, 0.82, 0.35)
		l.shaded = false
		l.line_spacing = -18.0
		l.vertical_alignment = VERTICAL_ALIGNMENT_TOP
		l.transform = topo.rotated_local(Vector3.UP, PI * f).translated_local(Vector3(0, 14.0, 1.68))
		add_child(l)
		torre.append(l)

func _gente(roupa: Color, casco: Color) -> Dictionary:
	var n: Node3D = pessoa.instantiate()
	add_child(n)
	for m: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false):
		m.visibility_range_end = 900.0
		for i in m.mesh.get_surface_count():
			var mat: StandardMaterial3D = m.mesh.surface_get_material(i)
			if mat and mat.resource_name in ["macacao", "capacete"]:
				m.set_surface_override_material(i, _cor(mat, roupa if mat.resource_name == "macacao" else casco))
	var d := {"node": n, "bandeira": null, "f": randf() * 9.0}
	for j in ["quadril", "tronco", "cabeca", "braco_E", "braco_D", "ante_E", "ante_D", "perna_E", "perna_D", "canela_E", "canela_D"]:
		d[j] = n.find_child(j, true, false)
	d.alto = d.quadril.position.y
	return d

var _cache := {}
func _cor(base: StandardMaterial3D, c: Color) -> StandardMaterial3D:
	var k := [base, c]
	if not _cache.has(k):
		var m: StandardMaterial3D = base.duplicate()
		m.albedo_color = c
		_cache[k] = m
	return _cache[k]

func _bandeira(f: Dictionary) -> MeshInstance3D:
	var haste := MeshInstance3D.new()
	var c := CylinderMesh.new()
	c.top_radius = 0.012
	c.bottom_radius = 0.012
	c.height = 1.1
	haste.mesh = c
	haste.position = Vector3(0, -0.24, -0.45)
	haste.rotation.x = -PI / 2           # ponta longe da mao: o pano fica na ponta
	f.ante_D.add_child(haste)
	var p := MeshInstance3D.new()
	var q := PlaneMesh.new()
	q.size = Vector2(0.9, 0.7)
	q.subdivide_width = 12
	q.subdivide_depth = 6
	q.orientation = PlaneMesh.FACE_Z
	p.mesh = q
	var sh := ShaderMaterial.new()
	sh.shader = load("res://bandeira.gdshader")
	p.material_override = sh
	p.position = Vector3(0, 0.18, 0.45)
	p.rotation = Vector3(PI / 2, 0, 0)
	haste.add_child(p)
	p.transform = Transform3D(Basis(Vector3.BACK, 0.0), Vector3(0.45, 0.2, 0))
	return p

# Poe a pessoa na pista: gira = 0 olha no sentido da corrida, -PI/2 olha para fora (para o asfalto, vista de dentro).
func _por(f: Dictionary, s: float, lat: float, gira := 0.0, alto := 0.0) -> void:
	f.node.transform = _quadro(s, lat).rotated_local(Vector3.UP, gira).translated_local(Vector3.UP * alto)

func _quadro(s: float, lat: float) -> Transform3D:
	var l: float = main.sim.track_length()
	var a: Vector3 = main.sim.track_point(fposmod(s, l), lat)
	var b: Vector3 = main.sim.track_point(fposmod(s + 1.0, l), lat)
	return Transform3D(Basis.looking_at(b - a, Vector3.UP), a)

# Pose por angulos em graus: [tronco, braco E, braco D, cotovelo E, cotovelo D, coxa E, coxa D, joelho E, joelho D, agacha (m)]
const PARADO := [2.0, 4.0, 4.0, 12.0, 12.0, 0.0, 0.0, 0.0, 0.0, 0.0]
const AGACHA := [32.0, 62.0, 62.0, 28.0, 28.0, 96.0, 14.0, -106.0, -104.0, 0.40]
const CURVA := [48.0, 60.0, 60.0, 20.0, 20.0, 22.0, 22.0, -34.0, -34.0, 0.07]
const SEGURA := [6.0, 58.0, 58.0, 42.0, 42.0, 4.0, 4.0, -8.0, -8.0, 0.01]
func _pose(f: Dictionary, a: Array, b: Array = [], k := 0.0) -> void:
	var p := []
	for i in 10:
		p.append(a[i] if b.is_empty() else lerpf(a[i], b[i], smoothstep(0.0, 1.0, k)))
	f.quadril.position.y = f.alto - p[9]
	f.tronco.rotation = Vector3(-deg_to_rad(p[0]), 0, 0)
	f.cabeca.rotation = Vector3(deg_to_rad(p[0] * 0.6), 0, 0)
	for q in [["braco_E", 1], ["braco_D", 2], ["ante_E", 3], ["ante_D", 4], ["perna_E", 5], ["perna_D", 6], ["canela_E", 7], ["canela_D", 8]]:
		f[q[0]].rotation = Vector3(deg_to_rad(p[q[1]]), 0, 0)
	f.braco_E.rotation.z = -0.10
	f.braco_D.rotation.z = 0.10

func _anda(f: Dictionary, passo: float, corre := 1.0) -> void:
	var s := sin(passo)
	var a := 26.0 + 14.0 * corre
	_pose(f, [5.0 + 6.0 * corre, -s * a, s * a, 40.0 + 40.0 * corre, 40.0 + 40.0 * corre, s * a, -s * a, -maxf(0.0, -cos(passo)) * 60.0 - 6.0, -maxf(0.0, cos(passo)) * 60.0 - 6.0, 0.02])

# Vai de A a B em linha reta andando; devolve verdadeiro quando chegou.
func _vai(f: Dictionary, alvo: Vector3, dt: float, vel := 3.4) -> bool:
	var n: Node3D = f.node
	var d := alvo - n.position
	d.y = 0.0
	if d.length() < 0.12:
		n.position = alvo
		return true
	n.position = n.position.move_toward(alvo, vel * dt)
	n.basis = Basis.looking_at(d.normalized(), Vector3.UP)
	var corre := clampf((vel - 1.5) / 3.0, 0.0, 1.0)
	f.f += dt * TAU * vel / (3.6 * sin(deg_to_rad(26.0 + 14.0 * corre)))      # passada do tamanho do deslocamento: o pe nao patina
	_anda(f, f.f, corre)
	return false

func _olha(f: Dictionary, p: Vector3) -> void:
	var d: Vector3 = p - f.node.position
	d.y = 0.0
	if d.length() > 0.05:
		f.node.basis = Basis.looking_at(d.normalized(), Vector3.UP)

func _veiculos(of: Array) -> void:
	while carros.size() < of.size():
		var o: Dictionary = of[carros.size()]
		var n: Node3D = preload("res://junta.gd").modelo("res://models/%s.glb" % KIND[o.kind], ["wheel_FL", "wheel_FR", "wheel_RL", "wheel_RR"])
		add_child(n)
		var ws := []
		for w in ["FL", "FR", "RL", "RR"]:
			ws.append(n.find_child("wheel_" + w, true, false))
		var luz := []
		for m: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false):
			for i in m.mesh.get_surface_count():
				var mat: StandardMaterial3D = m.mesh.surface_get_material(i)
				if mat == null:
					continue
				if mat.resource_name in ["tinta", "faixa"]:
					var c := _cor(mat, TINTA[o.kind] if mat.resource_name == "tinta" else FAIXA[o.kind])
					c.clearcoat_enabled = true
					c.clearcoat = 1.0
					c.clearcoat_roughness = 0.06
					m.set_surface_override_material(i, c)
				elif mat.resource_name.begins_with("giro"):
					var g: StandardMaterial3D = mat.duplicate()
					m.set_surface_override_material(i, g)
					luz.append([g, mat.resource_name == "giro_a", mat.emission_energy_multiplier])
		var gente := []
		if o.kind > 0:
			for k in 2:
				var g := _gente(Color(0.95, 0.40, 0.03) if o.kind == 1 else Color(0.06, 0.12, 0.32), Color(0.95, 0.95, 0.95))
				g.node.visible = false
				g.item = null
				gente.append(g)
		carros.append({"node": n, "wheels": ws, "kind": o.kind, "luz": luz, "gente": gente, "raio": 0.33 if o.kind == 0 else 0.4})

func limpa() -> void:
	for c in carros:
		c.node.visible = false
		for g in c.gente:
			g.node.visible = false

func atualiza(dt: float) -> void:
	t += dt
	var of: Array = main.sim.race_officials() if not main.race.is_empty() else []
	var info: Dictionary = main.sim.race_info() if not of.is_empty() else {}
	if of.is_empty():
		limpa()
	else:
		_veiculos(of)
	for i in of.size():
		var o: Dictionary = of[i]
		var c: Dictionary = carros[i]
		c.node.visible = true
		c.node.transform = o.xform
		for w in c.wheels:
			if w:
				w.basis = Basis(Vector3.RIGHT, -o.spin * 0.36 / c.raio)
		for l in c.luz:
			var on: bool = o.lights and (fmod(t * 2.6 + i * 0.37, 1.0) < 0.5) == l[1]
			l[0].emission_energy_multiplier = l[2] * (3.0 if on else 0.04)
		_resgate(o, c, info, dt)
	if main.track != "ims":
		_postos_mexe(info, dt)
		return
	torre_t -= dt
	if torre_t < 0.0 and not main.hud.tower.is_empty():
		torre_t = 0.5
		var tx := ""
		for i in mini(16, main.hud.tower.size()):
			tx += "%2d %3s\n" % [i + 1, main.hud.tower[i][0]]
		for l in torre:
			l.text = tx
	_fiscais(info, dt)
	_box(dt)

# Socorristas descem quando o veiculo para junto do acidente e voltam antes dele sair.
func _resgate(o: Dictionary, c: Dictionary, info: Dictionary, dt: float) -> void:
	var perto: bool = o.mode == 1 and o.v < 0.3 and info.get("inc_s", -1.0) >= 0.0 and absf(o.s - info.inc_s) < 90.0
	for k in c.gente.size():
		var g: Dictionary = c.gente[k]
		var n: Node3D = g.node
		var porta: Vector3 = o.xform * Vector3(-1.5 if k == 0 else 1.5, 0, -0.9)
		if perto:
			if not n.visible:
				n.visible = true
				n.position = porta
			var q := _quadro(info.inc_s, info.inc_lat)
			var lugar: Vector3 = q * (Vector3(-1.5, 0, 0.4) if k == 0 else Vector3(-1.4, 0, -1.1)) if o.kind == 2 else q * Vector3(-2.6 + 0.4 * k, 0, 2.0 - 3.6 * k + 0.5 * (o.s - info.inc_s) / 30.0)
			if _vai(g, lugar, dt, 3.6):
				_olha(g, q.origin)
				var m := 0.5 + 0.5 * sin(t * 2.2 + g.f)
				if o.kind == 2:
					_pose(g, CURVA, AGACHA, 0.35 + 0.3 * m)
				elif k == 0:
					_pose(g, SEGURA, CURVA, 0.4 + 0.35 * m)
				else:
					_pose(g, PARADO, SEGURA, m)
		elif n.visible:
			if o.v > 1.0 or _vai(g, porta, dt, 4.0):
				n.visible = false

# Postos fiscais de pista mista: abrigo, fiscal com bandeira e semaforo amarelo, que pisca enquanto o safety car esta na pista. Mais as placas de frenagem.
var lampada: StandardMaterial3D
var luzes := []
func _caixa(pai: Node3D, tam: Vector3, pos: Vector3, m: Material) -> MeshInstance3D:
	var b := BoxMesh.new()
	b.size = tam
	var i := MeshInstance3D.new()
	i.mesh = b
	i.material_override = m
	i.position = pos
	i.visibility_range_end = 1500.0
	pai.add_child(i)
	return i

func _postos() -> void:
	var arq := "res://data/postos_%s.json" % ("tar" if main.track == "taruma" else main.track)
	if not FileAccess.file_exists(arq):
		return
	var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(arq))
	var branco := _liso(Color(0.80, 0.79, 0.75), 0.8, 0.0)
	var preto := _liso(Color(0.02, 0.02, 0.022), 0.6, 0.0)
	var ferro := _liso(Color(0.42, 0.43, 0.44), 0.5, 0.6)
	var telha := _liso(Color(0.50, 0.12, 0.08), 0.7, 0.0)
	lampada = _liso(Color(0.35, 0.22, 0.02), 0.3, 0.0)
	lampada.emission_enabled = true
	lampada.emission = Color(1.0, 0.60, 0.02)
	for p in d.postos:                       # -Z olha para a pista, de frente para quem chega
		var n := _base(p, 0.45)
		_caixa(n, Vector3(2.2, 0.5, 2.0), Vector3(0, -0.17, 0), branco)
		_caixa(n, Vector3(2.2, 0.85, 0.12), Vector3(0, 0.5, -0.94), branco)
		for x in [-1.04, 1.04]:
			for z in [-0.94, 0.94]:
				_caixa(n, Vector3(0.07, 2.3, 0.07), Vector3(x, 1.2, z), ferro)
		_caixa(n, Vector3(2.7, 0.07, 2.5), Vector3(0, 2.38, 0), telha)
		_caixa(n, Vector3(0.09, 3.3, 0.09), Vector3(1.55, 1.4, -0.7), ferro)
		_caixa(n, Vector3(0.52, 0.52, 0.20), Vector3(1.55, 2.95, -0.76), preto)
		var l := MeshInstance3D.new()
		var c := CylinderMesh.new()
		c.top_radius = 0.19
		c.bottom_radius = 0.19
		c.height = 0.05
		l.mesh = c
		l.material_override = lampada
		l.rotation.x = PI / 2
		l.position = Vector3(1.55, 2.95, -0.88)
		n.add_child(l)
		var o := OmniLight3D.new()
		o.light_color = Color(1.0, 0.62, 0.08)
		o.omni_range = 14.0
		o.position = Vector3(1.55, 2.95, -1.2)
		o.distance_fade_enabled = true
		o.distance_fade_begin = 180.0
		n.add_child(o)
		luzes.append(o)
		var f := _gente(Color(0.95, 0.42, 0.03), Color(0.93, 0.93, 0.90))
		f.node.transform = n.transform.translated_local(Vector3(-0.35, 0.09, -0.25))
		f.bandeira = _bandeira(f)
		fiscais.append(f)
	for p in d.placas:
		var n := _base(p, 0.12)
		for x in [-0.42, 0.42]:
			_caixa(n, Vector3(0.06, 2.0, 0.06), Vector3(x, 0.9, 0.05), ferro)
		_caixa(n, Vector3(1.25, 0.85, 0.05), Vector3(0, 1.65, 0), branco)
		var r := Label3D.new()
		r.text = str(int(p[5]))
		r.font_size = 160
		r.outline_size = 14
		r.outline_modulate = Color(0.03, 0.03, 0.03)
		r.modulate = Color(0.03, 0.03, 0.03)
		r.pixel_size = 0.0040
		r.shaded = true
		r.double_sided = false
		r.rotation.y = PI
		r.position = Vector3(0, 1.65, -0.035)
		n.add_child(r)

func _base(p: Array, vira: float) -> Node3D:
	var n := Node3D.new()
	add_child(n)
	var q := _quadro(p[0], 0.0)
	var tras := q.basis.z                    # contra o sentido da corrida
	var dentro := q.basis.x * signf(p[1])    # do posto para a pista
	n.transform = Transform3D(Basis.looking_at(tras.lerp(dentro, vira).slide(Vector3.UP).normalized(), Vector3.UP), Vector3(p[2], p[3], p[4]))
	return n

func _postos_mexe(info: Dictionary, dt: float) -> void:
	if lampada == null:
		return
	var f: int = info.get("phase", 1)
	var amar: bool = f == 2
	var acesa := amar and fmod(t * 1.5, 1.0) < 0.5
	lampada.emission_energy_multiplier = 5.0 if acesa else 0.0
	for o in luzes:
		o.light_energy = 3.0 if acesa else 0.0
	var mostra: bool = amar or (f == 1 and not info.is_empty() and info.green >= 0.0 and info.clock - info.green < 14.0)
	for i in fiscais.size():
		var g: Dictionary = fiscais[i]
		g.f += dt
		g.bandeira.get_parent().visible = mostra
		if g.node.position.distance_squared_to(main.cam.global_position) > 180000.0:
			continue
		if mostra:
			g.bandeira.material_override.set_shader_parameter("cor", Color(0.98, 0.80, 0.02) if amar else Color(0.02, 0.62, 0.16))
			var a := sin(g.f * (4.2 if amar else 6.0) + i)
			_pose(g, [3.0, 6.0, 118.0 + 22.0 * a, 14.0, 24.0 + 10.0 * a, 0, 0, 0, 0, 0])
			g.braco_D.rotation.z = 0.35 + 0.55 * a
		else:
			var r := sin(g.f * 0.7 + i)
			_pose(g, [2.0 + r, 4.0, 4.0, 12.0 + 4.0 * r, 14.0, 0, 0, 0, 0, 0])

# Sinalizacao eletronica: barras de led verticais nos postes do alambrado (um poste sim, um nao) e paineis a cada 170 m (tamanho estimado).
func _leds() -> void:
	led = ShaderMaterial.new()
	led.shader = load("res://led.gdshader")
	var preto := _liso(Color(0.015, 0.015, 0.018), 0.5, 0.2)
	var l: float = main.sim.track_length()
	var vao: float = l / roundf(l / 2.0) * 18.0         # uma barra a cada 18 m, sempre em cima de um poste do modelo
	for tipo in 2:
		var passo := vao if tipo == 0 else 170.0
		var n := int(l / passo)
		var tam := Vector2(0.13, 2.4) if tipo == 0 else Vector2(1.1, 0.7)
		for camada in 2:
			var mm := MultiMesh.new()
			mm.transform_format = MultiMesh.TRANSFORM_3D
			mm.use_custom_data = true
			if camada == 0:
				var q := QuadMesh.new()
				q.size = tam
				mm.mesh = q
			else:
				var b := BoxMesh.new()
				b.size = Vector3(tam.x + 0.10, tam.y + 0.10, 0.10)
				mm.mesh = b
			mm.instance_count = n
			for i in n:
				var s := i * passo if tipo == 0 else (i + 0.5) * passo + 40.0
				var fora: float = main.sim.outer_wall(s)
				var x := _quadro(s, fora - 0.12)
				# de frente para quem vem: a barra acompanha o alambrado, o painel gira para o trafego
				var b := Basis.looking_at(-(x.basis * Vector3(-1.0, 0.0, 2.2 if tipo == 0 else 1.6)).normalized(), Vector3.UP)
				var p: Vector3 = x.origin + Vector3.UP * (2.75 if tipo == 0 else 3.3) + b.z * (0.055 if camada == 0 else 0.0) + x.basis * (Vector3(-0.04, 0, 0.13) if tipo == 0 else Vector3(-0.55, 0, 0))
				mm.set_instance_transform(i, Transform3D(b, p))
				mm.set_instance_custom_data(i, Color(tipo, s / l, i % 2, 0))
			var mi := MultiMeshInstance3D.new()
			mi.multimesh = mm
			mi.material_override = led if camada == 0 else preto
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			add_child(mi)

# 0 apagado, 1 verde, 2 amarela piscando, 3 quadriculada, 4 branca (ultima volta), 5 amarela com relargada nesta volta
func _estado_led(info: Dictionary) -> int:
	if info.is_empty():
		return 1
	if info.over:
		return 3
	if info.phase == 1:
		return 4 if info.laps > 0 and main.lider_volta() >= info.laps else 1
	return 5 if info.phase == 2 and info.step == 2 else 2

func _fiscais(info: Dictionary, dt: float) -> void:
	led.set_shader_parameter("estado", _estado_led(info))
	var f: int = info.get("phase", 1)
	var amar: bool = f == 2
	for i in fiscais.size():
		var g: Dictionary = fiscais[i]
		if g.node.position.distance_squared_to(main.cam.global_position) > 180000.0:
			continue
		var cor := Color(0.98, 0.80, 0.02) if amar else Color(0.02, 0.62, 0.16)
		var mostra: bool = amar or (f == 1 and not info.is_empty() and info.green >= 0.0 and info.clock - info.green < 14.0)
		if g.bandeira == null:                 # bandeira so no posto principal, na linha; na pista quem avisa sao os leds
			mostra = false
		elif info.get("over", false):
			cor = Color(-1, 0, 0)
			mostra = true
		if g.bandeira:
			g.bandeira.get_parent().visible = mostra
			g.bandeira.material_override.set_shader_parameter("cor", cor)
		g.f += dt
		if mostra:
			var a := sin(g.f * (4.2 if amar else 6.0) + i)
			_pose(g, [3.0, 6.0, 118.0 + 22.0 * a, 14.0, 24.0 + 10.0 * a, 0, 0, 0, 0, 0])
			g.braco_D.rotation.z = 0.35 + 0.55 * a
		else:
			var r := sin(g.f * 0.7 + i)
			_pose(g, [2.0 + r, 4.0, 4.0, 12.0 + 4.0 * r, 14.0, 0, 0, 0, 0, 0])

# ---------- Box ----------
# Seis pessoas passam o muro: quatro trocadores, reabastecedor e o do macaco pneumatico. Mais um com a placa atras do muro.
func _monta_box() -> void:
	for k in 7:
		var g := _gente(Color(0.88, 0.32, 0.03), Color(0.10, 0.10, 0.12))
		g.pneu = null
		if k < 4:
			var w: MeshInstance3D = _pneu()
			add_child(w)
			g.pneu = w
			var velho: MeshInstance3D = _pneu()
			add_child(velho)
			velho.visible = false
			g.velho = velho
		time_.append(g)
	var bomba := MeshInstance3D.new()
	var c := CylinderMesh.new()
	c.top_radius = 0.09
	c.bottom_radius = 0.06
	c.height = 0.55
	bomba.mesh = c
	bomba.material_override = _liso(Color(0.75, 0.76, 0.78), 0.3, 0.8)
	time_[4].ante_D.add_child(bomba)
	bomba.position = Vector3(-0.12, -0.32, -0.12)
	bomba.rotation.x = 1.2
	var placa := MeshInstance3D.new()
	var b := BoxMesh.new()
	b.size = Vector3(0.62, 0.45, 0.02)
	placa.mesh = b
	placa.material_override = _liso(Color(0.95, 0.75, 0.05), 0.5, 0.0)
	time_[6].ante_D.add_child(placa)
	placa.position = Vector3(0, -0.62, 0)
	placa.rotation.x = PI / 2
	_espera()

func _liso(c: Color, r: float, m: float) -> StandardMaterial3D:
	var k := StandardMaterial3D.new()
	k.albedo_color = c
	k.roughness = r
	k.metallic = m
	return k

func _pneu() -> MeshInstance3D:
	var p := MeshInstance3D.new()
	var c := CylinderMesh.new()
	c.top_radius = 0.335
	c.bottom_radius = 0.335
	c.height = 0.33
	c.radial_segments = 40
	p.mesh = c
	p.material_override = _liso(Color(0.02, 0.02, 0.022), 0.85, 0.0)
	var a := MeshInstance3D.new()
	var d := CylinderMesh.new()
	d.top_radius = 0.19
	d.bottom_radius = 0.19
	d.height = 0.336
	a.mesh = d
	a.material_override = _liso(Color(0.25, 0.26, 0.28), 0.35, 0.8)
	p.add_child(a)
	return p

func _lugar(k: int) -> Vector3:            # atras do muro das equipes
	return _quadro(BOX_S, BOX_LAT) * Vector3(-4.6, 0.0, [-2.6, 2.6, -1.4, 3.6, 1.2, 4.6, -4.6][k])

func _espera() -> void:
	var q := _quadro(BOX_S, BOX_LAT)
	for k in time_.size():
		var g: Dictionary = time_[k]
		g.node.position = q * Vector3(-3.9 if k < 6 else -4.4, 0.0, [-2.6, 2.6, -1.6, 3.5, 0.6, 4.6, -4.4][k])
		_olha(g, g.node.position + q.basis.x)
		_pose(g, SEGURA if k < 4 or k == 6 else PARADO)
		if g.pneu:
			g.pneu.visible = true
			_leva(g)
			g.velho.visible = false

func _leva(g: Dictionary, de: MeshInstance3D = null) -> void:           # pneu nas maos, em pe na frente do corpo
	var p: MeshInstance3D = de if de else g.pneu
	p.global_transform = g.node.global_transform * Transform3D(Basis(Vector3.RIGHT, PI / 2), Vector3(0, 0.88, -0.52))

func _encosta(p: MeshInstance3D, x: Transform3D, r: Vector3) -> void:
	p.global_transform = x * Transform3D(Basis(Vector3.BACK, PI / 2), r)

func _box(dt: float) -> void:
	main.roda_fora = [Vector3.ZERO, Vector3.ZERO, Vector3.ZERO, Vector3.ZERO]
	main.macaco = 0.0
	if main.tele.is_empty() or main.spec.model.begins_with("mc"):
		return
	var q := _quadro(BOX_S, BOX_LAT)
	var rel: Vector3 = q.affine_inverse() * main.car.position
	if rel.length() > 700.0 and time_.is_empty():
		return
	if time_.is_empty():
		_monta_box()
	var no_box: bool = absf(rel.z) < 3.0 and absf(rel.x) < 1.6 and main.tele.speed < 0.6
	if not no_box:
		if parada >= 0.0 or feita:
			if rel.length() > 14.0 or parada >= 0.0:
				parada = -1.0
				if rel.length() > 14.0:
					feita = false
					_espera()
		if feita:                              # carro foi embora: todos voltam para tras do muro
			for k in time_.size():
				_vai(time_[k], q * Vector3(-3.9, 0, [-2.6, 2.6, -1.6, 3.5, 0.6, 4.6, -4.4][k]), dt, 3.0)
		return
	if feita and parada < 0.0:
		return
	parada = dt if parada < 0.0 else parada + dt
	var x: Transform3D = main.car.global_transform
	var chao: Transform3D = x
	chao.origin -= x.basis.y * main.spec.cg
	main.macaco = 0.055 * (smoothstep(0.7, 1.1, parada) - smoothstep(6.9, 7.2, parada))
	for k in 4:
		var g: Dictionary = time_[k]
		var rr: Vector3 = main.wheel_rest[k]
		var fora := signf(rr.x)
		var pos: Vector3 = chao * Vector3(rr.x + fora * 0.95, 0, rr.z)
		var ini: Vector3 = q * Vector3(-3.9, 0, [-2.6, 2.6, -1.6, 3.5][k])
		var atraso := 0.0 if fora < 0.0 else 0.55          # lado de fora da a volta no carro
		var p := parada - atraso
		if p < 1.15 + atraso * 0.6:
			var volta: Vector3 = chao * Vector3(rr.x + fora * 1.2, 0, -3.3 if k < 2 else 3.4)
			_vai(g, volta if fora > 0.0 and p < 0.75 else pos, dt, 4.2 if fora < 0.0 else 6.4)
			_leva(g)
		else:
			g.node.position = g.node.position.move_toward(pos, 6.0 * dt)
			_olha(g, chao * Vector3(rr.x, 0, rr.z))
			var tira := smoothstep(1.7, 2.4, p)              # roda velha sai
			var poe := smoothstep(3.0, 3.8, p)               # nova entra
			main.roda_fora[k] = Vector3(fora * 0.55 * (tira - poe), 0, 0)
			var bate := 0.5 + 0.5 * sin(t * 34.0)
			var aperta: bool = (p > 1.15 and p < 1.75) or (p > 3.8 and p < 4.5)
			_pose(g, AGACHA, CURVA, 0.0 if aperta else 0.35)
			if aperta:
				g.tronco.rotation.x += 0.02 * bate
			var ponto: Vector3 = Vector3(rr.x + fora * 0.62, 0.17, rr.z + (0.78 if k < 2 else -0.78))
			g.pneu.visible = p < 2.7
			g.pneu.global_transform = chao * Transform3D(Basis.IDENTITY, ponto)
			g.velho.visible = p > 3.3
			g.velho.global_transform = g.pneu.global_transform
			if p > 4.9:
				_vai(g, ini, dt, 4.2)
				_leva(g, g.velho)
	var f: Dictionary = time_[4]                           # reabastecedor: bocal do lado esquerdo, atras do banco
	if parada < 0.9:
		_vai(f, chao * Vector3(-1.45, 0, 0.55), dt, 3.4)
	elif parada < TROCA - 0.7:
		f.node.position = chao * Vector3(-1.45, 0, 0.55)
		_olha(f, chao * Vector3(0, 0, 0.55))
		_pose(f, SEGURA, CURVA, 0.45)
	else:
		_vai(f, q * Vector3(-3.9, 0, 0.6), dt, 3.0)
	var m: Dictionary = time_[5]                           # macaco pneumatico: engata a mangueira na traseira
	if parada < 0.7:
		_vai(m, chao * Vector3(-0.75, 0, 3.0), dt, 4.6)
	elif parada < 7.2:
		m.node.position = chao * Vector3(-0.75, 0, 3.0)
		_olha(m, chao * Vector3(0, 0, 2.2))
		_pose(m, CURVA, AGACHA, 0.3)
	else:
		_vai(m, q * Vector3(-3.9, 0, 4.6), dt, 3.6)
	if parada > TROCA:
		feita = true
		parada = -1.0
		main.box_pronto()

# Falta quanto para o box (m, no sentido da pista) e se o carro esta sendo atendido.
func no_box() -> bool:
	return parada >= 0.0

func falta() -> float:
	var l: float = main.sim.track_length()
	return fposmod(BOX_S - main.tele.s, l)
