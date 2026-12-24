extends "res://trailer.gd"
# Final de corrida em Indianapolis visto de bordo: acidente logo a frente, amarela, resgate, relargada e bandeirada.
var alvo := 0

func volta_lider() -> int: return int(main.lider_volta())

func _roda() -> void:
	var C = main.Cam
	var nv := 6
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--nv="):
			nv = int(a.trim_prefix("--nv="))
	main.start_race(true, 7, 13, 33, {"voltas": nv, "regra": 1, "completa": false, "chance": 0.0})
	main.film = -1.0
	await get_tree().process_frame
	pula(func(): return info().green >= 0.0, 120.0)
	pula(func(): return volta_lider() >= 3 and r(0, 25) > 1350.0 and r(0, 25) < 1500.0, 200.0)
	# quem vai bater: o carro entre 45 e 160 m a frente
	var melhor := 1e9
	for i in range(1, 33):
		var x := fposmod(r(i, 25) - r(0, 25), L())
		if x > 45.0 and absf(x - 85.0) < melhor:
			melhor = absf(x - 85.0)
			alvo = i
	print("alvo ", alvo, " a ", melhor + 0.0, " volta ", volta_lider(), " s ", r(0, 25))
	await plano(7.0, "Voltas finais em Indianápolis", C.COCKPIT, func(_t): bordo(C.COCKPIT))
	main.sim.race_crash(alvo, 4)
	await plano(12.5, "", C.COCKPIT, func(_t): bordo(C.COCKPIT))
	print("inc ", info().inc_s, " fase ", info().phase, " eu s=", main.tele.s)
	await plano(6.0, "BANDEIRA AMARELA", C.TCAM, func(_t): bordo(C.TCAM))
	pula(func():
		for o in main.sim.race_officials():
			if o.kind > 0 and o.mode == 1 and o.v > 12.0 and fposmod(info().inc_s - o.s, L()) < 150.0:
				return true
		return false, 120.0)
	await plano(9.0, "Resgate a caminho", C.TV, func(t):
		var i := info()
		main.cam.look_at_from_position(at(i.inc_s + 17.0 - t * 0.4, clampf(i.inc_lat + 9.5, -3.0, 9.5), 2.6), at(i.inc_s - 7.0, i.inc_lat + 1.0, 0.7))
		main.cam.fov = 58.0)
	await plano(9.0, "", C.TV, func(t):
		var i := info()
		main.cam.look_at_from_position(at(i.inc_s - 15.0 + t * 0.5, clampf(i.inc_lat + 7.5, -3.0, 9.0), 1.7), at(i.inc_s, i.inc_lat, 0.7))
		main.cam.fov = 52.0)
	var perto := func():
		var x := fposmod(info().inc_s - r(0, 25), L())
		return x < 210.0 and x > 150.0
	pula(perto, 200.0)
	print("passando: fase ", info().phase, " passo ", info().step, " volta ", volta_lider(), " meu s ", r(0, 25), " veiculos ", main.sim.race_officials().filter(func(o): return o.kind > 0 and o.mode == 1).size())
	await plano(9.0, "A fila contorna a equipe de resgate", C.COCKPIT, func(_t): bordo(C.COCKPIT))
	pula(func(): return info().zone or info().over, 400.0)
	print("relarga: volta ", volta_lider(), " over ", info().over, " s lider ", r(lider(), 25))
	await plano(13.0, "RELARGADA: última volta", C.COCKPIT, func(_t): bordo(C.COCKPIT))
	pula(func(): return (volta_lider() >= nv and r(0, 25) > L() - 1050.0) or info().over, 200.0)
	print("fim: volta ", volta_lider(), " over ", info().over, " s ", main.tele.s)
	await plano(16.0, "BANDEIRADA", C.COCKPIT, func(_t): bordo(C.COCKPIT))
	print("FINAL FIM ", main.sim.race_info())
	get_tree().quit()
