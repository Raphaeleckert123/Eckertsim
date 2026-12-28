extends SceneTree
## Fotos da vida no box: camera dentro da faixa do box, olhando as vagas. Saida build/shots/box_<pista>_<n>.jpg
func _initialize() -> void:
	root.add_child(load("res://main.tscn").instantiate())
	await create_timer(4.0).timeout
	var m = root.get_child(root.get_child_count() - 1)
	var q: Array = m.sim.box_quadros()
	print("vagas ", q.size())
	for l in m.find_children("*", "CanvasLayer", true, false):
		l.visible = false
	for l in m.find_children("*", "Control", true, false):
		l.visible = false
	var c := Camera3D.new(); c.fov = 62.0; c.far = 3000.0; root.add_child(c)
	for n in 4:
		var a: Transform3D = q[[2, q.size() / 2, q.size() - 4, q.size() / 2][n]]
		c.global_position = a * Vector3(-7.0, 3.4, 9.0)
		c.look_at(a * Vector3(3.0, 0.8, -8.0)); c.current = true
		if n == 3:
			c.global_position = a * Vector3(16.0, 5.0, 10.0); c.look_at(a * Vector3(3.0, 0.5, -4.0))
		for i in 25:
			c.current = true
			await process_frame
		root.get_texture().get_image().save_jpg(ProjectSettings.globalize_path("res://../build/shots/box_%s_%d.jpg" % [m.track, n]), 0.9)
	quit()
