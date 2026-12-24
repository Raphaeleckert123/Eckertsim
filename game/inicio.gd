extends Control
# Menu inicial: pista, carro e sessao. A pista so carrega quando o jogador manda ir.
const Main := preload("res://main.gd")
const FILE := "user://controles.json"
const PISTAS := {
	"ims": {"onde": "Speedway, Indiana", "que": "Oval de 4.023 m", "carros": ["ir18", "ir18_short", "ir18_road"], "max": 33},
	"stpete": {"onde": "St. Petersburg, Flórida", "que": "Rua, 2.927 m, 14 curvas", "carros": ["ir18_road", "mc40"], "max": 27},
	"taruma": {"onde": "Viamão, Rio Grande do Sul", "que": "Misto, 3.014 m, 9 curvas", "carros": ["mc40", "ir18_road"], "max": 20}}
const TIPOS := {"treino": "Treino livre", "corrida": "Corrida", "demo": "Volta demo"}
const COR := Color(0.95, 0.42, 0.08)
var pista := "ims"
var carro := "ir18"
var tipo := "treino"
var cfg := {}
var corrida := {"carros": 33, "posicao": 11, "voltas": 10, "nivel": 1.0, "regra": 1, "completa": 0, "chance": 1.0, "danos": 1}
var uso := {"litros": 100.0, "consumo": 1.0, "desgaste": 1.0, "composto": 0}
var carregando: Array[String] = []
static var guardado: Array[Resource] = []        # segura os modelos ate a pista abrir
var barra := ProgressBar.new()
var ir := Button.new()
var linhas := {}          # contorno de cada pista
var b_pista := {}
var b_carro := {}
var b_tipo := {}
var caixa_carro: HBoxContainer
var opcoes: GridContainer
var salva := true          # os testes nao mexem nas escolhas do jogador

func _ready() -> void:
	if not OS.get_cmdline_user_args().is_empty() and not "--inicio" in OS.get_cmdline_user_args():
		get_tree().change_scene_to_file.call_deferred("res://main.tscn")      # atalho de linha de comando: direto para a pista
		return
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	if FileAccess.file_exists(FILE):
		var d = JSON.parse_string(FileAccess.get_file_as_string(FILE))
		if d is Dictionary:
			cfg = d
			if d.get("corrida") is Dictionary:
				corrida.merge(d.corrida, true)
			if d.get("inicio") is Dictionary:
				uso.merge(d.inicio.get("uso", {}), true)
				pista = d.inicio.get("pista", pista) if PISTAS.has(d.inicio.get("pista", "")) else pista
				carro = d.inicio.get("carro", carro)
				tipo = d.inicio.get("tipo", tipo) if TIPOS.has(d.inicio.get("tipo", "")) else tipo
	var fundo := ColorRect.new()
	fundo.color = Color(0.035, 0.042, 0.055)
	fundo.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(fundo)
	var m := MarginContainer.new()
	m.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	for l in ["left", "right"]:
		m.add_theme_constant_override("margin_" + l, 56)
	for l in ["top", "bottom"]:
		m.add_theme_constant_override("margin_" + l, 30)
	add_child(m)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 14)
	m.add_child(v)
	_texto(v, "IndySim", 34, Color.WHITE)
	var hp := _fila(v, 14)
	for k in PISTAS:
		linhas[k] = _contorno(k)
		var b := _cartao(hp, func(): pista = k; _atualiza())
		b.custom_minimum_size = Vector2(0, 196)
		b.draw.connect(_desenha.bind(b, k))
		b_pista[k] = b
	_texto(v, "Carro", 17, Color(1, 1, 1, 0.6))
	caixa_carro = _fila(v, 10)
	for k in Main.CARS:
		var b := _cartao(caixa_carro, func(): carro = k; _atualiza())
		b.text = Main.CARS[k].name
		b.custom_minimum_size.y = 46
		b_carro[k] = b
	_texto(v, "Sessão", 17, Color(1, 1, 1, 0.6))
	var ht := _fila(v, 10)
	for k in TIPOS:
		var b := _cartao(ht, func(): tipo = k; _atualiza())
		b.text = TIPOS[k]
		b.custom_minimum_size.y = 46
		b_tipo[k] = b
	opcoes = GridContainer.new()
	opcoes.columns = 6
	opcoes.add_theme_constant_override("h_separation", 16)
	opcoes.add_theme_constant_override("v_separation", 8)
	v.add_child(opcoes)
	var vazio := Control.new()
	vazio.size_flags_vertical = Control.SIZE_EXPAND_FILL
	v.add_child(vazio)
	var h := _fila(v, 14)
	ir.text = "Ir para a pista"
	ir.custom_minimum_size = Vector2(260, 54)
	ir.add_theme_font_size_override("font_size", 21)
	for e in ["normal", "hover", "pressed", "focus"]:
		ir.add_theme_stylebox_override(e, _estilo(COR.lightened(0.12) if e != "normal" else COR, Color.WHITE if e == "focus" else COR))
	ir.pressed.connect(_ir)
	h.add_child(ir)
	barra.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	barra.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	barra.visible = false
	h.add_child(barra)
	var meio := Control.new()
	meio.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	h.add_child(meio)
	var sai := Button.new()
	sai.text = "Sair do jogo"
	sai.custom_minimum_size = Vector2(150, 54)
	sai.pressed.connect(func(): get_tree().quit())
	h.add_child(sai)
	_atualiza()
	ir.grab_focus()

