extends SceneTree
# Onde o processador gasta, em corrida cheia: chama cada parte do quadro com cronometro. -- --taruma --mc40
var t := {}
var pior := {}
func c(nome: String, f: Callable) -> void:
	var a := Time.get_ticks_usec()
	f.call()
	var d := (Time.get_ticks_usec() - a) / 1000.0
	t[nome] = t.get(nome, 0.0) + d
	pior[nome] = maxf(pior.get(nome, 0.0), d)

func _initialize() -> void:
	var m = load("res://main.tscn").instantiate()
	root.add_child(m)
	await create_timer(1.5).timeout
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	m.start_race(true, 10, 3, 20)
	m.cam_mode = m.Cam.COCKPIT
	await create_timer(4.0).timeout
	m.set_process(false)
	var n := 0
	var t0 := Time.get_ticks_usec()
	while Time.get_ticks_usec() - t0 < 8e6:
		await process_frame
		var dt := 0.014
		c("vigia", func(): m.menu.vigia(dt))
		c("telemetria", func(): m.tele = m.sim.telemetry())
		c("box", func(): m._pit(dt))
		c("carro", func(): m.car.transform = m.tele.xform)
		c("rivais", func(): m._race_update())
		c("equipe", func(): m.equipe.atualiza(dt))
		c("tanque", func(): m._conta_tanque())
		c("danos", func(): m.danos.atualiza())
		c("pneus", func(): m.pneus.atualiza())
		c("espelho", func(): m._retrovisor())
		c("camera", func(): m._camera(dt))
		c("som", func(): m._sound())
		c("painel", func(): m.display.feed(m.tele, dt))
		c("hud", func(): m.hud.show_data(m.tele, m.sim.ffb_active()))
		n += 1
	var tot := (Time.get_ticks_usec() - t0) / 1000.0 / n
	print("quadro medio %.1f ms, %d quadros" % [tot, n])
	var ks := t.keys()
	ks.sort_custom(func(a, b): return t[a] > t[b])
	for k in ks:
		print("%-12s medio %6.2f  pior %6.2f ms" % [k, t[k] / n, pior[k]])
	for v in [Performance.TIME_PROCESS, Performance.TIME_PHYSICS_PROCESS, Performance.OBJECT_NODE_COUNT, Performance.RENDER_TOTAL_OBJECTS_IN_FRAME]:
		print("monitor ", v, " ", Performance.get_monitor(v))
	quit()
