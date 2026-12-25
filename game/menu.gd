extends PanelContainer
# Menu: dirigir, mapear volante/pedais por movimento e configurar FFB com seguranca.
static var arquivo := "user://controles.json"
const AXES := ["Volante", "Acelerador", "Freio", "Embreagem"]
const BTNS := ["Subir marcha", "Descer marcha", "Híbrido"]
const Bordo := preload("res://bordo.gd")
const BTNS_BORDO := ["Painel a bordo: abrir", "Painel a bordo: cima", "Painel a bordo: baixo", "Ajuste a bordo: menos", "Ajuste a bordo: mais"]
var title: Label
var b_bordo := {}        # "tecla:acao" ou "pad:acao" -> botao que mostra a escolha
var espera := []         # captura de tecla ou botao do controle: [tipo, acao]
var fora := false        # aberto no menu inicial, sem pista
var main: Node3D
var cfg := {"axes": {}, "buttons": {}, "range": 540.0, "ffb": false, "gain": 0.6, "limit": 0.3, "damp": 0.15, "detalhe": 1.0, "invert": false, "tested": false, "autogear": true, "maos": true, "halo": 1.0,
	"corrida": {"carros": 33, "posicao": 11, "voltas": 10, "nivel": 1.0, "regra": 1, "completa": 0, "chance": 1.0, "danos": 1},
	"acerto": {"asa_f": 1.0, "asa_t": 1.0, "mola_f": 1.0, "mola_t": 1.0, "amort": 1.0, "stagger": 0.0, "marchas": 1.0}, "mics": [1.0, 1.0, 1.0, 1.0, 1.0], "spotter": 100.0, "bordo_tecla": Bordo.TECLAS.duplicate(), "bordo_pad": Bordo.BOTOES.duplicate(), "bordo_pov": 1.0, "grafico": 2.0, "filtro": 0.0, "hora": 1.0, "quadros": 0.0, "vibra": 0.7, "eletronica": {"abs": 0.8, "tc": 0.7},
	"ajuda_pad": {"abs": 1.0, "tc": 1.0, "est": 0.8, "freio": 1.0, "linha": 2.0, "re": 1.0, "auto": 1.0}, "ajuda_vol": {"abs": 0.0, "tc": 0.0, "est": 0.0, "freio": 0.0, "linha": 0.0, "re": 0.0}}
const PRONTAS := {"Aliviado": {"abs": 1.0, "tc": 1.0, "est": 0.8, "freio": 1.0, "linha": 2.0, "re": 1.0}, "Intermediário": {"abs": 0.8, "tc": 0.8, "est": 0.65, "freio": 0.0, "linha": 1.0, "re": 1.0}, "Real": {"abs": 0.0, "tc": 0.0, "est": 0.0, "freio": 0.0, "linha": 0.0, "re": 0.0}}
var abas: TabContainer
var caixa_aj: VBoxContainer
var res := Label.new()
var peso := Label.new()
var status := Label.new()
var live := Label.new()
var rows := {}
var wait := {}
var ffb_btn := Button.new()
var test_btn := Button.new()
var testando := false
var tinha := false      # o volante mapeado ja apareceu nesta sessao
var sumiu := 0.0
var procura := 0.0
var invert_box := CheckBox.new()

func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_CENTER)
	custom_minimum_size = Vector2(760, 0)
	grow_horizontal = Control.GROW_DIRECTION_BOTH
	grow_vertical = Control.GROW_DIRECTION_BOTH
	var st := StyleBoxFlat.new()
	st.bg_color = Color(0.04, 0.05, 0.08, 0.93)
	st.set_corner_radius_all(8)
	st.set_content_margin_all(24)
	add_theme_stylebox_override("panel", st)
	fora = main.get("fora") == true
	_load()
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 10)
	add_child(v)
	var outer := v
	title = Label.new()
	title.text = ("Configurações: %s em " if fora else "IndySim: %s em ") % main.spec.name + main.NAMES[main.track]
	title.add_theme_font_size_override("font_size", 26)
	v.add_child(title)
	var h := HBoxContainer.new()
	v.add_child(h)
	if fora:
		_button(h, "Voltar", toggle)
	else:
		_botoes_pista(h)
	_abas(outer)