func _texto(p: Node, s: String, tam: int, cor: Color) -> Label:
	var l := Label.new()
	l.text = s
	l.add_theme_font_size_override("font_size", tam)
	l.modulate = cor
	p.add_child(l)
	return l

func _fila(p: Node, sep: int) -> HBoxContainer:
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", sep)
	p.add_child(h)
	return h

func _estilo(fundo: Color, borda: Color) -> StyleBoxFlat:
	var s := StyleBoxFlat.new()
	s.bg_color = fundo
	s.border_color = borda
	s.set_border_width_all(2)
	s.set_corner_radius_all(6)
	s.set_content_margin_all(8)
	return s

func _cartao(p: Node, f: Callable) -> Button:
	var b := Button.new()
	b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	b.pressed.connect(f)
	p.add_child(b)
	return b

func _marca(b: Button, on: bool) -> void:
	for e in ["normal", "hover", "pressed", "focus", "disabled"]:
		b.add_theme_stylebox_override(e, _estilo(Color(0.13, 0.15, 0.19) if on or e == "hover" else Color(0.075, 0.088, 0.115), COR if on else Color(1, 1, 1, 0.55) if e == "focus" else Color(1, 1, 1, 0.08)))
	b.queue_redraw()

# Eixo da pista lido do proprio arquivo dela.
func _contorno(k: String) -> PackedVector2Array:
	var f := FileAccess.open("res://data/%s.trk" % k, FileAccess.READ)
	var r := PackedVector2Array()
	if f == null:
		return r
	f.seek(4)
	var n := f.get_32()
	f.seek(80)
	for i in n:
		var x := f.get_float()
		var y := f.get_float()
		f.get_float()
		f.get_float()
		if i % 6 == 0:
			r.append(Vector2(x, -y))
	if k == "ims":                                                     # deitada, para caber
		for i in r.size():
			r[i] = r[i].rotated(PI / 2)
	r.append(r[0])
	return r

func _desenha(b: Button, k: String) -> void:
	var p: PackedVector2Array = linhas[k]
	if p.size() > 3:
		var q := Rect2(p[0], Vector2.ZERO)
		for x in p:
			q = q.expand(x)
		var area := Vector2(b.size.x - 40, 104)
		var e := minf(area.x / q.size.x, area.y / q.size.y)
		var o := PackedVector2Array()
		for x in p:
			o.append((x - q.get_center()) * e + Vector2(b.size.x / 2, 66))
		b.draw_polyline(o, COR if k == pista else Color(1, 1, 1, 0.75), 3.0, true)
	var ft := get_theme_default_font()
	b.draw_string(ft, Vector2(16, 144), Main.NAMES[k], HORIZONTAL_ALIGNMENT_LEFT, b.size.x - 32, 20)
	b.draw_string(ft, Vector2(16, 165), PISTAS[k].onde, HORIZONTAL_ALIGNMENT_LEFT, b.size.x - 32, 14, Color(1, 1, 1, 0.65))
	b.draw_string(ft, Vector2(16, 184), PISTAS[k].que, HORIZONTAL_ALIGNMENT_LEFT, b.size.x - 32, 14, Color(1, 1, 1, 0.65))

