extends Node
## Controle (PS5, PS4, Xbox): le alavanca, gatilhos e botoes, faz vibrar e navega nos menus. Volante de corrida nunca entra aqui.
const VOLANTES := ["wheel", "g25", "g27", "g29", "g920", "g923", "racing", "fanatec", "thrustmaster", "simucube", "simagic", "moza", "cammus", "asetek", "pedal", "shifter", "handbrake"]
const BOTOES := "R2 acelera   L2 freia   alavanca esquerda vira   R1/L1 marchas   X híbrido   triângulo câmera   quadrado neutro e ré   seta para cima volta à pista   seta para baixo escolhe o ajuste a bordo, esquerda/direita mudam   Options menu"
var main: Node3D
var pad := -1              # controle em uso; -1 = nenhum
var em_uso := false        # o jogador esta dirigindo com ele
var tremor := 0.0
var pancada := 0.0

static func eh_controle(i: int) -> bool:
	if not Input.is_joy_known(i):
		return false
	var n := Input.get_joy_name(i).to_lower()
	return not VOLANTES.any(func(v): return v in n)

static func acha() -> int:
	for i in Input.get_connected_joypads():
		if eh_controle(i):
			return i
	return -1

# Nos menus: setas e alavanca andam, X confirma, bolinha volta. Devolve true se usou o evento.
static var alav := Vector2i.ZERO
static func no_menu(e: InputEvent) -> bool:
	if not (e is InputEventJoypadButton or e is InputEventJoypadMotion) or not eh_controle(e.device):
		return false
	if e is InputEventJoypadButton:
		var a: String = {JOY_BUTTON_DPAD_UP: "ui_up", JOY_BUTTON_DPAD_DOWN: "ui_down", JOY_BUTTON_DPAD_LEFT: "ui_left", JOY_BUTTON_DPAD_RIGHT: "ui_right", JOY_BUTTON_A: "ui_accept"}.get(e.button_index, "")
		if a == "":
			return false
		_acao(a, e.pressed)
		return true
	if e.axis != JOY_AXIS_LEFT_X and e.axis != JOY_AXIS_LEFT_Y:
		return false
	var k := 0 if e.axis == JOY_AXIS_LEFT_X else 1
	var novo := int(signf(e.axis_value)) if absf(e.axis_value) > (0.35 if alav[k] != 0 else 0.6) else 0
	if novo != alav[k]:
		var nomes: Array = [["ui_left", "ui_right"], ["ui_up", "ui_down"]][k]
		if alav[k] != 0:
			_acao(nomes[0 if alav[k] < 0 else 1], false)
		if novo != 0:
			_acao(nomes[0 if novo < 0 else 1], true)
		alav[k] = novo
	return true

static func _acao(a: String, on: bool) -> void:
	var v := InputEventAction.new()
	v.action = a
	v.pressed = on
	Input.parse_input_event(v)

func _ready() -> void:
	pad = acha()
	Input.joy_connection_changed.connect(_mudou)

func _mudou(_i: int, _on: bool) -> void:
	var antes := pad
	pad = acha()
	if pad >= 0 and antes < 0:
		main.aviso("Controle encontrado: " + Input.get_joy_name(pad))
	elif pad < 0 and antes >= 0 and em_uso:
		_troca(false)
		if not main.menu.visible:
			main.menu.toggle()           # caiu a conexao no meio da volta: para o jogo
		main.aviso("Controle desconectado")

func _troca(on: bool) -> void:
	em_uso = on
	main.sim.set_pad(on, 0.0, 0.0, 0.0, false)
	main.menu.aplica_ajudas()
	if on:
		main.aviso("Dirigindo no controle: ajudas em %s" % main.menu.nome_ajudas())
	elif pad >= 0:
		Input.stop_joy_vibration(pad)