func _botoes_pista(h: Node) -> void:
	_button(h, "Menu inicial", func():
		if main.sim.net_role() == 2 and main.sim.telemetry().speed > 1.0:      # online: so sai da pista com o carro parado
			title.text = "Pare o carro para voltar ao box"
			return
		var Rede := preload("res://rede.gd")
		if is_instance_valid(Rede.eu):
			Rede.eu.sai()
		main.sair_da_pista())
	_button(h, "Dirigir", toggle)
	_button(h, "Volta demo", func(): main.demo())
	_button(h, "Recomeçar parado", func(): main.restart(); toggle())
	_button(h, "Largada lançada", func(): main.restart(80.0); toggle())
	_button(h, "Sair do jogo", func(): get_tree().quit())

func _abas(outer: Node) -> void:
	abas = TabContainer.new()
	outer.add_child(abas)
	_corrida(_aba(abas, "Corrida"))
	_acerto(_aba(abas, "Acerto"))
	_som(_aba(abas, "Som"))
	_imagem(_aba(abas, "Imagem"))
	caixa_aj = _aba(abas, "Ajudas")
	_ajudas()
	_bordo(_aba(abas, "A bordo"))
	var v := _aba(abas, "Controles e FFB")
	if not main.car_id.begins_with("ir18"):
		abas.set_tab_disabled(0, true)
		abas.current_tab = 3
	var g := GridContainer.new()
	g.columns = 3
	g.add_theme_constant_override("h_separation", 18)
	v.add_child(g)
	for a in AXES:
		_map_row(g, a, "axes")
	for b in BTNS:
		_map_row(g, b, "buttons")
	var s := GridContainer.new()
	s.columns = 3
	s.add_theme_constant_override("h_separation", 18)
	v.add_child(s)
	_slider(s, "Giro do volante (graus)", "range", 180, 1080, 10)
	var pct := func(x): return "%d%%" % roundi(x * 100.0)
	_regua(s, "Força do FFB (100% = curva mais forte usa a base toda)", cfg, "gain", 0, 1.5, 0.05, pct, _apply)
	_regua(s, "Detalhe da pista (ondulação, zebra, freada)", cfg, "detalhe", 0, 3, 0.1, pct, _apply)
	_regua(s, "Teto de segurança", cfg, "limit", 0.05, 1, 0.05, pct, _apply)
	_regua(s, "Amortecimento", cfg, "damp", 0, 1, 0.05, pct, _apply)
	var f := HBoxContainer.new()
	v.add_child(f)
	ffb_btn.pressed.connect(_toggle_ffb)
	f.add_child(ffb_btn)
	var rb := Button.new()
	rb.text = "Resetar FFB (F9)"
	rb.pressed.connect(reset_ffb)
	f.add_child(rb)
	test_btn.text = "Testar direção da força"
	test_btn.pressed.connect(_test)
	f.add_child(test_btn)
	invert_box.text = "Inverter força"
	invert_box.button_pressed = cfg.invert
	invert_box.toggled.connect(func(on): cfg.invert = on; _apply())
	f.add_child(invert_box)
	var ag := CheckBox.new()
	ag.text = "Câmbio automático"
	ag.button_pressed = cfg.autogear
	ag.toggled.connect(func(on): cfg.autogear = on; _apply())
	f.add_child(ag)
	status.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	v.add_child(status)
	live.modulate = Color(1, 1, 1, 0.6)
	v.add_child(live)
	var keys := Label.new()
	keys.text = "Teclado: setas dirigem, E/Q marchas, N neutro e ré, espaço híbrido, C câmera, M microfone, F9 reseta o FFB, R volta à pista, P piloto automático, B box assistido (treino), Esc menu\nTab abre os ajustes a bordo. Atalhos: F1/F2 ABS e F3/F4 TC (MC40), 1/2 weight jacker (IR-18), 3/4 barra dianteira, 5/6 barra traseira, 7/8 freio, 9/0 mapa do motor"
	keys.modulate = Color(1, 1, 1, 0.6)
	keys.add_theme_font_size_override("font_size", 13)
	outer.add_child(keys)
	var err: String = main.sim.open_input()
	status.text = err if err != "" else _found()
	# O FFB ligado pelo jogador volta sozinho ao trocar de pista ou carro. Teste, video e servidor nunca mexem no volante.
	if err == "" and cfg.ffb and cfg.tested and _jogando() and not fora:
		_liga_ffb()
	_apply()

# O Godot liga eixos e botoes de qualquer controle ao menu; com volante isso muda ajuste sozinho. Menu so por mouse e teclado.
static func sem_controle_no_menu() -> void:
	for a in InputMap.get_actions():
		if String(a).begins_with("ui_"):
			for e in InputMap.action_get_events(a):
				if e is InputEventJoypadButton or e is InputEventJoypadMotion:
					InputMap.action_erase_event(a, e)

