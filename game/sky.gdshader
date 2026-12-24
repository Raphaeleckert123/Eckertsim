shader_type sky;
// Ceu diurno com nuvens de tempo bom e neblina clara no horizonte.
uniform sampler2D noise : filter_linear_mipmap, repeat_enable;
uniform float cover = 0.45;
void sky() {
	vec3 d = EYEDIR; float h = max(d.y, 0.0);
	vec3 c = mix(vec3(0.60, 0.72, 0.86), vec3(0.12, 0.30, 0.66), pow(h, 0.55));
	c = mix(vec3(0.80, 0.85, 0.90), c, smoothstep(0.0, 0.16, h));
	if (d.y > 0.015) {
		vec2 p = d.xz / (d.y + 0.10);
		float n = texture(noise, p * 0.055).r * 0.55 + texture(noise, p * 0.17 + 0.3).r * 0.30 + texture(noise, p * 0.53).r * 0.15;
		float k = smoothstep(1.0 - cover, 1.18 - cover, n * 1.05) * smoothstep(0.015, 0.12, d.y);
		float s = texture(noise, p * 0.17 + 0.3 + LIGHT0_DIRECTION.xz * 0.02).r;
		c = mix(c, mix(vec3(0.72, 0.76, 0.82), vec3(1.10, 1.09, 1.06), clamp(1.35 - s * 1.1, 0.0, 1.0)), k * 0.92);
	}
	if (LIGHT0_ENABLED) c += LIGHT0_COLOR * (pow(max(dot(d, LIGHT0_DIRECTION), 0.0), 900.0) * 6.0 + pow(max(dot(d, LIGHT0_DIRECTION), 0.0), 12.0) * 0.10);
	if (d.y < 0.0) c = mix(vec3(0.80, 0.85, 0.90), vec3(0.20, 0.24, 0.17), smoothstep(0.0, 0.12, -d.y));
	COLOR = c;
}
