shader_type spatial;
render_mode cull_disabled;
// Pano da bandeira: ondula preso na haste. cor.r < 0 = quadriculada.
uniform vec3 cor = vec3(0.02, 0.62, 0.16);
void vertex() {
	float k = UV.x;
	VERTEX.z += k * (0.09 * sin(k * 9.0 - TIME * 15.0) + 0.04 * sin(UV.y * 7.0 + TIME * 11.0));
	VERTEX.y -= 0.07 * k * k;
}
void fragment() {
	vec3 c = cor;
	if (cor.r < 0.0) { vec2 q = floor(UV * vec2(8.0, 6.0)); c = vec3(mod(q.x + q.y, 2.0) < 0.5 ? 0.02 : 0.9); }
	ALBEDO = c * 0.8; ROUGHNESS = 0.9; SPECULAR = 0.1;
	BACKLIGHT = c * 0.12;
}
