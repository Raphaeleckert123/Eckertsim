shader_type spatial;
// Grama; com earth = 1 o barranco ingreme mostra manchas de terra vermelha.
#include "res://grass_common.gdshaderinc"
uniform float earth = 0.0;
global uniform float agua;                                    // 0 seco, 1 encharcado
uniform bool mapa = false;                                    // classes medidas: R piso batido, G terra
uniform sampler2D solo : hint_default_black, repeat_disable, filter_linear_mipmap;
uniform vec2 canto; uniform vec2 lado = vec2(1120.0, 980.0);   // mundo do canto noroeste, tamanho em metros
uniform sampler2D longe : hint_default_black, repeat_disable, filter_linear_mipmap; uniform vec2 canto2; uniform float lado2 = 4400.0;      // entorno
uniform sampler2D caixa : hint_default_black, repeat_disable, filter_linear_mipmap; uniform sampler2D pedra : source_color, filter_linear_mipmap_anisotropic, repeat_enable; uniform sampler2D pedra_n : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D real_g : source_color, filter_linear_mipmap_anisotropic, repeat_enable; uniform sampler2D real_gn : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable; uniform sampler2D real_t : source_color, filter_linear_mipmap_anisotropic, repeat_enable; uniform sampler2D real_tn : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;      // fotografadas (Poly Haven)
varying vec3 wp; varying vec3 wn;
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; wn = NORMAL; TANGENT = vec3(1.0, 0.0, 0.0); BINORMAL = vec3(0.0, 0.0, 1.0); }
void fragment() {
	float b = texture(grain, wp.xz * 0.045 + wp.y * 0.07).r, d = texture(grain, wp.xz * 0.4).r;
	vec3 e = mix(vec3(0.19, 0.088, 0.046), vec3(0.32, 0.175, 0.10), d);
	float m = earth * smoothstep(0.50, 0.66, b * 0.75 + d * 0.15 + 0.9 * (1.0 - normalize(wn).y));
	vec3 c = grass_color(wp); vec2 u = (wp.xz - canto) / lado; vec3 k = mapa && all(greaterThan(u, vec2(0.0))) && all(lessThan(u, vec2(1.0))) ? texture(solo, u).rgb : vec3(0.0); float alto = mapa && all(greaterThan(u, vec2(0.0))) && all(lessThan(u, vec2(1.0))) ? clamp(texture(solo, u).a * 2.0 - 1.0, 0.0, 1.0) : 0.0;
	if (alto > 0.0) {                                         // mal cuidada: touceiras altas, palha seca e falhas
		float tou = texture(grain, wp.xz * 0.24 + 0.17).r, pal = texture(grain, wp.xz * 0.031 + 0.4).r, fio = texture(blades, wp.xz * 0.21).g * 4.0;
		vec3 s = c * mix(vec3(0.62, 0.66, 0.55), vec3(1.25, 1.12, 0.95), smoothstep(0.32, 0.66, tou)); s = mix(s, vec3(0.205, 0.175, 0.080) * (0.55 + 0.7 * clamp(fio, 0.0, 1.2)), smoothstep(0.40, 0.68, pal * 0.7 + tou * 0.35) * 0.62); c = mix(c, s, alto);
	}
	if (mapa) {                                               // cor da grama puxada para a da foto aerea: oliva, menos saturada, com manchas largas
		float lg = dot(c, vec3(0.30, 0.59, 0.11)), man = texture(grain, wp.xz * 0.0065 + 0.7).r, man2 = texture(grain, wp.zx * 0.027 + 0.2).r;
		c = mix(vec3(lg) * vec3(1.16, 1.06, 0.62), c, 0.42) * mix(0.92, 1.42, smoothstep(0.30, 0.70, man * 0.65 + man2 * 0.35));
		vec3 rg = mix(texture(real_g, wp.xz * 0.37).rgb, texture(real_g, wp.zx * 0.113 + 0.3).rgb, 0.35) / textureLod(real_g, vec2(0.5), 12.0).rgb; c *= mix(vec3(1.0), clamp(rg, vec3(0.25), vec3(2.6)), 0.70);
	}
	float ny = normalize(wn).y, tufo = dot(texture(blades, wp.xz * 0.55).rgb, vec3(0.33)) / max(0.02, dot(textureLod(blades, vec2(0.5), 12.0).rgb, vec3(0.33)));
	float seco = texture(grain, wp.xz * 0.0135 + 0.31).r;
	float t = smoothstep(0.36, 0.86, k.g * 1.05 + (b - 0.5) * 0.75 + (d - 0.5) * 0.45 + (seco - 0.5) * 0.5 - (clamp(tufo, 0.4, 1.8) - 1.0) * 0.22), h = smoothstep(0.35, 0.6, k.r + (d - 0.5) * 0.25);
	if (mapa) {                                               // cor da terra pela razao medida na foto aerea entre ela e a grama ao lado
		vec3 gm = textureLod(blades, vec2(0.5), 12.0).rgb; gm *= (0.45 + 4.2 * dot(gm, vec3(0.33))) * tint;
		e = gm * mix(vec3(1.80, 0.80, 1.35), vec3(2.60, 1.60, 3.0), clamp(k.b * 1.3, 0.0, 1.0)) * (0.8 + 0.4 * d) * (0.88 + 0.24 * b);
		vec2 q = ny < 0.6 ? vec2(wp.x + wp.z, wp.y * 1.6) : wp.xz;       // na face do corte a textura acompanha a parede
		e = mix(e, mix(vec3(0.165, 0.066, 0.034), vec3(0.250, 0.135, 0.085), clamp(d * 0.6 + b * 0.6 - 0.1, 0.0, 1.0)), 0.72);      // argila vermelha (E)
		if (ny < 0.6) e *= 0.72 + 0.5 * texture(grain, vec2((wp.x + wp.z) * 0.9, wp.y * 0.12)).r;                        // riscos da pa e da enxurrada
		vec3 pe = texture(real_t, q * 0.42).rgb / textureLod(real_t, vec2(0.5), 12.0).rgb; float lu = 0.21 * pow(dot(pe, vec3(0.33)), 1.5); e = mix(e, vec3(dot(e, vec3(0.33))), 0.06) * (0.85 + 1.9 * lu) * (0.8 + 0.4 * texture(grain, wp.xz * 0.011).r);      // cascalho miudo na terra
	} else { e = mix(e, mix(vec3(0.30, 0.225, 0.145), vec3(0.40, 0.31, 0.21), d), clamp(k.b * 1.3, 0.0, 1.0)); }
	c = mix(mix(c, e * 1.05, t * 0.94), vec3(0.17, 0.155, 0.14) * (0.8 + 0.4 * d), h); m = max(m, max(t, h));
	if (mapa) { vec3 f = texture(longe, (wp.xz - canto2) / lado2).rgb; vec2 a = abs(u - 0.5); float fora = smoothstep(0.46, 0.5, max(a.x, a.y)); c = mix(c, mix(vec3(0.15, 0.135, 0.065), vec3(0.20, 0.17, 0.09), b), f.r * 0.75 * fora); c = mix(c, e * 1.1, f.g * 0.7 * fora); c = mix(c, vec3(0.035, 0.05, 0.02), f.b * 0.8 * fora); }
	ALBEDO = mix(c, mix(e, c, max(t, h)), m); ROUGHNESS = 0.92; SPECULAR = 0.15;
	NORMAL_MAP = texture(blades_n, wp.xz * 0.55).rgb; NORMAL_MAP_DEPTH = 0.8 * (1.0 - m);
	if (mapa) {
		float te = max(t, earth * m); NORMAL_MAP = mix(texture(real_gn, wp.xz * 0.37).rgb, texture(real_tn, wp.xz * 0.42).rgb, te); NORMAL_MAP_DEPTH = mix(NORMAL_MAP_DEPTH, 0.55, te);
		float baixo = texture(grain, wp.xz * 0.055 + 0.6).r + (d - 0.5) * 0.12, poca = te * smoothstep(0.93, 0.985, ny) * smoothstep(0.74 - 0.20 * agua, 0.82 - 0.20 * agua, 1.0 - baixo) * smoothstep(0.15, 0.4, agua);
		ALBEDO *= mix(vec3(1.0), mix(vec3(0.72, 0.76, 0.70), vec3(0.46, 0.40, 0.36), te), smoothstep(0.0, 0.5, agua));
		ROUGHNESS = mix(ROUGHNESS, mix(0.80, 0.55, te), smoothstep(0.0, 0.6, agua)); SPECULAR = mix(SPECULAR, 0.28, te * agua);
		ALBEDO = mix(ALBEDO, vec3(0.115, 0.062, 0.038), poca * 0.85); ROUGHNESS = mix(ROUGHNESS, 0.04, poca); SPECULAR = mix(SPECULAR, 0.5, poca); NORMAL_MAP_DEPTH *= 1.0 - poca;
	}
	if (mapa) {
		float cx = all(greaterThan(u, vec2(0.0))) && all(lessThan(u, vec2(1.0))) ? smoothstep(0.3, 0.7, texture(caixa, u).r + (d - 0.5) * 0.5) : 0.0;      // caixa de brita
		if (cx > 0.0) { ALBEDO = mix(ALBEDO, texture(pedra, wp.xz * 0.7).rgb * (0.75 + 0.5 * b), cx); NORMAL_MAP = mix(NORMAL_MAP, texture(pedra_n, wp.xz * 0.7).rgb, cx); NORMAL_MAP_DEPTH = mix(NORMAL_MAP_DEPTH, 1.0, cx); }
	}
}
