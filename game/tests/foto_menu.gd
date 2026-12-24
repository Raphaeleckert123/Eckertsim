extends Node
var main: Node3D
func _ready() -> void:
	for k in 2:
		main.menu.visible = true
		main.menu.find_children("*", "TabContainer", true, false)[0].current_tab = [0, 3][k]
		await get_tree().create_timer(1.0).timeout
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png(ProjectSettings.globalize_path("res://../build/shots/menu%d.png" % k))
	get_tree().quit()
