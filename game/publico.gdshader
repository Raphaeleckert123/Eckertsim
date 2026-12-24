shader_type spatial;
// Publico: COLOR.r diz a peca; as cores da roupa e da pele vem de INSTANCE_CUSTOM (sorteio por pessoa).
render_mode cull_back, diffuse_burley;
uniform float ini = 0.0;
uniform float fim = 0.0;
varying flat vec4 sorte;
float h(float x) { return fract(sin(x * 91.17) * 4373.13); }
vec3 roupa(float x) {
	vec3 c[8] = {vec3(.80, .80, .78), vec3(.02, .02, .025), vec3(.45, .03, .03), vec3(.03, .08, .30), vec3(.06, .22, .10), vec3(.70, .45, .05), vec3(.25, .26, .28), vec3(.10, .30, .55)};
	return c[int(x * 7.99)];
}
void vertex() {
	sorte = INSTANCE_CUSTOM;
	float t = TIME * (2.2 + 3.0 * sorte.x) + sorte.y * 40.0;
	float alto = smoothstep(0.5, 1.8, VERTEX.y);
	float pula = sorte.w;                 // so quem torce
	VERTEX.x += alto * (0.012 + 0.07 * pula) * sin(t * 0.7);
	VERTEX.z += alto * 0.010 * sin(t * 0.43);
}
void fragment() {
	float d = distance(CAMERA_POSITION_WORLD, (INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xyz);
	if ((ini > 0.0 && d < ini) || (fim > 0.0 && d >= fim)) discard;
	float k = COLOR.r;
	vec3 pele = mix(vec3(.62, .38, .26), vec3(.16, .08, .05), h(sorte.x * 7.0) * h(sorte.y * 3.0));
	vec3 calca = mix(vec3(.03, .05, .12), vec3(.32, .27, .20), step(.6, h(sorte.z * 5.0)));
	float bone = step(.55, h(sorte.x * 13.0));
	vec3 cab = bone > .5 ? roupa(h(sorte.y * 17.0)) : mix(vec3(.015, .01, .008), vec3(.20, .12, .05), h(sorte.z * 19.0));
	ALBEDO = k < .12 ? pele : k < .37 ? roupa(sorte.z) : k < .62 ? calca : k < .87 ? cab : vec3(.45);
	ROUGHNESS = .88;
	SPECULAR = .25;
}
