extends Node
# Multijogador, lado do jogador: entra pela URL, espera na sala, corre e volta a sala. Fica na raiz da arvore, sobrevive a troca de cena.
# O servidor e o servidor.gd (sem janela). UDP direto (ENet), em IPv6 e IPv4; nenhum programa ou servico de fora.
const PORTA := 24680
const VERSAO := 2
const JOGO := "0.3"             # versao do jogo: a mesma de docs/VERSAO.md
enum { LIVRE, LIGANDO, SALA, PISTA }
static var eu: Node = null
static var pid := 0        # servidor aberto por este jogo: fecha junto com ele
var peer: ENetMultiplayerPeer
var fase := LIVRE
var nome := "Piloto"
var convite := {}
var tentar: Array = []
var alvo := ""
var t_liga := 0.0
var sala := {}            # ultimo quadro da sala mandado pelo servidor
var largada := {}         # pista, carro, n, lugar, semente, voltas, nomes
var aviso := ""
var resultado := ""
var main: Node3D
var t_ficha := 0.0
var t_envio := 0.0
var t_ouve := 0.0         # segundos desde o ultimo pacote
signal mudou

static func pega(arv: SceneTree) -> Node:
	if eu == null or not is_instance_valid(eu):
		eu = load("res://rede.gd").new()
		eu.name = "Rede"
		arv.root.add_child.call_deferred(eu)
	return eu

# --- enderecos e URL ---
static func tipo(ip: String) -> String:
	if ":" in ip:
		var a := ip.split("%")[0].to_lower()
		if a == "0:0:0:0:0:0:0:1" or a == "::1" or a.begins_with("fe8") or a.begins_with("fe9") or a.begins_with("fea") or a.begins_with("feb"):
			return ""
		if a.begins_with("fc") or a.begins_with("fd"):
			return "local"
		return "v6" if a.begins_with("2") or a.begins_with("3") else ""
	var p := ip.split(".")
	if p.size() != 4:
		return ""
	var a := int(p[0])
	var b := int(p[1])
	if a == 127 or a == 0 or a >= 224 or (a == 169 and b == 254):
		return ""
	if a == 10 or (a == 172 and b >= 16 and b < 32) or (a == 192 and b == 168) or (a == 100 and b >= 64 and b < 128):       # 100.64/10: CGNAT da operadora ou rede privada virtual
		return "local"
	return "v4"

# "host", "host:porta" (tunel) ou "[ipv6]:porta" -> [host, porta]
static func separa(e: String, porta: int) -> Array:
	var i := e.rfind(":")
	if e.begins_with("["):
		var f := e.find("]")
		return [e.substr(1, f - 1), clampi(int(e.substr(f + 2)), 1, 65535) if f > 0 and e.length() > f + 2 else porta]
	if i > 0 and e.count(":") == 1:
		return [e.left(i), clampi(int(e.substr(i + 1)), 1, 65535)]
	return [e, porta]

# A fisica le a pista do disco. No jogo exportado ela esta dentro do pacote: tira uma copia para user://.
static func pista_no_disco(k: String) -> String:
	var de := "res://data/%s" % k
	if not OS.has_feature("template"):
		return de + ".trk"
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("user://pistas"))
	var para := "user://pistas/" + k
	for x in [".trk", ".box", "_box.trk"]:
		if FileAccess.file_exists(de + x) and FileAccess.get_md5(de + x) != FileAccess.get_md5(para + x):      # servidor e jogo dividem a copia: so escreve se mudou
			var f := FileAccess.open(para + x, FileAccess.WRITE)
			if f:
				f.store_buffer(FileAccess.get_file_as_bytes(de + x))
				f.close()
	return para + ".trk"

static func monta_url(chave: String, porta: int, ate: int, fixos: Array, ips: Array) -> String:
	var e: Array = fixos.duplicate()
	for q in ["v6", "v4", "local"] if fixos.is_empty() else []:     # com endereco informado, os deste computador nao vao na URL
		for ip in ips:
			if tipo(ip) == q and not ip in e:
				e.append(ip)
	return "indysim://entrar?k=%s&p=%d&ate=%d&em=%s" % [chave, porta, ate, ",".join(e)]

