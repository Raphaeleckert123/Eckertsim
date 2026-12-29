extends Node
# Servidor dedicado, sem janela: Godot --headless --path game -- --servidor [--pista=ims] [--voltas=20] [--carros=33] [--porta=24680] [--espera=60] [--horas=6] [--nivel=1.0] [--endereco=meu.dominio]
# Simula os bots, as bandeiras e o resgate; quem entra assume um carro, quem sai devolve ao bot. Escreve a URL no console e em user://servidor.txt.
const Rede := preload("res://rede.gd")
const MAX := {"ims": 33, "stpete": 27, "longbeach": 27, "taruma": 20}
const MODELO := {"ir18": 0, "mc40": 1, "mc40_2022": 1, "ir18_road": 3}
var op := {"pista": "ims", "voltas": "20", "carros": "33", "porta": "24680", "espera": "60", "horas": "6", "nivel": "1.0", "endereco": "", "carro": ""}
var sim: Node
var peer := ENetMultiplayerPeer.new()
var gente := {}           # id -> {nome, pronto, lugar, ouve, na_pista}
var chave := ""
var ate := 0
var correndo := false
var conta := 0.0
var t_sala := 0.0
var t_todos := 0.0
var t_prova := 0.0
var t_fim := -1.0
var t_diz := 0.0
var t_vazio := 0.0
var semente := 1
var n := 33
var pausado := false
var regras := [1.0, 1.0, 1.0, 0.0]        # danos, consumo, desgaste, agua: iguais para todos
var dados := ""

func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		var q := a.trim_prefix("--").split("=", true, 1)
		if q.size() == 2 and op.has(q[0]):
			op[q[0]] = q[1]
	if not MAX.has(op.pista):
		op.pista = "ims"
	if not MODELO.has(op.carro):
		op.carro = {"ims": "ir18", "stpete": "ir18_road", "longbeach": "ir18_road", "taruma": "mc40"}[op.pista]
	n = clampi(int(op.carros), 2, MAX[op.pista])
	Engine.max_fps = 120
	sim = ClassDB.instantiate("IndySim")
	add_child(sim)
	sim.set_car(MODELO[op.carro])
	var e: String = sim.load_track(Rede.pista_no_disco(op.pista))
	dados = Rede.dados_da_pista(op.pista)
	sim.set_paused(true)
	peer.set_bind_ip("*")                              # uma porta so, em IPv6 e IPv4
	var err := peer.create_server(int(op.porta), 40)
	if e != "" or err != OK:
		printerr("SERVIDOR FALHOU ", e, " porta ", op.porta, " erro ", err)
		_arquivo("ERRO\nNão consegui abrir a porta UDP %s. Já existe um servidor aberto?" % op.porta)
		get_tree().quit(1)
		return
	peer.peer_connected.connect(func(id: int): gente[id] = {"nome": "", "pronto": false, "lugar": -1, "ouve": 0.0, "na_pista": false, "ok": false, "ficha": 0.0, "novo": true})
	peer.peer_disconnected.connect(_saiu)
	conta = float(op.espera)
	_convite()

func _arquivo(s: String) -> void:
	var f := FileAccess.open("user://servidor.txt", FileAccess.WRITE)
	if f:
		f.store_string(s)

# URL temporaria: senha sorteada que vence. Quem ja entrou continua.
func _convite() -> void:
	chave = Marshalls.raw_to_base64(Crypto.new().generate_random_bytes(12)).replace("+", "-").replace("/", "_")
	ate = int(Time.get_unix_time_from_system() + float(op.horas) * 3600.0)
	var ips := Array(IP.get_local_addresses())
	var fixos := []
	for x in op.endereco.split(",", false):
		fixos.append(x)
	var url := Rede.monta_url(chave, int(op.porta), ate, fixos, ips)
	var tem := {}
	for ip in ips:
		tem[Rede.tipo(ip)] = true
	var pub := []
	for q in [["v6", "IPv6"], ["v4", "IPv4"]]:
		if tem.has(q[0]):
			pub.append(q[1])
	var alc := "SÓ REDE LOCAL OU VPN: este computador não tem endereço público, quem está fora não consegue entrar"
	if not fixos.is_empty():
		alc = "endereço informado: " + str(op.endereco)
	elif not pub.is_empty():
		alc = "endereço público em " + " e ".join(pub) + " (a porta UDP %s precisa estar liberada no roteador e no firewall)" % op.porta
	print("SERVIDOR ", op.pista, " ", op.carro, " ", n, " carros, porta UDP ", op.porta, "\nALCANCE ", alc, "\nURL ", url)
	_arquivo("OK\n%s\n%s" % [url, alc])

func _manda(id: int, b: PackedByteArray, certo: bool) -> void:
	peer.set_target_peer(id)
	peer.transfer_mode = MultiplayerPeer.TRANSFER_MODE_RELIABLE if certo else MultiplayerPeer.TRANSFER_MODE_UNRELIABLE
	peer.put_packet(b)

