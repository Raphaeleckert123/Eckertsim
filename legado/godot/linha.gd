extends MeshInstance3D
## Linha ideal pintada na pista a frente do carro. Verde: pode acelerar; amarelo: alivie; vermelho: freie. So nas pistas com linha calculada.
const PASSO := 4.0
const N := 56
var modo := 0              # 0 desligada, 1 so nas freadas, 2 inteira
var malha := ArrayMesh.new()
var idx := PackedInt32Array()

func _ready() -> void:
	mesh = malha
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	extra_cull_margin = 16384.0
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.vertex_color_use_as_albedo = true
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	m.render_priority = 2
	material_override = m
	for i in N - 1:
		idx.append_array([i * 2, i * 2 + 1, i * 2 + 2, i * 2 + 1, i * 2 + 3, i * 2 + 2])

func atualiza(sim: Object, t: Dictionary, ligada: bool) -> void:
	visible = ligada and modo > 0
	if not visible:
		return
	var s0: float = snappedf(t.s, PASSO)          # presa ao chao: nao escorrega com o carro
	if sim.track_line(s0).y <= 0.0:
		visible = false
		return
	var v := PackedVector3Array()
	var c := PackedColorArray()
	var ant: float = sim.track_line(s0).y
	for i in N:
		var s := s0 + (i + 1) * PASSO
		var l: Vector2 = sim.track_line(s)
		var freando := l.y < ant - 0.15
		ant = l.y
		var ex: float = t.speed / maxf(l.y, 5.0)
		var cor := Color(0.10, 0.85, 0.25)
		if freando and ex > 0.90:
			cor = Color(1.0, 0.75, 0.05).lerp(Color(1.0, 0.08, 0.04), clampf((ex - 0.96) / 0.08, 0.0, 1.0))
		elif ex > 1.02:
			cor = Color(1.0, 0.75, 0.05)
		var d: float = s - t.s
		cor.a = 0.55 * clampf((d - 3.0) / 8.0, 0.0, 1.0) * clampf((N * PASSO - d) / 60.0, 0.0, 1.0)
		if modo == 1 and not freando:
			cor.a *= 0.0
		for a in [-0.22, 0.22]:
			v.append(sim.track_point(s, l.x + a) + Vector3.UP * 0.045)
			c.append(cor)
	var ar := []
	ar.resize(Mesh.ARRAY_MAX)
	ar[Mesh.ARRAY_VERTEX] = v
	ar[Mesh.ARRAY_COLOR] = c
	ar[Mesh.ARRAY_INDEX] = idx
	malha.clear_surfaces()
	malha.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, ar)
