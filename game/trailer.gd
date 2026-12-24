extends Node
# Trailer: uma corrida so, com cortes. Entre um plano e outro a fisica corre rapido, sem gravar.
# --cena=n grava so o plano n; --foto salva uma imagem por plano em build/shots/t*.png em vez de rodar o plano inteiro.
var main: Node3D
var foto := false
var so := -1
var nplano := 0

func L() -> float: return main.sim.track_length()
func info() -> Dictionary: return main.sim.race_info()

func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		if a == "--foto":
			foto = true
		if a.begins_with("--cena="):
			so = int(a.trim_prefix("--cena="))
	main.sim.set_manual(true)
	main.film = -1.0
	main.menu.visible = false
	main.hud.limpo = true
	process_priority = 100
	_roda.call_deferred()

func _direcao() -> void:
	pass

# Corre a prova ate a condicao valer (ou o limite em segundos), sem mostrar.
func pula(ate: Callable, limite := 200.0) -> bool:
	var n := 0.0
	while n < limite:
		main.sim.advance(250)
		n += 0.25
		main.race = main.sim.race_state()
		if ate.call():
			return true
	print("LIMITE no plano ", nplano)
	return false

func carro(i: int) -> Transform3D:
	return main._race_xf(i)

func lider() -> int:
	for i in main.race.size() / main.RS:
		if int(main.race[i * main.RS + 27]) == 0:
			return i
	return 0

func r(i: int, k: int) -> float: return main.race[i * main.RS + k]

func at(s: float, lat: float, h: float) -> Vector3: return main._at(s, lat, h)

# Grava um plano: dur segundos, legenda, camera(tempo). modo de som = ponto de vista.
func plano(dur: float, legenda: String, modo: int, camera: Callable, mic := -1) -> void:
	nplano += 1
	if so > 0 and nplano != so:
		return
	main.mic = mic
	main.menu.aplica_som()
	main.hud.cartela = legenda
	main.cam_mode = modo
	var t := 0.0
	var i := 0
	while t < dur:
		main.trailer_cam = func(dt):
			main.cam.fov = 60.0
			camera.call(t)
		await get_tree().process_frame
		var dt := get_process_delta_time()
		t += dt
		i += 1
		if foto:
			if i == 1:
				t = dur * 0.55
				main.sim.advance(int(t * 1000.0))
			if i > 5:
				await RenderingServer.frame_post_draw
				get_viewport().get_texture().get_image().save_png(ProjectSettings.globalize_path("res://../build/shots/t%02d.png" % nplano))
				break
	print("plano %d ok: %s | fase %s s=%.0f v=%.0f" % [nplano, legenda, info().get("phase"), main.tele.s, main.tele.speed * 3.6])

func onde(alvo: Vector3, de: Vector3, tam: float, lo := 4.0, hi := 55.0) -> void:
	main.cam.look_at_from_position(de, alvo)
	main.cam.fov = clampf(rad_to_deg(2.0 * atan(tam / de.distance_to(alvo))), lo, hi)

func bordo(modo: int) -> void:
	main.cam_mode = modo
	main._camera(0.016)
	main._shake(0.016)

func preso(i: int, p: Vector3, alvo: Vector3, fov: float) -> void:           # camera colada num carro
	var x := carro(i)
	main.cam.look_at_from_position(x * p, x * alvo, x.basis.y)
	main.cam.fov = fov

func titulo(dur: float, texto: String) -> void:
	main.hud.escuro = 1.0
	await plano(dur, texto, main.Cam.TV, func(_t): onde(carro(lider()).origin, at(r(lider(), 25) + 60.0, 15.0, 4.0), 12.0))
	main.hud.escuro = 0.0

