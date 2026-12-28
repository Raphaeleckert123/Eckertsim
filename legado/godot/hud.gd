extends Control
# Tela no estilo de transmissao de corrida (desenho proprio): torre de posicoes, faixa de bandeira, legendas e quadro de telemetria.
var t := {}
var ffb := false
var note := ""
var kmh := false
var tower := []          # corrida: [numero, cor, e o jogador?, metros andados, velocidade] por ordem
var flag := ""
var lap := 0           # corrida: volta atual (0 = apresentacao)
var por_volta := 0.0   # litros por volta, medidos
var voltas := 0        # total de voltas da prova (0 = sem fim)
var dica := ""
var aviso := ""
var spotter := ""      # o que o spotter esta dizendo
var limpo := false
var painel := []       # ajustes a bordo: [nome, valor, fracao, escolhido?]
var avaria := ""       # dano mais grave do carro do jogador
var cartela := ""       # trailer: legenda grande
var escuro := 0.0
var font: Font          # texto
var forte: FontVariation   # numeros e titulos: condensada e pesada
const FUNDO := Color(0.035, 0.045, 0.075, 0.86)
const CLARO := Color(0.93, 0.95, 0.98)
const FRACO := Color(0.72, 0.77, 0.86)
const MARCA := Color(0.96, 0.42, 0.06)
const VERDE := Color(0.10, 0.74, 0.32)
const AMARELO := Color(1.0, 0.80, 0.06)
const VERMELHO := Color(0.93, 0.16, 0.14)
const LINHA := 24.0
var linhas := {}         # numero -> {y, pos, mudou, sinal, gap}
var relogio := 0.0
var t_gap := 0.0
var faixa := 0.0         # abertura da faixa da bandeira, 0 a 1
var faixa_txt := ""
var legenda := 0.0
var legenda_txt := ""

func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	font = ThemeDB.fallback_font
	forte = FontVariation.new()
	forte.base_font = font
	forte.variation_embolden = 0.75
	forte.variation_transform = Transform2D(Vector2(0.86, 0), Vector2(0, 1), Vector2.ZERO)

func show_data(d: Dictionary, ffb_on: bool) -> void:
	t = d
	ffb = ffb_on
	queue_redraw()

func _process(dt: float) -> void:
	relogio += dt
	faixa = move_toward(faixa, 1.0 if flag != "" else 0.0, dt * 4.0)
	if flag != "":
		faixa_txt = flag
	legenda = move_toward(legenda, 1.0 if aviso != "" else 0.0, dt * 6.0)
	if aviso != "":
		legenda_txt = aviso
	if tower.is_empty():
		linhas.clear()
		return
	t_gap -= dt
	var novo := t_gap <= 0.0
	if novo:
		t_gap = 0.5
	for i in tower.size():
		var e: Array = tower[i]
		var k := str(e[0])
		if not linhas.has(k):
			linhas[k] = {"y": float(i), "pos": i, "mudou": -9.0, "sinal": 0, "lider": 0.0, "frente": 0.0}
		var l: Dictionary = linhas[k]
		if l.pos != i:
			l.sinal = 1 if i < l.pos else -1
			l.mudou = relogio
			l.pos = i
		l.y = lerpf(l.y, float(i), 1.0 - exp(-dt * 9.0))
		if novo and e.size() > 4:
			var v := maxf(e[4], 12.0)
			l.lider = (tower[0][3] - e[3]) / v
			l.frente = (tower[i - 1][3] - e[3]) / v if i > 0 else 0.0

static func clock(v: float) -> String:
	return "--:--.---" if v <= 0.0 else "%d:%06.3f" % [int(v / 60.0), fmod(v, 60.0)]

func _txt(p: Vector2, s: String, size_: int, c := Color.WHITE, w := 200.0, al := HORIZONTAL_ALIGNMENT_LEFT, f: Font = null) -> void:
	draw_string(f if f else font, p, s, al, w, size_, c)

func _sombra(p: Vector2, s: String, size_: int, c: Color, w: float) -> void:
	draw_string_outline(font, p, s, HORIZONTAL_ALIGNMENT_CENTER, w, size_, 6, Color(0, 0, 0, 0.7))
	draw_string(font, p, s, HORIZONTAL_ALIGNMENT_CENTER, w, size_, c)

