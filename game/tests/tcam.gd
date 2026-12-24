extends SceneTree
# Fotos do carro: camera do teto e de perto do capo
func _initialize() -> void:
	var m = load("res://main.tscn").instantiate()
	root.add_child(m)
	await create_timer(1.5).timeout
	m.menu.visible = false
	m.hud.visible = false
	m.cam_mode = m.Cam.TCAM
	await create_timer(0.6).timeout
	root.get_texture().get_image().save_jpg(ProjectSettings.globalize_path("res://../build/shots/vista_t0.jpg"), 0.9)
	m.set_process(false)
	var x: Transform3D = m.car.transform
	var k := 1
	for p in [[Vector3(0, 2.2, -4.0), Vector3(0, 0.7, -0.6)], [Vector3(-2.4, 1.9, -2.2), Vector3(0, 0.8, -0.4)], [Vector3(0, 1.8, 0.3), Vector3(0, 0.7, -1.6)]]:
		m.cam.fov = 45.0
		m.cam.look_at_from_position(x * p[0], x * p[1], Vector3.UP)
		for i in 6:
			await process_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_jpg(ProjectSettings.globalize_path("res://../build/shots/vista_t%d.jpg" % k), 0.9)
		k += 1
	quit()
