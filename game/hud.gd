extends Control
# HUD desenhado: velocidade, marcha, luzes de giro, tempos, hibrido, pedais e FFB.
var t := {}
var ffb := false
var note := ""
var kmh := false
var tower := []          # corrida: [numero, cor, e o jogador?] por ordem
var flag := ""
var lap := 0           # corrida: volta atual (0 = apresentacao)
var por_volta := 0.0   # litros por volta, medidos
var voltas := 0        # total de voltas da prova (0 = sem fim)
var dica := ""
var aviso := ""
var spotter := ""      # o que o spotter esta dizendo
var limpo := false
var avaria := ""       # dano mais grave do carro do jogador
var cartela := ""       # trailer: legenda grande
var escuro := 0.0
var font: Font

func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	font = ThemeDB.fallback_font

func show_data(d: Dictionary, ffb_on: bool) -> void:
	t = d
	ffb = ffb_on
	queue_redraw()

static func clock(v: float) -> String:
	return "--:--.---" if v <= 0.0 else "%d:%06.3f" % [int(v / 60.0), fmod(v, 60.0)]

func _txt(p: Vector2, s: String, size_: int, c := Color.WHITE, w := 200.0, al := HORIZONTAL_ALIGNMENT_LEFT) -> void:
	draw_string(font, p + Vector2(1.5, 1.5), s, al, w, size_, Color(0, 0, 0, 0.6))
	draw_string(font, p, s, al, w, size_, c)

func _bar(r: Rect2, v: float, c: Color) -> void:
	draw_rect(r, Color(1, 1, 1, 0.12))
	var h := r.size.y * clampf(v, 0.0, 1.0)
	draw_rect(Rect2(r.position + Vector2(0, r.size.y - h), Vector2(r.size.x, h)), c)

func _draw() -> void:
	if escuro > 0.0:
		draw_rect(Rect2(Vector2.ZERO, size), Color(0, 0, 0, escuro))
	if cartela != "":
		_txt(Vector2(0, size.y * (0.5 if escuro > 0.9 else 0.9)), cartela, 52 if escuro > 0.9 else 30, Color.WHITE, size.x, HORIZONTAL_ALIGNMENT_CENTER)
	if t.is_empty() or limpo:
		return
	if dica != "":
		_txt(Vector2(0, 88), dica, 20, Color.WHITE, size.x, HORIZONTAL_ALIGNMENT_CENTER)
	if aviso != "":
		_txt(Vector2(0, size.y - 40), aviso, 22, Color(1.0, 0.9, 0.5), size.x, HORIZONTAL_ALIGNMENT_CENTER)
	if avaria != "":
		_txt(Vector2(0, 116), avaria + ": vá ao box", 20, Color(1.0, 0.45, 0.3), size.x, HORIZONTAL_ALIGNMENT_CENTER)
	if spotter != "":
		_txt(Vector2(0, 150), "Spotter: " + spotter, 26, Color(0.55, 0.95, 1.0), size.x, HORIZONTAL_ALIGNMENT_CENTER)
	if note != "":
		_txt(Vector2(0, 40), note, 18, Color.WHITE, size.x, HORIZONTAL_ALIGNMENT_CENTER)
	var o := Vector2(size.x - 330, size.y - 170)
	draw_rect(Rect2(o, Vector2(306, 146)), Color(0.02, 0.03, 0.05, 0.62))
	var q: float = clampf((t.rpm / t.rpm_max - 0.79) / 0.19, 0.0, 1.0)
	for i in 10:
		var on := q * 10.0 > i
		var c := Color(0.2, 0.9, 0.3) if i < 4 else Color(1.0, 0.75, 0.1) if i < 7 else Color(1.0, 0.15, 0.1)
		if t.rpm > t.rpm_max * 0.98:
			c = Color(0.25, 0.5, 1.0)
		draw_circle(o + Vector2(22 + i * 29, 18), 8, c if on else Color(1, 1, 1, 0.1))
	_txt(o + Vector2(14, 104), "N" if t.gear == 0 else "R" if t.gear < 0 else str(t.gear), 72, Color.WHITE, 60, HORIZONTAL_ALIGNMENT_CENTER)
	_txt(o + Vector2(84, 80), "%d" % (t.speed * (3.6 if kmh else 2.23694)), 44, Color.WHITE, 90, HORIZONTAL_ALIGNMENT_RIGHT)
	_txt(o + Vector2(180, 80), "km/h" if kmh else "mph", 16, Color(1, 1, 1, 0.7))
	_txt(o + Vector2(84, 104), ("%d mph" % (t.speed * 2.23694) if kmh else "%d km/h" % (t.speed * 3.6)), 16, Color(1, 1, 1, 0.7), 90, HORIZONTAL_ALIGNMENT_RIGHT)
	_txt(o + Vector2(84, 130), "%d rpm" % t.rpm, 16, Color(1, 1, 1, 0.7), 90, HORIZONTAL_ALIGNMENT_RIGHT)
	if t.get("abs", false):
		_txt(o + Vector2(268, 62), "ABS", 14, Color(1.0, 0.75, 0.1))
	if t.get("tc", false):
		_txt(o + Vector2(268, 82), "TC", 14, Color(1.0, 0.75, 0.1))
	_bar(Rect2(o + Vector2(226, 42), Vector2(14, 90)), t.throttle, Color(0.25, 0.85, 0.35))
	_bar(Rect2(o + Vector2(246, 42), Vector2(14, 90)), t.brake, Color(0.95, 0.2, 0.15))
	if t.hybrid:
		_bar(Rect2(o + Vector2(266, 42), Vector2(14, 90)), t.battery, Color(0.2, 0.7, 1.0))
	if ffb:
		_bar(Rect2(o + Vector2(286, 42), Vector2(10, 90)), abs(t.ffb), Color(1.0, 0.2, 0.15) if t.ffb_sat else Color(1.0, 0.8, 0.2))
	_consumo(t)
	if flag != "":
		var fc := Color(0.1, 0.65, 0.2) if flag.begins_with("BANDEIRA V") else Color(0.92, 0.92, 0.92) if flag.begins_with("QUAD") else Color(0.95, 0.75, 0.05)
		draw_rect(Rect2(Vector2(size.x / 2 - 190, 22), Vector2(380, 40)), fc)
		draw_string(font, Vector2(size.x / 2 - 190, 50), flag, HORIZONTAL_ALIGNMENT_CENTER, 380, 22, Color.BLACK)
	if not tower.is_empty():
		var n := mini(tower.size(), 16)
		draw_rect(Rect2(Vector2(24, 24), Vector2(126, 12 + n * 26)), Color(0.02, 0.03, 0.05, 0.68))
		for i in n:
			var e: Array = tower[i]
			var y := 32.0 + i * 26.0
			if e[2]:
				draw_rect(Rect2(Vector2(24, y - 2), Vector2(126, 26)), Color(0.9, 0.35, 0.05, 0.85))
			_txt(Vector2(28, y + 18), str(i + 1), 17, Color.WHITE, 28, HORIZONTAL_ALIGNMENT_RIGHT)
			draw_rect(Rect2(Vector2(66, y + 3), Vector2(8, 17)), e[1])
			_txt(Vector2(84, y + 18), ("#" + e[0]) if str(e[0]).is_valid_int() else str(e[0]).left(9), 17 if str(e[0]).is_valid_int() else 13)
		if lap > 0:
			var y0 := 44.0 + n * 26.0
			draw_rect(Rect2(Vector2(24, y0), Vector2(190, 84)), Color(0.02, 0.03, 0.05, 0.68))
			_txt(Vector2(36, y0 + 24), "Volta %d" % lap + (" de %d" % voltas if voltas > 0 else ""), 19)
			_txt(Vector2(36, y0 + 48), "Atual   " + clock(t.lap), 17)
			_txt(Vector2(36, y0 + 72), "Última  " + clock(t.last if lap > 1 else 0.0), 17, Color(0.7, 0.9, 1.0))
		return
	draw_rect(Rect2(Vector2(24, 24), Vector2(236, 112)), Color(0.02, 0.03, 0.05, 0.62))
	_txt(Vector2(38, 52), "Volta %d" % (t.laps + 1), 18)
	_txt(Vector2(38, 78), "Atual   " + clock(t.lap), 18, Color.WHITE if t.valid else Color(1, 0.55, 0.4))
	_txt(Vector2(38, 102), "Última  " + clock(t.last), 18, Color(1, 1, 1, 0.8))
	_txt(Vector2(38, 126), "Melhor  " + clock(t.best), 18, Color(0.7, 0.9, 1.0))