# Placa inclinada, a forma que se repete em toda a tela.
func _placa(r: Rect2, c: Color, inc := 8.0) -> void:
	draw_colored_polygon(PackedVector2Array([r.position + Vector2(inc, 0), Vector2(r.end.x + inc, r.position.y), r.end, Vector2(r.position.x, r.end.y)]), c)

func _barra(r: Rect2, v: float, c: Color) -> void:
	draw_rect(r, Color(1, 1, 1, 0.13))
	draw_rect(Rect2(r.position, Vector2(r.size.x * clampf(v, 0.0, 1.0), r.size.y)), c)

func _cor_bandeira(s: String) -> Color:
	return VERDE if s.begins_with("BANDEIRA V") else CLARO if s.begins_with("QUAD") or s.begins_with("ÚLTIMA") else AMARELO if s.begins_with("AMARELA") else MARCA

func _draw() -> void:
	if escuro > 0.0:
		draw_rect(Rect2(Vector2.ZERO, size), Color(0, 0, 0, escuro))
	if cartela != "":
		_sombra(Vector2(0, size.y * (0.5 if escuro > 0.9 else 0.9)), cartela, 52 if escuro > 0.9 else 30, Color.WHITE, size.x)
	if t.is_empty() or limpo:
		return
	_bandeira()
	if dica != "":
		_sombra(Vector2(0, 92), dica, 20, Color.WHITE, size.x)
	if avaria != "":
		_sombra(Vector2(0, 120), avaria + ": vá ao box", 20, Color(1.0, 0.55, 0.4), size.x)
	if spotter != "":
		_sombra(Vector2(0, 152), "Spotter: " + spotter, 25, Color(0.6, 0.95, 1.0), size.x)
	if note != "":
		_sombra(Vector2(0, 40), note, 17, Color.WHITE, size.x)
	if legenda > 0.01:
		var w := font.get_string_size(legenda_txt, HORIZONTAL_ALIGNMENT_LEFT, -1, 20).x + 44.0
		var p := Vector2(size.x / 2 - w / 2, size.y - 62)
		_placa(Rect2(p, Vector2(w * legenda, 36)), FUNDO)
		_placa(Rect2(p, Vector2(6, 36)), MARCA)
		if legenda > 0.95:
			_txt(p + Vector2(4, 25), legenda_txt, 20, CLARO, w, HORIZONTAL_ALIGNMENT_CENTER)
	_telemetria()
	_consumo()
	_painel()
	if tower.is_empty():
		_treino()
	else:
		_torre()

func _bandeira() -> void:
	if faixa <= 0.01:
		return
	var c := _cor_bandeira(faixa_txt)
	var w := maxf(300.0, forte.get_string_size(faixa_txt, HORIZONTAL_ALIGNMENT_LEFT, -1, 23).x + 60.0)
	var o := Vector2(size.x / 2 - w / 2, 22)
	var pisca := 1.0 if not faixa_txt.begins_with("AMARELA") else 0.86 + 0.14 * sin(relogio * 6.0)
	_placa(Rect2(o + Vector2(w * (1.0 - faixa) / 2, 0), Vector2(w * faixa, 40)), Color(c.r * pisca, c.g * pisca, c.b * pisca), 12.0)
	if faixa_txt.begins_with("QUAD"):
		for k in 12:
			for j in 2:
				if (k + j) % 2 == 0:
					draw_rect(Rect2(o + Vector2(w / 2 - 72 + k * 12, 42 + j * 6), Vector2(12, 6)), Color(0.05, 0.05, 0.06, faixa))
				else:
					draw_rect(Rect2(o + Vector2(w / 2 - 72 + k * 12, 42 + j * 6), Vector2(12, 6)), Color(1, 1, 1, faixa))
	if faixa > 0.9:
		_txt(o + Vector2(6, 29), faixa_txt, 23, Color.WHITE if c == VERDE or c == MARCA else Color(0.05, 0.05, 0.07), w, HORIZONTAL_ALIGNMENT_CENTER, forte)

