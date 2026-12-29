extends Node
## Ajustes a bordo: painel na tela, navegavel com o carro andando. Teclas, controle e volante configuraveis no menu, aba A bordo.
const ACOES := ["abre", "cima", "baixo", "menos", "mais"]
const NOMES := ["Abrir e fechar o painel", "Linha de cima", "Linha de baixo", "Diminuir", "Aumentar"]
const TECLAS := {"abre": KEY_TAB, "cima": KEY_PAGEUP, "baixo": KEY_PAGEDOWN, "menos": KEY_COMMA, "mais": KEY_PERIOD}
const BOTOES := {"abre": JOY_BUTTON_DPAD_DOWN, "cima": JOY_BUTTON_DPAD_UP, "baixo": JOY_BUTTON_DPAD_DOWN, "menos": JOY_BUTTON_DPAD_LEFT, "mais": JOY_BUTTON_DPAD_RIGHT}
const FICA := 6.0           # segundos na tela sem ninguem mexer
var main: Node3D
var sel := 0
var aberto := 0.0
var antes := {}
var repete := {}

func itens() -> Array:
	return main.BORDO.keys().filter(main._tem)

func atual() -> String:
	var l := itens()
	return l[posmod(sel, l.size())]

func faz(a: String) -> void:
	var tava := aberto > 0.0
	aberto = FICA
	match a:
		"abre":
			if tava:
				aberto = 0.0
		"cima", "baixo":
			if tava:             # o primeiro toque so mostra o painel
				sel = posmod(sel + (1 if a == "baixo" else -1), itens().size())
		"menos", "mais":
			main._ajusta(atual(), 1 if a == "mais" else -1)

func _input(e: InputEvent) -> void:
	if main.menu.visible or main.film != 0.0 or not e is InputEventKey or not e.pressed:
		return
	for a in ACOES:
		if e.keycode == int(main.menu.cfg.bordo_tecla[a]) and (not e.echo or a in ["menos", "mais"]):
			faz(a)
			get_viewport().set_input_as_handled()
			return

# Botao do controle; devolve true se era deste painel.
func do_controle(b: int) -> bool:
	var m: Dictionary = main.menu.cfg.bordo_pad
	if aberto > 0.0 and b == JOY_BUTTON_B:
		aberto = 0.0
		return true
	if aberto <= 0.0 and b == int(m.abre):
		faz("abre")
		return true
	for a in ["cima", "baixo", "menos", "mais", "abre"]:
		if b == int(m[a]) and (aberto > 0.0 or a in ["menos", "mais", "baixo"]):
			faz(a)
			return true
	return false

func _process(dt: float) -> void:
	aberto = maxf(aberto - dt, 0.0)
	main.hud.painel = [] if aberto <= 0.0 else itens().map(func(k): return [main.BORDO[k][0], main.valor(k), main.fracao(k), k == atual()])
	if main.menu.visible or main.film != 0.0:
		return
	# Volante: cada acao no botao escolhido, ou o direcional da base
	for i in ACOES.size():
		var a: String = ACOES[i]
		var m: Dictionary = main.menu.cfg.buttons.get(main.menu.BTNS_BORDO[i], {})
		var d: int = main.menu._index(m.id) if m.has("id") else -1
		_pulso(a, d >= 0 and int(m.button) in main.sim.device_state(d).pressed, dt)
	if main.menu.cfg.bordo_pov > 0.5:
		var v: Dictionary = main.menu.cfg.axes.get("Volante", {})
		var d: int = main.menu._index(v.id) if v.has("id") else -1
		var p: int = main.sim.device_state(d).pov if d >= 0 else -1
		for k in 4:
			_pulso(["cima", "mais", "baixo", "menos"][k], p == k * 9000, dt, "pov")

func _pulso(a: String, on: bool, dt: float, de := "") -> void:
	var k := de + a
	if on:
		repete[k] = repete.get(k, 0.0) + dt
		if not antes.get(k, true) or (repete[k] > 0.45 and a in ["menos", "mais"]):      # segurar repete o ajuste
			repete[k] = 0.0 if not antes.get(k, true) else 0.33
			faz(a)
	else:
		repete[k] = 0.0
	antes[k] = on
