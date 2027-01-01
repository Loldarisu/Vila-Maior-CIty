shader_type spatial;
render_mode cull_disabled;
#include "res://shaders/luz_rua.gdshaderinc"
global uniform sampler2D alturas : filter_linear, repeat_disable;
global uniform sampler2D rebaixo : filter_linear, repeat_disable;
global uniform sampler2D coberto : filter_linear, repeat_disable;
uniform sampler2D folha : source_color, filter_linear_mipmap, repeat_disable;
uniform sampler2D ruido : filter_linear, repeat_enable;
uniform sampler2D quintais : filter_linear_mipmap, repeat_disable; uniform vec4 quintal = vec4(0.0);
uniform sampler2D quintais_i : filter_nearest, repeat_disable; uniform vec4 quintal_m = vec4(1.0);   // indice dos quadrados; 1 / tamanho do mosaico, lado, margem
vec4 quintal_em(vec2 p, float lod) {
	vec2 q = (p - quintal.xy) / quintal_m.z; if (quintal.z < 1.0 || q.x < 0.0 || q.y < 0.0 || q.x >= quintal.z || q.y >= quintal.w) return vec4(0.0);
	vec3 i = texelFetch(quintais_i, ivec2(q), 0).rgb * 255.0; if (i.b < 1.0) return vec4(0.0);
	return textureLod(quintais, (floor(i.rg + 0.5) * (quintal_m.z + 2.0 * quintal_m.w) + quintal_m.w + fract(q) * quintal_m.z) * quintal_m.xy, lod);
}
uniform float raio = 44.0; uniform vec2 origem = vec2(-2048.0); uniform vec2 medida = vec2(4096.0);
varying vec3 tom; varying flat float cel; varying float base; varying vec3 lr;
void vertex() {
	vec3 o = MODEL_MATRIX[3].xyz; float h1 = fract(sin(dot(o.xz, vec2(12.98, 78.23))) * 43758.5), h2 = fract(h1 * 91.7), h3 = fract(h2 * 53.3); o.x += (h1 - 0.5) * 0.7; o.z += (h2 - 0.5) * 0.7;
	vec2 g = ((o.xz - origem) * 0.5 + 0.5) / (medida * 0.5 + 1.0); float y = texture(alturas, g).r; float b = texture(rebaixo, g).g; vec4 c = textureLod(coberto, (o.xz - origem) / medida, 0.0); float n = textureLod(ruido, o.xz / 21.0, 0.0).r;
	vec2 qt = quintal_em(o.xz, 0.0).rg;
	float s = (0.30 + 0.42 * h3) * (0.60 + n) * (1.0 - 0.55 * c.r) * (1.0 - 0.45 * c.g) * mix(1.0, 1.35, 1.0 - c.a); s *= 1.0 - 0.45 * smoothstep(0.3, 0.9, b); s *= step(b, 0.885) * (1.0 - smoothstep(0.25, 0.5, c.b)); s *= 1.0 - smoothstep(0.12, 0.45, max(qt.r, qt.g)); s *= 1.0 - smoothstep(raio * 0.6, raio, distance(o.xz, MAIN_CAM_INV_VIEW_MATRIX[3].xyz.xz)); if (s < 0.10) s = 0.0;
	float a = h3 * 6.283; vec2 d = vec2(cos(a), sin(a)); vec3 w = o; w.xz += vec2(VERTEX.x * d.x - VERTEX.z * d.y, VERTEX.x * d.y + VERTEX.z * d.x) * s * 2.6; w.y = y + VERTEX.y * s * 1.25 - 0.03; w.xz += VERTEX.y * s * 0.16 * vec2(sin(TIME * 1.7 + o.x * 0.4), sin(TIME * 1.3 + o.z * 0.5));
	lr = luz_da_rua(w, vec3(0.0, 1.0, 0.0), 0.0);
	VERTEX = w - MODEL_MATRIX[3].xyz; NORMAL = vec3(0.0, 1.0, 0.0); tom = mix(vec3(0.78, 1.0, 0.70), vec3(1.18, 1.02, 0.80), smoothstep(0.35, 0.7, n)) * (0.80 + 0.35 * h2); base = 1.0 - UV.y; float mt = c.r; cel = h1 < 0.07 + 0.30 * mt ? 3.0 : (h2 < smoothstep(0.40, 0.75, n) * 0.55 + 0.06 ? 1.0 : (h3 < 0.5 ? 0.0 : 2.0));
}
void fragment() { vec4 c = texture(folha, vec2((cel + 0.004 + UV.x * 0.992) / 4.0, UV.y)); if (c.a < 0.33) discard; ALBEDO = c.rgb * tom * 0.92 * (0.45 + 0.65 * base); EMISSION = ALBEDO * lr; ROUGHNESS = 0.75; SPECULAR = 0.2; BACKLIGHT = c.rgb * vec3(0.55, 0.60, 0.25) * base; NORMAL = normalize((VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz); }