func _aba(p: TabContainer, nome: String) -> VBoxContainer:
	var b := VBoxContainer.new()
	b.name = nome
	b.add_theme_constant_override("separation", 10)
	p.add_child(b)
	return b

# Controle deslizante ligado a um dicionario; mostra o valor com o formato pedido.
func _regua(g: Node, texto: String, d, k, lo: float, hi: float, st: float, mostra: Callable, muda: Callable) -> void:
	var l := Label.new()
	l.text = texto
	g.add_child(l)
	var s := HSlider.new()
	s.min_value = lo
	s.max_value = hi
	s.step = st
	s.value = d[k]
	s.custom_minimum_size.x = 330
	g.add_child(s)
	var n := Label.new()
	n.text = mostra.call(d[k])
	g.add_child(n)
	s.value_changed.connect(func(x): d[k] = x; n.text = mostra.call(x); muda.call())

func _grade(v: Node) -> GridContainer:
	var g := GridContainer.new()
	g.columns = 3
	g.add_theme_constant_override("h_separation", 18)
	v.add_child(g)
	return g

func _corrida(v: VBoxContainer) -> void:
	var c: Dictionary = cfg.corrida
	var g := _grade(v)
	var num := func(x): return str(int(x))
	_regua(g, "Carros", c, "carros", 2, 33, 1, num, _grava)
	_regua(g, "Posição de largada", c, "posicao", 1, 33, 1, num, _grava)
	_regua(g, "Voltas", c, "voltas", 2, 200, 1, num, _grava)
	_regua(g, "Nível dos pilotos", c, "nivel", 0.90, 1.05, 0.01, func(x): return "%d%%" % roundi(x * 100.0), _grava)
	_regua(g, "Safety car", c, "regra", 0, 1, 1, func(x): return "ligado" if x > 0.5 else "desligado", _grava)
	_regua(g, "Danos", c, "danos", 0, 1, 1, func(x): return "ligados" if x > 0.5 else "desligados", _grava)
	_regua(g, "Batidas e quebras", c, "chance", 0, 2, 1, func(x): return ["nunca", "frequência real da Indy 500", "condensada para prova curta"][int(x)], _grava)
	_regua(g, "Regra da amarela", c, "completa", 0, 1, 1, func(x): return "completa" if x else "curta", _grava)
	if not fora:
		_button(v, "Largar", _larga)
	res.add_theme_font_size_override("font_size", 14)
	v.add_child(res)

func _larga() -> void:
	if main.sim.net_role() == 2:
		main.aviso("Corrida online: quem larga é o servidor")
		return
	var c: Dictionary = cfg.corrida
	var k: float = 0.0 if c.chance < 0.5 else 1.0 if c.chance < 1.5 else clampf(200.0 / c.voltas, 1.0, 10.0)
	main.demo_on = false
	main.autopilot = false
	main.sim.set_damage(float(c.get("danos", 1)))
	main.start_race(false, int(c.posicao) - 1, randi() % 100000, maxi(int(c.carros), int(c.posicao)), {"voltas": int(c.voltas), "regra": int(c.regra), "completa": c.completa > 0.5, "chance": k, "nivel": c.nivel})
	wait = {}
	get_viewport().gui_release_focus()

func resultado(r: Array) -> void:
	var o := []
	for i in r.size():
		var e: Dictionary = r[i]
		o.append("%2dº  #%s  %s%s" % [i + 1, main.race_nums[e.car], "abandonou na volta %d" % (e.laps + 1) if e.out else main.hud.clock(e.time), "  (+%d s)" % int(e.pen) if e.pen > 0.0 else ""])
	var col := []
	for i in 11:
		col.append("%-34s%-34s%s" % [o[i] if i < o.size() else "", o[i + 11] if i + 11 < o.size() else "", o[i + 22] if i + 22 < o.size() else ""])
	res.text = "Resultado\n" + "\n".join(col)
	main.sim.race_stop()
	main.sim.set_paused(true)
	main.race = PackedFloat32Array()
	main.hud.tower = []
	main.hud.flag = ""
	main.hud.dica = ""
	for q in main.rivals:
		q.node.visible = false
	main.restart()
	visible = true

