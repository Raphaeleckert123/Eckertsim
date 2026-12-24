shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_schlick_ggx;
// Folhagem: recorte, luz atravessando a folha, vento e tom proprio de cada arvore. UV2: x luz da copa, y balanco.
uniform sampler2D tex : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform float vento = 1.0;
varying float luz; varying vec3 tom;
void vertex() {
	vec3 o = MODEL_MATRIX[3].xyz; float h = fract(sin(dot(o.xz, vec2(12.9898, 78.233))) * 43758.5453), h2 = fract(h * 57.31), s = UV2.y;
	luz = UV2.x; tom = mix(vec3(0.82, 0.90, 0.80), vec3(1.18, 1.08, 0.88), h) * (0.86 + 0.28 * h2);
	float t = TIME * (0.9 + 0.3 * h) + o.x * 0.05 + o.z * 0.03, len = length(MODEL_MATRIX[0].xyz);
	VERTEX.xz += vec2(sin(t) + 0.4 * sin(t * 2.7 + 1.0), cos(t * 0.8)) * s * s * 0.30 * vento + vec2(sin(t * 5.1 + VERTEX.y * 2.0), cos(t * 4.3 + VERTEX.x * 2.0)) * s * 0.045 * vento / len;
}
void fragment() {
	vec4 c = texture(tex, UV); vec2 p = UV * vec2(textureSize(tex, 0)); float mip = max(0.0, 0.5 * log2(max(dot(dFdx(p), dFdx(p)), dot(dFdy(p), dFdy(p)))));
	ALPHA = c.a * (1.0 + mip * 0.28); ALPHA_SCISSOR_THRESHOLD = 0.42;
	NORMAL = FRONT_FACING ? NORMAL : -NORMAL;                  // a normal e a da copa, igual nos dois lados
	ALBEDO = c.rgb * tom * mix(0.42, 1.15, luz); AO = luz; AO_LIGHT_AFFECT = 0.45; ROUGHNESS = 0.72; SPECULAR = 0.22; BACKLIGHT = c.rgb * vec3(0.85, 1.0, 0.45) * 0.55 * luz;
}
