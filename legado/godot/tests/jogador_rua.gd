extends SceneTree
# Corrida com o jogador dirigindo pelo teclado (sem piloto automatico): entrega do volante, largada, volta a pista, amarela e resultado.
func _initialize():
	var s = ClassDB.instantiate("IndySim")
	root.add_child(s)
	s.load_track("res://data/stpete.trk")
	s.set_manual(true)
	s.set_autopilot(false, 100.0, 0.0)
	s.set_auto_gear(true)
	s.race_rules(3, 1, false, 0.0)
	s.race_level(0.95)
	s.race_setup(12, 4, 7)
	s.set_paused(false)
	var ok := true
	var mao := -1.0
	var t0 := Time.get_ticks_msec()
	var yel := false
	var fase := -1
	var parado := 0
	for i in 4000:
		s.set_keyboard(0.0, 1.0, 0.0, false)
		s.advance(100)
		var f: Dictionary = s.race_info()
		var t: Dictionary = s.telemetry()
		if mao < 0.0 and f.manual:
			mao = f.clock
			print("volante entregue em %.1f s, s %.0f, %.0f km/h" % [mao, t.s, t.speed * 3.6])
		if f.phase != fase:
			fase = f.phase
			print("%.1f s fase %d lider %s seguir %d punicao %.0f" % [f.clock, fase, f.lead, f.follow, f.pen])
		parado = parado + 1 if t.speed < 25.0 and f.manual else 0
		if parado > 20:
			s.race_rejoin()
			parado = 0
		if f.clock > 60.0 and not yel:
			yel = true
			s.race_breakdown(6)
		ok = ok and is_finite(t.speed)
		if f.over and f.clock > f.fin + 5.0 and f.fin > 0.0 or f.clock > 420.0:
			break
		if Time.get_ticks_msec() - t0 > 60000:
			break
	var r: Array = s.race_result()
	print("resultado: ", r.map(func(e): return "%d:%.0f%s" % [e.car, e.time, "x" if e.out else ""]))
	var f: Dictionary = s.race_info()
	print("relogio %.0f, fim %s, amarelas %d, punicao %.0f" % [f.clock, f.over, f.yellows, f.pen])
	print("JOGADOR OK" if ok and mao > 0.0 and r.size() == 12 else "JOGADOR FALHOU")
	quit()
