extends Node
# Fotos da barreira de pneus: --taruma --mc40 --pneus. Passa reto no Laco e bate.
var main: Node3D
func _ready() -> void:
	main.menu.visible = false
	main.trailer_cam = func(_d): pass
	main.film = -1.0
	main.hud.visible = false
	var s = main.sim
	s.set_autopilot(false, 0.0, 0.0)
	s.set_manual(true)
	s.set_paused(false)
	s.reset_car(1118.0, -2.0, 44.0)
	var k := 0
	for q in 170:
		s.advance(33)
		await get_tree().process_frame
		if q in [18, 58, 64, 72, 90, 168]:
			var c: Vector3 = main.car.global_position
			var lado: Vector3 = main.car.global_transform.basis.x.normalized()
			var frente: Vector3 = -main.car.global_transform.basis.z.normalized()
			var pista: Vector3 = main.sim.track_point(1190.0, 0.0)
			var volta := Vector3(pista.x - c.x, 0, pista.z - c.z).normalized()
			main.cam.look_at_from_position(c + volta * 9.0 + volta.cross(Vector3.UP) * 5.0 + Vector3.UP * 3.6, c + Vector3.UP * 0.4)
			await RenderingServer.frame_post_draw
			get_viewport().get_texture().get_image().save_png("res://../build/shots/l%02d.png" % k)
			k += 1
	print("PNEUS mexidas %d, soltos %d" % [s.tyre_moved().size() / 5, s.tyre_loose().size() / 7])
	get_tree().quit()
