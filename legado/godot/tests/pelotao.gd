extends SceneTree
# Foto do pelotao em corrida, para conferir os carros juntados
func _initialize() -> void:
	var m = load("res://main.tscn").instantiate()
	root.add_child(m)
	await create_timer(1.0).timeout
	m.start_race(true, 10, 3, 33)
	m.cam_mode = m.Cam.CHASE
	await create_timer(5.0).timeout
	root.get_texture().get_image().save_jpg(ProjectSettings.globalize_path("res://../build/shots/vista_p_%s.jpg" % m.track), 0.9)
	m.queue_free()
	await create_timer(0.5).timeout
	print("PELOTAO OK")
	quit()
