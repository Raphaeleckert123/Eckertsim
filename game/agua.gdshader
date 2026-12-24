shader_type spatial;
// Agua da marina e da baia: cor funda, ondinhas em duas escalas e reflexo do ceu.
uniform sampler2D onda : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
varying vec3 mundo;
void vertex() { mundo = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	vec2 p = mundo.xz; float longe = smoothstep(60.0, 600.0, -VERTEX.z);
	vec3 a = texture(onda, p / 9.0 + TIME * vec2(0.020, 0.013)).rgb, b = texture(onda, p.yx / 31.0 - TIME * vec2(0.007, 0.011)).rgb;
	NORMAL_MAP = mix(a, b, 0.5); NORMAL_MAP_DEPTH = mix(0.55, 0.18, longe);
	ALBEDO = vec3(0.012, 0.050, 0.055); ROUGHNESS = mix(0.10, 0.24, longe); SPECULAR = 0.6; METALLIC = 0.0;
	TANGENT = normalize((VIEW_MATRIX * vec4(1.0, 0.0, 0.0, 0.0)).xyz); BINORMAL = normalize((VIEW_MATRIX * vec4(0.0, 0.0, -1.0, 0.0)).xyz);
}