# Torre: os cinco primeiros e, em grid grande, a vizinhanca do jogador.
func _torre() -> void:
	var o := Vector2(24, 22)
	var n := tower.size()
	var cabem := mini(n, int((size.y - 250.0) / LINHA))
	var eu := 0
	for i in n:
		if tower[i][2]:
			eu = i
	var ini := clampi(eu - (cabem - 5) / 2, 5, maxi(5, n - (cabem - 5)))
	var lider_ := fmod(relogio, 24.0) < 12.0
	var am := flag.begins_with("AMARELA")
	_placa(Rect2(o, Vector2(196, 34)), AMARELO if am else MARCA)
	_txt(o + Vector2(14, 25), "VOLTA %d" % maxi(lap, 1) + ("/%d" % voltas if voltas > 0 else "") if lap > 0 else "FORMAÇÃO", 21, Color(0.05, 0.05, 0.07) if am else Color.WHITE, 180, HORIZONTAL_ALIGNMENT_LEFT, forte)
	draw_rect(Rect2(o + Vector2(0, 34), Vector2(196, 18)), Color(0.02, 0.025, 0.045, 0.92))
	_txt(o + Vector2(0, 48), "PARA O LÍDER" if lider_ else "INTERVALO", 12, FRACO, 188, HORIZONTAL_ALIGNMENT_RIGHT)
	var y0 := o.y + 52
	draw_rect(Rect2(Vector2(o.x, y0), Vector2(196, cabem * LINHA + (3.0 if cabem < n else 0.0))), FUNDO)
	for i in n:
		var e: Array = tower[i]
		var l: Dictionary = linhas.get(str(e[0]), {})
		if l.is_empty():
			continue
		var fila: float = l.y
		if cabem < n:
			if i >= 5 and (i < ini or i >= ini + cabem - 5):
				continue
			if i >= 5:
				fila = clampf(fila - ini + 5.0, 5.0, cabem - 1.0) + 3.0 / LINHA
			else:
				fila = minf(fila, 4.0)
		var y := y0 + fila * LINHA
		var c: Color = e[1]
		if e[2]:
			draw_rect(Rect2(Vector2(o.x, y), Vector2(196, LINHA)), Color(MARCA.r, MARCA.g, MARCA.b, 0.38))
			draw_rect(Rect2(Vector2(o.x, y), Vector2(4, LINHA)), MARCA)
		elif i % 2 == 1:
			draw_rect(Rect2(Vector2(o.x, y), Vector2(196, LINHA)), Color(1, 1, 1, 0.035))
		_txt(Vector2(o.x + 6, y + 18), str(i + 1), 16, CLARO, 24, HORIZONTAL_ALIGNMENT_RIGHT, forte)
		var gente := not str(e[0]).is_valid_int()          # online: nome no lugar do numero
		var larg := 78.0 if gente else 40.0
		_placa(Rect2(Vector2(o.x + 38, y + 3), Vector2(larg, LINHA - 6)), c, 5.0)
		_txt(Vector2(o.x + 41, y + 18), str(e[0]).left(9), 13 if gente else 16, Color(0.04, 0.04, 0.06) if c.get_luminance() > 0.45 else Color.WHITE, larg, HORIZONTAL_ALIGNMENT_CENTER, forte)
		var ha: float = relogio - l.mudou
		if ha < 5.0 and l.sinal != 0:
			var m := Vector2(o.x + 52 + larg, y + LINHA / 2)
			var d: float = 5.0 * l.sinal
			draw_colored_polygon(PackedVector2Array([m + Vector2(-5, d * 0.7), m + Vector2(5, d * 0.7), m + Vector2(0, -d)]), Color(VERDE if l.sinal > 0 else VERMELHO, clampf(5.0 - ha, 0.0, 1.0)))
		var gap: float = l.lider if lider_ else l.frente
		var len_: float = tower[0][5] if tower[0].size() > 5 else 1.0e9
		var fora: float = tower[0][3] - e[3] if e.size() > 3 else 0.0
		var s := "LÍDER" if i == 0 else "+%dV" % int(fora / len_) if lider_ and fora >= len_ else "+%.1f" % maxf(gap, 0.0)
		_txt(Vector2(o.x + 96, y + 18), s, 14, FRACO if i else CLARO, 92, HORIZONTAL_ALIGNMENT_RIGHT, forte)
	if cabem < n:
		draw_rect(Rect2(Vector2(o.x, y0 + 5 * LINHA), Vector2(196, 3)), MARCA)
	if lap > 0:
		var p := Vector2(o.x + 214, o.y)
		_placa(Rect2(p, Vector2(168, 52)), FUNDO)
		_txt(p + Vector2(16, 20), "ATUAL", 12, FRACO)
		_txt(p + Vector2(16, 20), clock(t.lap), 17, CLARO, 146, HORIZONTAL_ALIGNMENT_RIGHT, forte)
		_txt(p + Vector2(12, 43), "ÚLTIMA", 12, FRACO)
		_txt(p + Vector2(12, 43), clock(t.last if lap > 1 else 0.0), 17, CLARO, 146, HORIZONTAL_ALIGNMENT_RIGHT, forte)