func _texto(id: int, d: Dictionary) -> void:
	var b := PackedByteArray([0])
	b.append_array(JSON.stringify(d).to_utf8_buffer())
	_manda(id, b, true)

func _nega(id: int, porque: String) -> void:
	_texto(id, {"t": "nao", "porque": porque})
	get_tree().create_timer(0.5).timeout.connect(func():
		if gente.has(id):
			peer.disconnect_peer(id))

# Quem corre com versao, fisica, aderencia ou acerto diferente sai na hora; o bot assume o carro
func _remove(id: int, porque: String) -> void:
	if not gente.has(id) or gente[id].has("fora"):
		return
	gente[id].fora = true
	print("REMOVIDO ", gente[id].nome, ": ", porque)
	if correndo and gente[id].lugar >= 0:
		sim.net_human(gente[id].lugar, false)
	gente[id].ok = false
	gente[id].ouve = 0.0
	_nega(id, "Removido do servidor. " + porque)

func _confere(id: int, d: Dictionary) -> String:
	var carro := Marshalls.base64_to_raw(str(d.get("c", "")))
	var r := Marshalls.base64_to_raw(str(d.get("r", "")))
	var a = bytes_to_var(Marshalls.base64_to_raw(str(d.get("a", ""))))
	if carro.size() % 8 != 0 or r.size() != 32 or not a is Dictionary:
		return "Os dados do carro chegaram incompletos."
	if str(d.get("p", "")) != dados:
		return "A pista é diferente da do servidor."
	if str(d.get("carro", "")) != op.carro:
		return "O carro é diferente do da corrida."
	for k in a:
		if not (a[k] is float or a[k] is int):
			return "Acerto inválido."
	var rr := r.to_float64_array()
	var nomes := ["danos", "consumo", "desgaste", "água na pista"]
	for k in 4:
		if absf(rr[k] - regras[k]) > 0.001:
			return "Regra diferente da do servidor: %s." % nomes[k]
	return sim.confere(carro.to_float64_array(), a)

func _saiu(id: int) -> void:
	if gente.has(id):
		if gente[id].ok:
			print("SAIU ", gente[id].nome)
		if correndo and gente[id].lugar >= 0:
			sim.net_human(gente[id].lugar, false)
		gente.erase(id)

func _validos() -> Array:
	return gente.keys().filter(func(id): return gente[id].ok)

func _livre() -> int:
	var usados := gente.values().map(func(g): return g.lugar)
	var livres := range(n).filter(func(k): return not k in usados)
	return livres.pick_random() if not livres.is_empty() else -1

func _nomes() -> Array:
	var r := []
	for k in n:
		r.append(str(k + 1))
	for g in gente.values():
		if g.ok and g.lugar >= 0:
			r[g.lugar] = g.nome
	return r

func _larga_para(id: int) -> void:
	_texto(id, {"t": "larga", "pista": op.pista, "carro": op.carro, "n": n, "lugar": gente[id].lugar, "semente": semente, "voltas": int(op.voltas), "regra": 1, "nivel": float(op.nivel), "nomes": _nomes(), "regras": regras, "md5": FileAccess.get_md5("res://data/%s.trk" % op.pista)})

func _comeca() -> void:
	semente = randi() % 100000
	for id in gente:
		gente[id].lugar = -1
		gente[id].na_pista = false
	for id in _validos():
		gente[id].lugar = _livre()
	sim.race_rules(int(op.voltas), 1, false, 0.0)
	sim.race_level(float(op.nivel))
	sim.set_autopilot(true, 110.0, 0.0)
	sim.race_setup(n, 0, semente)
	sim.set_consumables(-1.0, 0, regras[1], regras[2])
	sim.set_damage(regras[0])
	sim.net_start(1, 0)
	sim.set_paused(false)
	correndo = true
	t_fim = -1.0
	print("LARGADA com ", _validos().size(), " pessoas")
	for id in _validos():
		_larga_para(id)

func _termina() -> void:
	var o := []
	var nomes := _nomes()
	var r: Array = sim.race_result()
	for i in r.size():
		o.append("%2dº  %s%s" % [i + 1, nomes[r[i].car], "  (abandonou)" if r[i].out else ""])
	for id in _validos():
		_texto(id, {"t": "fim", "texto": "\n".join(o)})
		gente[id].pronto = false
		gente[id].lugar = -1
	print("FIM ", nomes[r[0].car] if not r.is_empty() else "")
	sim.race_stop()
	sim.set_paused(true)
	correndo = false
	conta = float(op.espera)

