extends SceneTree
# Fotos da largada em Indianapolis, da camera da TV e do cockpit, a partir da verde.
func _initialize() -> void:
	roda.call_deferred()
func foto(n: String) -> void:
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(ProjectSettings.globalize_path("res://../build/shots/larg_%s.png" % n))
func roda() -> void:
	var M := load("res://main.gd")
	M.track = "ims"
	M.car_id = "ir18"
	change_scene_to_file("res://main.tscn")
	await create_timer(2.0).timeout
	var m = current_scene
	m.start_race(true, 16, 2)
	m.sim.set_manual(true)
	var cam := Camera3D.new()
	m.add_child(cam)
	var t := 0.0
	for alvo in [24.0, 34.0, 40.0, 45.0]:
		while t < alvo:
			m.sim.advance(100.0)
			t += 0.1
		for k in 3:
			await process_frame
		var s: float = m.sim.telemetry().s
		var a: Vector3 = m.sim.track_point(s - 150.0, 0.0)
		cam.global_position = a + Vector3.UP * 26.0
		cam.look_at(m.sim.track_point(s + 60.0, 0.0))
		cam.far = 6000.0
		cam.fov = 48.0
		cam.make_current()
		await process_frame
		cam.make_current()
		await foto(str(int(alvo)))
	quit()
