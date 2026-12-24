shader_type spatial;
// Faixa interna: asfalto, concreto ou grama conforme o brilho medido no laser (UV2: volta, afastamento).
#include "res://grass_common.gdshaderinc"
uniform sampler2D tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D ctl : filter_linear, repeat_enable;
varying vec3 wp;
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	float b = texture(ctl, vec2(UV2.x, clamp(UV2.y, 0.005, 0.995))).r * 18000.0 + 4000.0;
	float n = texture(grain, wp.xz * 0.7).r - 0.5;
	float g = smoothstep(0.44, 0.56, texture(ctl, vec2(UV2.x, clamp(UV2.y, 0.005, 0.995))).g + n * 0.22);
	vec3 a = texture(tex, UV).rgb * mix(0.62, 1.9, smoothstep(6500.0, 13500.0, b));
	ALBEDO = mix(a, grass_color(wp), g); ROUGHNESS = 0.92; SPECULAR = mix(0.3, 0.12, g);
}
