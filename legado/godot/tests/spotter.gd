extends SceneTree
# Spotter com situacoes montadas a mao: cada passo tem de dizer a frase certa, sem repetir.
class SimFalso:
	func track_length() -> float: return 4000.0
class PistaFalsa extends Node3D:
	var track := "taruma"
	var sim := SimFalso.new()
var sp = preload("res://spotter.gd").new()
var ok := true

func carro(s: float, lat: float, v: float, pos: int, dist_: float) -> PackedFloat32Array:
	var r := PackedFloat32Array()
	r.resize(29)
	r[24] = v; r[25] = s; r[26] = lat; r[27] = pos; r[28] = dist_
	return r

func roda(nome: String, outros: Array, info: Dictionary, esperado: String, s0 := 1000.0, seg := 1.0) -> void:
	var race := carro(s0, 0.0, 50.0, 4, s0)
	for o in outros:
		race.append_array(carro(o[0], o[1], o[2], 1, o[0]))
	var i := {"on": true, "over": false, "phase": 1, "step": 0, "laps": 10, "inc_s": -1.0}
	i.merge(info, true)
	var n: int = sp.dito.size()
	for k in int(seg * 60):
		sp.atualiza(1.0 / 60.0, race, i, {"tyres": PackedFloat32Array([0, 50, 1, 0, 50, 1, 0, 50, 1, 0, 50, 1]), "tyre_good": 86.0})
	var d: Array = sp.dito.slice(n)
	var certo: bool = (d == []) if esperado == "" else (d.size() == 1 and esperado in d[0])
	ok = ok and certo
	print("%s %s: %s" % ["ok  " if certo else "RUIM", nome, d])

func _initialize() -> void:
	var m := PistaFalsa.new()
	sp.main = m
	var longe := [1500.0, 0.0, 50.0]
	roda("pista livre", [longe], {}, "")
	roda("carro na esquerda", [[1002.0, 2.5, 50.0]], {}, "Carro à esquerda")
	roda("tres lado a lado", [[1002.0, 2.5, 50.0], [999.0, -2.5, 50.0]], {}, "no meio")
	roda("abriu a esquerda", [[1020.0, 2.5, 50.0], [999.0, -2.5, 50.0]], {}, "Livre à esquerda, ainda à direita")
	roda("tudo livre", [longe], {}, "Livre")
	roda("mesma faixa colado atras", [[993.0, 0.0, 50.0]], {}, "")
	roda("chegando rapido", [[975.0, 0.0, 65.0]], {}, "chegando atrás")
	roda("parado na linha", [[1120.0, 0.2, 0.0]], {}, "Carro parado à frente, na sua linha")
	roda("carro no box", [[1001.0, 20.0, 30.0]], {}, "")
	roda("amarela", [longe], {"phase": 2, "inc_s": 1420.0}, "Acidente a 400 metros")
	roda("pneu frio", [longe], {"phase": 2, "inc_s": 1420.0}, "Pneu frio", 1000.0, 3.0)
	roda("box aberto", [longe], {"phase": 2, "step": 1, "inc_s": 1420.0}, "Box aberto")
	roda("relargada", [longe], {"phase": 2, "step": 2, "inc_s": 1420.0}, "Relargada nesta volta")
	roda("verde", [longe], {}, "Verde")
	roda("ultima volta", [longe], {"laps": 2}, "Última volta", 4010.0, 3.0)
	roda("fim", [longe], {"laps": 2, "over": true}, "quadriculada", 4010.0)
	m.track = "ims"
	roda("oval, por dentro", [[4012.0, 2.5, 50.0]], {"laps": 2}, "Carro por dentro", 4010.0)
	print("SPOTTER OK" if ok else "SPOTTER FALHA")
	sp.free()
	m.free()
	quit(0 if ok else 1)
