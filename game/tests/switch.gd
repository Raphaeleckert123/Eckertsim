extends SceneTree
# Troca de pista e de carro; confere comprimento e se a fisica anda.
func _initialize() -> void:
	_run.call_deferred()
func _run() -> void:
	change_scene_to_file("res://main.tscn")
	var ok := true
	for want in [["ims", 4072.7, "ir18"], ["stpete", 2935.0, "ir18_road"], ["longbeach", 3230.0, "ir18_road"], ["taruma", 3015.0, "ir18_road"], ["ims", 4072.7, "mc40"], ["stpete", 2935.0, "mc40"], ["longbeach", 3230.0, "mc40"], ["taruma", 3015.0, "mc40"]]:
		await create_timer(1.0).timeout
		var m = current_scene
		m.demo()
		await create_timer(2.0).timeout
		var good: bool = m.track == want[0] and m.car_id == want[2] and absf(m.sim.track_length() - want[1]) < 3.0 and m.tele.speed > 30.0
		print("%s %s %s: %.0f m, %.0f m/s" % ["ok" if good else "FALHA", m.car_id, m.track, m.sim.track_length(), m.tele.speed])
		ok = ok and good
		if want[2] == "ir18_road" and want[0] == "taruma":
			m.car_id = "mc40"
		m.switch_track()
	for id in ["ir18_short", "ir18_road"]:                        # demais versoes no oval
		await create_timer(1.0).timeout
		var c = current_scene
		c.track = "ims"
		c.car_id = id
		reload_current_scene()
		await create_timer(1.0).timeout
		c = current_scene
		c.demo()
		await create_timer(2.0).timeout
		var fine: bool = c.car_id == id and c.tele.speed > 30.0
		print("%s %s ims" % ["ok" if fine else "FALHA", id])
		ok = ok and fine
	print("TROCA OK" if ok else "TROCA FALHOU")
	quit(0 if ok else 1)
