extends SceneTree
# Tremor na tela: posicao dos rivais vista do carro do jogador, quadro a quadro, com o relogio do quadro irregular. Mede o quanto a velocidade relativa pula.
func mede(com: bool) -> float:
	var s = ClassDB.instantiate("IndySim")
	root.add_child(s)
	s.load_track("res://data/ims.trk")
	s.race_setup(12, 5, 3)
	s.set_autopilot(true, 53.0, 0.0)
	s.set_paused(false)
	await create_timer(1.5).timeout
	var ant := []; var va := []; var soma := 0.0; var n := 0; var t0 := Time.get_ticks_usec(); var rng := RandomNumberGenerator.new(); rng.seed = 1
	for q in 400:
		OS.delay_usec(rng.randi_range(4000, 9000))
		var t1 := Time.get_ticks_usec(); var dt := (t1 - t0) / 1e6; t0 = t1
		if com: s.quadro(dt, 0.0)
		var eu: Vector3 = s.telemetry().xform.origin
		OS.delay_usec(rng.randi_range(200, 2500))      # o que o jogo faz entre ler o proprio carro e os outros
		var r: PackedFloat32Array = s.race_state(); var pos := []; var ve := []
		for i in range(1, 12):
			pos.append(Vector3(r[29 * i], r[29 * i + 1], r[29 * i + 2]) - eu)
		if ant.size():
			for i in 11: ve.append(pos[i] - ant[i])
			if va.size():
				for i in 11:
					soma += (ve[i] - va[i]).length_squared(); n += 1
			va = ve
		ant = pos
	s.free()
	return sqrt(soma / n) * 1000
func _initialize():
	var a: float = await mede(false)
	var b: float = await mede(true)
	print("tremor dos rivais: sem o relogio de quadro %.1f mm, com %.1f mm" % [a, b])
	print("TREMOR OK" if b < 5.0 else "TREMOR FALHOU")
	quit(0 if b < 5.0 else 1)
