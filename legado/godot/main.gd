extends Node3D
# Cena principal: monta cenario, carro, cameras e som. A fisica roda no modulo nativo.

# cg: altura do CG; front: distancia do CG ao eixo dianteiro; eye/top: olhos e camera alta (lado, altura do solo, atras do eixo dianteiro)
const CARS := {
	"ir18": {"name": "Dallara IR-18 Speedway", "model": "ir18_speedway", "id": 0, "cg": 0.29, "front": 3.05 * (1.0 - 0.466), "wheelbase": 3.05, "ratio": 11.0, "eye": Vector3(0, 0.80, 1.27), "top": Vector3(0, 1.22, 1.55), "tilt": -3.0, "pace": 0.95, "kmh": false},
	"ir18_short": {"name": "Dallara IR-18 Short Oval", "model": "ir18_short", "id": 2, "cg": 0.29, "front": 3.05 * (1.0 - 0.466), "wheelbase": 3.05, "ratio": 11.0, "eye": Vector3(0, 0.80, 1.27), "top": Vector3(0, 1.22, 1.55), "tilt": -3.0, "pace": 0.95, "kmh": false},
	"ir18_road": {"name": "Dallara IR-18 Road", "model": "ir18_road", "id": 3, "cg": 0.29, "front": 3.05 * (1.0 - 0.466), "wheelbase": 3.05, "ratio": 11.0, "eye": Vector3(0, 0.80, 1.27), "top": Vector3(0, 1.22, 1.55), "tilt": -3.0, "pace": 0.95, "kmh": false},
	"mc40": {"name": "MC Tubarão MC40 (2026)", "model": "mc40", "id": 1, "cg": 0.38, "front": 2.50 * (1.0 - 0.44), "wheelbase": 2.50, "ratio": 13.0, "eye": Vector3(0, 0.84, 1.33), "top": Vector3(0, 1.30, 0.90), "tilt": -4.0, "pace": 0.953, "kmh": true},
	"mc40_2022": {"name": "MC Tubarão MC40 (2022)", "model": "mc40_2022", "id": 1, "cg": 0.38, "front": 2.50 * (1.0 - 0.44), "wheelbase": 2.50, "ratio": 13.0, "eye": Vector3(0, 0.84, 1.33), "top": Vector3(0, 1.30, 0.90), "tilt": -4.0, "pace": 0.953, "kmh": true},
}
static var car_id := ""          # chave de CARS; sobrevive a troca de cena
var spec: Dictionary
enum Cam { COCKPIT, TCAM, CHASE, TV }

static var sessao := {}         # escolhida no menu inicial: tipo ("treino", "corrida" ou "demo"), litros, composto, consumo, desgaste
static var track := ""           # "ims" ou "taruma"; sobrevive a troca de cena
const NAMES := {"ims": "Indianápolis (oval)", "stpete": "St. Petersburg (rua)", "longbeach": "Long Beach (rua)", "taruma": "Tarumã"}
var sim: Node
var car := Node3D.new()
var wheels: Array[Node3D] = []
var wheel_rest: Array[Vector3] = []
var steering: Node3D
var display: Control
var hidden_in_cockpit: Array[Node3D] = []
var bracos: RefCounted
var halo: MeshInstance3D     # aro do aeroscreen: translucido so na vista de dentro
var halo_mats: Array[StandardMaterial3D] = []
var cam := Camera3D.new()
var cam_mode := Cam.COCKPIT
var tele := {}
var hud: Control
var menu: Control
var spotter := preload("res://spotter.gd").new()
var kb_steer := 0.0
var molhada := 0.0     # agua na pista: 0 seca, 1 alagada
var chase_dir := Vector3.FORWARD
var tv_s := -1.0
var autopilot := false
var demo_on := false
var demo_t := 0.0
var film := 0.0        # duracao do video em gravacao (0 = jogo normal)
var film_ms := 0.0
var roteiro := Callable()
var controle: Node
var linha: MeshInstance3D
var gear_log := {}
var rivals := []       # corrida: {node, wheels, rest}
static var gerador: AudioStreamGenerator      # um so para o jogo todo: a thread de audio ainda le o gerador depois que a cena sai (fechava o jogo na troca de pista)
var synth: AudioStreamGeneratorPlayback
var race := PackedFloat32Array()
var race_nums := ["26"]
var race_cols := [Color(0.9, 0.35, 0.05)]
var shake_t := 0.0
var film_laps := 1     # voltas no video da corrida (--voltas=n)
var equipe: Node3D
var danos: Node3D
var pneus: Node3D
var lit0 := -1.0        # litros no comeco da volta
var volta_t := 0
var por_volta := 0.0
var roda_fora := [Vector3.ZERO, Vector3.ZERO, Vector3.ZERO, Vector3.ZERO]    # troca de pneu: roda fora do cubo
var trailer_cam := Callable()
var vida_box: Node3D      # gente e equipamento do box
var macaco := 0.0       # carro erguido no box (m)
var pit := 0            # box assistido: 0 nao, 1 entrando, 2 parado, 3 saindo
var mic := -1           # -1 = mistura do ponto de vista; 0 a 4 = so aquele microfone
var ajuste := {"jack": 0.0, "barra_f": 1.0, "barra_t": 1.0, "freio": 0.0, "mapa": 1.0}      # ajustes a bordo
var aviso_t := 0.0
var bordo: Node         # painel de ajustes a bordo
var motor: AudioStreamPlayer
# Ajustes a bordo: nome, passo, minimo, maximo
const BORDO := {"abs": ["ABS", 0.1, 0.0, 1.0], "tc": ["TC", 0.1, 0.0, 1.0], "jack": ["Weight jacker", 0.00159, -0.0127, 0.0127], "freio": ["Freio na frente", 0.005, -0.05, 0.05],
	"barra_f": ["Barra dianteira", 0.1, 0.5, 1.5], "barra_t": ["Barra traseira", 0.1, 0.5, 1.5], "mapa": ["Mapa do motor", 0.02, 0.84, 1.0], "gain": ["Força do FFB", 0.05, 0.0, 1.5], "detalhe": ["Detalhe da pista no FFB", 0.1, 0.0, 3.0], "spotter": ["Volume do spotter", 10.0, 0.0, 200.0], "halo": ["Opacidade do halo", 0.1, 0.1, 1.0]}
const MICS := ["capacete", "santantônio", "escapamento", "câmbio", "asa traseira"]
const RUAS := {"stpete": "stp", "longbeach": "lbc"}      # pistas de rua: sufixo dos dados de publico, arvores e ambiente
const RS := 29         # numeros por carro em race_state

