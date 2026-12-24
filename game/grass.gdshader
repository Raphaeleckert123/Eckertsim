shader_type spatial;
// Grama; com earth = 1 o barranco ingreme mostra manchas de terra vermelha.
#include "res://grass_common.gdshaderinc"
uniform float earth = 0.0;
uniform bool mapa = false;                                    // classes medidas: R piso batido, G terra
uniform sampler2D solo : hint_default_black, repeat_disable, filter_linear_mipmap;
uniform vec2 canto; uniform vec2 lado = vec2(1120.0, 980.0);   // mundo do canto noroeste, tamanho em metros
uniform sampler2D longe : hint_default_black, repeat_disable, filter_linear_mipmap; uniform vec2 canto2; uniform float lado2 = 4400.0;      // entorno
varying vec3 wp; varying vec3 wn;
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; wn = NORMAL; TANGENT = vec3(1.0, 0.0, 0.0); BINORMAL = vec3(0.0, 0.0, 1.0); }
void fragment() {
	float b = texture(grain, wp.xz * 0.045 + wp.y * 0.07).r, d = texture(grain, wp.xz * 0.4).r;
	vec3 e = mix(vec3(0.19, 0.088, 0.046), vec3(0.32, 0.175, 0.10), d);
	float m = earth * smoothstep(0.50, 0.66, b * 0.75 + d * 0.15 + 0.9 * (1.0 - normalize(wn).y));
	vec3 c = grass_color(wp); vec2 u = (wp.xz - canto) / lado; vec3 k = mapa && all(greaterThan(u, vec2(0.0))) && all(lessThan(u, vec2(1.0))) ? texture(solo, u).rgb : vec3(0.0);
	float t = smoothstep(0.22, 0.85, k.g + (b - 0.5) * 0.7 + (d - 0.5) * 0.35), h = smoothstep(0.35, 0.6, k.r + (d - 0.5) * 0.25);
	if (mapa) {                                               // cor da terra pela razao medida na foto aerea entre ela e a grama ao lado
		vec3 gm = textureLod(blades, vec2(0.5), 12.0).rgb; gm *= (0.45 + 4.2 * dot(gm, vec3(0.33))) * tint;
		e = gm * mix(vec3(1.80, 0.80, 1.35), vec3(2.60, 1.60, 3.0), clamp(k.b * 1.3, 0.0, 1.0)) * (0.8 + 0.4 * d) * (0.88 + 0.24 * b);
	} else { e = mix(e, mix(vec3(0.30, 0.225, 0.145), vec3(0.40, 0.31, 0.21), d), clamp(k.b * 1.3, 0.0, 1.0)); }
	c = mix(mix(c, e * 1.05, t * 0.94), vec3(0.17, 0.155, 0.14) * (0.8 + 0.4 * d), h); m = max(m, max(t, h));
	if (mapa) { vec3 f = texture(longe, (wp.xz - canto2) / lado2).rgb; vec2 a = abs(u - 0.5); float fora = smoothstep(0.46, 0.5, max(a.x, a.y)); c = mix(c, mix(vec3(0.15, 0.135, 0.065), vec3(0.20, 0.17, 0.09), b), f.r * 0.75 * fora); c = mix(c, e * 1.1, f.g * 0.7 * fora); c = mix(c, vec3(0.035, 0.05, 0.02), f.b * 0.8 * fora); }
	ALBEDO = mix(c, mix(e, c, max(t, h)), m); ROUGHNESS = 0.92; SPECULAR = 0.15;
	NORMAL_MAP = texture(blades_n, wp.xz * 0.55).rgb; NORMAL_MAP_DEPTH = 0.8 * (1.0 - m);
}
