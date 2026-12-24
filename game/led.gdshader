shader_type spatial;
render_mode unshaded, shadows_disabled;
// Paineis e barras de led das bandeiras. Pontos visiveis de perto; de longe vira cor cheia.
uniform int estado = 1;
varying flat vec4 d;
void vertex() { d = INSTANCE_CUSTOM; }
void fragment() {
	bool painel = d.x > 0.5;
	vec2 n = painel ? vec2(52.0, 26.0) : vec2(4.0, 72.0);
	float liga = 1.0; vec3 c = vec3(0.0, 0.9, 0.08);
	float alt = step(0.5, fract(TIME * 1.6 + (painel ? step(0.5, UV.x) * 0.5 : d.z * 0.5)));
	if (estado == 0) liga = 0.0;
	else if (estado == 2) { c = vec3(1.0, 0.62, 0.0); liga = mix(0.05, 1.0, alt); }
	else if (estado == 3) { vec2 q = floor(UV * (painel ? vec2(8.0, 4.0) : vec2(1.0, 8.0)) + vec2(floor(TIME * 3.0), 0.0)); c = vec3(1.0); liga = mod(q.x + q.y, 2.0); }
	else if (estado == 4) c = vec3(1.0);
	else if (estado == 5) { c = painel && UV.y > 0.5 ? vec3(0.02, 1.0, 0.16) : vec3(1.0, 0.62, 0.0); liga = painel ? 1.0 : mix(0.3, 1.0, alt); }
	vec2 g = fract(UV * n) - 0.5; float px = max(fwidth(UV.x * n.x), fwidth(UV.y * n.y));
	float ponto = mix(smoothstep(0.46, 0.30, length(g)) * 1.7, 0.85, clamp(px * 1.6, 0.0, 1.0));
	ALBEDO = vec3(0.01) + c * liga * ponto * 1.1;
}