func _ready() -> void:
	preload("res://menu.gd").sem_controle_no_menu()
	if track == "":
		track = "taruma" if "--taruma" in OS.get_cmdline_user_args() else "stpete" if "--stpete" in OS.get_cmdline_user_args() else "longbeach" if "--longbeach" in OS.get_cmdline_user_args() else "ims"
	if car_id == "":
		var a := OS.get_cmdline_user_args()
		car_id = "mc40_2022" if "--mc40_2022" in a else "mc40" if "--mc40" in a else "ir18_short" if "--short" in a else "ir18_road" if "--road" in a or track != "ims" else "ir18"
	spec = CARS[car_id]
	sim = ClassDB.instantiate("IndySim")
	add_child(sim)
	sim.set_car(spec.id)
	var err: String = sim.load_track(preload("res://rede.gd").pista_no_disco(track))
	molhada = 0.0 if track == "ims" else 0.7 if "--molhada" in OS.get_cmdline_user_args() else float(sessao.get("agua", 0.0))
	sim.set_agua(molhada)
	RenderingServer.global_shader_parameter_set("agua", molhada)
	if err != "":
		push_error(err)
	_environment()
	_scenery()
	_car()
	_audio()
	cam.near = 0.03
	cam.far = 16000.0 if track == "ims" else 7000.0
	add_child(cam)
	cam.make_current()
	var layer := CanvasLayer.new()
	add_child(layer)
	hud = preload("res://hud.gd").new()
	hud.kmh = spec.kmh
	layer.add_child(hud)
	spotter.main = self
	add_child(spotter)
	controle = preload("res://controle.gd").new()
	controle.main = self
	add_child(controle)
	linha = preload("res://linha.gd").new()
	add_child(linha)
	menu = preload("res://menu.gd").new()
	menu.main = self
	layer.add_child(menu)
	bordo = preload("res://bordo.gd").new()
	bordo.main = self
	add_child(bordo)
	equipe = preload("res://equipe.gd").new()
	equipe.main = self
	add_child(equipe)
	vida_box = preload("res://vida_box.gd").new()
	vida_box.main = self
	add_child(vida_box)
	danos = preload("res://danos.gd").new()
	danos.main = self
	add_child(danos)
	menu.aplica_acerto()
	restart()
	pneus = preload("res://pneus.gd").new()
	add_child(pneus)
	pneus.monta(sim)
	_consumiveis()
	if not sessao.is_empty():
		_sessao.call_deferred()
	if "--volante" in OS.get_cmdline_user_args():
		var vo: Node = load("res://tests/volante.gd").new()
		vo.main = self
		add_child.call_deferred(vo)
	if "--fps" in OS.get_cmdline_user_args():
		var fp: Node = load("res://tests/fps.gd").new()
		fp.main = self
		add_child.call_deferred(fp)
	if "--foto-menu" in OS.get_cmdline_user_args():
		var fm: Node = load("res://tests/foto_menu.gd").new()
		fm.main = self
		add_child.call_deferred(fm)
	if "--rua" in OS.get_cmdline_user_args():
		var ru: Node = load("res://tests/rua.gd").new()
		ru.main = self
		add_child.call_deferred(ru)
	if "--pneus" in OS.get_cmdline_user_args():
		var pt: Node = load("res://tests/pneus.gd").new()
		pt.main = self
		add_child(pt)
	if "--danos" in OS.get_cmdline_user_args():
		var dn: Node = load("res://tests/danos.gd").new()
		dn.main = self
		add_child.call_deferred(dn)
	if "--linhas" in OS.get_cmdline_user_args():
		var li: Node = load("res://tests/linhas.gd").new()
		li.main = self
		add_child(li)
	elif "--trailer" in OS.get_cmdline_user_args():
		var tr: Node = load("res://trailer.gd").new()
		tr.main = self
		add_child(tr)
	elif "--largada" in OS.get_cmdline_user_args():
		var la: Node = load("res://largada.gd").new()
		la.main = self
		add_child(la)
	elif "--final" in OS.get_cmdline_user_args():
		var fi: Node = load("res://final.gd").new()
		fi.main = self
		add_child(fi)
	elif "--shots" in OS.get_cmdline_user_args():
		_shots.call_deferred()
	elif "--look" in OS.get_cmdline_user_args():
		_look.call_deferred()
	elif "--fotos" in OS.get_cmdline_user_args():
		_fotos.call_deferred()
	elif "--film" in OS.get_cmdline_user_args() and "--race" in OS.get_cmdline_user_args():
		_film_race.call_deferred()
	elif "--race" in OS.get_cmdline_user_args():
		start_race.call_deferred()
	elif "--film" in OS.get_cmdline_user_args():
		_film.call_deferred()
	elif "--demo" in OS.get_cmdline_user_args():
		demo.call_deferred()

func restart(speed := 0.0) -> void:
	if sim.net_role() == 2:            # na corrida online so se volta pelo fim da fila
		sim.race_rejoin()
		return
	sim.reset_car(sim.track_length() - 30.0, 1.5 if track == "ims" else 0.0, speed if track == "ims" else minf(speed, 55.0))

func _consumiveis() -> void:
	sim.set_consumables(sessao.get("litros", -1.0), 2 if float(sessao.get("agua", 0.0)) > 0.35 or "--molhada" in OS.get_cmdline_user_args() else sessao.get("composto", 0), sessao.get("consumo", 1.0), sessao.get("desgaste", 1.0))
	lit0 = -1.0
	por_volta = 0.0

func _sessao() -> void:
	match sessao.tipo:
		"corrida":
			menu._larga()
		"demo":
			demo()
		"online":
			preload("res://rede.gd").eu.na_pista(self)
			if "--piloto" in OS.get_cmdline_user_args():
				sim.set_autopilot(true, 110.0, 0.0)
		_:
			menu.visible = false
			sim.set_paused(false)

# Volta ao menu inicial: solta o volante e larga a pista.
func sair_da_pista() -> void:
	sessao = {}
	sim.stop_ffb()
	get_tree().change_scene_to_file("res://inicio.tscn")

# Consumo medido volta a volta, para o painel dizer quantas voltas o tanque ainda faz.
func _conta_tanque() -> void:
	if tele.is_empty():
		return
	if tele.laps != volta_t:
		if lit0 > tele.fuel and tele.laps == volta_t + 1:
			por_volta = lit0 - tele.fuel if por_volta <= 0.0 else lerpf(por_volta, lit0 - tele.fuel, 0.5)
		volta_t = tele.laps
		lit0 = tele.fuel
	hud.por_volta = por_volta

func switch_track() -> void:
	var pistas := NAMES.keys()
	track = pistas[(pistas.find(track) + 1) % pistas.size()]
	if not car_id.begins_with("mc40"):                 # kit certo para o tipo de pista; "Trocar carro" escolhe outro
		car_id = "ir18" if track == "ims" else "ir18_road"
	sim.stop_ffb()
	get_tree().reload_current_scene()

func switch_car() -> void:
	var k := CARS.keys()
	car_id = k[(k.find(car_id) + 1) % k.size()]
	sim.stop_ffb()
	get_tree().reload_current_scene()

# Volta demonstrativa: largada lancada, linha de corrida e corte automatico de cameras.
func demo(pace := 0.0) -> void:
	sim.set_pace(pace if pace > 0.0 else spec.pace)
	menu.visible = false
	if track == "ims":
		sim.reset_car(sim.track_length() - 450.0, -4.6, 92.0)
	else:
		var ini: float = sim.track_length() - 60.0
		var ln: Vector2 = sim.track_line(ini)           # em cima da linha ideal, na velocidade dela
		sim.reset_car(ini, ln.x, minf(ln.y * 0.88, 62.0))
	sim.set_race_line(track == "ims")
	sim.set_autopilot(true, 110.0, 0.0)
	sim.set_paused(false)
	demo_on = true
	demo_t = 0.0
	hud.note = "VOLTA DEMO: piloto automático. C troca a câmera, Esc abre o menu"

func stop_demo() -> void:
	demo_on = false
	autopilot = false
	hud.note = ""
	sim.set_race_line(false)
	sim.set_autopilot(false, 97.0, 1.5)

