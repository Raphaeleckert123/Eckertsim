extends Node
# Spotter: avisa quem esta ao lado, bandeiras e perigos. A voz e a do Windows (portugues, se instalada); o texto aparece sempre na tela.
const PERTO := 5.8          # m entre os centros: ja ha sobreposicao
const LARGA := 7.4          # m: so libera depois daqui, para nao ficar repetindo
var main: Node3D
var voz := ""
var volume := 80
var ligado := true
var texto := ""
var some := 0.0
var dito: Array[String] = [] # historico, usado pelo teste
var _lado := [false, false]  # esquerda, direita
var _solta := [0.0, 0.0]
var _ultimo := {}            # assunto -> hora do ultimo aviso
var _t := 0.0
var _livre_em := 0.0
var _fase := -1
var _passo := -1
var _volta := -1
var _pos := -1
var _fim := false

func _ready() -> void:
	if AudioServer.get_driver_name() == "Dummy" or not DisplayServer.has_feature(DisplayServer.FEATURE_TEXT_TO_SPEECH):
		return               # gravacao e testes: nada sai na caixa de som
	var v := DisplayServer.tts_get_voices_for_language("pt")
	if not v.is_empty():
		voz = v[0]

func _exit_tree() -> void:
	if voz != "":
		DisplayServer.tts_stop()

# urgente: corta o que estiver sendo dito. espera: segundos sem repetir o mesmo assunto.
func fala(assunto: String, s: String, urgente := false, espera := 2.0) -> void:
	if not ligado or _t - float(_ultimo.get(assunto, -99.0)) < espera:
		return
	if not urgente and _t < _livre_em:
		return
	_ultimo[assunto] = _t
	_livre_em = _t + 0.5 + s.length() * 0.05
	texto = s
	some = 2.5
	dito.append(s)
	if dito.size() > 200:
		dito.pop_front()
	if voz != "" and volume > 0:
		DisplayServer.tts_speak(s, voz, volume, 1.0, 1.45, 0, urgente)

func atualiza(dt: float, race: PackedFloat32Array, info: Dictionary, tele: Dictionary) -> void:
	_t += dt
	some -= dt
	if some < 0.0:
		texto = ""
	const RS := 29
	var n := race.size() / RS
	if n < 2 or not info.get("on", false):
		return
	var oval: bool = main.track == "ims"
	var L: float = main.sim.track_length()
	var s0 := race[25]
	var lat0 := race[26]
	var v0 := race[24]
	var perto := [1e9, 1e9]
	var parado := 1e9
	var parado_lat := 0.0
	var chega := 1e9
	for i in range(1, n):
		var o := i * RS
		var ds := wrapf(race[o + 25] - s0, -L * 0.5, L * 0.5)
		var dl := race[o + 26] - lat0
		if absf(dl) > 14.0:
			continue         # box e areas de escape
		if absf(dl) > 0.9:
			var k := 0 if dl > 0.0 else 1
			perto[k] = minf(perto[k], absf(ds))
		var dv := race[o + 24] - v0
		if ds < -7.5 and ds > -45.0 and dv > 3.0 and -ds / dv < 2.2:
			chega = minf(chega, -ds)
		if ds > 15.0 and ds < 60.0 + 3.0 * v0 and race[o + 24] < 6.0 and v0 > 25.0 and ds < parado:
			parado = ds
			parado_lat = race[o + 26]
	_bandeira(info, race, L, oval)
	if info.over or v0 < 8.0:
		_lado = [false, false]
		return
	var antes := _lado.duplicate()
	for k in 2:
		if perto[k] < PERTO:
			_lado[k] = true
			_solta[k] = 0.0
		elif perto[k] > LARGA:
			_solta[k] += dt
			if _solta[k] > 0.25:
				_lado[k] = false
	var nome := ["por dentro", "por fora"] if oval else ["à esquerda", "à direita"]
	if _lado != antes:
		if _lado[0] and _lado[1]:
			fala("lado", "Três lado a lado, você no meio", true, 0.0)
		elif _lado[0] or _lado[1]:
			var k := 0 if _lado[0] else 1
			if antes[0] and antes[1]:
				fala("lado", "Livre " + nome[1 - k] + ", ainda " + nome[k], true, 0.0)
			else:
				fala("lado", "Carro " + nome[k], true, 0.0)
		else:
			fala("lado", "Livre", true, 0.0)
	elif _lado[0] or _lado[1]:
		fala("lado", "Ainda no meio" if _lado[0] and _lado[1] else "Ainda " + nome[0 if _lado[0] else 1], false, 3.0)
	if parado < 1e8 and info.phase == 1:
		fala("parado", "Carro parado à frente, " + ("à esquerda" if parado_lat > lat0 + 0.5 else "à direita" if parado_lat < lat0 - 0.5 else "na sua linha"), true, 5.0)
	elif chega < 1e8 and info.phase == 1 and not _lado[0] and not _lado[1]:
		fala("chega", "Carro chegando atrás", false, 7.0)
	if info.phase == 2 and info.step < 2 and tele.has("tyres"):
		var frio := 1e9
		for i in 4:
			frio = minf(frio, tele.tyres[i * 3 + 1])
		if frio < float(tele.tyre_good) - 15.0:
			fala("pneu", "Pneu frio, serpenteia para aquecer", false, 25.0)

func _bandeira(info: Dictionary, race: PackedFloat32Array, L: float, oval: bool) -> void:
	var volta := maxi(int(floor(race[28] / L)) + 1, 0)
	var pos := int(race[27]) + 1
	if _fase < 0:
		_fase = info.phase
		_passo = info.step
		_volta = volta
		_pos = pos
		return
	if info.over and not _fim:
		_fim = true
		fala("fim", "Bandeira quadriculada. Você chegou em %d" % pos, true, 0.0)
		return
	if info.phase != _fase:
		if info.phase == 1:
			fala("fase", "Verde, verde, verde!", true, 0.0)
		elif info.phase == 2:
			var d := fposmod(float(info.inc_s) - race[25], L)
			fala("fase", "Amarela, amarela! " + ("Acidente a %d metros" % (int(d / 50.0) * 50) if info.inc_s >= 0.0 and d > 50.0 and d < 900.0 else "Tira o pé"), true, 0.0)
		_fase = info.phase
		_passo = info.step
	elif info.phase == 2 and info.step != _passo:
		_passo = info.step
		fala("passo", "Box aberto" if _passo == 1 else "Relargada nesta volta, fique pronto", true, 0.0)
	if volta > _volta and info.phase == 1 and volta > 1:
		if _t < _livre_em:
			return           # ainda falando: o aviso da volta espera a vez
		if info.laps > 0 and volta == info.laps:
			fala("volta", "Última volta. Posição %d" % pos, false, 0.0)
		elif pos != _pos or volta % 5 == 0:
			fala("volta", "Posição %d" % pos + (", faltam %d voltas" % (info.laps - volta + 1) if info.laps > 0 else ""), false, 0.0)
		_pos = pos
	_volta = volta
