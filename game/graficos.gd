extends RefCounted
## Niveis de qualidade grafica. aplica() vale na hora, sem reabrir o jogo.
const NOMES := ["Baixa", "Média", "Alta", "Ultra"]
# escala da imagem 3D, serrilhado, alcance e tamanho da sombra, oclusao, retrovisor (0 desligado, 1 leve, 2 com sombra)
const NIVEL := [
	{"escala": 0.67, "msaa": Viewport.MSAA_DISABLED, "fxaa": true, "sombra": 120.0, "mapa": 2048, "cortes": 2, "ssao": false, "ret": 1, "lod": 3.0},
	{"escala": 0.80, "msaa": Viewport.MSAA_2X, "fxaa": false, "sombra": 200.0, "mapa": 2048, "cortes": 4, "ssao": false, "ret": 1, "lod": 1.5},
	{"escala": 1.00, "msaa": Viewport.MSAA_2X, "fxaa": false, "sombra": 400.0, "mapa": 4096, "cortes": 4, "ssao": true, "ret": 1, "lod": 1.0},
	{"escala": 1.00, "msaa": Viewport.MSAA_4X, "fxaa": false, "sombra": 450.0, "mapa": 4096, "cortes": 4, "ssao": true, "ret": 2, "lod": 1.0},
]
const CAMADA_SOL := 1 << 9          # o sol com sombra so vale para a camera principal
const CAMADA_SOL2 := 1 << 10        # copia sem sombra, so para o retrovisor leve

static func aplica(main: Node3D, nivel: int, quadros: int) -> void:
	var q: Dictionary = NIVEL[clampi(nivel, 0, 3)]
	Engine.max_fps = quadros
	var vp := main.get_viewport()
	vp.scaling_3d_mode = Viewport.SCALING_3D_MODE_FSR if q.escala < 1.0 else Viewport.SCALING_3D_MODE_BILINEAR
	vp.scaling_3d_scale = q.escala
	vp.msaa_3d = q.msaa
	vp.screen_space_aa = Viewport.SCREEN_SPACE_AA_FXAA if q.fxaa else Viewport.SCREEN_SPACE_AA_DISABLED
	vp.mesh_lod_threshold = q.lod
	RenderingServer.directional_shadow_atlas_set_size(q.mapa, true)
	if main.sol:
		main.sol.directional_shadow_max_distance = q.sombra
		main.sol.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS if q.cortes == 4 else DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
	if main.ambiente_:
		main.ambiente_.ssao_enabled = q.ssao
	main.ret_modo = q.ret
	if main.ret_cam:
		main.ret_cam.cull_mask = 0xFFFFF & ~(CAMADA_SOL if q.ret == 1 else CAMADA_SOL2)
		main.ret_cam.far = 350.0 if q.ret == 1 else 700.0
		main.ret_vp.msaa_3d = Viewport.MSAA_DISABLED if q.ret == 1 else Viewport.MSAA_2X
	if main.cam:
		main.cam.cull_mask = 0xFFFFF & ~CAMADA_SOL2

const FILTROS := ["Natural", "Transmissão de TV", "Cinema", "Cores vivas"]
const HORAS := ["Manhã", "Dia", "Fim de tarde"]
# contraste, saturacao, exposicao, brilho, sombra e luz da curva de cor, vinheta
const FILTRO := [
	{"con": 1.00, "sat": 1.00, "exp": 1.00, "glow": 0.25, "esc": Color(0, 0, 0), "cla": Color(1, 1, 1), "vin": 0.0},
	{"con": 1.05, "sat": 1.10, "exp": 1.06, "glow": 0.32, "esc": Color(0.012, 0.016, 0.022), "cla": Color(1, 0.995, 0.975), "vin": 0.10},
	{"con": 1.08, "sat": 0.88, "exp": 0.95, "glow": 0.45, "esc": Color(0.010, 0.026, 0.040), "cla": Color(1, 0.965, 0.90), "vin": 0.32},
	{"con": 1.08, "sat": 1.24, "exp": 1.03, "glow": 0.28, "esc": Color(0, 0, 0), "cla": Color(1, 1, 1), "vin": 0.0},
]
# altura e lado do sol, cor, forca, horizonte e quanto o ceu esquenta
const HORA := [
	{"rot": Vector3(-27, 70, 0), "cor": Color(1.0, 0.89, 0.74), "luz": 2.2, "hz": Color(0.84, 0.86, 0.88), "q": 0.25, "nev": 1.5},
	{"rot": Vector3(-52, 40, 0), "cor": Color(1.0, 0.95, 0.87), "luz": 2.4, "hz": Color(0.80, 0.85, 0.90), "q": 0.0, "nev": 1.0},
	{"rot": Vector3(-13, -62, 0), "cor": Color(1.0, 0.80, 0.60), "luz": 2.2, "hz": Color(0.90, 0.80, 0.70), "q": 1.0, "nev": 1.3},
]

static func visual(main: Node3D, filtro: int, hora: int) -> void:
	var env: Environment = main.ambiente_
	if env == null:
		return
	var f: Dictionary = FILTRO[clampi(filtro, 0, 3)]
	if not env.has_meta("base"):
		env.set_meta("base", [env.adjustment_contrast if env.adjustment_enabled else 1.0, env.adjustment_saturation if env.adjustment_enabled else 1.0, env.tonemap_exposure, env.fog_density])
	var b: Array = env.get_meta("base")
	env.adjustment_enabled = true
	env.adjustment_contrast = b[0] * f.con
	env.adjustment_saturation = b[1] * f.sat
	env.tonemap_exposure = b[2] * f.exp
	env.glow_intensity = f.glow
	if f.esc == Color(0, 0, 0) and f.cla == Color(1, 1, 1):
		env.adjustment_color_correction = null
	else:
		var g := Gradient.new()
		g.set_color(0, f.esc)
		g.set_color(1, f.cla)
		var t := GradientTexture1D.new()
		t.gradient = g
		env.adjustment_color_correction = t
	if main.molhada <= 0.0 and main.sol:
		var h: Dictionary = HORA[clampi(hora, 0, 2)]
		for s: DirectionalLight3D in [main.sol, main.sol2]:
			s.rotation_degrees = h.rot
			s.light_color = h.cor
			s.light_energy = h.luz
		env.fog_density = b[3] * h.nev
		env.fog_light_color = Color(0.78, 0.84, 0.90).lerp(Color(0.88, 0.74, 0.60), h.q)
		main.ceu_mat.set_shader_parameter("horizonte", Vector3(h.hz.r, h.hz.g, h.hz.b))
		main.ceu_mat.set_shader_parameter("quente", h.q)
	if main.vinheta == null and f.vin > 0.0:
		var cl := CanvasLayer.new()
		cl.layer = -1                 # por baixo dos mostradores
		main.add_child(cl)
		var r := ColorRect.new()
		r.set_anchors_preset(Control.PRESET_FULL_RECT)
		r.mouse_filter = Control.MOUSE_FILTER_IGNORE
		var m := ShaderMaterial.new()
		m.shader = Shader.new()
		m.shader.code = "shader_type canvas_item; uniform float f = 0.0; void fragment() { vec2 p = UV - 0.5; COLOR = vec4(0.0, 0.0, 0.0, f * smoothstep(0.18, 0.62, dot(p, p) * 1.25)); }"
		r.material = m
		cl.add_child(r)
		main.vinheta = r
	if main.vinheta:
		main.vinheta.visible = f.vin > 0.0
		(main.vinheta.material as ShaderMaterial).set_shader_parameter("f", f.vin * 1.6)