func _environment() -> void:
	var clouds := NoiseTexture2D.new()
	clouds.width = 1024
	clouds.height = 1024
	clouds.seamless = true
	clouds.generate_mipmaps = true
	clouds.noise = FastNoiseLite.new()
	clouds.noise.frequency = 0.008
	clouds.noise.fractal_octaves = 6
	var chuva: float = molhada
	var sky_mat := _shader("res://sky.gdshader", {"noise": clouds, "cover": 0.5 if track == "ims" else lerpf(0.62, 1.0, minf(chuva * 2.0, 1.0)), "cinza": minf(chuva * 1.6, 1.0)})
	var env := Environment.new()
	env.background_mode = Environment.BG_SKY
	env.sky = Sky.new()
	env.sky.sky_material = sky_mat
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	env.ambient_light_color = Color(0.60, 0.66, 0.74)
	env.ambient_light_sky_contribution = 0.5
	env.ambient_light_energy = 0.62
	env.tonemap_mode = Environment.TONE_MAPPER_AGX
	env.tonemap_exposure = 1.25
	env.ssao_enabled = true
	env.ssao_radius = 1.2
	env.glow_enabled = true
	env.glow_intensity = 0.25
	if track != "ims" and chuva <= 0.0:      # dia de sol no sul: mais contraste e cor, sombra marcada
		env.adjustment_enabled = true
		env.adjustment_contrast = 1.10
		env.adjustment_saturation = 1.16
		env.ambient_light_energy = 0.50
		sky_mat.set_shader_parameter("cover", 0.42)
	env.fog_enabled = true
	env.fog_light_color = Color(0.78, 0.84, 0.90)
	env.fog_density = 0.00012 if track == "ims" else 0.00026
	env.fog_sky_affect = 0.0
	if chuva > 0.0:                    # ceu fechado: luz difusa, neblina e reflexo das arvores no chao molhado
		env.ssr_enabled = true
		env.ssr_max_steps = 48
		env.ssr_fade_in = 0.1
		env.ssr_depth_tolerance = 0.6
		env.fog_density *= 1.0 + 2.5 * chuva
		env.fog_light_color = Color(0.62, 0.66, 0.70)
	var we := WorldEnvironment.new()
	we.environment = env
	add_child(we)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-52, 40, 0)
	sun.light_color = Color(1.0, 0.95, 0.87)
	sun.light_energy = lerpf(2.4, 0.55, minf(chuva * 1.6, 1.0))
	sun.shadow_enabled = true
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS
	sun.directional_shadow_max_distance = 450.0
	sun.directional_shadow_split_1 = 0.02
	sun.directional_shadow_split_2 = 0.08
	sun.directional_shadow_split_3 = 0.3
	sun.layers = preload("res://graficos.gd").CAMADA_SOL
	add_child(sun)
	sol = sun
	ambiente_ = env
	var sun2 := sun.duplicate() as DirectionalLight3D      # luz do retrovisor leve, sem sombra
	sun2.shadow_enabled = false
	sun2.layers = preload("res://graficos.gd").CAMADA_SOL2
	sun2.sky_mode = DirectionalLight3D.SKY_MODE_LIGHT_ONLY
	add_child(sun2)
	sol2 = sun2
	ceu_mat = sky_mat

func _scenery() -> void:
	var s: Node3D = load("res://models/%s.glb" % track).instantiate()
	add_child(s)
	if track == "ims":                                                # cidade ao redor (tools/blender/entorno_ims.py)
		var e: Node3D = load("res://models/ims_longe.glb").instantiate()
		add_child(e)
		for m: MeshInstance3D in e.find_children("*", "MeshInstance3D", true, false):
			m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var noise := NoiseTexture2D.new()
	noise.width = 512
	noise.height = 512
	noise.seamless = true
	noise.generate_mipmaps = true
	noise.noise = FastNoiseLite.new()
	noise.noise.frequency = 0.06
	noise.noise.fractal_octaves = 5
	var turf := {"grain": noise, "blades": load("res://textures/grass_blades.png"), "blades_n": load("res://textures/grass_normal.png"), "tint": Color(0.66, 0.64, 0.60) if track == "ims" else Color(0.70, 0.66, 0.62) if track == "taruma" else Color(0.73, 0.69, 0.60), "dry": 0.45 if track == "ims" else 0.6}
	var solo_t := {}
	if track == "taruma":                                             # classes do chao medidas (tools/geo/solo_taruma.py)
		var o: Array = JSON.parse_string(FileAccess.get_file_as_string("res://data/taruma_org.json"))
		solo_t = {"mapa": true, "real_g": load("res://textures/real_grama.jpg"), "real_gn": load("res://textures/real_grama_n.jpg"), "real_t": load("res://textures/real_terra.jpg"), "real_tn": load("res://textures/real_terra_n.jpg"), "solo": load("res://textures/solo_taruma.png"), "canto": Vector2(-560.0 - o[0], -(460.0 - o[1])), "longe": load("res://textures/solo_longe.png"), "canto2": Vector2(-2200.0 - o[0], -(2200.0 - o[1])), "caixa": load("res://textures/tar_caixa.png"), "pedra": load("res://textures/tar_brita.png"), "pedra_n": load("res://textures/tar_brita_n.png")}
		preload("res://mato.gd").planta(self)
		preload("res://publico.gd").senta(self)
		preload("res://ambiente.gd").monta(self)
	if track in RUAS:
		preload("res://mato.gd").planta(self, RUAS[track])
		preload("res://publico.gd").senta(self, RUAS[track])
		preload("res://ambiente.gd").monta(self)
		var ond := NoiseTexture2D.new()
		ond.width = 512
		ond.height = 512
		ond.seamless = true
		ond.as_normal_map = true
		ond.bump_strength = 6.0
		ond.generate_mipmaps = true
		ond.noise = FastNoiseLite.new()
		ond.noise.frequency = 0.018
		agua_ = _shader("res://agua.gdshader", {"onda": ond})
	for m: MeshInstance3D in s.find_children("*", "MeshInstance3D", true, false):
		for i in m.mesh.get_surface_count():
			var mat: StandardMaterial3D = m.mesh.surface_get_material(i)
			if mat == null:
				continue
			match mat.resource_name:
				"tyres" when track == "taruma":
					m.visible = false                                 # as pilhas de verdade sao da fisica (pneus.gd)
				"pneus" when track in RUAS:
					m.visible = false
				"asphalt" when track == "taruma":
					m.set_surface_override_material(i, _shader("res://road_tar.gdshader", {"volta": 3014.0}.merged(_tar(["pista", "remendo"]).merged({"asf": load("res://textures/real_asf.jpg"), "asf_n": load("res://textures/real_asf_n.jpg")})).merged({"baixo": noise})))
				"asphalt2", "apron", "conczebra" when track == "taruma":
					m.set_surface_override_material(i, _shader("res://road_tar.gdshader", {"simples": true, "tom": 1.9 if mat.resource_name == "conczebra" else 1.12}.merged(_tar(["pista", "remendo"]).merged({"asf": load("res://textures/real_asf.jpg"), "asf_n": load("res://textures/real_asf_n.jpg")})).merged({"baixo": noise})))
				_ when track == "taruma" and mat.resource_name.begins_with("zebra"):      # a pintura de cada zebra e do Motor Eckert; aqui, a textura comum
					mat.albedo_texture = load("res://textures/tar_zebra.png")
					mat.albedo_color = Color.WHITE
					mat.emission_enabled = false
					mat.metallic = 0.0
					mat.roughness = 0.7
					mat.uv1_scale = Vector3(0.25, 1, 1)
					mat.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
				"kerb", "white" when track == "taruma":
					var nm: String = {"kerb": "zebra", "white": "muro"}[mat.resource_name]
					mat.albedo_texture = load("res://textures/tar_%s.png" % nm)
					mat.albedo_color = Color.WHITE
					mat.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
				"agua" when track in RUAS:
					m.set_surface_override_material(i, agua_)
				"asphalt", "apron", "asf_escuro", "concreto_rua" when track in RUAS:
					m.set_surface_override_material(i, _shader("res://road_tar.gdshader", {"simples": true, "rua": mat.resource_name != "apron", "placas": mat.resource_name == "concreto_rua", "tom": {"asphalt": 1.0, "asf_escuro": 0.72}.get(mat.resource_name, 1.10)}.merged(_tar(["pista", "remendo"])).merged({"asf": load("res://textures/real_asf.jpg"), "asf_n": load("res://textures/real_asf_n.jpg"), "baixo": noise})))
				"tinta_branca", "tinta_amarela":
					mat.render_priority = 1
				"line" when track in RUAS:
					mat.albedo_color = Color(0.60, 0.60, 0.57)
					mat.render_priority = 1
				"asphalt":
					m.set_surface_override_material(i, _shader("res://road.gdshader", {"tex": mat.albedo_texture, "course": track != "ims", "rubber": load("res://textures/borracha.png")}))
				"faixa":
					m.set_surface_override_material(i, _shader("res://faixa.gdshader", {"tex": mat.albedo_texture, "ctl": load("res://textures/faixa.png")}.merged(turf)))
				"ortho":
					m.set_surface_override_material(i, _shader("res://ground.gdshader", {"ortho": mat.albedo_texture, "solo": load("res://textures/solo.png") if track == "ims" else null}.merged(turf)))
				"hedge" when track == "taruma":
					m.set_surface_override_material(i, _shader("res://grass.gdshader", {"earth": 0.0}.merged({"tint": Color(0.42, 0.50, 0.36)}).merged(turf)))
				"grass", "earth":
					m.set_surface_override_material(i, _shader("res://grass.gdshader", {"earth": 1.0 if mat.resource_name == "earth" else 0.0}.merged(solo_t).merged(turf)))
				"leaf":
					mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
					mat.alpha_scissor_threshold = 0.4
					mat.cull_mode = BaseMaterial3D.CULL_DISABLED
				"fence":
					mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
					mat.cull_mode = BaseMaterial3D.CULL_DISABLED
					m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				"line", "bricks", "line_amarela":
					mat.render_priority = 1

