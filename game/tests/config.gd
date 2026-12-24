extends SceneTree
# Configuracoes no menu inicial: abre, muda, fecha, e a escolha chega na pista. Usa um arquivo proprio, nao mexe nas escolhas do jogador.
const Menu := preload("res://menu.gd")
var ok := true
func diz(c: bool, n: String) -> void:
	print(("ok    " if c else "FALHA ") + n)
	ok = ok and c
func foto(n: String) -> void:
	if DisplayServer.get_name() != "headless":
		await create_timer(0.5).timeout
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png(ProjectSettings.globalize_path("res://../build/shots/%s.png" % n))
func _initialize() -> void:
	roda.call_deferred()
func roda() -> void:
	Menu.arquivo = "user://teste_config.json"
	if FileAccess.file_exists(Menu.arquivo):
		DirAccess.remove_absolute(ProjectSettings.globalize_path(Menu.arquivo))
	change_scene_to_file("res://inicio.tscn")
	await create_timer(0.6).timeout
	var i: Control = current_scene
	i.pista = "taruma"
	i.carro = "mc40"
	i.tipo = "treino"
	i.uso.litros = 35.0
	i._atualiza()
	await foto("inicio_cfg0")
	var t0 := Time.get_ticks_msec()
	i.configura()
	print("      abriu em %d ms" % (Time.get_ticks_msec() - t0))
	await process_frame
	var p = i.config
	diz(p != null and p.visible and not i.corpo.visible, "painel aberto por cima do menu inicial")
	for a in p.abas.get_tab_count():
		p.abas.current_tab = a
		await foto("cfg_%d" % a)
	p.cfg.eletronica.abs = 0.4
	p.cfg.grafico = 1.0
	p.cfg.ajuda_vol.est = 0.35
	p._apply()
	p.toggle()
	await process_frame
	diz(i.config == null and i.corpo.visible, "fechou e voltou ao menu inicial")
	diz(i.cfg.eletronica.abs == 0.4 and i.cfg.grafico == 1.0 and i.uso.litros == 35.0, "escolhas guardadas")
	i._ir()
	var t := 0.0
	while not (current_scene is Node3D) and t < 40.0:
		await create_timer(0.2).timeout
		t += 0.2
	await create_timer(1.5).timeout
	var m = current_scene
	diz(m.menu.cfg.eletronica.abs == 0.4 and m.menu.cfg.ajuda_vol.est == 0.35 and m.menu.cfg.grafico == 1.0, "a pista usa o que foi escolhido no menu inicial")
	m.bordo.sel = m.bordo.itens().find("abs")
	m.bordo.faz("mais")
	diz(is_equal_approx(m.menu.cfg.eletronica.abs, 0.5), "ABS sobe um ponto andando")
	m.bordo.faz("baixo")
	for k in 12:
		m.bordo.faz("menos")
	diz(m.menu.cfg.eletronica.tc == 0.0, "TC vai ate desligado")
	await process_frame
	await process_frame
	diz(m.tele.get("n_abs", -1) == 5 and m.tele.get("n_tc", -1) == 0, "painel do carro mostra ABS e TC")
	await process_frame
	diz(m.hud.painel.size() == m.bordo.itens().size(), "painel a bordo aberto com %d ajustes" % m.hud.painel.size())
	var e := InputEventKey.new()
	e.keycode = KEY_PAGEDOWN
	e.pressed = true
	var s0: int = m.bordo.sel
	m.bordo._input(e)
	diz(m.bordo.sel == s0 + 1, "tecla configurada anda no painel")
	m.menu.visible = true
	m.menu.espera = ["tecla", "abre"]
	e.keycode = KEY_J
	m.menu._input(e)
	m.menu.visible = false
	diz(int(m.menu.cfg.bordo_tecla.abre) == KEY_J, "botao do painel reconfigurado")
	await foto("bordo")
	DirAccess.remove_absolute(ProjectSettings.globalize_path(Menu.arquivo))
	print("CONFIG OK" if ok else "CONFIG FALHOU")
	quit(0 if ok else 1)