func _acerto(v: VBoxContainer) -> void:
	var a: Dictionary = cfg.acerto
	var g := _grade(v)
	var pc := func(x): return "%d%%" % roundi(x * 100.0)
	_regua(g, "Asa dianteira (carga)", a, "asa_f", 0.85, 1.2, 0.01, pc, _muda_acerto)
	_regua(g, "Asa traseira (carga)", a, "asa_t", 0.85, 1.2, 0.01, pc, _muda_acerto)
	_regua(g, "Molas dianteiras", a, "mola_f", 0.7, 1.4, 0.05, pc, _muda_acerto)
	_regua(g, "Molas traseiras", a, "mola_t", 0.7, 1.4, 0.05, pc, _muda_acerto)
	_regua(g, "Amortecedores", a, "amort", 0.6, 1.6, 0.05, pc, _muda_acerto)
	_regua(g, "Stagger (diferença de raio)", a, "stagger", -0.003, 0.003, 0.0005, func(x): return "%+.1f mm" % (x * 1000.0), _muda_acerto)
	_regua(g, "Relação das marchas", a, "marchas", 0.92, 1.08, 0.01, pc, _muda_acerto)
	v.add_child(peso)

func _muda_acerto() -> void:
	aplica_acerto()
	_grava()

func aplica_acerto() -> void:
	main.sim.set_tune(cfg.acerto.merged(main.ajuste))

func _som(v: VBoxContainer) -> void:
	var g := _grade(v)
	for i in 5:
		_regua(g, "Microfone: " + main.MICS[i], cfg.mics, i, 0.0, 2.0, 0.05, func(x): return "%d%%" % roundi(x * 100.0), func(): aplica_som(); _grava())
	_slider(g, "Spotter: volume da voz (%, 0 = desligado)", "spotter", 0.0, 200.0, 5.0)
	aplica_som()

func _imagem(v: VBoxContainer) -> void:
	var g := _grade(v)
	var G := preload("res://graficos.gd")
	_regua(g, "Qualidade gráfica", cfg, "grafico", 0.0, 3.0, 1.0, func(x): return G.NOMES[int(x)], func(): aplica_imagem(); _grava())
	_regua(g, "Filtro de imagem", cfg, "filtro", 0.0, 3.0, 1.0, func(x): return G.FILTROS[int(x)], func(): aplica_imagem(); _grava())
	_regua(g, "Hora do dia (pista seca)", cfg, "hora", 0.0, 2.0, 1.0, func(x): return G.HORAS[int(x)], func(): aplica_imagem(); _grava())
	_regua(g, "Limite de quadros por segundo", cfg, "quadros", 0.0, 240.0, 10.0, func(x): return "sem limite" if x < 1.0 else str(int(maxf(x, 30.0))), func(): aplica_imagem(); _grava())

func aplica_imagem() -> void:
	if fora:                 # sem pista nao ha imagem para mudar; vale quando ela abrir
		return
	preload("res://graficos.gd").aplica(main, int(cfg.grafico), 0 if cfg.quadros < 1.0 else maxi(30, int(cfg.quadros)))
	preload("res://graficos.gd").visual(main, int(cfg.filtro), int(cfg.hora))

# Botoes do painel a bordo: tecla, controle e volante para cada acao.
func _bordo(v: VBoxContainer) -> void:
	var g := GridContainer.new()
	g.columns = 5
	g.add_theme_constant_override("h_separation", 18)
	v.add_child(g)
	for s in ["", "Teclado", "Controle", "Volante", ""]:
		var l := Label.new()
		l.text = s
		l.modulate = Color(1, 1, 1, 0.65)
		g.add_child(l)
	for i in Bordo.ACOES.size():
		var a: String = Bordo.ACOES[i]
		var l := Label.new()
		l.text = Bordo.NOMES[i]
		g.add_child(l)
		for tipo in ["tecla", "pad"]:
			var b := Button.new()
			b.custom_minimum_size.x = 150
			b.pressed.connect(func():
				espera = [tipo, a]
				b.text = "aperte...")
			b_bordo[tipo + ":" + a] = b
			g.add_child(b)
		var info := Label.new()
		info.custom_minimum_size.x = 150
		rows[BTNS_BORDO[i]] = info
		g.add_child(info)
		_button(g, "Mapear", _start_map.bind(BTNS_BORDO[i], "buttons"))
	var q := _grade(v)
	_regua(q, "Direcional do volante navega o painel", cfg, "bordo_pov", 0, 1, 1, func(x): return "sim" if x > 0.5 else "não", _grava)
	_regua(q, "Opacidade do halo na cabine (100% = real)", cfg, "halo", 0.1, 1.0, 0.1, func(x): return "%d%%" % roundi(x * 100.0), aplica_bordo)
	var ma := CheckBox.new()
	ma.text = "Mãos do piloto na cabine"
	ma.button_pressed = cfg.maos
	ma.toggled.connect(func(on): cfg.maos = on; _apply())
	v.add_child(ma)
	_button(v, "Voltar aos botões de fábrica", func():
		cfg.bordo_tecla = Bordo.TECLAS.duplicate()
		cfg.bordo_pad = Bordo.BOTOES.duplicate()
		_mostra_bordo()
		_grava())
	var n := Label.new()
	n.text = "O painel aparece com o carro andando e some sozinho em 6 segundos. Os atalhos diretos (F1 a F4 e 1 a 0) continuam valendo."
	n.modulate = Color(1, 1, 1, 0.65)
	v.add_child(n)
	_mostra_bordo()

