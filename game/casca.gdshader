shader_type spatial;
uniform sampler2D tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float ini = 0.0; uniform float fim = 0.0; varying float troca_a; varying float troca_b; varying flat float ru;      // nivel de detalhe por arvore: cada folha entra e sai sozinha, o novo antes de o velho sair
void vertex() { ru = fract(sin(dot(VERTEX, vec3(12.9898, 78.233, 37.719))) * 43758.5453); float h = fract(sin(dot(MODEL_MATRIX[3].xz, vec2(12.9898, 78.233))) * 43758.5453), t = TIME * (0.9 + 0.3 * h) + MODEL_MATRIX[3].x * 0.05 + MODEL_MATRIX[3].z * 0.03; VERTEX.xz += vec2(sin(t) + 0.4 * sin(t * 2.7 + 1.0), cos(t * 0.8)) * UV2.y * UV2.y * 0.30;
	float dc = distance(MAIN_CAM_INV_VIEW_MATRIX[3].xz, MODEL_MATRIX[3].xz); troca_a = ini > 0.0 ? smoothstep(ini * 0.78, ini * 0.98, dc) : 1.0; troca_b = fim > 0.0 ? smoothstep(fim * 0.95, fim * 1.15, dc) : 0.0;
	if (troca_a <= 0.0 || troca_b >= 1.0) VERTEX = vec3(0.0);
}
void fragment() {
	if (ru >= troca_a || ru < troca_b) discard;
	ALBEDO = texture(tex, UV).rgb * 0.9; ROUGHNESS = 0.95; SPECULAR = 0.15; }