func _process(dt: float) -> void:
	peer.poll()
	while peer.get_available_packet_count() > 0:
		var id := peer.get_packet_peer()
		_recebe(id, peer.get_packet())
	for id in gente.keys():
		gente[id].ouve += dt
		if not gente[id].ok and gente[id].ouve > 6.0:
			peer.disconnect_peer(id)
			_saiu(id)
		elif gente.has(id) and correndo and gente[id].na_pista and gente[id].ouve > 2.0:     # travou ou caiu: o bot segura o carro ate voltar
			gente[id].na_pista = false
			sim.net_human(gente[id].lugar, false)
	for id in _validos():                               # sem ficha por 12 s: nao da para conferir, entao sai
		if correndo and gente[id].na_pista:
			gente[id].ficha += dt
			if gente[id].ficha > 12.0:
				_remove(id, "O jogo parou de mandar os dados do carro.")
	if Time.get_unix_time_from_system() > ate:
		_convite()
	if correndo:
		_corrida(dt)
	else:
		_sala(dt)

func _sala(dt: float) -> void:
	var v := _validos()
	if v.is_empty():
		conta = float(op.espera)
		return
	conta -= dt
	if v.all(func(id): return gente[id].pronto):
		conta = minf(conta, 3.0)
	t_sala -= dt
	if t_sala <= 0.0:
		t_sala = 0.5
		var gs := []
		for id in v:
			gs.append([gente[id].nome, gente[id].pronto])
		for id in v:
			_texto(id, {"t": "sala", "pista": op.pista, "carro": op.carro, "voltas": int(op.voltas), "n": n, "falta": maxi(0, ceili(conta)), "gente": gs})
	if conta <= 0.0:
		_comeca()

func _corrida(dt: float) -> void:
	t_todos += dt
	t_prova += dt
	var v := _validos()
	if t_todos >= 0.033:
		t_todos = fmod(t_todos, 0.033)
		var b := PackedByteArray([2])
		b.append_array(sim.net_snap())
		for id in v:
			_manda(id, b, false)
	if t_prova >= 0.1:
		t_prova = fmod(t_prova, 0.1)
		var b := PackedByteArray([3])
		b.append_array(sim.net_info())
		for id in v:
			_manda(id, b, false)
		if "--diz" in OS.get_cmdline_user_args() and int(t_diz + 0.1) / 5 != int(t_diz) / 5:
			var est := []
			for id in v:
				est.append("%s%s %d ms" % [gente[id].nome, "" if gente[id].na_pista else " (fora)", int(peer.get_peer(id).get_statistic(ENetPacketPeer.PEER_ROUND_TRIP_TIME))])
			var inf: Dictionary = sim.race_info()
			print("t %.0f fase %d toques %d quadros/s %d: %s" % [inf.clock, inf.phase, inf.touches, Engine.get_frames_per_second(), ", ".join(est)])
		t_diz += 0.1
		if t_fim < 0.0 and sim.race_info().over:
			t_fim = 0.0
	if t_fim >= 0.0:
		t_fim += dt
	t_vazio = t_vazio + dt if v.is_empty() else 0.0
	if t_fim > 75.0 or t_vazio > 20.0:
		_termina()

func _recebe(id: int, b: PackedByteArray) -> void:
	if not gente.has(id) or gente[id].has("fora") or b.size() < 2 or b.size() > 4096:
		return
	var g: Dictionary = gente[id]
	if b[0] == 1 and g.ok and correndo and g.lugar >= 0:
		g.ouve = 0.0
		if not g.na_pista:
			g.na_pista = true
			g.novo = true
			g.ficha = 0.0
			sim.net_human(g.lugar, true)
		if sim.net_recv_state(g.lugar, b.slice(1)):
			var m: String = sim.vigia_carro(g.lugar, g.novo)
			g.novo = false
			if m != "":
				_remove(id, m)
		return
	if b[0] != 0:
		return
	var d = JSON.parse_string(b.slice(1).get_string_from_utf8())
	if not d is Dictionary:
		return
	match str(d.get("t", "")):
		"oi":
			if g.ok:
				return
			if int(d.get("v", 0)) != Rede.VERSAO:
				_nega(id, "O servidor usa outra versão do jogo.")
			elif str(d.get("jogo", "")) != Rede.JOGO:
				_nega(id, "O servidor usa a versão %s do jogo e a sua é %s." % [Rede.JOGO, str(d.get("jogo", "antiga")).left(12)])
			elif str(d.get("fisica", "")) != Rede.assinatura():
				_nega(id, "A física do seu jogo é diferente da do servidor. Baixe a mesma versão.")
			elif str(d.get("k", "")) != chave:
				_nega(id, "Essa URL venceu ou está errada. Peça uma nova.")
			elif _validos().size() >= n:
				_nega(id, "A corrida está cheia: %d de %d." % [n, n])
			else:
				g.nome = str(d.get("nome", "Piloto")).strip_edges().left(12)
				g.ok = true
				g.ouve = 0.0
				print("ENTROU ", g.nome, " (", _validos().size(), " de ", n, ")")
				if correndo and t_fim < 0.0:                 # corrida em andamento: assume o carro de um bot
					g.lugar = _livre()
					_larga_para(id)
		"ficha":
			if not g.ok or not correndo:
				return
			g.ficha = 0.0
			var m := _confere(id, d)
			if m != "":
				_remove(id, m)
		"pronto":
			g.pronto = bool(d.get("on", false))
