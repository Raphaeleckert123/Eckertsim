shader_type spatial;
// Asfalto de Taruma: brita aparente (2 mm por ponto), emendas de pavimentacao, trincas seladas, borracha, freadas e poeira.
uniform sampler2D asf : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D asf_n : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D pista : filter_linear_mipmap_anisotropic, repeat_enable;      // volta x afastamento: R borracha, G freada, B poeira
uniform sampler2D remendo : filter_linear_mipmap_anisotropic, repeat_enable;
global uniform float agua;                                    // 0 seco, 1 encharcado
uniform sampler2D baixo : filter_linear_mipmap_anisotropic, repeat_enable;      // onde a agua para
uniform float volta = 3014.0; uniform bool simples = false; uniform bool rua = false; uniform bool placas = false; uniform float tom = 1.0;
void fragment() {
	vec2 m = vec2(UV.x, 1.0 - UV.y) * 12.0;                    // metros: ao longo, para a esquerda
	vec2 w = m / 2.6; vec3 a = texture(asf, w).rgb, a2 = texture(asf, w.yx * 0.31 + 0.27, 3.5).rgb;
	float g = texture(asf, m * vec2(0.008, 0.021), 3.0).g, perto = 1.0 - smoothstep(20.0, 70.0, -VERTEX.z);
	vec3 c = mix(vec3(0.137), a, 0.35 + 0.35 * perto) * (0.90 + 0.75 * a2.g) * (0.86 + 1.0 * g) * tom * 0.92;
	vec3 r = texture(remendo, m / 16.0).rgb; r.b = max(r.b, 0.8 * texture(remendo, m.yx / 21.0 + 0.4).b); float ro = 0.90;
	c *= 1.0 + (r.g - 0.5) * 0.55; c = mix(c, vec3(0.045), r.r * 0.55); ro = mix(ro, 0.62, r.r * 0.6); c *= 1.0 - 0.34 * smoothstep(0.35, 1.0, r.b);
	if (!simples) {
		float j = min(min(abs(m.y - 3.6), abs(m.y + 3.4)), abs(m.y - 0.05)); c *= 1.0 - 0.20 * (1.0 - smoothstep(0.012, 0.05, j)); c *= m.y > 3.6 ? 1.05 : m.y > 0.05 ? 0.96 : m.y > -3.4 ? 1.03 : 0.95;
		vec3 p = texture(pista, vec2(m.x / volta, clamp((m.y + 9.0) / 18.0, 0.003, 0.997))).rgb; float s = 0.75 + 0.5 * a.g / 0.14;
		c *= 1.0 - clamp(p.r * 0.46, 0.0, 0.55); c = mix(c, vec3(0.022), p.g * clamp(s, 0.4, 1.0) * 0.72); c = mix(c, vec3(0.27, 0.155, 0.095) * (0.6 + 2.8 * a.g), p.b * 0.40); ro = mix(ro, 0.74, clamp(p.r + p.g, 0.0, 1.0));
	}
	if (placas) {                                              // concreto de rua: placas de 4,6 x 3,7 m, juntas seladas, manchas
		vec2 pl = m / vec2(4.6, 3.7); vec2 f_ = abs(fract(pl) - 0.5) * vec2(4.6, 3.7); vec2 j2 = vec2(2.3, 1.85) - f_; float jt = 1.0 - smoothstep(0.008, 0.035, min(j2.x, j2.y)), id = fract(sin(dot(floor(pl), vec2(12.99, 78.23))) * 43758.5);
		c = vec3(0.335, 0.325, 0.300) * (0.88 + 0.16 * id) * (0.72 + 1.1 * a.g + 0.9 * (g - 0.137)) * (1.0 + (r.g - 0.5) * 0.4); c = mix(c, vec3(0.07), max(jt * 0.75, r.r * 0.45)); ro = 0.86;
	}
	if (rua) { float t_ = exp(-pow(UV2.x * 12.0 / 1.8, 2.0)); c *= 1.0 - 0.42 * t_; ro = mix(ro, 0.74, t_); }      // borracha na linha ideal
	ALBEDO = c; ROUGHNESS = ro; SPECULAR = 0.32; NORMAL_MAP = texture(asf_n, w).rgb; NORMAL_MAP_DEPTH = 0.75 * perto;
	if (agua > 0.0) {                                          // molhado escurece e brilha; agua parada nas partes baixas e nas trincas
		float mo = smoothstep(0.0, 0.5, agua), on = texture(baixo, m * vec2(0.0045, 0.022)).r * 0.75 + texture(baixo, m * vec2(0.021, 0.06) + 0.3).r * 0.25, pc = smoothstep(0.66 - 0.16 * agua, 0.76 - 0.14 * agua, on) * smoothstep(0.3, 0.8, agua);
		ALBEDO *= mix(1.0, 0.50, mo); ROUGHNESS = mix(mix(ro, 0.50 - 0.10 * agua, mo), 0.07, pc); SPECULAR = mix(0.32, mix(0.36, 0.5, pc), mo); NORMAL_MAP_DEPTH *= 1.0 - 0.9 * pc;
	}
}
