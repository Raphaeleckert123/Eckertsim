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
