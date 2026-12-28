extends SceneTree
# Grava as frases do spotter com a voz do Windows e mede o nivel que sai do canal de radio. Rodar com janela e --audio-driver Dummy.
func _initialize() -> void:
	var sp = load("res://spotter.gd").new()
	root.add_child(sp)
	await process_frame
	sp._grava_frases([] as Array[String])
	var t := 0.0
	while sp.gera > 0 and OS.is_process_running(sp.gera) and t < 60.0:
		await create_timer(0.5).timeout
		t += 0.5
	var n := 0
	for f in DirAccess.get_files_at(sp.pasta):
		n += 1 if f.ends_with(".wav") else 0
	print("%d frases gravadas em %.0f s" % [n, t])
	var cap := AudioEffectCapture.new()
	cap.buffer_length = 5.0
	AudioServer.add_bus_effect(AudioServer.get_bus_index("Radio"), cap)
	sp.volume = 100
	sp.fala("x", "Amarela, amarela! Acidente a 300 metros", true, 0.0)
	await create_timer(4.0).timeout
	var b := cap.get_buffer(cap.get_frames_available())
	var pico := 0.0
	var e := 0.0
	var m := 0
	for v in b:
		pico = maxf(pico, absf(v.x))
		if absf(v.x) > 0.01:
			e += v.x * v.x
			m += 1
	print("nivel da voz: pico %.2f, media %.1f dB" % [pico, linear_to_db(sqrt(e / maxf(m, 1.0)))])
	print("VOZ OK" if n > 100 and pico > 0.3 else "VOZ FALHOU")
	quit()