func _tar(n: Array) -> Dictionary:
	var r := {}
	for k in n:
		r[k] = load("res://textures/tar_%s.png" % k)
	return r

func _shader(path: String, params: Dictionary) -> ShaderMaterial:
	var r := ShaderMaterial.new()
	r.shader = load(path)
	for k in params:
		r.set_shader_parameter(k, params[k])
	return r

func _car() -> void:
	add_child(car)
	var body: Node3D = load("res://models/%s.glb" % spec.model).instantiate()
	body.position.y = -spec.cg
	car.add_child(body)
	for t in ["FL", "FR", "RL", "RR"]:
		var w: Node3D = body.find_child("wheel_" + t, true, false)
		wheels.append(w)
		wheel_rest.append(w.position)
	steering = body.find_child("steering_rim", true, false)
	var scr: MeshInstance3D = body.find_child("wheel_display", true, false)
	if scr:
		var vp := SubViewport.new()
		var ft: bool = spec.id == 1 # MC40: painel FT e volante proprios
		vp.size = preload("res://ft_display.gd").TAM if ft else Vector2i(1066, 752)
		vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
		vp.disable_3d = true
		add_child(vp)
		display = preload("res://ft_display.gd").new() if ft else preload("res://wheel_display.gd").new()
		display.size = Vector2(vp.size)
		display.kmh = spec.kmh
		vp.add_child(display)
		scr.set_surface_override_material(0, _aceso(vp, 1.0))
		for n in ["wheel_leds", "cockpit_leds"]: # leds e botoes: mesma textura, mais brilho
			var luz: MeshInstance3D = body.find_child(n, true, false)
			if luz:
				for i in luz.mesh.get_surface_count():
					if luz.mesh.surface_get_material(i).resource_name == "display":
						luz.set_surface_override_material(i, _aceso(vp, 2.2))
	bracos = preload("res://bracos.gd").new(body)
	halo = body.find_child("halo", true, false)
	if halo:
		for i in halo.mesh.get_surface_count():
			var tm: StandardMaterial3D = halo.mesh.surface_get_material(i).duplicate()
			tm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
			tm.depth_draw_mode = BaseMaterial3D.DEPTH_DRAW_ALWAYS
			tm.cull_mode = BaseMaterial3D.CULL_BACK
			tm.metallic_specular = 0.2
			halo_mats.append(tm)
	for n in (["helmet", "headpad", "piloto"] if bracos.lados.is_empty() else ["helmet", "headpad"]): # com bracos articulados o corpo aparece de dentro
		var part: Node3D = body.find_child(n, true, false)
		if part:
			hidden_in_cockpit.append(part)
	for m: MeshInstance3D in body.find_children("*", "MeshInstance3D", true, false):
		for i in m.mesh.get_surface_count():
			var mat: StandardMaterial3D = m.mesh.surface_get_material(i)
			if mat and mat.resource_name in ["paint", "accent", "white", "livery"]: # verniz: a importacao do glTF nao traz
				mat.clearcoat_enabled = true
				mat.clearcoat = 1.0
				mat.clearcoat_roughness = 0.06
			if mat and (mat.resource_name == "espelho" or String(m.name).begins_with("mirror_glass")):
				_espelho(body, m, i)
			if mat and mat.resource_name == "glass":
				mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
				mat.cull_mode = BaseMaterial3D.CULL_DISABLED
				m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF

# Retrovisores: uma camera so, atras do carro, dividida entre os espelhos. Desenha em todo quadro (alternar dava engasgo) e so com vista de dentro.
var ret_vp: SubViewport
var ret_cam: Camera3D
var ret_modo := 1               # 0 desligado, 1 leve, 2 com sombra
var sol: DirectionalLight3D
var sol2: DirectionalLight3D
var ceu_mat: ShaderMaterial
var vinheta: ColorRect
var ambiente_: Environment
var agua_: ShaderMaterial
func _espelho(body: Node3D, m: MeshInstance3D, sup: int) -> void:
	if DisplayServer.get_name() == "headless":
		return
	if ret_vp == null:
		ret_vp = SubViewport.new()
		ret_vp.size = Vector2i(768, 224)
		ret_vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
		ret_vp.msaa_3d = Viewport.MSAA_2X
		ret_vp.mesh_lod_threshold = 4.0
		add_child(ret_vp)
		ret_cam = Camera3D.new()
		ret_cam.fov = 21.0
		ret_cam.far = 700.0
		ret_vp.add_child(ret_cam)
	var x: Transform3D = body.global_transform.affine_inverse() * m.global_transform
	var lado := [AABB(), AABB()]
	var tem := [false, false]
	for v: Vector3 in m.mesh.surface_get_arrays(sup)[Mesh.ARRAY_VERTEX]:
		var p := x * v
		var k := 0 if p.x < 0.0 else 1
		lado[k] = lado[k].expand(p) if tem[k] else AABB(p, Vector3.ZERO)
		tem[k] = true
	var r := []
	for k in 2:
		var a: AABB = lado[k] if tem[k] else lado[1 - k]
		r.append(Vector4(a.position.x, a.position.y, maxf(a.size.x, 0.01), maxf(a.size.y, 0.01)))
	m.set_surface_override_material(sup, _shader("res://espelho.gdshader", {"img": ret_vp.get_texture(), "esq": r[0], "dir": r[1], "para_carro": Projection(x)}))

func _retrovisor() -> void:
	if ret_vp == null:
		return
	var usa: bool = cam_mode <= Cam.TCAM and not trailer_cam.is_valid() and ret_modo > 0
	ret_vp.render_target_update_mode = SubViewport.UPDATE_ONCE if usa else SubViewport.UPDATE_DISABLED
	if usa:
		ret_cam.global_transform = car.global_transform * Transform3D(Basis(Vector3.UP, PI) * Basis(Vector3.RIGHT, deg_to_rad(-1.5)), Vector3(0, 0.95 - spec.cg, 2.9))

func _aceso(vp: SubViewport, brilho: float) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.albedo_texture = vp.get_texture()
	m.albedo_color = Color(brilho, brilho, brilho)
	return m

func _audio() -> void:                     # gerado explosao por explosao no modulo nativo, para todos os carros e motores
	if gerador == null:
		gerador = AudioStreamGenerator.new()
	var g := gerador
	g.mix_rate = 48000.0
	g.buffer_length = 0.1
	var a := AudioStreamPlayer.new()
	a.stream = g
	motor = a
	add_child(a)
	a.play()
	synth = a.get_stream_playback()
	if fio_som == null and DisplayServer.get_name() != "headless":
		fio_som = Thread.new()
		fio_som.start(_som_ao_lado)

# O som e gerado fora do desenho: um quadro lento nao corta o som, e o som nao atrasa o quadro.
var fio_som: Thread
var som_fim := false
var trava_som := Mutex.new()
var ouvido := []                           # microfone, posicao, lado direito, velocidade, mudo
func _som_ao_lado() -> void:
	while not som_fim:
		OS.delay_msec(4)
		trava_som.lock()
		var o := ouvido
		trava_som.unlock()
		if o.is_empty():
			continue
		var n := synth.get_frames_available()
		if n < 192:
			continue
		var buf: PackedVector2Array = sim.render_audio(o[0], o[1], o[2], o[3], n)
		if o[4]:
			buf.fill(Vector2.ZERO)
		synth.push_buffer(buf)

func _exit_tree() -> void:
	som_fim = true
	if fio_som:
		fio_som.wait_to_finish()
		fio_som = null

