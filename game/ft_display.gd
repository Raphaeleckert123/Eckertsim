extends Control
# Painel do MC40, no formato da FuelTech FT700: 12 leds de troca em cima, 4 de cada lado, tela de 7 polegadas.
# Embaixo da tela, na mesma textura, os leds e os botoes do volante (tools/blender/volante_lotse.py).
# So aparece o que a fisica calcula.
const TAM := Vector2i(1066, 860)
const FACE := Rect2(0, 0, 1066, 672)
const TELA := Rect2(142, 128, 782, 440)
const LARANJA := Color(1.0, 0.42, 0.05)
const VERDE := Color(0.15, 0.9, 0.35)
const AMARELO := Color(1.0, 0.85, 0.1)
const VERMELHO := Color(1.0, 0.13, 0.08)
const AZUL := Color(0.15, 0.4, 1.0)
const CINZA := Color(0.55, 0.58, 0.62)
const BOTOES := [["N", Color(0.05, 0.55, 0.2)], ["PIT", Color(0.85, 0.08, 0.06)], ["TC-", Color(0.9, 0.75, 0.1)], ["TC+", Color(0.9, 0.75, 0.1)],
	["FAR", Color(0.12, 0.25, 0.8)], ["OK", Color(0.12, 0.25, 0.8)], ["MARK", Color(0.1, 0.1, 0.11)], ["RAD", Color(0.75, 0.76, 0.78)]]
var tele := {}
var kmh := true
var relogio := 0.0
var lento := 0.0
var rpm_txt := 0

func feed(n: Dictionary, dt: float) -> void:
	relogio += dt
	lento += dt
	tele = n
	if lento > 0.08: # numero grande muda 12 vezes por segundo, para dar para ler
		lento = 0.0
		rpm_txt = roundi(n.rpm / 10.0) * 10
	queue_redraw()

func texto(x: float, y: float, w: float, s: String, tam: int, c: Color, al := HORIZONTAL_ALIGNMENT_CENTER) -> void:
	draw_string(ThemeDB.fallback_font, Vector2(x, y), s, al, w, tam, c)

func tempo(t: float) -> String:
	return "--:--.---" if t <= 0.0 else "%d:%06.3f" % [int(t / 60.0), fmod(t, 60.0)]

func bloco(x: float, y: float, w: float, h: float, nome: String, valor: String, c := Color.WHITE, tam := 46) -> void:
	draw_rect(Rect2(x, y, w, h), Color(0.045, 0.05, 0.06))
	draw_rect(Rect2(x, y, 5, h), LARANJA)
	texto(x + 14, y + 26, w - 20, nome, 22, CINZA, HORIZONTAL_ALIGNMENT_LEFT)
	texto(x + 8, y + h - 14, w - 18, valor, tam, c, HORIZONTAL_ALIGNMENT_RIGHT)

func led(p: Vector2, r: float, c: Color, aceso: bool) -> void:
	draw_circle(p, r + 5.0, Color(0.0, 0.0, 0.0))
	draw_circle(p, r, c if aceso else Color(c.r, c.g, c.b) * 0.09 + Color(0.03, 0.03, 0.03))
	if aceso:
		draw_circle(p, r * 0.5, c.lerp(Color.WHITE, 0.55))