func _painel() -> void:
	if painel.is_empty():
		return
	var h := 44.0 + painel.size() * 28.0
	var o := Vector2(size.x - 344, maxf(size.y - 160 - h, 20.0))
	_placa(Rect2(o, Vector2(314, 32)), MARCA)
	_txt(o + Vector2(16, 23), "AJUSTES A BORDO", 18, Color.WHITE, 280, HORIZONTAL_ALIGNMENT_LEFT, forte)
	draw_rect(Rect2(o + Vector2(0, 32), Vector2(314, h - 32)), FUNDO)
	for i in painel.size():
		var e: Array = painel[i]
		var y := o.y + 38 + i * 28.0
		if e[3]:
			draw_rect(Rect2(Vector2(o.x, y), Vector2(314, 27)), Color(MARCA.r, MARCA.g, MARCA.b, 0.38))
			_txt(Vector2(o.x + 216, y + 19), "‹", 20, CLARO, 12, HORIZONTAL_ALIGNMENT_LEFT, forte)
			_txt(Vector2(o.x + 298, y + 19), "›", 20, CLARO, 12, HORIZONTAL_ALIGNMENT_LEFT, forte)
		_txt(Vector2(o.x + 14, y + 19), e[0], 15, CLARO if e[3] else FRACO, 206)
		_txt(Vector2(o.x + 226, y + 18), e[1], 15, CLARO, 72, HORIZONTAL_ALIGNMENT_CENTER, forte)
		_barra(Rect2(Vector2(o.x + 230, y + 22), Vector2(64, 3)), e[2], MARCA if e[3] else FRACO)

func _treino() -> void:
	var o := Vector2(24, 22)
	_placa(Rect2(o, Vector2(230, 34)), MARCA)
	_txt(o + Vector2(14, 25), "VOLTA %d" % (t.laps + 1), 21, Color.WHITE, 180, HORIZONTAL_ALIGNMENT_LEFT, forte)
	draw_rect(Rect2(o + Vector2(0, 34), Vector2(230, 98)), FUNDO)
	var q := [["ATUAL" if t.valid else "ATUAL (não vale)", clock(t.lap), CLARO if t.valid else Color(1, 0.55, 0.4)], ["ÚLTIMA", clock(t.last), CLARO], ["MELHOR", clock(t.best), Color(0.80, 0.55, 1.0)]]
	for i in 3:
		_txt(o + Vector2(14, 58 + i * 30), q[i][0], 13, FRACO, 130)
		_txt(o + Vector2(14, 58 + i * 30), q[i][1], 21, q[i][2], 204, HORIZONTAL_ALIGNMENT_RIGHT, forte)

