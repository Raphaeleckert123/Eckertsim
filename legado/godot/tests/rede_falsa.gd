extends "res://rede.gd"
# So para o teste do fiscal: diz ser de outra versao ou de outra fisica.
var caso := ""
func texto(d: Dictionary) -> void:
	if d.get("t", "") == "oi":
		if caso == "versao":
			d.jogo = "0.1"
		else:
			d.fisica = "outra"
	super.texto(d)
