extends SceneTree
# Servidor de verdade contra jogadores de verdade: honesto fica, quem muda versao, fisica, aderencia, acerto ou regra sai com o motivo certo.
# Godot --headless --path game -s res://tests/fiscal_rede.gd -- --url=<url> --caso=<honesto|acerto|versao|fisica|aderencia|regra|limite|calado> [--segundos=40]
const Rede := preload("res://rede.gd")
const ESPERA := {"versao": "usa a versão", "fisica": "física do seu jogo", "aderencia": "Acerto fora", "potencia": "potência", "regra": "danos", "limite": "Acerto fora", "calado": "parou de mandar"}
func arg(n: String, p: String) -> String:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--%s=" % n):
			return a.trim_prefix("--%s=" % n)
	return p
func _initialize() -> void:
	var caso := arg("caso", "honesto")
	load("res://menu.gd").arquivo = "user://teste_fiscal_%s.json" % caso
	var r = Rede.pega(self)
	await process_frame
	await process_frame
	if caso in ["versao", "fisica"]:                 # ligacao crua, com o cartao de visita adulterado
		r.set_script(preload("res://tests/rede_falsa.gd"))
		r.caso = caso
	r.entra(arg("url", ""), caso)
	var t0 := Time.get_ticks_msec()
	var correu := false
	var mexeu := false
	var limite := float(arg("segundos", "40")) * 1000.0
	var t_pista := 0
	while Time.get_ticks_msec() - t0 < 100000:
		await process_frame
		if r.fase == Rede.SALA and not r.sala.is_empty() and not correu:
			r.pronto(true)
		if r.fase == Rede.PISTA and not correu:
			correu = true
			var M = load("res://main.gd")
			M.track = r.largada.pista
			M.car_id = r.largada.carro
			M.sessao = {"tipo": "online", "lugar": int(r.largada.lugar)}
			change_scene_to_file("res://main.tscn")
			while r.main == null or not is_instance_valid(r.main) or not r.main.sim.net_joined():
				await process_frame
				if r.fase != Rede.PISTA:
					break
			if r.fase == Rede.PISTA:
				t_pista = Time.get_ticks_msec()
				r.main.sim.set_autopilot(true, 110.0, 0.0)
				r.main.sim.set_race_line(true)
				if caso == "acerto":
					r.main.menu.cfg.acerto.merge({"asa_t": 1.1, "mola_f": 1.2, "marchas": 0.97}, true)
					r.main.menu.aplica_acerto()
		if t_pista > 0 and not mexeu and Time.get_ticks_msec() - t_pista > 5000:
			mexeu = true
			match caso:
				"limite":
					r.main.menu.cfg.acerto.asa_t = 1.6
					r.main.menu.aplica_acerto()
				"potencia":
					r.main.sim.set_tune({"mapa": 1.3})
				"regra":
					r.main.sim.set_damage(0.0)
				"calado":
					r.t_ficha = 1e9
		if r.fase == Rede.LIVRE and r.aviso != "" and not r.aviso.begins_with("Tentando"):
			break
		if t_pista > 0 and Time.get_ticks_msec() - t_pista > limite:
			break
	var honesto := not ESPERA.has(caso)
	var ok: bool = (r.fase == Rede.PISTA and t_pista > 0) if honesto else (r.fase == Rede.LIVRE and str(ESPERA[caso]) in r.aviso)
	print("%s %s: fase %d, aviso \"%s\"" % ["ok   " if ok else "FALHA", caso, r.fase, r.aviso])
	quit(0 if ok else 1)