func _mostra_bordo() -> void:
	var nomes := {JOY_BUTTON_A: "X", JOY_BUTTON_B: "bolinha", JOY_BUTTON_X: "quadrado", JOY_BUTTON_Y: "triângulo", JOY_BUTTON_BACK: "Create", JOY_BUTTON_LEFT_STICK: "L3", JOY_BUTTON_RIGHT_STICK: "R3", JOY_BUTTON_LEFT_SHOULDER: "L1", JOY_BUTTON_RIGHT_SHOULDER: "R1",
		JOY_BUTTON_DPAD_UP: "seta cima", JOY_BUTTON_DPAD_DOWN: "seta baixo", JOY_BUTTON_DPAD_LEFT: "seta esquerda", JOY_BUTTON_DPAD_RIGHT: "seta direita", JOY_BUTTON_TOUCHPAD: "touchpad"}
	for a in Bordo.ACOES:
		b_bordo["tecla:" + a].text = OS.get_keycode_string(int(cfg.bordo_tecla[a]))
		b_bordo["pad:" + a].text = nomes.get(int(cfg.bordo_pad[a]), "botão %d" % int(cfg.bordo_pad[a]))

func _input(e: InputEvent) -> void:
	if espera.is_empty() or not visible:
		return
	if e is InputEventKey and e.pressed and not e.echo and e.keycode == KEY_ESCAPE:
		pass                     # Esc desiste
	elif espera[0] == "tecla" and e is InputEventKey and e.pressed and not e.echo:
		cfg.bordo_tecla[espera[1]] = int(e.keycode)
	elif espera[0] == "pad" and e is InputEventJoypadButton and e.pressed and preload("res://controle.gd").eh_controle(e.device) and e.button_index != JOY_BUTTON_START:
		cfg.bordo_pad[espera[1]] = int(e.button_index)
	else:
		return
	espera = []
	_mostra_bordo()
	_grava()
	get_viewport().set_input_as_handled()

# As ajudas do controle e as do volante/teclado sao guardadas separadas.
func _aj() -> Dictionary:
	return cfg.ajuda_pad if main.controle.em_uso else cfg.ajuda_vol

func nome_ajudas() -> String:
	var a := _aj()
	for k in PRONTAS:
		if PRONTAS[k].keys().all(func(q): return is_equal_approx(float(a[q]), PRONTAS[k][q])):
			return k
	return "Personalizado"

func aplica_ajudas() -> void:
	var a := _aj()
	main.sim.set_ajudas(a.abs, a.tc, a.est, a.freio, a.re > 0.5)
	main.sim.set_eletronica(cfg.eletronica.abs, cfg.eletronica.tc)
	main.sim.set_auto_gear(a.auto > 0.5 if a.has("auto") else cfg.autogear)
	main.linha.modo = int(a.linha)

