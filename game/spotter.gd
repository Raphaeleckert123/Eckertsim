extends Node
# Spotter: avisa quem esta ao lado, bandeiras e perigos. A voz e a do Windows (portugues, se instalada); o texto aparece sempre na tela.
const PERTO := 5.8          # m entre os centros: ja ha sobreposicao
const LARGA := 7.4          # m: so libera depois daqui, para nao ficar repetindo
var main: Node3D
var voz := ""
var pasta := ""              # frases gravadas neste PC com a voz do Windows
var toca := AudioStreamPlayer.new()
var fila: Array[String] = []
var frases := {}
var gera := 0                # processo que grava as frases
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
	_radio()
	if AudioServer.get_driver_name() == "Dummy" or not DisplayServer.has_feature(DisplayServer.FEATURE_TEXT_TO_SPEECH):
		return               # gravacao e testes: nada sai na caixa de som
	var v := DisplayServer.tts_get_voices_for_language("pt")
	if not v.is_empty():
		voz = v[0]
	_grava_frases([])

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
	if volume <= 0:
		return
	var p := _partes(s)
	if p.all(func(x): return FileAccess.file_exists(_arq(x))):
		if urgente:
			toca.stop()
			fila.clear()
		fila.append_array(p)
	elif voz != "":
		DisplayServer.tts_speak(s, voz, mini(volume, 100), 1.0, 1.45, 0, urgente)
		_grava_frases(p)

# Canal de radio proprio: corta grave e agudo, comprime e sobe. O motor baixa enquanto ele fala.
func _radio() -> void:
	if AudioServer.get_bus_index("Radio") < 0:
		AudioServer.add_bus()
		var b := AudioServer.bus_count - 1
		AudioServer.set_bus_name(b, "Radio")
		var hp := AudioEffectHighPassFilter.new()
		hp.cutoff_hz = 320.0
		var lp := AudioEffectLowPassFilter.new()
		lp.cutoff_hz = 4800.0
		var c := AudioEffectCompressor.new()
		c.threshold = -28.0
		c.ratio = 6.0
		c.attack_us = 500.0
		c.release_ms = 90.0
		c.gain = 20.0
		var l := AudioEffectHardLimiter.new()
		l.ceiling_db = -1.0
		for e in [hp, lp, c, l]:
			AudioServer.add_bus_effect(b, e)
	toca.bus = "Radio"
	add_child(toca)
	pasta = ProjectSettings.globalize_path("user://voz")

func _process(dt: float) -> void:
	if not toca.playing and not fila.is_empty():
		var s: String = fila.pop_front()
		if not frases.has(s):
			frases[s] = AudioStreamWAV.load_from_file(_arq(s))
		if frases[s]:
			toca.stream = frases[s]
			toca.volume_db = linear_to_db(maxf(volume, 1.0) / 100.0)
			toca.play()
	if main and "motor" in main and main.motor:
		main.motor.volume_db = move_toward(main.motor.volume_db, -9.0 if toca.playing or DisplayServer.has_feature(DisplayServer.FEATURE_TEXT_TO_SPEECH) and voz != "" and DisplayServer.tts_is_speaking() else 0.0, dt * 70.0)

func _arq(s: String) -> String:
	return pasta + "/" + s.md5_text() + ".wav"

# "Posição 3, faltam 12 voltas" vira duas gravacoes, para nao precisar de todas as combinacoes.
func _partes(s: String) -> Array[String]:
	var r: Array[String] = []
	for p in s.replace(", faltam", "|faltam").replace(". Posição", "|Posição").replace(". Você chegou", "|Você chegou").replace("! ", "!|").split("|"):
		r.append(p)
	return r

# Grava com a voz do Windows, em segundo plano, o que ainda falta.
func _grava_frases(mais: Array[String]) -> void:
	if DisplayServer.get_name() == "headless" or gera > 0 and OS.is_process_running(gera):
		return
	var l: Array[String] = ["Verde, verde, verde!", "Amarela, amarela!", "Tira o pé", "Box aberto", "Relargada nesta volta, fique pronto", "Livre", "Três lado a lado, você no meio", "Ainda no meio", "Carro chegando atrás", "Pneu frio, serpenteia para aquecer", "Última volta", "Bandeira quadriculada"]
	for a in ["por dentro", "por fora", "à esquerda", "à direita"]:
		l.append_array(["Carro " + a, "Ainda " + a, "Livre " + a] as Array[String])
	for a in [["por dentro", "por fora"], ["à esquerda", "à direita"]]:
		l.append_array(["Livre %s, ainda %s" % [a[0], a[1]], "Livre %s, ainda %s" % [a[1], a[0]]] as Array[String])
	for a in ["à esquerda", "à direita", "na sua linha"]:
		l.append("Carro parado à frente, " + a)
	for i in range(1, 34):
		l.append_array(["Posição %d" % i, "Você chegou em %d" % i, "faltam %d voltas" % i] as Array[String])
	for i in range(1, 18):
		l.append("Acidente a %d metros" % (i * 50))
	l.append_array(mais)
	var falta := l.filter(func(s): return not FileAccess.file_exists(_arq(s)))
	if falta.is_empty():
		return
	DirAccess.make_dir_recursive_absolute(pasta)
	var f := FileAccess.open(pasta + "/lista.txt", FileAccess.WRITE)
	for s in falta:
		f.store_line(s.md5_text() + "|" + s)
	f.close()
	var c := "$p = '%s'; " % pasta.replace("'", "''")
	c += "Add-Type -AssemblyName System.Speech; $v = New-Object System.Speech.Synthesis.SpeechSynthesizer; "
	c += "$pt = $v.GetInstalledVoices() | Where-Object { $_.Enabled -and $_.VoiceInfo.Culture.Name -like 'pt*' } | Select-Object -First 1; if (-not $pt) { exit 2 }; "
	c += "$v.SelectVoice($pt.VoiceInfo.Name); $v.Rate = 3; $v.Volume = 100; "
	c += "foreach ($l in [IO.File]::ReadAllLines($p + '/lista.txt', [Text.Encoding]::UTF8)) { $a = $l.Split('|', 2); $w = $p + '/' + $a[0]; "
	c += "$v.SetOutputToWaveFile($w + '.tmp'); $v.Speak($a[1]); $v.SetOutputToNull(); Move-Item -Force ($w + '.tmp') ($w + '.wav') }"
	gera = OS.create_process("powershell.exe", ["-NoProfile", "-WindowStyle", "Hidden", "-Command", c])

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
