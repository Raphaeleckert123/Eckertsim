extends SceneTree
# Peso do desenho em corrida cheia: -- --taruma --mc40 [--carros=20]. Tempo de quadro com o sincronismo desligado.
func mede(m, nome: String, seg := 5.0) -> void:
	await create_timer(1.0).timeout
	var vs := [root.get_viewport_rid()]
	if m.ret_vp:
		vs.append(m.ret_vp.get_viewport_rid())
	for v in vs:
		RenderingServer.viewport_set_measure_render_time(v, true)
	var q := []
	var gpu := [0.0, 0.0]
	var cpu := 0.0
	var t0 := Time.get_ticks_usec()
	var a := t0
	while a - t0 < seg * 1e6:
		await process_frame
		var b := Time.get_ticks_usec()
		q.append((b - a) / 1000.0)
		a = b
		for k in vs.size():
			gpu[k] += RenderingServer.viewport_get_measured_render_time_gpu(vs[k])
		cpu += Performance.get_monitor(Performance.TIME_PROCESS) * 1000.0
	var n := q.size()
	var salto := 0.0
	for k in range(1, n):
		salto += absf(q[k] - q[k - 1]) / (n - 1)
	q.sort()
	print("%-26s %5.0f fps | quadro medio %5.1f, 1%% pior %5.1f, maximo %5.1f ms | muda %4.1f ms entre quadros | placa: tela %4.1f, espelho %4.1f | script %4.1f | desenhos %d tri %.1f M | video %d MB" % [nome, n / seg, seg * 1000.0 / n, q[int(n * 0.99)], q[-1], salto, gpu[0] / n, gpu[1] / n, cpu / n, Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME), Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME) / 1e6, Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576.0])

func _initialize() -> void:
	var m = load("res://main.tscn").instantiate()
	root.add_child(m)
	await create_timer(1.5).timeout
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	Engine.max_fps = 0
	var n := 20
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--carros="):
			n = int(a.get_slice("=", 1))
	m.start_race(true, 10, 3, n)
	m.cam_mode = m.Cam.COCKPIT
	await create_timer(4.0).timeout
	print("janela ", root.size)
	if "graficos" in ",".join(OS.get_cmdline_user_args()):
		for k in 4:
			load("res://graficos.gd").aplica(m, k, 0)
			await mede(m, load("res://graficos.gd").NOMES[k])
	else:
		await mede(m, "como estava")
	quit()
