shader_type spatial;
// Grama; com earth = 1 o barranco ingreme mostra manchas de terra vermelha.
#include "res://grass_common.gdshaderinc"
uniform float earth = 0.0;
varying vec3 wp; varying vec3 wn;
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; wn = NORMAL; TANGENT = vec3(1.0, 0.0, 0.0); BINORMAL = vec3(0.0, 0.0, 1.0); }
void fragment() {
	float b = texture(grain, wp.xz * 0.045 + wp.y * 0.07).r, d = texture(grain, wp.xz * 0.4).r;
	vec3 e = mix(vec3(0.20, 0.075, 0.035), vec3(0.36, 0.16, 0.08), d);
	float m = earth * smoothstep(0.50, 0.66, b * 0.75 + d * 0.15 + 0.9 * (1.0 - normalize(wn).y));
	ALBEDO = mix(grass_color(wp), e, m); ROUGHNESS = 0.92; SPECULAR = 0.15;
	NORMAL_MAP = texture(blades_n, wp.xz * 0.55).rgb; NORMAL_MAP_DEPTH = 0.8 * (1.0 - m);
}
