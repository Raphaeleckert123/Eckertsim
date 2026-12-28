extends Control
# Tela, leds e botoes do volante da IndyCar (Cosworth CCW Mk3) numa textura so.
# Leiaute de tools/blender/volante.py: tela em cima, uma fila de leds, uma fila de botoes.
# So aparece o que a fisica calcula: sem combustivel nem temperatura de pneu inventados.
var tele := {}
var kmh := false

const W := 1066.0
const H := 623.0
const CEL := 40.0
const BOT := 88.0
const PASSO := 10.0 # metros entre as passagens guardadas para o delta
const CIANO := Color(0.35, 0.85, 1.0)
const VERDE := Color(0.15, 0.9, 0.35)
const AMARELO := Color(1.0, 0.85, 0.1)
const VERMELHO := Color(1.0, 0.16, 0.1)
const AZUL := Color(0.15, 0.4, 1.0)
const ROXO := Color(0.62, 0.3, 1.0)
const BOTOES := [["R", Color(0.2, 0.45, 1.0)], ["DRK", Color(1.0, 0.85, 0.2)], ["WJ-", Color(0.1, 0.75, 0.7)], ["PLC", Color(0.2, 0.85, 1.0)],
	["-", Color(0.62, 0.35, 1.0)], ["HYB", Color(0.15, 0.85, 0.35)], ["UP", Color(1.0, 0.55, 0.15)], ["RAD", Color(0.5, 0.75, 1.0)],
	["WJ+", Color(0.5, 0.75, 1.0)], ["NEU", Color(0.2, 0.45, 1.0)], ["+", Color(0.62, 0.35, 1.0)], ["OT", Color(1.0, 0.2, 0.15)]]
const ANEIS := [Color(0.62, 0.3, 1.0), Color(1.0, 0.2, 0.15), Color(0.2, 0.6, 1.0), Color(0.15, 0.9, 0.35)]

var relogio := 0.0
var bateria := -1.0
var fluxo := 0.0 # fracao da bateria por segundo: positivo recarrega, negativo entrega
var volta := -1
var agora := PackedFloat32Array()
var melhor := PackedFloat32Array()
var delta := NAN

func feed(n: Dictionary, dt: float) -> void:
	relogio += dt
	if bateria >= 0.0 and dt > 0.0:
		fluxo = lerpf(fluxo, (n.battery - bateria) / dt, 0.15)
	bateria = n.battery
	if n.laps != volta:
		if n.laps > volta and volta >= 0 and n.last > 0.0 and n.last == n.best:
			melhor = agora.duplicate()
		volta = n.laps
		agora.fill(-1.0)
		delta = NAN
	var i := int(maxf(n.s, 0.0) / PASSO)
	if i >= agora.size():
		var antes := agora.size()
		agora.resize(i + 1)
		for k in range(antes, i + 1):
			agora[k] = -1.0
	if agora[i] < 0.0:
		agora[i] = n.lap
		delta = n.lap - melhor[i] if n.valid and i < melhor.size() and melhor[i] >= 0.0 else NAN
	tele = n
	queue_redraw()

func texto(x: float, y: float, w: float, s: String, tam: int, c: Color, al := HORIZONTAL_ALIGNMENT_CENTER) -> void:
	draw_string(ThemeDB.fallback_font, Vector2(x, y), s, al, w, tam, c)

func quadro(x: float, y: float, w: float, h: float, nome: String, valor: String, c: Color, fundo := Color(0.02, 0.03, 0.05), tam := 60) -> void:
	draw_rect(Rect2(x, y, w, h), fundo)
	draw_rect(Rect2(x, y, w, 34), c * Color(0.55, 0.55, 0.55))
	draw_rect(Rect2(x, y, w, h), c, false, 3.0)
	texto(x, y + 27, w, nome, 26, Color.WHITE)
	texto(x, y + 34 + (h - 34) * 0.5 + tam * 0.36, w, valor, tam, Color.WHITE)

func tempo(t: float) -> String:
	if t <= 0.0:
		return "--.---"
	return "%.3f" % t if t < 60.0 else "%d:%06.3f" % [int(t / 60.0), fmod(t, 60.0)]

