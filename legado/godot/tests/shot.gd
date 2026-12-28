extends SceneTree
# Fotos do cenario: godot --path game -s tests/shot.gd
func _initialize():
	var sim = ClassDB.instantiate("IndySim"); root.add_child(sim); sim.load_track("res://data/ims.trk")
	var d := GLTFDocument.new(); var st := GLTFState.new()
	print("glb ", d.append_from_file("res://models/ims.glb", st)); root.add_child(d.generate_scene(st))
	var e := WorldEnvironment.new(); var env := Environment.new(); env.background_mode = Environment.BG_SKY
	env.sky = Sky.new(); env.sky.sky_material = ProceduralSkyMaterial.new(); env.tonemap_mode = Environment.TONE_MAPPER_AGX; e.environment = env; root.add_child(e)
	var sun := DirectionalLight3D.new(); sun.rotation_degrees = Vector3(-50, 35, 0); sun.shadow_enabled = true; sun.directional_shadow_max_distance = 400; root.add_child(sun)
	var cam := Camera3D.new(); cam.far = 6000; root.add_child(cam); cam.make_current()
	var L: float = sim.track_length()
	var views = [[L-60.0, 1.0, 1.1, 60.0, 0.0], [330.0, 0.0, 1.1, 60.0, 1.0], [L-260.0, 24.0, 32.0, 200.0, -10.0], [250.0, 60.0, 160.0, 420.0, 0.0]]
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://../build/shots"))
	for i in views.size():
		var v = views[i]; var a: Vector3 = sim.track_point(v[0], v[1]) + Vector3.UP * v[2]; var b: Vector3 = sim.track_point(fmod(v[0] + v[3], L), v[4]) + Vector3.UP
		cam.look_at_from_position(a, b)
		for k in 12: await process_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png("res://../build/shots/v%d.png" % i)
	print("fps ", Engine.get_frames_per_second()); sim.free(); quit()