func _ajudas() -> void:
	for n in caixa_aj.get_children():
		caixa_aj.remove_child(n)
		n.queue_free()
	var a := _aj()
	if fora:
		var q := HBoxContainer.new()
		caixa_aj.add_child(q)
		for k in 2:
			_button(q, ["Volante e teclado", "Controle"][k], func(): main.controle.em_uso = k == 1; _ajudas(); (caixa_aj.get_child(0).get_child(k) as Control).grab_focus())
	var l := Label.new()
	l.text = "Ajudas para %s. Agora: %s" % ["o controle" if main.controle.em_uso else "volante e teclado", nome_ajudas()]
	caixa_aj.add_child(l)
	var h := HBoxContainer.new()
	caixa_aj.add_child(h)
	for k in PRONTAS:
		_button(h, k, func():
			a.merge(PRONTAS[k], true)
			aplica_ajudas()
			_grava()
			_ajudas()
			(caixa_aj.get_child(2 if fora else 1).get_child(PRONTAS.keys().find(k)) as Control).grab_focus())
	var g := GridContainer.new()
	g.columns = 3
	g.add_theme_constant_override("h_separation", 18)
	caixa_aj.add_child(g)
	var muda := func():
		aplica_ajudas()
		_grava()
		l.text = "Ajudas para %s. Agora: %s" % ["o controle" if main.controle.em_uso else "volante e teclado", nome_ajudas()]
	var pct := func(x): return "desligado" if x <= 0.0 else "%d%%" % roundi(x * 100.0)
	var sn := func(x): return "sim" if x > 0.5 else "não"
	if main.spec.id == 1:
		_regua(g, "ABS do MC40 (F1/F2 andando)", cfg.eletronica, "abs", 0, 1, 0.1, pct, muda)
		_regua(g, "TC do MC40 (F3/F4 andando)", cfg.eletronica, "tc", 0, 1, 0.1, pct, muda)
	else:
		_regua(g, "Ajuda de ABS", a, "abs", 0, 1, 0.1, pct, muda)
		_regua(g, "Ajuda de tração", a, "tc", 0, 1, 0.1, pct, muda)
	_regua(g, "Estabilidade (segura a rodada)", a, "est", 0, 1, 0.05, pct, muda)
	_regua(g, "Freada assistida (pistas mistas)", a, "freio", 0, 1, 0.1, pct, muda)
	_regua(g, "Linha ideal na pista (pistas mistas)", a, "linha", 0, 2, 1, func(x): return ["desligada", "só nas freadas", "inteira"][int(x)], muda)
	_regua(g, "Ré automática (parado, freie de novo)", a, "re", 0, 1, 1, sn, muda)
	if a.has("auto"):
		_regua(g, "Câmbio automático", a, "auto", 0, 1, 1, sn, muda)
		_regua(g, "Vibração", cfg, "vibra", 0, 1, 0.1, pct, muda)
		var b := Label.new()
		b.text = preload("res://controle.gd").BOTOES
		b.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		b.modulate = Color(1, 1, 1, 0.7)
		caixa_aj.add_child(b)

# Navegacao pelo controle: L1/R1 trocam de aba.
func muda_aba(d: int) -> void:
	var i := abas.current_tab
	for k in abas.get_tab_count():
		i = posmod(i + d, abas.get_tab_count())
		if not abas.is_tab_disabled(i):
			break
	abas.current_tab = i
	foca(abas.get_current_tab_control())

func foca(p: Node = null) -> void:
	if not main.controle.em_uso and not fora:
		return
	for n: Control in (p if p else self).find_children("*", "Control", true, false):
		if (n is Button or n is Slider) and n.is_visible_in_tree() and n.focus_mode == Control.FOCUS_ALL and (p or n.text in ["Dirigir", "Voltar"]):
			n.grab_focus()
			return

func aplica_som() -> void:
	main.sim.set_mics(main.mic, PackedFloat32Array(cfg.mics))
	main.spotter.volume = int(cfg.spotter)
	main.spotter.ligado = cfg.spotter > 0.0

func _grava() -> void:
	var f := FileAccess.open(arquivo, FileAccess.WRITE)
	if f:
		f.store_string(JSON.stringify(cfg))

func _found() -> String:
	var n := []
	for d in main.sim.devices():
		n.append(d.name + (" (FFB)" if d.ffb else ""))
	return "Nenhum volante ou pedal encontrado. Ligue e reabra o jogo." if n.is_empty() else "Encontrado: " + ", ".join(n)

func _button(p: Node, text: String, f: Callable) -> void:
	var b := Button.new()
	b.text = text
	b.pressed.connect(f)
	p.add_child(b)

func _map_row(g: Node, name_: String, kind: String) -> void:
	var l := Label.new()
	l.text = name_
	g.add_child(l)
	var info := Label.new()
	info.custom_minimum_size.x = 330
	g.add_child(info)
	rows[name_] = info
	_button(g, "Mapear", _start_map.bind(name_, kind))

func _slider(g: Node, text: String, key: String, lo: float, hi: float, st: float) -> void:
	var l := Label.new()
	l.text = text
	g.add_child(l)
	var s := HSlider.new()
	s.min_value = lo
	s.max_value = hi
	s.step = st
	s.value = cfg[key]
	s.custom_minimum_size.x = 330
	g.add_child(s)
	var n := Label.new()
	n.text = str(cfg[key])
	g.add_child(n)
	s.value_changed.connect(func(x): cfg[key] = x; n.text = str(snappedf(x, 0.01)); _apply())

