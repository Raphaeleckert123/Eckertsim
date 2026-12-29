extends SceneTree
# Menu inicial: escolhe cada pista e sessao, vai para a pista, dirige e volta ao menu.
var img := not DisplayServer.get_name() == "headless"
func _initialize() -> void:
	roda.call_deferred()
func espera(s: float) -> void:
	await create_timer(s).timeout
func roda() -> void:
	var ok := true
	var k := 0
	for q in [["taruma", "mc40", "treino"], ["ims", "ir18", "corrida"], ["stpete", "ir18_road", "demo"]]:
		change_scene_to_file("res://inicio.tscn")
		await espera(0.6)
		var i: Control = current_scene
		i.salva = false
		i.pista = q[0]
		i.carro = q[1]
		i.tipo = q[2]
		i.uso.litros = 50.0
		i._atualiza()
		await espera(0.4)
		if img:
			await RenderingServer.frame_post_draw
			root.get_texture().get_image().save_png(ProjectSettings.globalize_path("res://../build/shots/inicio%d.png" % k))
		k += 1
		i._ir()
		var t := 0.0
		while not (current_scene is Node3D) and t < 40.0:
			await espera(0.2)
			t += 0.2
		await espera(3.0)
		var m = current_scene
		var bom: bool = m is Node3D and m.track == q[0] and m.car_id == q[1] and not m.menu.visible and not m.tele.is_empty() and m.tele.fuel < 36.0 and (q[2] != "corrida" or m.race.size() > 0)
		print("%s %s: carregou em %.1f s, tanque %.1f L" % ["ok   " if bom else "FALHA", q, t, m.tele.get("fuel", -1.0) if m is Node3D else -1.0])
		ok = ok and bom
		if bom:
			if img and k == 2:
				await RenderingServer.frame_post_draw
				root.get_texture().get_image().save_png(ProjectSettings.globalize_path("res://../build/shots/inicio9.png"))
			m.sair_da_pista()
			await espera(0.5)
			ok = ok and current_scene is Control
	print("INICIO OK" if ok else "INICIO FALHOU")
	quit(0 if ok else 1)
