shader_type spatial;
// Asfalto: textura + borracha. No oval ela vem medida do laser (UV2: volta, distancia do muro); no misto segue a linha ideal.
uniform bool course = false;
uniform sampler2D tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D rubber : filter_linear_mipmap_anisotropic, repeat_enable;
void fragment() {
	vec3 c = texture(tex, UV).rgb;
	float big = texture(tex, UV * vec2(0.031, 0.17)).r / 0.125;
	float groove = exp(-pow(UV2.x * 12.0 / 1.7, 2.0)), k = mix(1.0, 0.62, groove);
	if (!course) { k = texture(rubber, vec2(UV2.x, clamp(UV2.y, 0.006, 0.994))).r * 0.75 + 0.5; k = clamp(1.0 + (k - 1.0) * 2.4, 0.35, 1.12) * 0.62; groove = clamp((0.62 - k) * 3.0, 0.0, 1.0); }
	ALBEDO = c * k * clamp(0.85 + 0.15 * big, 0.7, 1.2); ROUGHNESS = mix(0.86, 0.70, groove); SPECULAR = 0.35;
}