func _atualiza() -> void:
	if not carro in PISTAS[pista].carros:
		carro = PISTAS[pista].carros[0]
	for k in b_pista:
		_marca(b_pista[k], k == pista)
	for k in b_carro:
		b_carro[k].visible = k in PISTAS[pista].carros
		_marca(b_carro[k], k == carro)
	for k in b_tipo:
		_marca(b_tipo[k], k == tipo)
	for c in opcoes.get_children():
		opcoes.remove_child(c)
		c.queue_free()
	if tipo == "demo":
		return
	var mx: int = PISTAS[pista].max
	var num := func(x): return str(int(x))
	var vezes := func(x): return "desligado" if x < 0.05 else "real" if absf(x - 1.0) < 0.05 else "%.1fx" % x
	if tipo == "corrida":
		corrida.carros = mini(int(corrida.carros), mx)
		corrida.posicao = mini(int(corrida.posicao), int(corrida.carros))
		_regua("Carros", corrida, "carros", 2, mx, 1, num)
		_regua("Largada", corrida, "posicao", 1, mx, 1, num)
		_regua("Voltas", corrida, "voltas", 2, 200, 1, num)
		_regua("Nível dos pilotos", corrida, "nivel", 0.90, 1.01, 0.01, func(x): return "%d%%" % roundi(x * 100.0))
		_regua("Danos", corrida, "danos", 0, 1, 1, func(x): return "ligados" if x > 0.5 else "desligados")
		_regua("Batidas e quebras", corrida, "chance", 0, 2, 1, func(x): return ["nunca", "frequência real", "condensada"][int(x)])
	_regua("Tanque", uso, "litros", 5, 100, 5, func(x): return "%d%%" % int(x))
	_regua("Consumo", uso, "consumo", 0, 3, 0.5, vezes)
	_regua("Desgaste dos pneus", uso, "desgaste", 0, 3, 0.5, vezes)

func _regua(nome: String, d: Dictionary, k: String, lo: float, hi: float, passo: float, mostra: Callable) -> void:
	_texto(opcoes, nome, 15, Color(1, 1, 1, 0.8))
	var s := HSlider.new()
	s.min_value = lo
	s.max_value = hi
	s.step = passo
	s.value = d[k]
	s.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	s.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	opcoes.add_child(s)
	var n := _texto(opcoes, mostra.call(d[k]), 15, Color.WHITE)
	n.custom_minimum_size.x = 118
	s.value_changed.connect(func(x): d[k] = x; n.text = mostra.call(x))

func _ir() -> void:
	cfg["corrida"] = corrida
	cfg["inicio"] = {"pista": pista, "carro": carro, "tipo": tipo, "uso": uso}
	var f := FileAccess.open(FILE, FileAccess.WRITE) if salva else null
	if f:
		f.store_string(JSON.stringify(cfg))
		f.close()
	Main.track = pista
	Main.car_id = carro
	Main.sessao = {"tipo": tipo, "litros": uso.litros * 0.01 * (60.0 if carro == "mc40" else 70.0), "consumo": uso.consumo, "desgaste": uso.desgaste, "composto": int(uso.composto)}
	carregando = ["res://main.tscn", "res://models/%s.glb" % pista, "res://models/%s.glb" % Main.CARS[carro].model]
	if pista == "ims":
		carregando.append("res://models/ims_longe.glb")
	for c in carregando:
		ResourceLoader.load_threaded_request(c)
	ir.disabled = true
	ir.text = "Carregando"
	barra.visible = true

func _process(_dt: float) -> void:
	if carregando.is_empty():
		return
	var soma := 0.0
	var falta := false
	for c in carregando:
		var p := []
		var st := ResourceLoader.load_threaded_get_status(c, p)
		soma += p[0] if not p.is_empty() else 0.0
		falta = falta or st == ResourceLoader.THREAD_LOAD_IN_PROGRESS
	barra.value = 100.0 * soma / carregando.size()
	if falta:
		return
	guardado.clear()
	for c in carregando:
		guardado.append(ResourceLoader.load_threaded_get(c))
	carregando.clear()
	get_tree().change_scene_to_packed(guardado[0])
