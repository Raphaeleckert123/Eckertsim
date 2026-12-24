extends "res://trailer.gd"
# Demo da largada em Indianapolis: formacao vista de cima, verde de dentro do pelotao, reta e curva 1. Sem cortes no tempo depois da formacao.
func atras(d: float, h: float, fr: float, fov: float) -> void:
	var s := r(0, 25)
	main.cam.look_at_from_position(at(s - d, 0.0, h), at(s + fr, 0.0, 0.0))
	main.cam.fov = fov

func _roda() -> void:
	var C = main.Cam
	main.start_race(true, 16, 2, 33, {"voltas": 5, "regra": 1, "completa": false, "chance": 0.0})
	main.film = -1.0
	await get_tree().process_frame
	pula(func(): return info().clock >= 17.0, 60.0)
	await plano(7.5, "Formação: 11 filas de 3", C.TV, func(t): atras(150.0 - t * 4.0, 24.0, 70.0, 46.0))
	await plano(12.5, "Verde", C.COCKPIT, func(_t): bordo(C.COCKPIT))
	await plano(7.0, "", C.TV, func(t): atras(120.0, 26.0, 90.0, 46.0))
	await plano(12.0, "Curva 1", C.COCKPIT, func(_t): bordo(C.COCKPIT))
	await plano(8.0, "", C.TV, func(t): atras(110.0, 28.0, 100.0, 50.0))
	print("LARGADA FIM toques ", info().touches, " relogio ", info().clock, " verde ", info().green)
	get_tree().quit()
