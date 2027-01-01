shader_type spatial;
render_mode cull_disabled, diffuse_burley, depth_prepass_alpha;
#include "res://shaders/luz_rua.gdshaderinc"
uniform sampler2D folha : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D casca0 : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D casca1 : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D casca2 : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D ruido : filter_linear_mipmap, repeat_enable;
uniform float alcance = 95.0; instance uniform float roxa = 0.0;       // 1 = folha roxa
varying flat float vis; varying flat vec3 tom; varying vec3 lr;
void vertex() {
	vec3 o = MODEL_MATRIX[3].xyz; float d = distance(o.xz, MAIN_CAM_INV_VIEW_MATRIX[3].xz); vis = 1.0 - smoothstep(alcance - 12.0, alcance, d);
	if (d > alcance) VERTEX = vec3(0.0); float h = fract(sin(dot(o.xz, vec2(12.98, 78.23))) * 43758.5); tom = mix(vec3(0.82, 0.88, 0.80), vec3(1.12, 1.05, 0.95), h);
	vec3 wv = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; lr = luz_da_rua(wv, normalize(vec3(wv.x - o.x, 0.6, wv.z - o.z)), wv.y - o.y) * 0.8;
	float t = TIME; vec3 v = VERTEX; float a = UV2.x * 0.10 * (0.6 + v.y * 0.05); VERTEX.x += a * (sin(t * 1.1 + o.x * 0.05 + v.y * 0.3) + 0.35 * sin(t * 4.3 + v.x * 2.0 + v.y)); VERTEX.z += a * 0.7 * sin(t * 0.9 + o.z * 0.06 + v.z * 0.8);
}
void fragment() {
	float di = fract(52.9829189 * fract(dot(FRAGCOORD.xy, vec2(0.06711056, 0.00583715)))); if (!IN_SHADOW_PASS && vis < di) discard;
	if (UV.x < -0.5) { vec2 q = vec2(-UV.x, UV.y); vec3 a = COLOR.a < 0.12 ? texture(casca0, q).rgb * vec3(1.25, 1.2, 1.1) : COLOR.a < 0.37 ? texture(casca1, q).rgb * vec3(1.0, 0.86, 0.76) : texture(casca2, q).rgb; ALBEDO = a * (0.75 + 0.5 * texture(ruido, q * vec2(0.5, 0.13)).r); ROUGHNESS = 0.95; SPECULAR = 0.2; }
	else { vec4 c = texture(folha, UV); ALPHA = c.a; ALPHA_SCISSOR_THRESHOLD = 0.40 - 0.22 * smoothstep(12.0, 80.0, length(VERTEX)); vec3 a = c.rgb; float l = dot(a, vec3(0.3, 0.6, 0.1)); a = mix(a, l * vec3(0.80, 0.24, 0.36), roxa); ALBEDO = a * COLOR.rgb * tom * 0.86; ROUGHNESS = 0.62; SPECULAR = 0.3; BACKLIGHT = a * vec3(0.42, 0.50, 0.18) * COLOR.rgb; if (!FRONT_FACING) NORMAL = -NORMAL; }
	EMISSION = ALBEDO * lr;
}
