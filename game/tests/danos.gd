extends Node
# Fotos de conferencia dos danos: --danos. Batida na curva 1, destrocos, resgate com o safety car contornando.
var main: Node3D
var k := 0
func _ready() -> void:
	main.sim.set_manual(true)
	main.start_race(true, 10, 11, 33, {"voltas": 9})
	main.menu.visible = false
	main.trailer_cam = func(_d): pass
	main.film = -1.0
	main.cam_mode = main.Cam.TV
	main.hud.visible = false
	var s = main.sim
	var bateu := false
	var achou := 0
	var t0 := Time.get_ticks_msec()
	while Time.get_ticks_msec() - t0 < 75000 and k < 8:
		s.advance(50 if k == 0 or k > 3 else 16)
		var f: Dictionary = s.race_info()
		if f.phase == 1 and f.clock > 42.0 and not bateu:
			bateu = true
			s.race_crash(17, 1)
		var p: PackedFloat32Array = s.debris()
		if bateu and k < 4 and p.size() > 7:
			achou += 1
			if achou in [12, 45, 110, 200]:
				await foto(Vector3.ZERO, 7.0 + 2.0 * k)
		var of: Array = s.race_officials()
		if k >= 4 and f.phase == 2 and not of.is_empty() and of[0].mode == 1 and f.inc_s > 0.0:
			var d := fposmod(f.inc_s - of[0].s, s.track_length())
			if k == 4 and d < 60.0 and of[0].v > 5.0:
				await foto(of[0].xform.origin, 16.0)
				print("safety car a %.0f m do resgate, afastamento %.1f, acidente em %.1f, %.0f km/h" % [d, of[0].lat, f.inc_lat, of[0].v * 3.6])
			elif k == 5 and d < 12.0:
				await foto(of[0].xform.origin, 18.0)
				print("ao lado: afastamento %.1f" % of[0].lat)
				break
	print("DANOS FOTOS %d" % k)
	get_tree().quit()
func _pos(i: int) -> Vector3:
	return main._race_xf(i).origin
func foto(alvo: Vector3, dist: float) -> void:
	for i in 3:
		await get_tree().process_frame
	var h: float = main.sim.race_officials()[0].s
	if k < 4:
		main.race = main.sim.race_state()
		alvo = _pos(17)
		h = main.race[17 * 29 + 25]
	main.cam.look_at_from_position(main._at(h + dist, 7.0 if k < 4 else 9.5, 3.0 + 0.3 * dist), alvo)
	main.cam.fov = 60.0
	await get_tree().process_frame
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(ProjectSettings.globalize_path("res://../build/shots/d%d.png" % k))
	k += 1
