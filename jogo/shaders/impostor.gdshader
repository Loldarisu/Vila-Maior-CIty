shader_type spatial;
render_mode cull_disabled, diffuse_lambert_wrap;
#include "res://shaders/luz_rua.gdshaderinc"
uniform sampler2D tex : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform float alcance = 95.0; uniform float fim = 1500.0;
varying flat vec3 tom; varying vec2 q; varying flat float roxa; varying vec3 lr;
void vertex() {
	roxa = INSTANCE_CUSTOM.w;
	vec3 o = MODEL_MATRIX[3].xyz; vec3 cam = (INV_VIEW_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xyz; vec3 v = cam - o; float d = distance(o.xz, MAIN_CAM_INV_VIEW_MATRIX[3].xz); vec3 f = normalize(vec3(v.x, 0.0, v.z)); vec3 r = vec3(f.z, 0.0, -f.x); float s = length(MODEL_MATRIX[1].xyz);
	float h = fract(sin(dot(o.xz, vec2(12.98, 78.23))) * 43758.5); tom = mix(vec3(0.82, 0.88, 0.80), vec3(1.12, 1.05, 0.95), h) * (0.78 + 0.22 * fract(h * 7.3));
	q = vec2(VERTEX.x, VERTEX.y); float fl = h > 0.5 ? 1.0 : -1.0; vec3 w = o + (r * VERTEX.x * INSTANCE_CUSTOM.y + vec3(0.0, VERTEX.y * INSTANCE_CUSTOM.z, 0.0)) * s; if (d < alcance - 12.0 || d > fim) w = o;
	VERTEX = (inverse(MODEL_MATRIX) * vec4(w, 1.0)).xyz; UV = vec2((INSTANCE_CUSTOM.x + (VERTEX.x * 0.0) + 0.5 + q.x * 0.49 * fl) / 5.0, (1.0 - q.y) * 0.4985 + (fract(h * 13.7) > 0.5 ? 0.5 : 0.0));
	lr = luz_da_rua(w, f, w.y - o.y) * 0.9;
	vec3 n = normalize(f * 0.55 + r * q.x * 0.8 + vec3(0.0, 0.55 + q.y * 0.3, 0.0)); NORMAL = normalize(inverse(mat3(MODEL_MATRIX)) * n);
}
void fragment() { vec4 c = texture(tex, UV); ALPHA = c.a; ALPHA_SCISSOR_THRESHOLD = 0.32; float l = dot(c.rgb, vec3(0.3, 0.6, 0.1)); c.rgb = mix(c.rgb, l * vec3(0.80, 0.24, 0.36), roxa); ALBEDO = c.rgb * tom * (0.95 + 0.35 * q.y); BACKLIGHT = c.rgb * vec3(0.24, 0.28, 0.10); ROUGHNESS = 0.85; SPECULAR = 0.15; NORMAL = normalize(NORMAL); EMISSION = ALBEDO * lr; }
