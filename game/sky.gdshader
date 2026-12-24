shader_type sky;
// Ceu diurno com nuvens de tempo bom e neblina clara no horizonte.
uniform sampler2D noise : filter_linear_mipmap, repeat_enable;
uniform float cover = 0.45; uniform float cinza = 0.0; uniform vec3 horizonte = vec3(0.80, 0.85, 0.90); uniform float quente = 0.0;      // cinza: ceu fechado de chuva
void sky() {
	vec3 d = EYEDIR; float h = max(d.y, 0.0);
	vec3 c = mix(vec3(0.60, 0.72, 0.86), vec3(0.12, 0.30, 0.66), pow(h, 0.55));
	float ps = LIGHT0_ENABLED ? 0.5 + 0.5 * dot(normalize(d.xz + 1e-5), normalize(LIGHT0_DIRECTION.xz + 1e-5)) : 0.5; vec3 hz = mix(horizonte, horizonte * vec3(1.25, 0.86, 0.60), quente * ps * ps);      // fim de tarde: o lado do sol esquenta
	c = mix(hz, c * mix(1.0, 0.72, quente), smoothstep(0.0, mix(0.16, 0.34, quente), h));
	if (d.y > 0.015) {
		vec2 p = d.xz / (d.y + 0.10);
		float n = texture(noise, p * 0.055).r * 0.55 + texture(noise, p * 0.17 + 0.3).r * 0.30 + texture(noise, p * 0.53).r * 0.15;
		float k = smoothstep(1.0 - cover, 1.18 - cover, n * 1.05) * smoothstep(0.015, 0.12, d.y);
		float s = texture(noise, p * 0.17 + 0.3 + LIGHT0_DIRECTION.xz * 0.02).r;
		c = mix(c, mix(vec3(0.72, 0.76, 0.82), vec3(1.10, 1.09, 1.06), clamp(1.35 - s * 1.1, 0.0, 1.0)) * mix(vec3(1.0), vec3(1.0, 0.80, 0.64), quente), k * 0.92);
	}
	if (LIGHT0_ENABLED) c += LIGHT0_COLOR * (pow(max(dot(d, LIGHT0_DIRECTION), 0.0), 900.0) * 6.0 + pow(max(dot(d, LIGHT0_DIRECTION), 0.0), 12.0) * 0.10);
	if (d.y < 0.0) c = mix(hz, vec3(0.20, 0.24, 0.17), smoothstep(0.0, 0.12, -d.y));
	if (cinza > 0.0) {
		vec2 p = d.xz / (max(d.y, 0.0) + 0.16); float n = texture(noise, p * 0.04).r * 0.6 + texture(noise, p * 0.13 + 0.2).r * 0.4;
		vec3 f = mix(vec3(0.30, 0.33, 0.37), vec3(0.52, 0.55, 0.58), n) * mix(1.12, 0.85, smoothstep(0.0, 0.5, h)); if (d.y < 0.0) f *= mix(1.0, 0.45, smoothstep(0.0, 0.12, -d.y));
		c = mix(c, f, cinza);
	}
	COLOR = c;
}