static func le_url(u: String) -> Dictionary:
	u = u.strip_edges()
	var i := u.find("?")
	if not u.begins_with("indysim://") or i < 0:
		return {}
	var r := {}
	for par in u.substr(i + 1).split("&"):
		var q := par.split("=", true, 1)
		if q.size() == 2:
			r[q[0]] = q[1]
	if not r.has("k") or not r.has("em"):
		return {}
	var em := []
	for x in r.em.split(","):
		if x.length() > 2 and x.length() < 254:
			em.append(x)
	return {"k": r.k, "p": clampi(int(r.get("p", PORTA)), 1, 65535), "ate": int(r.get("ate", 0)), "em": em}

# --- ligacao ---
func entra(url: String, quem: String) -> bool:
	sai()
	convite = le_url(url)
	if convite.is_empty() or convite.em.is_empty():
		_diz("Essa URL não é de uma corrida do IndySim.")
		return false
	if convite.ate > 0 and Time.get_unix_time_from_system() > convite.ate:
		_diz("Essa URL já venceu. Peça uma nova a quem abriu o servidor.")
		return false
	nome = quem.strip_edges().left(12) if quem.strip_edges() != "" else "Piloto"
	tentar = convite.em.duplicate()
	_proximo()
	return true

func _proximo() -> void:
	if peer:
		peer.close()
		peer = null
	if tentar.is_empty():
		fase = LIVRE
		_diz("Não consegui chegar ao servidor em nenhum endereço. Ele precisa aceitar conexões de fora na porta UDP %d." % convite.p)
		return
	alvo = tentar.pop_front()
	peer = ENetMultiplayerPeer.new()
	fase = LIGANDO
	t_liga = 0.0
	var hp := separa(alvo, convite.p)
	if peer.create_client(hp[0], hp[1]) != OK:
		peer = null
		_proximo.call_deferred()
		return
	_diz("Tentando %s" % alvo)

func sai() -> void:
	if peer:
		peer.close()
	peer = null
	fase = LIVRE
	sala = {}
	largada = {}

func _notification(o: int) -> void:
	if o == NOTIFICATION_PREDELETE and pid > 0:
		OS.kill(pid)
		pid = 0

func _diz(s: String) -> void:
	aviso = s
	mudou.emit()

func _manda(b: PackedByteArray, certo: bool) -> void:
	peer.set_target_peer(1)
	peer.transfer_mode = MultiplayerPeer.TRANSFER_MODE_RELIABLE if certo else MultiplayerPeer.TRANSFER_MODE_UNRELIABLE
	peer.put_packet(b)

func texto(d: Dictionary) -> void:
	var b := PackedByteArray([0])
	b.append_array(JSON.stringify(d).to_utf8_buffer())
	_manda(b, true)

# Impressao digital do programa da fisica: mudou uma linha, muda a assinatura
static func assinatura() -> String:
	return FileAccess.get_md5("res://bin/indysim.dll")

static func dados_da_pista(p: String) -> String:
	return FileAccess.get_md5("res://data/%s.trk" % p) + FileAccess.get_md5("res://data/%s.box" % p)

# De 2 em 2 segundos, na pista: numeros do carro, acerto e regras em uso, para o servidor conferir
func _ficha() -> void:
	if not is_instance_valid(main):
		return
	var a := {}
	for k in main.menu.cfg.acerto:
		a[k] = main.menu.cfg.acerto[k]
	for k in main.ajuste:
		a[k] = main.ajuste[k]
	texto({"t": "ficha", "c": Marshalls.raw_to_base64(main.sim.ficha_carro().to_byte_array()), "a": Marshalls.raw_to_base64(var_to_bytes(a)), "r": Marshalls.raw_to_base64(main.sim.ficha_regras().to_byte_array()), "p": dados_da_pista(str(largada.pista)), "carro": str(largada.carro)})

func ida_e_volta() -> float:
	var p := peer.get_peer(1) if peer else null
	return minf(p.get_statistic(ENetPacketPeer.PEER_ROUND_TRIP_TIME), p.get_statistic(ENetPacketPeer.PEER_LAST_ROUND_TRIP_TIME)) / 1000.0 if p else 0.0        # a media comeca em 500 ms e demora a cair

