shader_type spatial;
// Vidro do retrovisor: imagem da camera de tras, invertida como num espelho. Cada lado ve a sua metade, com sobra no meio.
uniform sampler2D img : source_color, filter_linear, repeat_disable;
uniform vec4 esq; uniform vec4 dir; uniform mat4 para_carro; varying vec3 p;
void vertex() { p = (para_carro * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	bool e = p.x < 0.0; vec4 r = e ? esq : dir; vec2 u = clamp((p.xy - r.xy) / r.zw, 0.0, 1.0);
	float x = e ? mix(0.0, 0.62, u.x) : mix(0.38, 1.0, u.x);
	ALBEDO = vec3(0.0); EMISSION = texture(img, vec2(1.0 - x, 1.0 - u.y)).rgb * 0.85; ROUGHNESS = 0.08; SPECULAR = 0.4;
}
