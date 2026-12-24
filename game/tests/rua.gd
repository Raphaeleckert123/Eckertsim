extends Node
# Corrida em St. Petersburg dentro do jogo, com fotos: --rua
var main: Node3D
func _ready() -> void:
	main.sim.set_manual(true)
	main.start_race(true, 10, 5, 27, {"voltas": 3})
	var s = main.sim
	var k := 0
	for alvo in [1.0, 5.0, 11.0, 15.0, 24.0, 32.0, 45.0, 62.0]:
		while s.race_info().clock < alvo:
			s.advance(33)
			await get_tree().process_frame
		if k in [0, 2, 5]:
			main.cam_mode = main.Cam.TV
		else:
			main.cam_mode = main.Cam.COCKPIT if k % 2 else main.Cam.CHASE
		for i in 12:
			s.advance(16)
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png(ProjectSettings.globalize_path("res://../build/shots/r%d.png" % k))
		k += 1
	print("RUA OK ", s.race_info())
	get_tree().quit()