func _roda() -> void:
	var C = main.Cam
	main.start_race(true, 7, 13, 33, {"voltas": 12, "regra": 1, "completa": false, "chance": 0.0})
	main.film = -1.0
	await get_tree().process_frame
	pula(func(): return r(lider(), 25) > 1750.0, 60.0)
	await titulo(2.2, "INDYSIM")
	await plano(4.5, "", C.TV, func(t):
		var pc: Vector3 = main.equipe.carros[0].node.position
		var s: float = main.sim.race_officials()[0].s
		main.cam.look_at_from_position(at(s + 26.0 - t, 4.0, 1.5), pc + Vector3.UP * 0.8)
		main.cam.fov = 42.0)
	await plano(4.5, "33 carros. O líder decide a largada entre a 3 e a 4.", C.CHASE, func(t):
		var s := r(lider(), 25)
		main.cam.look_at_from_position(at(s + 48.0 - t * 3.0, 3.0, 9.0), at(s - 38.0, 0.5, 0.0))
		main.cam.fov = 50.0)
	pula(func(): return info().green >= 0.0, 60.0)
	await plano(4.5, "BANDEIRA VERDE", C.TV, func(_t):
		var s := r(lider(), 25)
		onde(at(s - 14.0, 0.0, 0.4), at(3150.0, 21.0, 5.0) if s < 3160.0 else at(3520.0, 21.0, 5.0), 11.0, 8.0))
	await plano(6.0, "Microfone do capacete", C.COCKPIT, func(_t): bordo(C.COCKPIT), 0)
	await plano(4.0, "Microfone do escapamento", C.CHASE, func(_t): preso(0, Vector3(1.15, 0.55, 3.4), Vector3(-0.2, 0.25, -2.0), 68.0), 2)
	await plano(4.0, "Microfone do câmbio", C.TCAM, func(_t): preso(0, Vector3(-1.25, 0.25, 1.9), Vector3(0.1, 0.1, -4.0), 72.0), 3)
	pula(func(): return main.tele.s < 0.0 or (r(lider(), 25) > 1480.0 and r(lider(), 25) < 1700.0), 60.0)
	await plano(6.5, "A serpente na reta oposta", C.CHASE, func(t):
		var s := r(lider(), 25)
		main.cam.look_at_from_position(at(s + 55.0, 0.0, 17.0 + t), at(s - 48.0, 0.0, 0.0))
		main.cam.fov = 46.0)
	await plano(5.0, "", C.TV, func(_t): onde(carro(0).origin, at(2390.0, 13.0, 2.2), 7.0, 6.0))
	await plano(4.0, "Microfone da asa traseira", C.CHASE, func(_t): bordo(C.TCAM), 4)
	pula(func(): return r(19, 25) > 760.0 and r(19, 25) < 900.0 and info().phase == 1, 90.0)
	main.sim.race_crash(19, 2)
	pula(func(): return r(19, 25) > 1060.0, 20.0)
	await plano(6.5, "", C.TV, func(_t): onde(carro(19).origin, at(1420.0, 17.0, 5.0), 9.0, 7.0))
	await plano(3.0, "AMARELA", C.CHASE, func(_t):
		var f: Dictionary = main.equipe.fiscais[5]
		var p: Vector3 = f.node.position
		main.cam.look_at_from_position(p + f.node.basis * Vector3(1.7, 1.5, -3.4), p + Vector3.UP * 1.35)
		main.cam.fov = 48.0)
	await plano(3.0, "Bandeira eletrônica no alambrado", C.TV, func(t):
		main.cam.look_at_from_position(at(1962.0 + t * 1.5, 1.0, 1.6), at(1995.0, -7.4, 3.0))
		main.cam.fov = 40.0)
	pula(func():
		var o: Dictionary = main.sim.race_officials()[0]
		return o.mode == 1 and o.v > 18.0, 60.0)
	await plano(4.0, "Safety car na pista", C.TV, func(t):
		var o: Dictionary = main.sim.race_officials()[0]
		var p: Vector3 = o.xform.origin
		main.cam.look_at_from_position(at(o.s + 13.0 + t, o.lat + 4.5, 1.3), p + Vector3.UP * 0.6)
		main.cam.fov = 48.0)
	pula(func():
		var i := info()
		for o in main.sim.race_officials():
			if o.kind == 2 and o.mode == 1 and absf(o.s - i.inc_s) < 60.0:
				return true
		return false, 120.0)
	await plano(9.0, "Resgate e ambulância", C.TV, func(t):
		var i := info()
		main.cam.look_at_from_position(at(i.inc_s + 15.0 - t * 0.5, clampf(i.inc_lat + 9.0, -3.0, 9.0), 2.5), at(i.inc_s - 5.0, i.inc_lat, 0.7))
		main.cam.fov = 54.0)
	pula(func(): return info().step >= 1 and r(0, 25) > 1400.0 and r(0, 25) < 1700.0, 200.0)
	await plano(4.0, "Fila formada, box aberto", C.CHASE, func(t):
		var o: Dictionary = main.sim.race_officials()[0]
		main.cam.look_at_from_position(at(o.s + 20.0 + t * 2.0, 3.0, 6.0), at(o.s - 45.0, 0.0, 0.0))
		main.cam.fov = 48.0)
	pula(func(): return info().zone, 200.0)
	await plano(8.5, "RELARGADA", C.TCAM, func(_t): bordo(C.TCAM))
	# parada: carro sozinho no pit lane, vizinhos parados nas vagas
	main.sim.race_stop()
	main.race = PackedFloat32Array()
	for k in 32:
		var n: Node3D = main.rivals[k].node
		n.visible = k in [2, 5, 9, 14]
		if n.visible:
			n.transform = main.equipe._quadro(main.equipe.BOX_S + {2: -24.4, 5: 12.2, 9: 24.4, 14: 48.8}[k], main.equipe.BOX_LAT).translated_local(Vector3.UP * main.spec.cg)
	main.sim.reset_car(3795.0, main.equipe.VIA, 26.5)
	main.pit = 1
	await get_tree().process_frame
	await plano(4.4, "Parada nos boxes", C.CHASE, func(_t): onde(main.car.position + Vector3.UP * 0.3, at(3915.6, 13.5, 1.7), 4.2, 10.0, 50.0))
	await plano(5.0, "", C.CHASE, func(t):
		main.cam.look_at_from_position(at(3909.2 - t * 0.35, 14.4, 1.9), at(3904.4, 18.6, 0.5))
		main.cam.fov = 56.0)
	await plano(5.5, "", C.CHASE, func(t):
		main.cam.look_at_from_position(at(3898.1, 15.6, 3.4 - t * 0.1), main.car.position + Vector3.UP * 0.2)
		main.cam.fov = 58.0)
	await titulo_fim()
	print("TRAILER FIM")
	get_tree().quit()

func titulo_fim() -> void:
	main.hud.escuro = 1.0
	await plano(2.6, "INDYSIM", main.Cam.CHASE, func(_t): onde(main.car.position, main.car.position + Vector3(9, 4, 9), 8.0))
