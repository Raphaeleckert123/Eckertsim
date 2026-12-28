extends Node3D
## Faz as vezes da pista para abrir o painel de configuracoes no menu inicial: mesmo painel, mesmo arquivo, volante de verdade.
const Main := preload("res://main.gd")
const Controle := preload("res://controle.gd")
const NAMES := Main.NAMES
const MICS := Main.MICS
class Mao:
	var em_uso := false
class Marca:
	var modo := 0
class Voz:
	var volume := 0
	var ligado := false
var fora := true
var fechar := Callable()
var track := ""
var car_id := ""
var spec: Dictionary
var sim: Node
var controle := Mao.new()
var linha := Marca.new()
var spotter := Voz.new()
var ajuste := {}
var mic := -1
var demo_on := false

func abre(pista: String, carro: String) -> String:
	track = pista
	car_id = carro
	spec = Main.CARS[carro]
	controle.em_uso = Controle.acha() >= 0
	sim = ClassDB.instantiate("IndySim")
	add_child(sim)
	sim.set_paused(true)
	sim.set_car(spec.id)
	return sim.load_track(preload("res://rede.gd").pista_no_disco(pista))

func aviso(_s: String) -> void:
	pass

func fecha() -> void:
	sim.stop_ffb()
	fechar.call()