func _input(e: InputEvent) -> void:
	if main.film != 0.0 or main.roteiro.is_valid():
		return
	if e is InputEventKey and e.pressed and em_uso and not main.menu.visible and e.keycode in [KEY_UP, KEY_DOWN, KEY_LEFT, KEY_RIGHT]:
		_troca(false)
		return
	if not (e is InputEventJoypadButton or e is InputEventJoypadMotion) or not eh_controle(e.device):
		return
	pad = e.device
	if not em_uso and (e is InputEventJoypadButton or absf(e.axis_value) > 0.5):
		_troca(true)
	if e is InputEventJoypadButton and e.pressed and e.button_index == JOY_BUTTON_START:
		main.menu.toggle()
		get_viewport().set_input_as_handled()
		return
	if main.menu.visible:
		if e is InputEventJoypadButton and e.pressed:
			match e.button_index:
				JOY_BUTTON_B:
					main.menu.toggle()
				JOY_BUTTON_LEFT_SHOULDER:
					main.menu.muda_aba(-1)
				JOY_BUTTON_RIGHT_SHOULDER:
					main.menu.muda_aba(1)
		if no_menu(e):
			get_viewport().set_input_as_handled()
		return
	if e is InputEventJoypadButton and e.pressed:
		match e.button_index:
			JOY_BUTTON_RIGHT_SHOULDER:
				main.sim.shift(1)
			JOY_BUTTON_LEFT_SHOULDER:
				main.sim.shift(-1)
			JOY_BUTTON_Y:
				main.troca_camera()
			JOY_BUTTON_X:
				main.neutro_re()
			JOY_BUTTON_DPAD_UP:
				main.volta_pista()
			JOY_BUTTON_DPAD_DOWN:
				main.bordo_troca()
			JOY_BUTTON_DPAD_LEFT:
				main.bordo_muda(-1)
			JOY_BUTTON_DPAD_RIGHT:
				main.bordo_muda(1)

# Le o controle e manda para a fisica. Devolve false quando quem dirige e o teclado ou o volante.
func dirige() -> bool:
	if not em_uso or pad < 0:
		return false
	var x := Input.get_joy_axis(pad, JOY_AXIS_LEFT_X)
	x = signf(x) * pow(clampf((absf(x) - 0.08) / 0.88, 0.0, 1.0), 1.5)      # zona morta e centro mais macio
	main.sim.set_pad(true, -x, _gatilho(JOY_AXIS_TRIGGER_RIGHT), _gatilho(JOY_AXIS_TRIGGER_LEFT), Input.is_joy_button_pressed(pad, JOY_BUTTON_A))
	return true

func _gatilho(a: JoyAxis) -> float:
	return clampf((Input.get_joy_axis(pad, a) - 0.04) / 0.92, 0.0, 1.0)

func _process(dt: float) -> void:
	if not em_uso or pad < 0 or main.tele.is_empty():
		return
	tremor -= dt
	if tremor > 0.0:
		return
	tremor = 0.05
	var f: float = main.menu.cfg.vibra
	if f <= 0.0 or main.menu.visible or main.demo_on:
		Input.stop_joy_vibration(pad)
		return
	var t: Dictionary = main.tele
	var w: PackedFloat32Array = t.wheels
	var anda := clampf(t.speed / 12.0, 0.0, 1.0)
	var desl := clampf((maxf(maxf(w[3], w[8]), maxf(w[13], w[18])) - 1.05) * 0.8, 0.0, 0.7)
	var grama := 0.3 if w[4] + w[9] + w[14] + w[19] > 0.0 else 0.0
	pancada = maxf(pancada * 0.75, float(t.hit))
	var fino := maxf(desl, 0.45 if t.abs else 0.0) * anda
	var grosso := maxf(maxf(clampf(absf(t.zebra) * 1.2, 0.0, 0.6), grama) * anda, clampf(pancada, 0.0, 1.0))
	Input.start_joy_vibration(pad, clampf(fino * f, 0.0, 1.0), clampf(grosso * f, 0.0, 1.0), 0.12)
