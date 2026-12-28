extends Node
# Lista volante e pedais que o jogo enxerga; nao liga forca nenhuma. --volante
var main: Node3D
func _ready() -> void:
	await get_tree().create_timer(1.5).timeout
	var d: Array = main.sim.devices()
	print("DISPOSITIVOS ", d.size())
	for i in d.size():
		print(d[i], " eixos ", main.sim.device_state(i).axes.slice(0, 8), " ligado ", main.sim.device_state(i).get("connected"))
	get_tree().quit()
