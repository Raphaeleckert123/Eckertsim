extends Node3D
## Barreira de pneus na tela. Pilha parada fica em blocos por trecho; a que saiu do lugar e os pneus soltos seguem a fisica (pneus.h).
const TRECHO := 48
var sim: Object
var lugar := []                 # por pilha: [multimesh, indice, base]
var movidas: MultiMesh
var soltos: MultiMesh
var fora := {}

static func pneu() -> ArrayMesh:       # pneu de rua usado: 62 cm x 20 cm, com ombro, sulcos e furo
	var perfil := [Vector2(0.19, -0.085), Vector2(0.235, -0.10), Vector2(0.285, -0.095), Vector2(0.306, -0.072), Vector2(0.31, -0.03), Vector2(0.31, 0.03), Vector2(0.306, 0.072), Vector2(0.285, 0.095), Vector2(0.235, 0.10), Vector2(0.19, 0.085), Vector2(0.20, 0.0), Vector2(0.19, -0.085)]
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var n := 18
	for j in perfil.size() - 1:
		var a: Vector2 = perfil[j]
		var b: Vector2 = perfil[j + 1]
		var nr := Vector2(b.y - a.y, a.x - b.x).normalized()
		for i in n:
			var p := []
			for q in [[a, i], [b, i], [b, i + 1], [a, i + 1]]:
				var t: float = TAU * q[1] / n
				p.append([Vector3(cos(t) * q[0].x, q[0].y, sin(t) * q[0].x), Vector3(cos(t) * nr.x, nr.y, sin(t) * nr.x), Vector2(float(q[1]) / n, q[0].y)])
			for k in [0, 1, 2, 0, 2, 3]:
				st.set_normal(p[k][1])
				st.set_uv(p[k][2])
				st.add_vertex(p[k][0])
	st.index()
	return st.commit()

static func _mat() -> ShaderMaterial:
	var s := Shader.new()
	s.code = "shader_type spatial; render_mode cull_disabled; varying vec4 cor; void vertex() { cor = INSTANCE_CUSTOM; } float h(vec2 p) { return fract(sin(dot(p, vec2(12.98, 78.2))) * 43758.5); } void fragment() { float r = h(floor(UV * vec2(54.0, 90.0)) + cor.a * 90.0), sulco = smoothstep(0.35, 0.5, abs(fract(UV.y * 32.0) - 0.5)) * step(abs(UV.y), 0.07); vec3 c = cor.rgb * (0.82 + 0.2 * r); c = mix(c, vec3(0.03), step(0.90 - 0.10 * cor.a, r) * 0.8); c = mix(c, vec3(0.025), sulco * 0.55); ALBEDO = c; ROUGHNESS = 0.82; SPECULAR = 0.25; }"
	var m := ShaderMaterial.new()
	m.shader = s
	return m

func _mm(malha: Mesh, n: int) -> MultiMesh:
	var m := MultiMesh.new()
	m.transform_format = MultiMesh.TRANSFORM_3D
	m.use_custom_data = true
	m.mesh = malha
	m.instance_count = n
	return m

static func cor(i: int, k: int) -> Color:      # pintados em grupos de tres pilhas, vermelho e branco
	var g := fposmod(sin(i * 12.9 + k * 7.7) * 43758.5, 1.0)
	return Color(0.46, 0.05, 0.035, g) if (i / 3) % 2 == 0 else Color(0.66, 0.65, 0.61, g)

func monta(s: Object) -> void:
	sim = s
	var d: PackedFloat32Array = sim.tyre_stacks()
	if d.is_empty():
		return
	var malha := pneu()
	malha.surface_set_material(0, _mat())
	var total := d.size() / 3
	var ini := 0
	while ini < total:                 # um bloco nunca junta duas barreiras distantes: some pela distancia do centro
		var a := ini
		var n := 1
		while n < TRECHO and a + n < total and Vector2(d[(a + n) * 3] - d[(a + n - 1) * 3], d[(a + n) * 3 + 2] - d[(a + n - 1) * 3 + 2]).length() < 3.0:
			n += 1
		ini += n
		var m := _mm(malha, n * 4)
		var c := Vector3(d[a * 3], d[a * 3 + 1], d[a * 3 + 2])
		var no := MultiMeshInstance3D.new()
		no.position = c
		for i in n:
			var p := Vector3(d[(a + i) * 3], d[(a + i) * 3 + 1], d[(a + i) * 3 + 2]) - c
			for k in 4:
				m.set_instance_transform(i * 4 + k, _t(p, a + i, k))
				m.set_instance_custom_data(i * 4 + k, cor(a + i, k))
			lugar.append([m, i, p])
		no.multimesh = m
		no.visibility_range_end = 1600.0
		add_child(no)
	movidas = _mm(malha, 1024)
	soltos = _mm(malha, 320)
	for x: MultiMesh in [movidas, soltos]:
		x.visible_instance_count = 0
		var no := MultiMeshInstance3D.new()
		no.multimesh = x
		no.custom_aabb = AABB(Vector3(-3000, -50, -3000), Vector3(6000, 200, 6000))
		add_child(no)

static func _t(p: Vector3, i: int, k: int) -> Transform3D:
	return Transform3D(Basis(Vector3.UP, i * 1.7 + k * 0.9), p + Vector3(0.012 * sin(i * 3.1 + k * 5.0), 0.105 + 0.208 * k, 0.012 * cos(i * 2.3 + k * 4.0)))

func atualiza() -> void:
	if movidas == null:
		return
	var d: PackedFloat32Array = sim.tyre_moved()
	var agora := {}
	var n := 0
	for o in range(0, d.size(), 5):
		var i := int(d[o])
		agora[i] = true
		if not fora.has(i):
			for k in 4:
				lugar[i][0].set_instance_transform(lugar[i][1] * 4 + k, Transform3D(Basis().scaled(Vector3.ONE * 0.0001), lugar[i][2]))
		if d[o + 4] > 0.5 and n + 4 <= 1024:
			for k in 4:
				movidas.set_instance_transform(n, _t(Vector3(d[o + 1], d[o + 2], d[o + 3]), i, k))
				movidas.set_instance_custom_data(n, cor(i, k))
				n += 1
	for i: int in fora:
		if not agora.has(i):
			for k in 4:
				lugar[i][0].set_instance_transform(lugar[i][1] * 4 + k, _t(lugar[i][2], i, k))
	fora = agora
	movidas.visible_instance_count = n
	var q: PackedFloat32Array = sim.tyre_loose()
	for j in q.size() / 7:
		var o := j * 7
		var e := Vector3(q[o + 3], q[o + 4], q[o + 5]).normalized()
		var x := e.cross(Vector3.RIGHT if absf(e.x) < 0.8 else Vector3.BACK).normalized()
		soltos.set_instance_transform(j, Transform3D(Basis(x, e, x.cross(e)) * Basis(Vector3.UP, q[o + 6]), Vector3(q[o], q[o + 1], q[o + 2])))
		soltos.set_instance_custom_data(j, cor(j / 4 * 3, j))
	soltos.visible_instance_count = q.size() / 7
