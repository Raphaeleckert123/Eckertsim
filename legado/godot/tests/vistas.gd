extends SceneTree
# Fotos paradas da pista: -- --taruma --vistas=nome:s:lat:altura:s_alvo:lat_alvo:altura_alvo;...  salva em build/shots
func _initialize() -> void:
	var m = load("res://main.tscn").instantiate()
	root.add_child(m)
	await create_timer(1.5).timeout
	m.menu.visible = false
	m.hud.visible = false
	m.set_process(false)
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--vistas="):
			for v in a.trim_prefix("--vistas=").split(";"):
				var p: PackedStringArray = v.split(":")
				var de: Vector3 = m.sim.track_point(float(p[1]), float(p[2])) + Vector3.UP * float(p[3])
				var para: Vector3 = m.sim.track_point(float(p[4]), float(p[5])) + Vector3.UP * float(p[6])
				m.cam.fov = 60.0
				m.cam.look_at_from_position(de, para, Vector3.UP)
				for k in 6:
					await process_frame
				await RenderingServer.frame_post_draw
				root.get_texture().get_image().save_jpg(ProjectSettings.globalize_path("res://../build/shots/vista_%s.jpg" % p[0]), 0.9)
	quit()
