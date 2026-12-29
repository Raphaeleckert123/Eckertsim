extends Node
# Desempenho em tempo real com a grade cheia: --fps
var main: Node3D
func _ready() -> void:
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	main.start_race(true, 10, 5, 33, {"voltas": 5})
	await get_tree().create_timer(4.0).timeout
	var c0: float = main.sim.race_info().clock
	var t0 := Time.get_ticks_usec()
	var pior := 0.0
	var n := 0
	var ant := t0
	while Time.get_ticks_usec() - t0 < 12000000:
		await get_tree().process_frame
		var a := Time.get_ticks_usec()
		pior = maxf(pior, (a - ant) / 1000.0)
		ant = a
		n += 1
	var dt := (Time.get_ticks_usec() - t0) / 1e6
	print("FPS %s media %.0f, pior quadro %.0f ms, relogio da corrida / real %.3f" % [main.track, n / dt, pior, (main.sim.race_info().clock - c0) / dt])
	get_tree().quit()