func pronto(on: bool) -> void:
	if fase == SALA:
		texto({"t": "pronto", "on": on})

func _process(dt: float) -> void:
	if peer == null:
		return
	peer.poll()
	t_liga += minf(dt, 0.25)            # um quadro longo e a pista carregando, nao silencio da rede
	t_ouve += minf(dt, 0.25)
	var st := peer.get_connection_status()
	if fase == LIGANDO:
		if st == MultiplayerPeer.CONNECTION_DISCONNECTED or t_liga > 3.0:
			_proximo()
			return
		if st == MultiplayerPeer.CONNECTION_CONNECTED:
			fase = SALA
			t_ouve = 0.0
			texto({"t": "oi", "v": VERSAO, "jogo": JOGO, "fisica": assinatura(), "k": convite.k, "nome": nome})
			_diz("Ligado, esperando a sala")
	elif st == MultiplayerPeer.CONNECTION_DISCONNECTED or t_ouve > 8.0:
		var antes := aviso
		_caiu("A ligação com o servidor caiu." if antes == "" or fase == PISTA else antes)
		return
	while peer and peer.get_available_packet_count() > 0:
		_recebe(peer.get_packet())
	if peer and fase == PISTA and is_instance_valid(main) and main.sim.net_joined():
		t_envio += dt
		t_ficha -= dt
		if t_ficha <= 0.0:
			t_ficha = 2.0
			_ficha()
		if t_envio >= 0.016:
			t_envio = fmod(t_envio, 0.016)
			var b := PackedByteArray([1])
			b.append_array(main.sim.net_state())
			_manda(b, false)

func _caiu(s: String) -> void:
	print("REDE ", s)
	var na_pista := fase == PISTA
	sai()
	_diz(s)
	if na_pista and is_instance_valid(main):
		main.sair_da_pista()

func _recebe(b: PackedByteArray) -> void:
	if b.size() < 2:
		return
	t_ouve = 0.0
	match b[0]:
		0:
			var d = JSON.parse_string(b.slice(1).get_string_from_utf8())
			if d is Dictionary:
				_texto(d)
		2:
			if fase == PISTA and is_instance_valid(main) and main.sim.net_role() == 2:
				main.sim.net_recv_snap(b.slice(1), ida_e_volta() * 0.5)
		3:
			if fase == PISTA and is_instance_valid(main) and main.sim.net_role() == 2:
				main.sim.net_recv_info(b.slice(1))

func _texto(d: Dictionary) -> void:
	match d.get("t", ""):
		"nao":
			_caiu(str(d.get("porque", "O servidor recusou a entrada.")))
		"sala":
			sala = d
			aviso = ""
			mudou.emit()
		"larga":
			if not FileAccess.file_exists("res://data/%s.trk" % str(d.get("pista", "")).validate_filename()) or FileAccess.get_md5("res://data/%s.trk" % d.pista) != d.md5:
				_caiu("A pista deste jogo é diferente da do servidor. Os dois precisam da mesma versão.")
				return
			largada = d
			fase = PISTA
			mudou.emit()
		"fim":
			resultado = str(d.get("texto", ""))
			fase = SALA
			if is_instance_valid(main):
				main.sair_da_pista()

# Chamado pela pista quando ela termina de carregar.
func na_pista(m: Node3D) -> void:
	main = m
	var g := largada
	t_ficha = 0.0
	m.sessao.merge({"litros": -1.0, "composto": 0, "agua": 0.0, "consumo": float(g.regras[1]), "desgaste": float(g.regras[2])}, true)       # as regras sao as do servidor, nao as do menu
	m.sim.set_agua(float(g.regras[3]))
	m.start_race(false, int(g.lugar), int(g.semente), int(g.n), {"voltas": int(g.voltas), "regra": int(g.regra), "nivel": float(g.nivel), "online": true})
	m.sim.set_damage(float(g.regras[0]))
	m.sim.net_start(2, int(g.lugar))
	for i in range(1, int(g.n)):                       # nome de quem esta em cada carro
		var k: int = i - 1 if i - 1 < int(g.lugar) else i
		m.race_nums[i] = str(g.nomes[k])
	m.race_nums[0] = nome
