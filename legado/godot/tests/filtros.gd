extends SceneTree
# Fotos dos filtros de imagem e das horas do dia, com o pelotao na pista
func _initialize() -> void:
	var G := preload("res://graficos.gd")
	var m = load("res://main.tscn").instantiate()
	root.add_child(m)
	await create_timer(1.0).timeout
	m.start_race(true, 10, 3, 33)
	m.cam_mode = m.Cam.CHASE
	await create_timer(4.0).timeout
	for q in [[0, 1], [1, 1], [2, 1], [3, 1], [0, 0], [0, 2]]:
		G.visual(m, q[0], q[1])
		await create_timer(1.0).timeout
		root.get_texture().get_image().save_jpg(ProjectSettings.globalize_path("res://../build/shots/vista_f%d%d.jpg" % q), 0.9)
	m.queue_free()
	await create_timer(0.5).timeout
	print("FILTROS OK")
	quit()
