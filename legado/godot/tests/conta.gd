extends SceneTree
# Quantos objetos cada parte da cena tem
func conta(n: Node) -> Array:
	var r := [1, 0, 0]
	if n is GeometryInstance3D:
		r[1] = 1
		var me: Mesh = n.mesh if n is MeshInstance3D else n.multimesh.mesh if n is MultiMeshInstance3D and n.multimesh else null
		r[2] = me.get_surface_count() if me else 0
	for x in n.get_children():
		var q := conta(x)
		for k in 3:
			r[k] += q[k]
	return r
func _initialize() -> void:
	var m = load("res://main.tscn").instantiate()
	root.add_child(m)
	await create_timer(1.0).timeout
	m.start_race(true, 10, 3, 20)
	await create_timer(1.0).timeout
	var l := []
	for x in m.get_children():
		var q := conta(x)
		l.append([q[1], "%-34s nos %5d  desenhaveis %5d  superficies %5d  %s" % [x.name, q[0], q[1], q[2], x.scene_file_path]])
	l.sort_custom(func(a, b): return a[0] > b[0])
	for x in l.slice(0, 16):
		print(x[1])
	print("filhos ", l.size())
	quit()
