extends Node3D
# Danos na tela: asas tortas ou arrancadas em cada carro e os pedacos espalhados pela pista. Quem calcula e a fisica (car.cpp, pecas.h).
const ASAS := ["asa_E", "asa_D", "asa_T"]
const N := 7                    # numeros por carro em damage() e por pedaco em debris()
var main: Node3D
var corpos := []                # por carro: [asa_E, asa_D, asa_T]
var mm := []

func _ready() -> void:
	var casa: Node3D = main.car
	for t in 4:
		var m := MultiMesh.new()
		m.transform_format = MultiMesh.TRANSFORM_3D
		m.mesh = _malha(casa, t)
		m.instance_count = 90
		m.visible_instance_count = 0
		var i := MultiMeshInstance3D.new()
		i.multimesh = m
		i.custom_aabb = AABB(Vector3(-3000, -50, -3000), Vector3(6000, 200, 6000))
		add_child(i)
		mm.append(m)

# Meia asa e asa traseira sao as pecas do proprio carro, centradas; placa e lasca sao chapas de carbono recortadas.
func _malha(casa: Node3D, tipo: int) -> Mesh:
	if tipo == 0 or tipo == 2:
		var o: MeshInstance3D = casa.find_child("asa_E" if tipo == 0 else "asa_T", true, false)
		if o:
			var c := o.mesh.get_aabb().get_center()
			var novo := ArrayMesh.new()
			for s in o.mesh.get_surface_count():
				var a := o.mesh.surface_get_arrays(s)
				var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
				for k in v.size():
					v[k] -= c
				a[Mesh.ARRAY_VERTEX] = v
				novo.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
				novo.surface_set_material(s, o.mesh.surface_get_material(s))
			return novo
	var borda := [Vector2(-0.24, -0.10), Vector2(-0.05, -0.13), Vector2(0.21, -0.09), Vector2(0.25, 0.04), Vector2(0.10, 0.13), Vector2(-0.02, 0.07), Vector2(-0.20, 0.12)] if tipo != 3 else [Vector2(-0.09, -0.02), Vector2(0.01, -0.05), Vector2(0.10, -0.01), Vector2(0.03, 0.02), Vector2(0.01, 0.06), Vector2(-0.05, 0.02)]
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var p := func(q: Vector2, y: float) -> Vector3: return Vector3(q.x, y + 0.9 * q.x * q.x, q.y)
	for lado: float in [1.0, -1.0]:
		for k in borda.size():
			var a: Vector2 = borda[k]
			var b: Vector2 = borda[(k + 1) % borda.size()]
			var tri := [Vector2.ZERO, a, b] if lado > 0.0 else [Vector2.ZERO, b, a]
			for q: Vector2 in tri:
				st.set_normal(Vector3(0, lado, 0))
				st.add_vertex(p.call(q, 0.004 * lado))
	var mat := StandardMaterial3D.new()
	mat.albedo_color = Color(0.03, 0.03, 0.034)
	mat.roughness = 0.35
	mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	st.set_material(mat)
	return st.commit()

func _corpo(i: int) -> Array:
	while corpos.size() <= i:
		var n: Node3D = main.car if corpos.is_empty() else main.rivals[corpos.size() - 1].node
		var l := []
		for a in ASAS:
			l.append(n.find_child(a, true, false))
		corpos.append(l)
	return corpos[i]

func atualiza() -> void:
	var d: PackedFloat32Array = main.sim.damage()
	for i in d.size() / N:
		if i > main.rivals.size():
			break
		var c := _corpo(i)
		for k in 3:
			var o: Node3D = c[k]
			if o == null:
				continue
			var x := d[i * N + k]
			o.visible = x < 0.5
			o.basis = Basis.IDENTITY if x < 0.02 else Basis(Vector3.BACK, (0.0 if k == 2 else 0.07 * x * (1.0 if k == 0 else -1.0))) * Basis(Vector3.RIGHT, 0.05 * x)
	var falta := ""
	if d.size() >= N:
		if maxf(d[0], d[1]) > 0.15:
			falta = "Asa dianteira quebrada" if maxf(d[0], d[1]) >= 0.5 else "Asa dianteira torta"
		elif d[2] > 0.15:
			falta = "Asa traseira danificada"
		if minf(minf(d[3], d[4]), minf(d[5], d[6])) < 0.6:
			falta = "Pneu furado"
	main.hud.avaria = falta
	var p: PackedFloat32Array = main.sim.debris()
	var n := [0, 0, 0, 0]
	for i in p.size() / N:
		var o := i * N
		var t := int(p[o])
		mm[t].set_instance_transform(n[t], Transform3D(Basis.from_euler(Vector3(p[o + 4], p[o + 5], p[o + 6])), Vector3(p[o + 1], p[o + 2] + (0.06 if t != 3 else 0.0), p[o + 3])))
		n[t] += 1
	for t in 4:
		mm[t].visible_instance_count = n[t]