func _telemetria() -> void:
	var o := Vector2(size.x - 336, size.y - 142)
	_placa(Rect2(o, Vector2(306, 118)), FUNDO, 14.0)
	var f: float = t.rpm / t.rpm_max
	var troca := f > 0.98
	for i in 24:                              # giro: faixa de segmentos no alto do quadro
		var x := (i + 0.5) / 24.0
		var on := clampf((f - 0.35) / 0.63, 0.0, 1.0) > x
		var c := Color(0.30, 0.55, 1.0) if troca else VERDE if x < 0.6 else AMARELO if x < 0.84 else VERMELHO
		_placa(Rect2(o + Vector2(14 + i * 12.2, 6), Vector2(9, 9)), c if on else Color(1, 1, 1, 0.10), 3.0)
	_placa(Rect2(o + Vector2(12, 24), Vector2(66, 82)), MARCA if not troca else Color(0.30, 0.55, 1.0), 9.0)
	_txt(o + Vector2(15, 89), "N" if t.gear == 0 else "R" if t.gear < 0 else str(t.gear), 66, Color.WHITE, 66, HORIZONTAL_ALIGNMENT_CENTER, forte)
	_txt(o + Vector2(84, 66), "%d" % (t.speed * (3.6 if kmh else 2.23694)), 50, CLARO, 98, HORIZONTAL_ALIGNMENT_RIGHT, forte)
	_txt(o + Vector2(84, 84), "km/h" if kmh else "mph", 13, FRACO, 98, HORIZONTAL_ALIGNMENT_RIGHT)
	_txt(o + Vector2(84, 104), "%d rpm" % t.rpm, 15, FRACO, 98, HORIZONTAL_ALIGNMENT_RIGHT, forte)
	var b := [["ACEL", t.throttle, VERDE], ["FREIO", t.brake, VERMELHO]]
	if t.hybrid:
		b.append(["HÍBR", t.battery, Color(0.25, 0.70, 1.0)])
	if ffb:
		b.append(["FFB", absf(t.ffb), VERMELHO if t.ffb_sat else AMARELO])
	for i in b.size():
		var y := 28.0 + i * 16.0
		_txt(o + Vector2(194, y + 9), b[i][0], 11, FRACO, 40)
		_barra(Rect2(o + Vector2(232, y), Vector2(66, 9)), b[i][1], b[i][2])
	for i in 2:
		if t.get(["abs", "tc"][i], false):
			_placa(Rect2(o + Vector2(194 + i * 48, 92), Vector2(40, 17)), AMARELO, 4.0)
			_txt(o + Vector2(196 + i * 48, 105), ["ABS", "TC"][i], 13, Color(0.05, 0.05, 0.07), 40, HORIZONTAL_ALIGNMENT_CENTER, forte)

# Tanque e pneus: borracha que resta e temperatura (azul frio, verde no ponto, vermelho quente).
func _consumo() -> void:
	if not t.has("fuel"):
		return
	var o := Vector2(24, size.y - 122)
	_placa(Rect2(o, Vector2(250, 98)), FUNDO, 12.0)
	var voltas_t: float = t.fuel / por_volta if por_volta > 0.0 else 0.0
	var pouco := por_volta > 0.0 and voltas_t < 2.0
	_txt(o + Vector2(20, 20), "COMBUSTÍVEL", 11, FRACO)
	_txt(o + Vector2(18, 45), "%.1f L" % t.fuel, 23, VERMELHO if pouco else CLARO, 110, HORIZONTAL_ALIGNMENT_LEFT, forte)
	_barra(Rect2(o + Vector2(16, 54), Vector2(104, 7)), t.fuel / t.fuel_max, VERMELHO if pouco else AMARELO)
	_txt(o + Vector2(14, 82), "%.1f voltas, %.2f L/volta" % [voltas_t, por_volta] if por_volta > 0.0 else "", 11, FRACO, 124)
	for i in 4:
		var p := o + Vector2(146 + (i % 2) * 54, 9 + (i / 2) * 42)
		var x: float = (t.tyres[i * 3 + 1] - t.tyre_good) / 35.0
		var c := VERDE.lerp(VERMELHO if x > 0.0 else Color(0.25, 0.5, 1.0), clampf(absf(x) - 0.25, 0.0, 1.0))
		var resta: float = clampf(1.0 - t.tyres[i * 3], 0.0, 1.0)
		draw_rect(Rect2(p, Vector2(14, 36)), Color(1, 1, 1, 0.13))
		draw_rect(Rect2(p + Vector2(0, 36.0 * (1.0 - resta)), Vector2(14, 36.0 * resta)), c)
		_txt(p + Vector2(18, 24), "%d" % roundi(resta * 100.0), 14, CLARO, 34, HORIZONTAL_ALIGNMENT_LEFT, forte)