func toggle() -> void:
	if fora:
		main.fecha()
		return
	visible = not visible
	if not visible and main.demo_on:
		main.stop_demo()
	if visible:
		_ajudas()
		foca()
	wait = {}
	main.sim.set_paused(visible and main.sim.net_role() == 0)       # online o tempo nao para
	if not visible:
		get_viewport().gui_release_focus()

func _index(id: String) -> int:
	var d: Array = main.sim.devices()
	for i in d.size():
		if d[i].id == id:
			return i
	return -1

func _start_map(name_: String, kind: String) -> void:
	var base := []
	for i in main.sim.devices().size():
		base.append(main.sim.device_state(i))
	wait = {"name": name_, "kind": kind, "base": base, "best": 0.0, "hold": 0.0, "limit": 12.0}
	status.text = "Aperte o botão de: " + name_ if kind == "buttons" else ("Gire o volante bem para a DIREITA e segure." if name_ == "Volante" else "Pise até o fim e segure: " + name_)

func _process(dt: float) -> void:
	if not visible:
		return
	if peso.is_visible_in_tree():
		var ti: Dictionary = main.sim.tune_info()
		peso.text = "Peso na frente %.1f%%   Peso cruzado (dianteira direita + traseira esquerda) %.1f%%" % [ti.front * 100.0, ti.cross * 100.0]
	var parts := []
	for i in main.sim.devices().size():
		var st: Dictionary = main.sim.device_state(i)
		var a := []
		for k in 8:
			if st.mask >> k & 1:
				a.append("%+.2f" % st.axes[k])
		parts.append("[%d] %s %s" % [i, " ".join(a), st.pressed])
	live.text = "Leitura: " + "   ".join(parts)
	if not wait.is_empty():
		_mapping(dt)

func _mapping(dt: float) -> void:
	wait.limit -= dt
	if wait.limit <= 0.0:
		status.text = "Nada se moveu. Tente mapear de novo."
		wait = {}
		return
	var devs: Array = main.sim.devices()
	for i in wait.base.size():
		var st: Dictionary = main.sim.device_state(i)
		if wait.kind == "buttons":
			for b in st.pressed:
				if not b in wait.base[i].pressed:
					cfg.buttons[wait.name] = {"id": devs[i].id, "button": b}
					status.text = "%s mapeado." % wait.name
					wait = {}
					_apply()
					return
			continue
		for k in 8:
			var d: float = abs(st.axes[k] - wait.base[i].axes[k])
			if d > wait.best + 0.02:
				wait.best = d
				wait.hold = 0.0
				wait.found = {"id": devs[i].id, "axis": k, "rest": wait.base[i].axes[k], "full": st.axes[k]}
	if wait.kind == "axes" and wait.best > 0.25:
		wait.hold += dt
		if wait.hold > 0.8:
			var f: Dictionary = wait.found
			# Folga de 3% nas pontas: pedal solto = 0, no fim = 100%.
			var span: float = f.full - f.rest
			f.rest += span * 0.03
			f.full -= span * 0.03
			f.right = signf(span)
			cfg.axes[wait.name] = f
			status.text = "%s mapeado." % wait.name
			wait = {}
			_apply()

func _apply() -> void:
	var sim = main.sim
	sim.use_devices(true)
	for i in AXES.size():
		var m: Dictionary = cfg.axes.get(AXES[i], {})
		var dev := _index(m.id) if m.has("id") else -1
		sim.map_axis(i, dev, int(m.get("axis", 0)), m.get("rest", -1.0), m.get("full", 1.0))
		rows[AXES[i]].text = "não mapeado" if m.is_empty() else ("eixo %d de %s%s" % [m.axis, m.id, "" if dev >= 0 else " (desconectado)"])
	for i in BTNS.size():
		var m: Dictionary = cfg.buttons.get(BTNS[i], {})
		sim.map_button(i, _index(m.id) if m.has("id") else -1, int(m.get("button", 0)))
		rows[BTNS[i]].text = "não mapeado" if m.is_empty() else "botão %d de %s" % [m.button, m.id]
	for b in BTNS_BORDO:
		var m: Dictionary = cfg.buttons.get(b, {})
		rows[b].text = "não mapeado" if m.is_empty() else "botão %d de %s" % [m.button, m.id]
	sim.set_range(cfg.range)
	_ffb_ajuste()
	aplica_ajudas()
	aplica_som()
	aplica_imagem()
	invert_box.set_pressed_no_signal(cfg.invert)
	ffb_btn.text = "Desligar FFB" if sim.ffb_active() else "Ligar FFB"
	test_btn.disabled = testando or not sim.ffb_active()
	_grava()

