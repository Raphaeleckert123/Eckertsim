extends SceneTree
# Menu sem controle, escala do FFB nova no arquivo e nenhuma forca pedida fora de hora. Nao liga o volante.
func _initialize() -> void:
	var m = load("res://main.tscn").instantiate()
	root.add_child(m)
	await create_timer(1.0).timeout
	var ruim := []
	for a in InputMap.get_actions():
		if String(a).begins_with("ui_"):
			for e in InputMap.action_get_events(a):
				if e is InputEventJoypadButton or e is InputEventJoypadMotion:
					ruim.append(a)
	if InputMap.action_get_events("ui_left").is_empty():
		ruim.append("teclado sumiu")
	if m.menu.cfg.has("nm") or m.menu.cfg.gain > 1.5:
		ruim.append("escala antiga")
	if m.sim.ffb_active():
		ruim.append("ligou o volante sozinho")
	print("FFB OK ganho %.2f" % m.menu.cfg.gain if ruim.is_empty() else "FFB FALHA %s" % [ruim])
	quit()