func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO, Vector2(TAM)), Color.BLACK)
	draw_rect(FACE, Color(0.022, 0.023, 0.026))
	draw_rect(TELA.grow(8), Color(0.0, 0.0, 0.0))
	if tele.is_empty():
		return
	var f: float = tele.rpm / tele.rpm_max
	var g: int = tele.gear
	var troca := f > (0.975 if g < 6 else 0.995)
	var pisca := fmod(relogio, 0.1) < 0.06
	var x := TELA.position.x
	var y := TELA.position.y
	# --- barra de giro
	var corte: float = tele.rpm_max
	draw_rect(Rect2(x + 10, y + 34, 762, 54), Color(0.07, 0.075, 0.085))
	for i in 60:
		var q := (i + 0.5) / 60.0
		if q <= f:
			draw_rect(Rect2(x + 10 + i * 12.7, y + 34, 10.5, 54), VERDE if q < 0.78 else (AMARELO if q < 0.92 else VERMELHO))
	for k in range(0, int(corte / 1000.0) + 1):
		var px := x + 10 + 762.0 * k * 1000.0 / corte
		draw_line(Vector2(px, y + 26), Vector2(px, y + 34), CINZA, 2.0)
		texto(px - 20, y + 24, 40, str(k), 22, CINZA)
	# --- centro: marcha, velocidade, giro
	draw_rect(Rect2(x + 266, y + 98, 250, 332), VERMELHO if troca and pisca else Color(0.03, 0.034, 0.042))
	texto(x + 266, y + 288, 250, "N" if g == 0 else ("R" if g < 0 else str(g)), 230, Color.WHITE)
	texto(x + 266, y + 372, 250, "%d" % roundi(tele.speed * (3.6 if kmh else 2.23694)), 84, LARANJA)
	texto(x + 266, y + 416, 250, "km/h" if kmh else "mph", 26, CINZA)
	# --- esquerda: motor
	bloco(x + 10, y + 98, 248, 80, "RPM", str(rpm_txt), VERMELHO if f > 0.95 else Color.WHITE, 54)
	bloco(x + 10, y + 182, 122, 80, "TPS %", "%d" % roundi(clampf(tele.throttle, 0.0, 1.0) * 100.0))
	bloco(x + 136, y + 182, 122, 80, "FREIO %", "%d" % roundi(clampf(tele.brake, 0.0, 1.0) * 100.0))
	var nivel := func(k): return "OFF" if tele.get(k, 0) == 0 else str(tele[k])
	bloco(x + 10, y + 266, 122, 80, "ABS", nivel.call("n_abs"), AMARELO if tele.get("abs", false) else Color.WHITE)
	bloco(x + 136, y + 266, 122, 80, "TC", nivel.call("n_tc"), AMARELO if tele.get("tc", false) else Color.WHITE)
	if tele.has("fuel"):
		bloco(x + 10, y + 350, 248, 80, "COMBUSTÍVEL L", "%.1f" % tele.fuel)
	# --- direita: tempos
	bloco(x + 524, y + 98, 248, 80, "VOLTA %d" % (tele.laps + 1), tempo(tele.lap), Color.WHITE if tele.valid else AMARELO, 42)
	bloco(x + 524, y + 182, 248, 80, "ÚLTIMA", tempo(tele.last), Color.WHITE, 42)
	bloco(x + 524, y + 266, 248, 80, "MELHOR", tempo(tele.best), VERDE, 42)
	var w: PackedFloat32Array = tele.wheels
	draw_rect(Rect2(x + 524, y + 350, 248, 80), Color(0.045, 0.05, 0.06))
	draw_rect(Rect2(x + 524, y + 350, 5, 80), LARANJA)
	texto(x + 538, y + 376, 100, "PNEUS", 22, CINZA, HORIZONTAL_ALIGNMENT_LEFT)
	for i in 4: # cor = quanto cada pneu escorrega
		var e := clampf(absf(w[i * 5 + 3]), 0.0, 1.5)
		draw_rect(Rect2(x + 650 + (i % 2) * 58, y + 356 + (i / 2) * 36, 50, 32), VERDE.darkened(0.45).lerp(AMARELO, clampf(e, 0.0, 1.0)).lerp(VERMELHO, clampf(e * 2.0 - 2.0, 0.0, 1.0)))
	# --- leds do painel: 12 em cima, 4 de cada lado
	var n := int(clampf((f - 0.78) / 0.18, 0.0, 1.0) * 12.0)
	for i in 12:
		var c := VERDE if i < 4 else (AMARELO if i < 8 else VERMELHO)
		led(Vector2(203 + i * 60, 72), 17.0, AZUL if troca else c, pisca if troca else i < n)
	var sinais := [tele.hit > 0.0, tele.brake > 0.05, w[3] > 1.0 or w[8] > 1.0, w[13] > 1.0 or w[18] > 1.0]
	for i in 4:
		for lado in 2:
			led(Vector2(70 if lado == 0 else 996, 190 + i * 104), 15.0, [VERMELHO, AZUL, AMARELO, AMARELO][i], sinais[i])
	# --- volante: 15 leds e 8 botoes
	n = int(clampf((f - 0.78) / 0.18, 0.0, 1.0) * 15.0)
	for i in 15:
		var c := VERDE if i < 5 else (AMARELO if i < 10 else VERMELHO)
		var on := pisca if troca else i < n
		draw_rect(Rect2(i * 50, 680, 50, 32), (AZUL if troca else c) if on else c * 0.10)
	for i in 8:
		var c: Color = BOTOES[i][1]
		var o := Vector2(i * 133, 718)
		draw_rect(Rect2(o, Vector2(133, 133)), c * 0.62)
		var s: String = BOTOES[i][0]
		texto(o.x, o.y + 66 + (30 if s.length() == 1 else 16), 133, s, 84 if s.length() == 1 else 44, Color.BLACK if c.v > 0.72 and c.s < 0.95 and i != 1 and i < 4 or i == 7 else Color.WHITE)