func _draw() -> void:
	draw_rect(Rect2(0, 0, W, 752), Color.BLACK)
	if tele.is_empty():
		return
	var f: float = tele.rpm / tele.rpm_max
	var g: int = tele.gear
	# --- tela
	texto(383, 250, 300, "N" if g == 0 else ("R" if g < 0 else str(g)), 300, AMARELO)
	texto(383, 372, 300, "%d" % roundi(tele.speed * (3.6 if kmh else 2.23694)), 112, Color.WHITE)
	texto(383, 408, 300, "km/h" if kmh else "mph", 30, CIANO)
	quadro(18, 16, 350, 122, "ÚLTIMA", tempo(tele.last), VERDE)
	quadro(18, 150, 350, 122, "MELHOR", tempo(tele.best), ROXO)
	quadro(18, 284, 350, 122, "VOLTA %d" % (tele.laps + 1), tempo(tele.lap), CIANO if tele.valid else AMARELO)
	var tem := not is_nan(delta)
	quadro(698, 16, 350, 122, "DELTA", "%+.2f" % delta if tem else "--.--", CIANO, Color(0.02, 0.03, 0.05) if not tem else (Color(0.0, 0.35, 0.1) if delta <= 0.0 else Color(0.45, 0.03, 0.02)))
	if tele.hybrid:
		var modo := "RECARREGA" if fluxo > 0.01 else ("ENTREGA" if fluxo < -0.01 else "HÍBRIDO")
		quadro(698, 150, 350, 122, modo, "%d %%" % roundi(tele.battery * 100.0), VERMELHO if fluxo > 0.01 else VERDE)
	quadro(698, 284, 350, 122, "RPM", "%d" % (roundi(tele.rpm / 10.0) * 10), CIANO)
	draw_rect(Rect2(18, 420, W - 36, 24), Color(0.06, 0.07, 0.09))
	draw_rect(Rect2(18, 420, (W - 36) * clampf(f, 0.0, 1.0), 24), VERDE if f < 0.92 else (AMARELO if f < 0.97 else VERMELHO))
	var w: PackedFloat32Array = tele.wheels
	for i in 4: # carga em cada pneu; a cor e quanto ele escorrega
		var r := Rect2(18 + (i % 2) * 180, 458 + (i / 2) * 78, 170, 70)
		var e := clampf(absf(w[i * 5 + 3]), 0.0, 1.5)
		draw_rect(r, Color(0.03, 0.05, 0.08).lerp(Color(0.6, 0.35, 0.0), clampf(e, 0.0, 1.0)).lerp(Color(0.7, 0.05, 0.03), clampf(e * 2.0 - 2.0, 0.0, 1.0)))
		draw_rect(r, Color(0.35, 0.4, 0.45), false, 2.0)
		texto(r.position.x, r.position.y + 50, 170, "%.1f kN" % (w[i * 5 + 2] / 1000.0), 42, Color.WHITE)
	for k in 2:
		var y := 458.0 + k * 78.0
		var v: float = clampf(tele.throttle if k == 0 else tele.brake, 0.0, 1.0)
		texto(398, y + 48, 130, "ACEL" if k == 0 else "FREIO", 34, CIANO, HORIZONTAL_ALIGNMENT_LEFT)
		draw_rect(Rect2(528, y, 520, 70), Color(0.06, 0.07, 0.09))
		draw_rect(Rect2(528, y, 520 * v, 70), VERDE if k == 0 else VERMELHO)
	# --- dez leds de troca: verde, amarelo, vermelho; na hora de trocar pisca tudo azul
	var troca: bool = f > (0.975 if g < 6 else 0.995)
	var acesos := int(clampf((f - 0.84) / 0.13, 0.0, 1.0) * 10.0)
	for i in 10:
		var c := VERDE if i < 3 else (AMARELO if i < 6 else VERMELHO)
		if troca:
			c = AZUL if fmod(relogio, 0.1) < 0.06 else Color.BLACK
		elif i >= acesos:
			c = c * 0.04
		led(i, c)
	var fora := w[4] + w[9] + w[14] + w[19] > 0.0
	for i in 3:
		led(10 + i, (VERMELHO if fluxo > 0.01 else VERDE) if tele.hybrid and absf(fluxo) > 0.01 else VERDE * 0.04)
		led(13 + i, AMARELO if fora or tele.hit > 0.0 else AMARELO * 0.04)
	for i in 4:
		led(16 + i, ANEIS[i] * 0.55)
	for i in 8: # barra de carga nas laterais do cockpit
		led(20 + i, (VERMELHO if i < 2 else (AMARELO if i < 4 else VERDE)) * (1.0 if tele.battery * 8.0 > i + 0.5 else 0.04))
	# --- doze botoes iluminados
	for i in 12:
		var c: Color = BOTOES[i][1]
		var o := Vector2(i * BOT, H + 41)
		var forte := 1.0 if i == 5 and fluxo < -0.01 else 0.62
		draw_rect(Rect2(o, Vector2(BOT, BOT)), c * 0.30)
		draw_circle(o + Vector2(BOT, BOT) * 0.5, 33.0, c * forte)
		texto(o.x, o.y + 55, BOT, BOTOES[i][0], 32 if BOTOES[i][0].length() > 1 else 46, Color.WHITE)

func led(i: int, c: Color) -> void:
	draw_rect(Rect2(i * CEL, H + 3, CEL, 37), Color(c.r, c.g, c.b))
