extends Node
# Fotos de conferencia das pinturas: --linhas. Lista: s, afastamento, altura, s do alvo, afastamento do alvo.
var main: Node3D
func _ready() -> void:
	main.set_process(false)
	main.menu.visible = false
	main.hud.visible = false
	main.car.visible = false
	main.cam.fov = 62.0
	var k := 0
	for p in [[1330.0, 15.0, 6.0, 1430.0, 11.0], [2270.0, 9.0, 6.0, 2380.0, 14.0], [3230.0, 17.5, 5.0, 3300.0, 15.0], [690.0, 17.0, 5.0, 790.0, 14.0], [300.0, 14.0, 9.0, 480.0, 19.0], [1700.0, 6.0, 14.0, 1850.0, 40.0], [2900.0, 4.0, 14.0, 3050.0, 45.0], [3400.0, 14.0, 8.0, 3560.0, 24.0]]:
		main.cam.look_at_from_position(main._at(p[0], p[1], p[2]), main._at(p[3], p[4], 0.0))
		for i in 6:
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png(ProjectSettings.globalize_path("res://../build/shots/p%d.png" % k))
		k += 1
	get_tree().quit()