func _ffb_ajuste() -> void:
	# Antes de confirmar o sentido, a forca fica limitada a 8%: sentido errado joga o volante para o lado.
	main.sim.set_ffb(cfg.gain, cfg.limit if cfg.tested else minf(cfg.limit, 0.08), cfg.damp, cfg.invert)
	main.sim.set_ffb_detail(cfg.detalhe)

# Forca, detalhe e spotter mudados pelo painel a bordo, sem parar o jogo.
func aplica_bordo() -> void:
	_ffb_ajuste()
	aplica_som()
	_grava()

func _toggle_ffb() -> void:
	if main.sim.ffb_active():
		main.sim.stop_ffb()
		cfg.ffb = false
		status.text = "FFB desligado."
	else:
		_liga_ffb()
	_apply()

func _jogando() -> bool:
	return DisplayServer.get_name() != "headless" and OS.get_cmdline_user_args().is_empty()

# Procura os aparelhos de novo, limpa o efeito preso na base e religa a forca (sobe em 1,5 s).
func reset_ffb() -> void:
	main.sim.test_torque(0.0)
	main.sim.stop_ffb()
	var err: String = main.sim.open_input()
	if err != "":
		status.text = err
	else:
		_apply()
		_liga_ffb()
	main.aviso(status.text)

# Vigia o volante mapeado: se cair, pausa (fora do online), procura a cada 2 s em qualquer porta USB e religa a forca.
func vigia(dt: float) -> void:
	var m: Dictionary = cfg.axes.get("Volante", {})
	if m.is_empty() or not _jogando():
		return
	var i := _index(m.id)
	if i >= 0 and main.sim.device_state(i).connected:
		if sumiu > 0.5:
			_apply()
			status.text = "Volante de volta."
			if cfg.ffb:
				_liga_ffb()
			main.aviso(status.text)
		tinha = true
		sumiu = 0.0
		return
	if not tinha:
		return
	var antes := sumiu
	sumiu += dt
	if antes <= 0.5 and sumiu > 0.5:
		procura = 0.0
		status.text = "Volante desconectado. Procurando..."
		main.aviso(status.text)
		if not visible and main.sim.net_role() == 0 and not main.demo_on:
			toggle()
	if sumiu > 0.5:
		procura -= dt
		if procura <= 0.0:
			procura = 2.0
			main.sim.stop_ffb()
			main.sim.open_input()

func _liga_ffb() -> void:
	var m: Dictionary = cfg.axes.get("Volante", {})
	var err: String = "Mapeie o volante primeiro." if m.is_empty() else main.sim.start_ffb(_index(m.id))
	if err == "":
		cfg.ffb = true
	status.text = err if err != "" else ("FFB ligado." if cfg.tested else "FFB ligado com força mínima. Faça o teste de direção para liberar o resto.")
	_apply()

func _test() -> void:
	var m: Dictionary = cfg.axes["Volante"]
	var i := _index(m.id)
	if i < 0:
		status.text = "Volante desconectado."
		return
	testando = true
	test_btn.disabled = true
	status.text = "Solte o volante..."
	await get_tree().create_timer(1.5).timeout
	var a: float = main.sim.device_state(i).axes[m.axis]
	main.sim.test_torque(0.08)
	await get_tree().create_timer(1.9).timeout
	var d: float = main.sim.device_state(i).axes[m.axis] - a
	main.sim.test_torque(0.0)
	testando = false
	test_btn.disabled = not main.sim.ffb_active()
	if abs(d) < 0.01:
		status.text = "O volante quase não se moveu. Confira se a base está ligada e tente de novo."
		return
	cfg.invert = d < 0.0
	cfg.tested = true
	status.text = "Sentido confirmado. O teto de segurança escolhido está liberado."
	_apply()

func _load() -> void:
	if FileAccess.file_exists(arquivo):
		var d = JSON.parse_string(FileAccess.get_file_as_string(arquivo))
		if d is Dictionary:
			if d.has("nm"):                # arquivo da escala antiga, em Nm: o ganho nao vale mais
				d.erase("nm")
				d.gain = 0.6
			for k in d:                    # por secao: opcao nova que falta no arquivo antigo fica com o padrao
				if cfg.get(k) is Dictionary and d[k] is Dictionary:
					cfg[k].merge(d[k], true)
				else:
					cfg[k] = d[k]