func _unhandled_input(e: InputEvent) -> void:
	if not (e is InputEventKey and e.pressed and not e.echo):
		return
	match e.keycode:
		KEY_ESCAPE:
			menu.toggle()
		KEY_C:
			troca_camera()
		KEY_N:
			neutro_re()
		KEY_F9:
			menu.reset_ffb()
		KEY_R:
			volta_pista()
		KEY_M:
			mic = mic + 1 if mic < 4 else -1
			menu.aplica_som()
			aviso("Som: mistura do ponto de vista" if mic < 0 else "Microfone: " + MICS[mic])
		KEY_B:
			if race.is_empty() and track == "ims" and pit == 0:
				pit = 1
				aviso("Box assistido: o piloto automático leva o carro")
		KEY_1, KEY_2:
			_ajusta("jack", 1 if e.keycode == KEY_2 else -1)
		KEY_3, KEY_4:
			_ajusta("barra_f", 1 if e.keycode == KEY_4 else -1)
		KEY_5, KEY_6:
			_ajusta("barra_t", 1 if e.keycode == KEY_6 else -1)
		KEY_7, KEY_8:
			_ajusta("freio", 1 if e.keycode == KEY_8 else -1)
		KEY_9, KEY_0:
			_ajusta("mapa", 1 if e.keycode == KEY_0 else -1)
		KEY_F1, KEY_F2:
			_ajusta("abs", 1 if e.keycode == KEY_F2 else -1)
		KEY_F3, KEY_F4:
			_ajusta("tc", 1 if e.keycode == KEY_F4 else -1)
		KEY_E, KEY_PAGEUP:
			sim.shift(1)
		KEY_Q, KEY_PAGEDOWN:
			sim.shift(-1)
		KEY_P:
			autopilot = not autopilot
			sim.set_autopilot(autopilot, 97.0, 1.5)

func troca_camera() -> void:
	demo_t = -1.0e9 # escolha manual de camera desliga o corte automatico
	cam_mode = ((cam_mode + 1) % 4) as Cam

func volta_pista() -> void:
	if not race.is_empty():
		sim.race_rejoin()
	else:
		restart()

# Um toque: neutro. Outro toque, parado: re. Mais um: primeira.
func neutro_re() -> void:
	var g: int = tele.get("gear", 1)
	if g > 0:
		aviso("Neutro" if sim.engata(0) else "")
	elif g == 0:
		if sim.engata(-1):
			aviso("Ré")
		elif sim.engata(1):
			aviso("Primeira")
		else:
			aviso("Pare o carro para engatar")
	elif sim.engata(1):
		aviso("Primeira")
	else:
		aviso("Pare o carro para sair da ré")

# ABS e TC so existem no MC40; weight jacker so no IR-18.
func _tem(k: String) -> bool:
	return k != "jack" and k != "halo" if spec.id == 1 else k != "abs" and k != "tc"

func _bordo_n(k: String) -> float:
	return menu.cfg.eletronica[k] if k in ["abs", "tc"] else menu.cfg[k] if k in ["gain", "detalhe", "spotter", "halo"] else ajuste[k]

func _halo() -> void:
	if halo == null:
		return
	var a: float = menu.cfg.get("halo", 1.0) if cam_mode == Cam.COCKPIT else 1.0
	for i in halo_mats.size():
		halo_mats[i].albedo_color.a = a
		halo.set_surface_override_material(i, halo_mats[i] if a < 0.99 else null)

func fracao(k: String) -> float:
	return inverse_lerp(BORDO[k][2], BORDO[k][3], _bordo_n(k))

func valor(k: String) -> String:
	var x := _bordo_n(k)
	match k:
		"abs", "tc":
			return str(roundi(x * 10.0)) if x > 0.0 else "desligado"
		"jack":
			return "%+d" % roundi(x / 0.00159)
		"freio":
			return "%+.1f%%" % (x * 100.0)
		"spotter":
			return "%d%%" % roundi(x) if x > 0.0 else "desligado"
	return "%d%%" % roundi(x * 100.0)

func _ajusta(k: String, d: int) -> void:
	if not _tem(k):
		aviso("%s: este carro não tem" % BORDO[k][0])
		return
	if k == "abs" or k == "tc":
		var el: Dictionary = menu.cfg.eletronica
		el[k] = snappedf(clampf(el[k] + 0.1 * d, 0.0, 1.0), 0.1)
		menu.aplica_ajudas()
		menu._grava()
	elif k in ["gain", "detalhe", "spotter", "halo"]:
		menu.cfg[k] = snappedf(clampf(menu.cfg[k] + d * BORDO[k][1], BORDO[k][2], BORDO[k][3]), 0.01)
		menu.aplica_bordo()
	else:
		ajuste[k] = clampf(ajuste[k] + d * BORDO[k][1], BORDO[k][2], BORDO[k][3])
		menu.aplica_acerto()
	if bordo.aberto <= 0.0:
		aviso("%s: %s" % [BORDO[k][0], valor(k)])

func aviso(s: String) -> void:
	hud.aviso = s
	aviso_t = 2.5

# Box assistido: entra pela faixa de rolagem a 60 mph, para na vaga, espera a equipe e sai.
func _pit(dt: float) -> void:
	if pit == 0:
		return
	var v: float = tele.speed
	var lim := 26.8
	var s: float = tele.s
	var dentro: bool = s > 3680.0 or s < 260.0
	if pit == 1:
		if not dentro:                    # aproxima pela parte de dentro da pista e reduz antes da entrada
			var d := fposmod(3640.0 - s, sim.track_length())
			var vt := minf(95.0, sqrt(lim * lim + 2.0 * 9.0 * maxf(d - 20.0, 0.0)))
			sim.set_autopilot(true, vt if v < vt else vt - 8.0, 14.0 if d < 60.0 else 5.5)
			return
		var f: float = equipe.falta()
		if f > 2000.0:
			f = 0.0
		var vt := minf(lim, sqrt(2.0 * 8.0 * maxf(f - 0.2, 0.0)))
		sim.set_autopilot(true, -20.0 if f < 0.35 else vt if v < vt else vt - 6.0, equipe.VIA if f > 34.0 else equipe.BOX_LAT)
		if v < 0.4 and f < 6.0:
			pit = 2
	elif pit == 2:
		sim.set_autopilot(true, -20.0, equipe.BOX_LAT)
	elif pit == 3:
		var a := fposmod(s - equipe.BOX_S, sim.track_length())
		sim.set_autopilot(true, lim if a < 430.0 else 95.0, lerpf(equipe.BOX_LAT, equipe.VIA, smoothstep(2.0, 28.0, a)) if a < 480.0 else 9.0)
		if a > 700.0 and a < 1500.0:
			pit = 0
			sim.set_autopilot(autopilot, 97.0, 1.5)

func lider_volta() -> int:
	for i in race.size() / RS:
		if int(race[i * RS + 27]) == 0:
			return int(floor(race[i * RS + 28] / sim.track_length())) + 1
	return 0

func box_pronto() -> void:
	if pit == 2:
		pit = 3
	sim.repair()                       # asa trocada
	sim.box_service(-1.0, sessao.get("composto", 0))
	aviso("Liberado do box: tanque cheio, pneus novos e asa trocada")

