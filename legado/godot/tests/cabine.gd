extends SceneTree
# Fotos de dentro da cabine, parado: frente, esquerda, direita e baixo. Uso: -s res://tests/cabine.gd -- --stpete --road
func _initialize() -> void:
	var m = load("res://main.tscn").instantiate()
	root.add_child(m)
	await create_timer(2.0).timeout
	m.menu.visible = false
	m.hud.visible = false
	m.cam_mode = m.Cam.COCKPIT
	await create_timer(0.6).timeout
	var base: Transform3D = m.cam.global_transform
	m.set_process(false)
	for v in [["frente", 0.0, 0.0, 75.0], ["esq", 55.0, -12.0, 75.0], ["dir", -55.0, -12.0, 75.0], ["baixo", 0.0, -42.0, 75.0]]:
		m.cam.fov = v[3]
		m.cam.global_transform = base * Transform3D(Basis(Vector3.UP, deg_to_rad(v[1])) * Basis(Vector3.RIGHT, deg_to_rad(v[2])), Vector3.ZERO)
		for k in 6:
			await process_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_jpg(ProjectSettings.globalize_path("res://../build/shots/cab_%s.jpg" % v[0]), 0.92)
	for h in [0.5, 0.2]:
		m.menu.cfg.halo = h
		m._halo()
		m.cam.fov = 62.0
		m.cam.global_transform = base
		for k in 6:
			await process_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_jpg(ProjectSettings.globalize_path("res://../build/shots/cab_halo%d.jpg" % int(h * 100)), 0.92)
	for g in [35.0, 100.0]:
		m.steering.basis = Basis(Vector3.RIGHT, deg_to_rad(-18.0)) * Basis(Vector3.BACK, deg_to_rad(g))
		m.bracos.move()
		m.cam.fov = 75.0
		m.cam.global_transform = base * Transform3D(Basis(Vector3.RIGHT, deg_to_rad(-20.0)), Vector3.ZERO)
		for k in 6:
			await process_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_jpg(ProjectSettings.globalize_path("res://../build/shots/cab_giro%d.jpg" % int(g)), 0.92)
	quit()
