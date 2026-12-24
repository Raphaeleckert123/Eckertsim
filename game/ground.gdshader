shader_type spatial;
// Foto aerea (60 cm/pixel) fora da pista; onde a foto e verde entra a grama detalhada.
#include "res://grass_common.gdshaderinc"
uniform sampler2D solo : filter_linear_mipmap_anisotropic;     // R piso duro, G agua, B areia (tools/geo/solo.py)
uniform sampler2D ortho : source_color, filter_linear_mipmap_anisotropic;
varying vec3 wp;
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	vec3 c = texture(ortho, UV).rgb;
	float g = texture(grain, wp.xz * 0.9).r * 0.6 + texture(grain, wp.xz * 0.13).r * 0.4;
	vec3 m = texture(solo, UV).rgb; float n = texture(grain, wp.xz * 0.45).r - 0.5, l = dot(textureLod(ortho, UV, 4.0).rgb, vec3(0.33));
	float green = 1.0 - smoothstep(0.42, 0.58, m.r + n * 0.2), agua = smoothstep(0.45, 0.55, m.g), areia = smoothstep(0.42, 0.58, m.b + n * 0.2);
	vec3 hard = pow(c, vec3(1.25)) * (0.5 + 1.0 * g) * 0.85;
	vec3 k = mix(hard, grass_color(wp) * clamp(0.62 + l * 2.6, 0.75, 1.1), green);
	k = mix(k, vec3(0.36, 0.31, 0.23) * (0.8 + 0.4 * g), areia);
	ALBEDO = mix(k, vec3(0.035, 0.055, 0.055), agua); ROUGHNESS = mix(0.95, 0.08, agua); SPECULAR = mix(0.12, 0.5, agua);
}
