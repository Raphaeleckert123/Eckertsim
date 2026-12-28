extends SceneTree
# Controle simulado: evento de botao e alavanca chegam ao jogo, menu anda, re e neutro, e uma saida do box de verdade com o polegar.
var m
var ok := true
func diz(c: bool, n: String) -> void:
	print(("ok    " if c else "FALHA ") + n)
	ok = ok and c
func botao(b: int) -> void:
	for p in [true, false]:
		var e := InputEventJoypadButton.new()
		e.device = 0
		e.button_index = b
		e.pressed = p
		m.controle._input(e)
		await process_frame
func _initialize() -> void:
	var foto := "--foto" in OS.get_cmdline_user_args()
	load("res://menu.gd").arquivo = "user://teste_controle.json"        # nao mexe nas escolhas do jogador
	m = load("res://main.tscn").instantiate()
	root.add_child(m)
	while m.tele.is_empty():
		await process_frame
	m.controle.pad = 0
	m.controle._troca(true)
	diz(m.menu.nome_ajudas() == "Aliviado", "ajudas do controle: " + m.menu.nome_ajudas())
	m.menu.visible = true
	m.menu._ajudas()
	for i in m.menu.abas.get_tab_count():
		m.menu.muda_aba(1)
		if m.menu.abas.get_current_tab_control().name == "Ajudas":
			break
	await process_frame
	diz(root.gui_get_focus_owner() != null, "aba Ajudas aberta com foco para o controle")
	if foto:
		await create_timer(0.6).timeout
		root.get_texture().get_image().save_png(ProjectSettings.globalize_path("res://../build/shots/aba_ajudas.png"))
	m.menu.toggle()
	var s = m.sim
	s.set_manual(true)
	m.film = 1.0e-6                 # tempo por conta do teste
	s.reset_car(300.0, s.track_line(300.0).x, 0.0)
	var anda := func(ms: int, x: float, t: float, b: float):
		s.set_pad(true, x, t, b, false)
		s.advance(ms)
	s.set_ajudas(1.0, 1.0, 0.8, 1.0, true)
	s.set_auto_gear(true)
	anda.call(400, 0.0, 0.0, 0.0)
	anda.call(1500, 0.0, 0.0, 1.0)
	var t: Dictionary = s.telemetry()
	diz(t.gear == -1 and t.speed > 0.5, "freio de novo parado: re automatica (marcha %d, %.1f m/s)" % [t.gear, t.speed])
	anda.call(2500, 0.0, 1.0, 0.0)
	t = s.telemetry()
	diz(t.gear >= 1 and t.speed > 3.0, "acelerador: volta para a frente (marcha %d, %.1f m/s)" % [t.gear, t.speed])
	diz(s.engata(0), "neutro com o carro andando")
	diz(not s.engata(-1), "re negada andando")
	s.reset_car(s.track_length() - 60.0, 0.0, 35.0)
	var fora := 0
	for i in 2600:                 # uma volta, 50 ms por comando
		t = s.telemetry()
		if t.last > 0.0:
			break
		var a: Vector3 = s.track_point(t.s + 8.0 + t.speed * 0.45, s.track_line(t.s + 8.0 + t.speed * 0.45).x)
		var q: Vector3 = t.xform.affine_inverse() * a
		anda.call(50, clampf(atan2(-q.x, -q.z) * 11.0, -1.0, 1.0), 1.0, 0.0)
		fora += 1 if t.wheels[4] + t.wheels[9] > 1.5 else 0
	diz(t.last > 0.0 and fora < 20, "volta so com alavanca e acelerador cheio: %.2f s, %d passos fora" % [t.last, fora])
	if foto:
		m.menu.visible = false
		m.cam_mode = m.Cam.CHASE
		s.reset_car(2290.0, s.track_line(2290.0).x, 55.0)
		anda.call(300, 0.0, 1.0, 0.0)
		for i in 30:
			await process_frame
		m.set_process(false)
		m.linha.modo = 2
		m.linha.atualiza(s, s.telemetry(), true)
		for i in 3:
			await process_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png(ProjectSettings.globalize_path("res://../build/shots/linha.png"))
	print("CONTROLE OK" if ok else "CONTROLE FALHOU")
	quit()
