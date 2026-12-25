extends RefCounted
## Bracos do piloto: a luva gira com o volante e o cotovelo se resolve por dois ossos (ombro fixo no carro).
var lados := []

func _init(corpo: Node3D) -> void:
	for t in ["L", "R"]:
		var m := corpo.find_child("manga_" + t, true, false) as Node3D
		var a := corpo.find_child("ante_" + t, true, false) as Node3D
		var p := corpo.find_child("punho_" + t, true, false) as Node3D
		var l := corpo.find_child("luva_" + t, true, false) as Node3D
		if m and a and p and l:
			var pai := m.get_parent() as Node3D
			var pulso := _em(pai, p)
			lados.append({"m": m, "a": a, "p": p, "l": l, "pai": pai, "v1": a.position - m.position, "v2": pulso - a.position})

# Posicao de n no referencial do carro, sem depender da arvore da cena.
static func _em(pai: Node3D, n: Node3D) -> Vector3:
	var p := n.position
	var k := n.get_parent() as Node3D
	while k and k != pai:
		p = k.transform * p
		k = k.get_parent() as Node3D
	return p

func mostra(sim: bool) -> void:
	for d in lados:
		for k in ["m", "a", "l"]:
			d[k].visible = sim

func move() -> void:
	for d in lados:
		var om: Vector3 = d.m.position
		var alvo := _em(d.pai, d.p)
		var a: float = d.v1.length()
		var b: float = d.v2.length()
		var v := alvo - om
		var c := clampf(v.length(), absf(a - b) + 0.01, a + b - 0.002)
		var e := v.normalized()
		var x := (a * a - b * b + c * c) / (2.0 * c)
		var dobra := Vector3(signf(om.x) * 0.45, -1.0, 0.0)
		dobra = (dobra - e * dobra.dot(e)).normalized()
		var cot := om + e * x + dobra * sqrt(maxf(a * a - x * x, 0.0))
		cot.x = clampf(cot.x, -0.232, 0.232)        # o cotovelo nao atravessa a parede da cabine
		d.m.basis = Basis(Quaternion(d.v1.normalized(), (cot - om).normalized()))
		d.a.position = cot
		d.a.basis = Basis(Quaternion(d.v2.normalized(), (alvo - cot).normalized()))
