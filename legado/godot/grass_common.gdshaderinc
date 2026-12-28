// Grama com textura de laminas em duas escalas, variacao larga, faixas de corte e trechos secos.
uniform sampler2D blades : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D blades_n : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D grain : filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec3 tint = vec3(1.0);
uniform float dry = 0.35;
vec3 grass_color(vec3 p) {
	vec3 a = texture(blades, p.xz * 0.55).rgb, b = texture(blades, p.zx * 0.083 + 0.37).rgb;
	float m = texture(grain, p.xz * 0.021).r, l = texture(grain, p.zx * 0.0047).r, f = texture(grain, p.xz * 0.19).r;
	vec3 c = a * (0.45 + 4.2 * dot(b, vec3(0.33)));
	c *= mix(vec3(0.80, 0.98, 0.72), vec3(1.25, 1.12, 0.80), clamp((m * 0.7 + l * 0.7 - 0.45) * 2.0 * dry + 0.25, 0.0, 1.0));
	return c * (0.72 + 0.56 * f) * tint;
}