# Tanque e pneus: borracha que resta e temperatura (azul frio, verde no ponto, vermelho quente).
func _consumo(t: Dictionary) -> void:
	if not t.has("fuel"):
		return
	var o := Vector2(24, size.y - 132)
	draw_rect(Rect2(o, Vector2(262, 108)), Color(0.02, 0.03, 0.05, 0.62))
	var voltas_t: float = t.fuel / por_volta if por_volta > 0.0 else 0.0
	_txt(o + Vector2(12, 26), "%.1f L" % t.fuel, 20, Color(1, 0.35, 0.25) if por_volta > 0.0 and voltas_t < 2.0 else Color.WHITE)
	_txt(o + Vector2(12, 48), "%.1f voltas" % voltas_t if por_volta > 0.0 else "tanque", 15, Color(1, 1, 1, 0.75))
	draw_rect(Rect2(o + Vector2(12, 58), Vector2(104, 8)), Color(1, 1, 1, 0.14))
	draw_rect(Rect2(o + Vector2(12, 58), Vector2(104.0 * t.fuel / t.fuel_max, 8)), Color(1.0, 0.75, 0.15))
	_txt(o + Vector2(12, 92), "%.2f L/volta" % por_volta if por_volta > 0.0 else "", 14, Color(1, 1, 1, 0.6))
	for i in 4:
		var p := o + Vector2(138 + (i % 2) * 60, 10 + (i / 2) * 48)
		var x: float = (t.tyres[i * 3 + 1] - t.tyre_good) / 35.0
		var c := Color(0.2, 0.85, 0.35).lerp(Color(1.0, 0.2, 0.1) if x > 0.0 else Color(0.25, 0.5, 1.0), clampf(absf(x) - 0.25, 0.0, 1.0))
		var resta: float = clampf(1.0 - t.tyres[i * 3], 0.0, 1.0)
		draw_rect(Rect2(p, Vector2(16, 40)), Color(1, 1, 1, 0.14))
		draw_rect(Rect2(p + Vector2(0, 40.0 * (1.0 - resta)), Vector2(16, 40.0 * resta)), c)
		_txt(p + Vector2(20, 26), "%d%%" % roundi(resta * 100.0), 14)
