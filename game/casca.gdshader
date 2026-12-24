shader_type spatial;
uniform sampler2D tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
void vertex() { float h = fract(sin(dot(MODEL_MATRIX[3].xz, vec2(12.9898, 78.233))) * 43758.5453), t = TIME * (0.9 + 0.3 * h) + MODEL_MATRIX[3].x * 0.05 + MODEL_MATRIX[3].z * 0.03; VERTEX.xz += vec2(sin(t) + 0.4 * sin(t * 2.7 + 1.0), cos(t * 0.8)) * UV2.y * UV2.y * 0.30; }
void fragment() { ALBEDO = texture(tex, UV).rgb * 0.9; ROUGHNESS = 0.95; SPECULAR = 0.15; }
