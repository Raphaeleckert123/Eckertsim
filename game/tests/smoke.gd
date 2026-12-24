extends SceneTree
# Verifica o modulo nativo dentro da Godot: thread, tempo real, telemetria.
func _initialize():
	var s = ClassDB.instantiate("IndySim")
	root.add_child(s)
	print("pista: '", s.load_track("res://data/ims.trk"), "' entrada: '", s.open_input(), "' ", s.devices())
	s.reset_car(0.0, 0.0, 85.0)
	s.set_autopilot(true, 89.4, 0.0)
	s.set_paused(false)
	await create_timer(5.0).timeout
	var t = s.telemetry()
	print("5 s: s=%.0f v=%.1f m/s lat=%.2f marcha=%d passo_max=%.3f ms" % [t.s, t.speed, t.lat, t.gear, t.step_ms])
	var ok: bool = abs(t.s - 440.0) < 40.0 and abs(t.lat) < 2.0
	print("SMOKE OK" if ok else "SMOKE FALHOU")
	s.free()
	quit(0 if ok else 1)
