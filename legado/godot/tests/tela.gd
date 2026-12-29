extends SceneTree
# Fotos da tela: treino, corrida, amarela. Uso: -s res://tests/tela.gd -- --stpete --road
func _initialize() -> void:
	load("res://menu.gd").arquivo = "user://teste_tela.json"
	var m = load("res://main.tscn").instantiate()
	root.add_child(m)
	while m.tele.is_empty():
		await process_frame
	m.sim.use_devices(false)
	m.menu.visible = false
	m.sim.set_paused(false)
	m.demo()
	await create_timer(7.0).timeout
	m.aviso("Barra dianteira: 110%")
	await foto("tela_treino")
	m.stop_demo()
	m.start_race(true, 9, 1, 20 if m.track != "ims" else 33, {"voltas": 12, "regra": 1, "completa": false, "chance": 0.0, "nivel": 1.0})
	for k in 2:
		await create_timer([24.0, 6.0][k]).timeout
		if k == 1:
			m.sim.race_yellow()
			await create_timer(1.5).timeout
		await foto("tela_corrida%d" % k)
	quit()
func foto(n: String) -> void:
	await create_timer(0.6).timeout
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(ProjectSettings.globalize_path("res://../build/shots/%s.png" % n))