func _process(dt: float) -> void:
	aviso_t -= dt
	if aviso_t < 0.0:
		hud.aviso = ""
	if roteiro.is_valid():             # pedais e volante por conta de um roteiro de gravacao
		roteiro.call(dt)
	elif not controle.dirige():
		_keyboard(dt)
	menu.vigia(dt)
	if film != 0.0:
		film_ms += dt * 1000.0
		sim.advance(int(film_ms))
		film_ms -= int(film_ms)
	sim.quadro(dt, film_ms)      # escolhe um instante so para todos os carros deste quadro
	tele = sim.telemetry()
	if spec.id == 1:
		tele.n_abs = roundi(menu.cfg.eletronica.abs * 10.0)
		tele.n_tc = roundi(menu.cfg.eletronica.tc * 10.0)
	_pit(dt)
	linha.atualiza(sim, tele, film == 0.0 and not demo_on and not autopilot)
	car.transform = tele.xform
	car.position += car.basis.y * macaco
	var w: PackedFloat32Array = tele.wheels
	for i in 4:
		var yaw: float = tele.wheel_angle if i < 2 else 0.0
		wheels[i].position = wheel_rest[i] + Vector3.UP * w[i * 5] + roda_fora[i]
		wheels[i].basis = Basis(Vector3.UP, yaw) * Basis(Vector3.RIGHT, -w[i * 5 + 1])
	steering.basis = Basis(Vector3.RIGHT, deg_to_rad(-18.0)) * Basis(Vector3.BACK, tele.steer)
	bracos.move()
	_halo()
	bracos.mostra(menu.cfg.get("maos", true) or cam_mode != Cam.COCKPIT)
	if demo_on:
		demo_t += dt
		if demo_t >= 0.0:
			cam_mode = [Cam.COCKPIT, Cam.TV, Cam.CHASE, Cam.TCAM, Cam.TV][int(demo_t / 9.0) % 5]
	if not rivals.is_empty():
		_race_update()
	equipe.atualiza(dt)
	vida_box.atualiza(dt)
	_conta_tanque()
	danos.atualiza()
	pneus.atualiza()
	_retrovisor()
	if film >= 0.0:
		_camera(dt)
		if not rivals.is_empty():
			_shake(dt)
	elif trailer_cam.is_valid():
		trailer_cam.call(dt)
		for x in hidden_in_cockpit:
			x.visible = cam_mode != Cam.COCKPIT
	elif not race.is_empty():
		var info: Dictionary = sim.race_info()
		_direct(info.clock, info.green)
	_sound()
	if display:
		display.feed(tele, dt)
	hud.show_data(tele, sim.ffb_active())

# Corrida: 33 carros, largada lancada em filas de tres. auto = o piloto automatico guia o carro 26.
func start_race(auto := true, slot := 10, seed_ := 3, n := 33, op := {}) -> void:
	menu.visible = false
	if track != "ims":                  # grade em fila dupla na reta: cabem menos carros
		n = mini(n, 27 if track in RUAS else 20)
		slot = mini(slot, n - 1)
	_rivals()
	sim.race_rules(op.get("voltas", film_laps), op.get("regra", 1), op.get("completa", false), op.get("chance", 0.0))
	sim.race_level(op.get("nivel", 1.0))
	pit = 0
	for k in 32:
		rivals[k].node.visible = k < n - 1
	sim.set_autopilot(auto, 110.0, 0.0)
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--semente="):
			seed_ = int(arg.trim_prefix("--semente="))
	sim.race_setup(n, slot, seed_)
	_consumiveis()
	sim.set_paused(false)
	demo_on = false

func _rivals() -> void:
	if not rivals.is_empty():
		return
	var info: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://textures/pinturas/cores.json"))
	var junta := preload("res://junta.gd")
	var moveis: Array = ["wheel_FL", "wheel_FR", "wheel_RL", "wheel_RR"] + preload("res://danos.gd").ASAS
	for k in 32:
		var root := Node3D.new()
		add_child(root)
		var mc: bool = car_id.begins_with("mc40")
		var body: Node3D = junta.modelo("res://models/%s.glb" % (["mc40", "mc40_2022"][1 if k % 4 == 1 else 0] if mc else spec.model), moveis)
		body.position.y = -spec.cg
		root.add_child(body)
		var lv: int = k
		if sessao.get("tipo", "") == "online":            # todos veem a mesma pintura no mesmo carro
			lv = (k if k < int(sessao.lugar) else k + 1) % 32
		var c: Array = info.cor[lv]
		var b: Array = info.base[lv]
		var acc := Color(c[0], c[1], c[2]).linear_to_srgb()
		race_nums.append(info.num[lv])
		race_cols.append(Color(b[0], b[1], b[2]).linear_to_srgb())
		var own := {}
		for m: MeshInstance3D in body.find_children("*", "MeshInstance3D", true, false):
			for i in m.mesh.get_surface_count():
				var mat: StandardMaterial3D = m.mesh.surface_get_material(i)
				if mat == null or not mat.resource_name in (["paint", "livery"] if mc else ["paint", "accent"]):
					continue
				if not own.has(mat.resource_name):
					var d: StandardMaterial3D = mat.duplicate()
					if mc:                                 # MC40 do pelotao: a mesma pintura, tingida com a cor de cada numero
						d.albedo_color = Color.WHITE if k % 4 == 1 or k % 5 == 0 else Color(b[0], b[1], b[2]).linear_to_srgb().lerp(Color.WHITE, 0.15)
					elif mat.resource_name == "paint":
						d.albedo_texture = load("res://textures/pinturas/%02d.jpg" % (lv + 1))
					else:
						d.albedo_color = acc
					own[mat.resource_name] = d
				m.set_surface_override_material(i, own[mat.resource_name])
		var ws := []
		var rest := []
		for t in ["FL", "FR", "RL", "RR"]:
			var w: Node3D = body.find_child("wheel_" + t, true, false)
			ws.append(w)
			rest.append(w.position)
		rivals.append({"node": root, "wheels": ws, "rest": rest})

func _race_xf(i: int) -> Transform3D:
	var o := i * RS
	var v := func(a: int) -> Vector3: return Vector3(race[o + a], race[o + a + 1], race[o + a + 2])
	return Transform3D(Basis(v.call(3), v.call(6), v.call(9)), v.call(0))

func _race_update() -> void:
	race = sim.race_state()
	if race.is_empty():
		return
	var n := race.size() / RS
	for k in n - 1:
		var r: Dictionary = rivals[k]
		var o := (k + 1) * RS
		r.node.transform = _race_xf(k + 1)
		for i in 4:
			r.wheels[i].position = r.rest[i] + Vector3.UP * race[o + 12 + i * 2]
			r.wheels[i].basis = Basis(Vector3.UP, race[o + 20] if i < 2 else 0.0) * Basis(Vector3.RIGHT, -race[o + 13 + i * 2])
	var tw := []
	tw.resize(n)
	for i in n:
		tw[int(race[i * RS + 27])] = [race_nums[i], race_cols[i], i == 0, race[i * RS + 28], race[i * RS + 24], sim.track_length()]
	hud.tower = tw
	var info: Dictionary = sim.race_info()
	var len_: float = sim.track_length()
	hud.lap = maxi(int(floor(race[28] / len_)) + 1, 0)
	hud.voltas = info.laps
	hud.flag = ""
	hud.dica = ""
	if info.over:
		hud.flag = "QUADRICULADA: VOCÊ EM %dº" % (int(race[27]) + 1)
		if film >= 0.0 and sim.net_role() == 0 and not menu.visible and info.fin > 0.0 and info.clock > info.fin + 6.0:
			menu.resultado(sim.race_result())
	elif info.phase == 0:
		hud.flag = "FORMAÇÃO: 11 FILAS DE 3" if track == "ims" else "FORMAÇÃO: FILA DUPLA"
		if info.zone:
			hud.dica = "Zona de largada: %s" % ("você é o líder, acelere quando quiser" if info.lead else "o líder decide")
		elif info.to_hand > 0.0:
			hud.dica = "Assuma o volante em %d m" % int(info.to_hand)
	elif info.phase == 2:
		hud.flag = "AMARELA: " + ["BOX FECHADO", "BOX ABERTO", "RELARGADA NESTA VOLTA"][info.step]
		if info.zone:
			hud.dica = "Zona de relargada: %s" % ("você é o líder, acelere quando quiser" if info.lead else "o líder decide")
		elif info.follow >= 0:
			hud.dica = "Siga o #%s" % race_nums[info.follow]
		elif info.lead:
			hud.dica = "Siga o safety car"
	elif info.clock - info.green < 4.0:
		hud.flag = "BANDEIRA VERDE"
	elif hud.lap > 1 and fposmod(race[28], len_) < 350.0:
		hud.flag = "VOLTA %d" % hud.lap if hud.lap != info.laps else "ÚLTIMA VOLTA"
	if film == 0.0:
		spotter.atualiza(get_process_delta_time(), race, info, tele)
		hud.spotter = spotter.texto
	if info.takeover > 0.0:
		hud.dica = "Você assume o volante em %d s" % ceili(info.takeover)
	if info.pen > 0.0:
		hud.dica = "Punição: +%d s" % int(info.pen)

