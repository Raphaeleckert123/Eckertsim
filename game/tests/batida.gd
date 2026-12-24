extends SceneTree
# Rodada e batida nos pneus da curva 1 de Taruma: o piloto erra, a fisica faz o resto.
# -- --taruma --mc40 --cam=cockpit|fora|tcam [--erro=s,volante,freio,duracao]
func _initialize() -> void:
	var cam := "cockpit"
	var erro := [165.0, 1.6, 1.0, 0.7]
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--cam="):
			cam = a.trim_prefix("--cam=")
		elif a.begins_with("--erro="):
			erro = Array(a.trim_prefix("--erro=").split(",")).map(func(x): return float(x))
	var m = load("res://main.tscn").instantiate()
	root.add_child(m)
	while m.tele.is_empty():
		await process_frame
	var s = m.sim
	s.set_manual(true)
	s.use_devices(false)          # so na gravacao: o volante ligado no PC teria prioridade
	m.demo()
	m.demo_t = -1.0e9
	m.hud.note = ""
	var L: float = s.track_length()
	var ini := L - 260.0
	s.reset_car(ini, s.track_line(ini).x, minf(s.track_line(ini).y * 0.88, 62.0))
	m.film = 60.0 if cam != "fora" else -1.0
	m.cam_mode = {"cockpit": m.Cam.COCKPIT, "tcam": m.Cam.TCAM, "fora": m.Cam.TV}[cam]
	if cam == "fora":
		m.trailer_cam = func(_d): pass
		m.hud.visible = false
	var t := 0.0
	var te := -1.0
	var rel := [0.0]              # a funcao do roteiro so enxerga copia de numero solto
	var parado := 0.0
	var log_t := 0.0
	while t < 24.0:
		await process_frame
		var dt := root.get_process_delta_time()
		t += dt
		var q := fposmod(m.tele.s + L * 0.5, L) - L * 0.5
		if te < 0.0 and q > erro[0]:
			te = 0.0
			s.set_autopilot(false, 97.0, 0.0)
			m.demo_on = false
			m.roteiro = func(_dt):
				if rel[0] < erro[3]:
					s.set_keyboard(erro[1], 0.0, erro[2], false)        # puxa o volante com o pe no freio: a traseira passa
				elif rel[0] < erro[3] + 1.0:
					s.set_keyboard(-0.9, 0.0, 0.25, false)              # contra-esterco atrasado
				else:
					s.set_keyboard(0.0, 0.0, 1.0, false)                # freio ate parar
		if te >= 0.0:
			te += dt
			rel[0] = te
			log_t -= dt
			if log_t <= 0.0:
				log_t = 0.25
				print("%.2f s=%.0f lat=%.1f v=%.0f km/h rumo=%.0f" % [te, q, m.tele.lat, m.tele.speed * 3.6, rad_to_deg(m.car.rotation.y)])
			parado = parado + dt if m.tele.speed < 0.6 else 0.0
			if parado > 3.0:
				break
		if cam == "fora":
			var p: Vector3 = s.track_point(290.0, -11.0) + Vector3.UP * 2.6
			var a: Vector3 = m.car.global_position + Vector3.UP * 0.4
			m.cam.global_position = p
			m.cam.look_at(a)
			m.cam.fov = clampf(rad_to_deg(2.0 * atan(6.0 / p.distance_to(a))), 9.0, 58.0)
	print("BATIDA OK avarias ", s.telemetry().get("damage", "?"))
	quit()
