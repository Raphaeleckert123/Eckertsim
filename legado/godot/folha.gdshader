shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_schlick_ggx, alpha_to_coverage;
// Folhagem: recorte, luz atravessando a folha, vento e tom proprio de cada arvore. UV2: x luz da copa, y balanco.
uniform sampler2D tex : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D tex_n : hint_normal, filter_linear_mipmap_anisotropic, repeat_disable;
uniform float vento = 1.0;
uniform float ini = 0.0; uniform float fim = 0.0; varying float troca_a; varying float troca_b; varying flat float ru;      // nivel de detalhe por arvore: cada folha entra e sai sozinha, o novo antes de o velho sair
varying float luz; varying vec3 tom;
void vertex() {
	ru = fract(sin(dot(VERTEX, vec3(12.9898, 78.233, 37.719))) * 43758.5453);
	vec3 o = MODEL_MATRIX[3].xyz; float h = fract(sin(dot(o.xz, vec2(12.9898, 78.233))) * 43758.5453), h2 = fract(h * 57.31), s = UV2.y;
	luz = UV2.x; tom = mix(vec3(0.82, 0.90, 0.80), vec3(1.18, 1.08, 0.88), h) * (0.86 + 0.28 * h2);
	float t = TIME * (0.9 + 0.3 * h) + o.x * 0.05 + o.z * 0.03, len = length(MODEL_MATRIX[0].xyz);
	VERTEX.xz += vec2(sin(t) + 0.4 * sin(t * 2.7 + 1.0), cos(t * 0.8)) * s * s * 0.30 * vento + vec2(sin(t * 5.1 + VERTEX.y * 2.0), cos(t * 4.3 + VERTEX.x * 2.0)) * s * 0.045 * vento / len;
	float dc = distance(MAIN_CAM_INV_VIEW_MATRIX[3].xz, MODEL_MATRIX[3].xz); troca_a = ini > 0.0 ? smoothstep(ini * 0.78, ini * 0.98, dc) : 1.0; troca_b = fim > 0.0 ? smoothstep(fim * 0.95, fim * 1.15, dc) : 0.0;
	if (troca_a <= 0.0 || troca_b >= 1.0) VERTEX = vec3(0.0);
}
void fragment() {
	if (ru >= troca_a || ru < troca_b) discard;
	vec4 c = texture(tex, UV); vec2 p = UV * vec2(textureSize(tex, 0)); float mip = max(0.0, 0.5 * log2(max(dot(dFdx(p), dFdx(p)), dot(dFdy(p), dFdy(p)))));
	ALPHA = c.a * (1.0 + mip * 0.28); ALPHA_SCISSOR_THRESHOLD = 0.42; ALPHA_ANTIALIASING_EDGE = 0.30; ALPHA_TEXTURE_COORDINATE = p;
	NORMAL = FRONT_FACING ? NORMAL : -NORMAL;                  // a normal e a da copa, igual nos dois lados; o relevo das folhas entra por cima
	NORMAL_MAP = texture(tex_n, UV).xyz; NORMAL_MAP_DEPTH = 0.75;
	ALBEDO = c.rgb * tom * mix(0.46, 0.88, luz); AO = luz; AO_LIGHT_AFFECT = 0.45; ROUGHNESS = 0.72; SPECULAR = 0.12; BACKLIGHT = c.rgb * vec3(0.85, 1.0, 0.45) * 0.34 * luz;
}