func _keyboard(dt: float) -> void:
	var v: float = max(tele.get("speed", 0.0), 5.0)
	var dir := Input.get_axis("ui_right", "ui_left")
	# Limite de volante conforme a velocidade: no teclado nao da para dosar 370 km/h.
	var limit: float = minf(3.2, minf(0.12, 38.0 / (v * v)) * (spec.wheelbase + 0.0009 * v * v) * spec.ratio)
	kb_steer = move_toward(kb_steer, dir * limit, limit * dt * (2.2 if dir != 0.0 else 4.0))
	sim.set_keyboard(kb_steer, Input.get_action_strength("ui_up"), Input.get_action_strength("ui_down"), Input.is_key_pressed(KEY_SPACE))

func _camera(dt: float) -> void:
	var x: Transform3D = car.transform
	var inside := cam_mode == Cam.COCKPIT
	for n in hidden_in_cockpit:
		n.visible = not inside
	cam.fov = 62.0
	match cam_mode:
		Cam.COCKPIT:
			cam.transform = x * Transform3D(Basis(Vector3.RIGHT, deg_to_rad(spec.tilt)), spec.eye - Vector3(0, spec.cg, spec.front))
		Cam.TCAM:
			cam.transform = x * Transform3D(Basis(Vector3.RIGHT, deg_to_rad(-7.0)), spec.top - Vector3(0, spec.cg, spec.front))
		Cam.CHASE:
			chase_dir = chase_dir.lerp(-x.basis.z, 1.0 - exp(-dt * 9.0)).normalized()
			cam.look_at_from_position(x.origin - chase_dir * 6.2 + Vector3.UP * 1.65, x.origin + chase_dir * 6.0 + Vector3.UP * 0.4)
		Cam.TV:
			var step := 380.0 if track == "ims" else 210.0
			var post: float = (floor(tele.s / step) + 0.55) * step
			tv_s = post
			var p: Vector3 = sim.track_point(post, 24.0 if track == "ims" else 13.0) + Vector3.UP * (7.0 if track == "ims" else 4.5)
			cam.look_at_from_position(p, x.origin)
			cam.fov = clampf(rad_to_deg(2.0 * atan(7.0 / p.distance_to(x.origin))), 5.0, 55.0)

func _sound() -> void:
	if fio_som and film == 0.0:
		trava_som.lock()
		ouvido = [cam_mode as int, cam.global_position, cam.global_transform.basis.x, Vector3.ZERO if cam_mode == Cam.TV else tele.vel, menu.visible]
		trava_som.unlock()
		return
	if fio_som:                            # gravando video: o som acompanha o quadro, sem fio separado
		som_fim = true
		fio_som.wait_to_finish()
		fio_som = null
	var n := synth.get_frames_available()
	if n <= 0:
		return
	var mic := cam_mode as int         # COCKPIT, TCAM, CHASE, TV: mesma ordem dos pontos de captura
	var buf: PackedVector2Array = sim.render_audio(mic, cam.global_position, cam.global_transform.basis.x, Vector3.ZERO if cam_mode == Cam.TV else tele.vel, n)
	if menu.visible:
		buf.fill(Vector2.ZERO)
	synth.push_buffer(buf)

# Balanco da camera no ar sujo (amplitude estimada, ate 0,25 grau).
func _shake(dt: float) -> void:
	shake_t += dt
	if cam_mode == Cam.TV:
		return
	var a: float = deg_to_rad(clampf(tele.turb * 2.4, 0.0, 0.25))
	var t := shake_t * TAU
	cam.rotate_object_local(Vector3.RIGHT, a * (0.6 * sin(t * 9.1) + 0.4 * sin(t * 14.7 + 1.3)))
	cam.rotate_object_local(Vector3.BACK, a * (0.6 * sin(t * 7.3 + 0.5) + 0.4 * sin(t * 17.9)))

func _at(s: float, lat: float, h: float) -> Vector3:
	return sim.track_point(fposmod(s, sim.track_length()), lat) + Vector3.UP * h

# Direcao do video da corrida: planos amarrados a posicao do carro 26.
func _direct(clock: float, green: float) -> void:
	var p := race[28]                      # metros do carro 26 desde a linha
	var s: float = race[25]
	if p > sim.track_length() + 150.0 and p < sim.track_length() * film_laps - 220.0:
		_direct2(fposmod(p, sim.track_length()), s)
		return
	if p >= sim.track_length() * film_laps - 220.0:
		p = 9000.0
	var lead := 0
	for i in 33:
		if int(race[i * RS + 27]) == 0:
			lead = i
	var ls := race[lead * RS + 25]
	cam.fov = 60.0
	if clock < 4.5:
		cam_mode = Cam.CHASE
		cam.look_at_from_position(_at(ls + 34.0 - clock * 2.0, 2.0, 7.5), _at(ls - 40.0, 0.0, 0.0))
		cam.fov = 48.0
	elif clock < 8.5:
		cam_mode = Cam.CHASE
		cam.look_at_from_position(_at(s - 42.0, 0.0, 15.0), _at(s + 35.0, 0.0, 0.0))
	elif (green < 0.0 or clock < green + 3.6) and ls > 700.0 and ls < 3500.0:      # lider longe da reta principal: dali a camera so veria arquibancada
		cam_mode = Cam.COCKPIT if int(clock / 7.0) % 2 else Cam.CHASE
		_camera(0.016)
		if cam_mode == Cam.CHASE:
			cam.look_at_from_position(_at(ls + 30.0, 1.0, 6.5), _at(ls - 30.0, 0.0, 0.0))
	elif green < 0.0 or clock < green + 3.6:
		cam_mode = Cam.TV
		cam.look_at_from_position(_at(45.0, 20.0, 6.0), _at(ls - 25.0, 0.0, 0.5))
		cam.fov = clampf(rad_to_deg(2.0 * atan(9.0 / cam.position.distance_to(_at(ls, 0.0, 0.5)))), 9.0, 46.0)
	elif p < 560.0:
		cam_mode = Cam.COCKPIT
		_camera(0.016)
	elif p < 980.0:
		cam_mode = Cam.CHASE
		_camera(0.016)
	elif p < 1450.0:
		cam_mode = Cam.TCAM
		_camera(0.016)
	elif p < 1850.0:
		cam_mode = Cam.CHASE
		cam.look_at_from_position(_at(s - 24.0, 3.0, 8.0), _at(s + 45.0, 0.0, 0.0))
	elif p < 2330.0:
		cam_mode = Cam.TV
		cam.look_at_from_position(_at(2130.0, 22.0, 5.0), car.position)
		cam.fov = clampf(rad_to_deg(2.0 * atan(11.0 / cam.position.distance_to(car.position))), 7.0, 50.0)
	elif p < 3080.0:
		cam_mode = Cam.COCKPIT
		_camera(0.016)
	elif p < 3480.0:
		cam_mode = Cam.CHASE
		_camera(0.016)
	elif p < 3800.0:
		cam_mode = Cam.TCAM
		_camera(0.016)
	else:
		cam_mode = Cam.TV
		cam.look_at_from_position(_at(40.0, 20.0, 5.0), car.position)
		cam.fov = clampf(rad_to_deg(2.0 * atan(11.0 / cam.position.distance_to(car.position))), 9.0, 50.0)
	for n in hidden_in_cockpit:
		n.visible = cam_mode != Cam.COCKPIT
	_shake(get_process_delta_time())

# Planos da segunda volta em diante.
func _direct2(q: float, s: float) -> void:
	cam_mode = Cam.TCAM
	if q < 820.0 or (q > 2950.0 and q < 3700.0):
		cam_mode = Cam.COCKPIT
	elif (q > 1250.0 and q < 1650.0) or (q > 2330.0 and q < 2950.0):
		cam_mode = Cam.CHASE
	elif q > 1650.0 and q < 2330.0:
		cam_mode = Cam.TV
		cam.look_at_from_position(_at(2060.0, 21.0, 3.5), car.position)
		cam.fov = clampf(rad_to_deg(2.0 * atan(8.0 / cam.position.distance_to(car.position))), 6.0, 50.0)
	elif q >= 3700.0:
		cam_mode = Cam.CHASE
		cam.fov = 60.0
		cam.look_at_from_position(_at(s - 20.0, 2.0, 7.0), _at(s + 45.0, 0.0, 0.0))
	if cam_mode in [Cam.COCKPIT, Cam.TCAM] or (cam_mode == Cam.CHASE and q < 3700.0):
		_camera(0.016)
	for n in hidden_in_cockpit:
		n.visible = cam_mode != Cam.COCKPIT
	_shake(get_process_delta_time())

func _film_race() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--voltas="):
			film_laps = maxi(int(a.trim_prefix("--voltas=")), 1)
	sim.set_manual(true)
	start_race()
	film = -1.0                            # camera por conta de _direct
	var t := 0.0
	var log_ := -1
	while true:
		await get_tree().process_frame
		var dt := get_process_delta_time()
		t += dt
		if race.is_empty():
			continue
		var info: Dictionary = sim.race_info()
		if int(t) / 4 != log_:
			log_ = int(t) / 4
			print("%.1fs verde=%.1f s=%.0f P%d %.0f km/h vacuo %.2f turb %.2f toques %d cam %d" % [t, info.green, race[25], int(race[27]) + 1, race[24] * 3.6, tele.def, tele.turb, info.touches, cam_mode])
		if race[28] > sim.track_length() * film_laps + 130.0 or t > 40.0 + 55.0 * film_laps:
			break
	get_tree().quit()

# Gravacao com --write-movie: fisica presa ao relogio do video, para imagem e som sairem sincronizados.
func _film() -> void:
	sim.set_manual(true)
	demo()
	hud.note = ""
	film = 42.0 if track == "ims" else 100.0
	if track != "ims":
		demo_t = -1.0e9                    # volta inteira: cortes pela posicao na pista
	var fim := 0.0
	var volta := false
	while tele.is_empty():
		await get_tree().process_frame
	var lines := []
	var g := -1
	var t := 0.0
	while t < film:
		await get_tree().process_frame
		t += get_process_delta_time()
		if track != "ims":
			var q: float = tele.s / sim.track_length()
			cam_mode = Cam.TCAM if q > 0.30 and q < 0.43 and volta else Cam.CHASE if q > 0.60 and q < 0.72 and volta and not "--onboard" in OS.get_cmdline_user_args() else Cam.COCKPIT
			if not volta and q < 0.5:
				volta = true
			elif volta and fim == 0.0 and q < 0.02 and t > 30.0:
				fim = t
				print("volta completa: %.2f s, ultima %.3f" % [t, tele.get("last_lap", 0.0)])
			if fim > 0.0 and t > fim + 3.0:
				break
		gear_log[tele.gear] = gear_log.get(tele.gear, 0.0) + get_process_delta_time()
		if tele.gear != g:
			g = tele.gear
			lines.append("%.1fs s=%.0f %dª %.0f km/h %d rpm" % [t, tele.s, g, tele.speed * 3.6, tele.rpm])
	print("marchas (s): ", gear_log, "\n", "\n".join(lines))
	get_tree().quit()

# Modo de verificacao: fotos de cada camera com o piloto automatico.
func _shots() -> void:
	var dir := ProjectSettings.globalize_path("res://../build/shots/")
	menu.visible = false
	sim.set_paused(false)
	demo()
	demo_t = -1.0e9
	await get_tree().create_timer(8.0).timeout
	var i := 0
	for mode in [Cam.COCKPIT, Cam.CHASE, Cam.TCAM, Cam.TV]:
		cam_mode = mode
		var t0 := Time.get_ticks_usec()
		for k in 90:
			await get_tree().process_frame
		var ms := (Time.get_ticks_usec() - t0) / 90000.0
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png(dir + "g%d.png" % i)
		print("camera %d: %.2f ms/quadro  s=%.0f v=%.0f mph passo_max=%.3f ms" % [mode, ms, tele.s, tele.speed * 2.23694, tele.step_ms])
		i += 1
	menu.visible = true
	await get_tree().create_timer(0.3).timeout
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(dir + "g_menu.png")
	get_tree().quit()

# Inspecao da pista: fotos paradas, sem carro, em pontos fixos ao longo da volta.
func _look() -> void:
	set_process(false)
	menu.visible = false
	hud.visible = false
	car.visible = false
	cam.fov = 60.0
	var len_: float = sim.track_length()
	var at := []
	for i in 8:
		at.append(len_ * i / 8.0 + 120.0)
	if track == "taruma":
		at = [40.0, 225.0, 275.0, 320.0, 400.0, 560.0, 735.0, 1060.0, 1365.0, 1500.0, 1700.0, 1970.0, 2100.0, 2290.0, 2600.0, 2740.0]
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--at="):
			at = Array(arg.trim_prefix("--at=").split(",")).map(func(x): return float(x))
	var alto := 1.0
	var desv := 0.0                      # camera deslocada para o lado (m)
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--desv="):
			desv = float(arg.trim_prefix("--desv="))
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--alto="):
			alto = float(arg.trim_prefix("--alto="))
	if "--amarela" in OS.get_cmdline_user_args() and track != "ims":        # confere postos com o safety car na pista
		equipe._postos_mexe({"phase": 2}, 0.3)
	for i in at.size():
		var s: float = at[i]
		var a: Vector3 = sim.track_point(s, desv) + Vector3.UP * alto
		var b: Vector3 = sim.track_point(fmod(s + 30.0, len_), desv * 1.45) + Vector3.UP * maxf(0.8, alto - 9.0)
		if "--topo" in OS.get_cmdline_user_args():                  # de cima, norte para cima: 150 m de altura de quadro, para comparar com a foto aerea
			cam.far = 1000.0
			cam.look_at_from_position(sim.track_point(s, 0.0) + Vector3.UP * 129.9, sim.track_point(s, 0.0), Vector3.FORWARD)
		else:
			cam.look_at_from_position(a, b)
		for k in 6:
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png(ProjectSettings.globalize_path("res://../build/shots/l%02d.png" % i))
	get_tree().quit()

# Inspecao do carro: parado na pista, fotos em volta e do banco do piloto. Lista: posicao, alvo (referencial do carro, chao = 0), abertura.
func _fotos() -> void:
	menu.visible = false
	hud.visible = false
	sim.reset_car(260.0 if track == "taruma" else 40.0 if track == "stpete" else sim.track_length() - 130.0, 0.0, 0.0)
	sim.set_paused(false)
	await get_tree().create_timer(1.5).timeout
	set_process(false)
	var views := {
		"q1": [Vector3(4.4, 1.7, -5.6), Vector3(0.1, 0.42, 0.1), 32.0], "q2": [Vector3(-4.6, 2.2, 5.6), Vector3(0, 0.45, 0.2), 32.0],
		"lado": [Vector3(9.5, 0.9, 0.1), Vector3(0, 0.55, 0.1), 31.0], "frente": [Vector3(0, 1.2, -9.0), Vector3(0, 0.55, 0), 17.0],
		"bico": [Vector3(1.7, 1.25, -4.4), Vector3(0, 0.45, -1.0), 42.0], "cabine": [Vector3(1.6, 1.65, -1.9), Vector3(0, 0.78, -0.2), 40.0],
		"traseira": [Vector3(2.2, 1.35, 4.6), Vector3(0, 0.45, 1.4), 42.0], "piloto": [Vector3(0, spec.eye.y, spec.eye.z - spec.front), Vector3(0, spec.eye.y - 0.2, spec.eye.z - spec.front - 4.0), 62.0]}
	for n: String in views:
		var v: Array = views[n]
		for part in hidden_in_cockpit:
			part.visible = n != "piloto"
		var up: Vector3 = car.transform.basis.y
		cam.fov = v[2]
		cam.look_at_from_position(car.transform * (v[0] - Vector3(0, spec.cg, 0)), car.transform * (v[1] - Vector3(0, spec.cg, 0)), up)
		for k in 8:
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png(ProjectSettings.globalize_path("res://../build/shots/%s_%s.png" % [spec.model, n]))
	get_tree().quit()
