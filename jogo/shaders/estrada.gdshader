shader_type spatial;
render_mode cull_back, diffuse_burley;
#include "res://shaders/luz_rua.gdshaderinc"
uniform int tipo = 1; // 1 alcatrao, 2 paralelo, 3 terra batida, 4 passeio, 5 lancil/betao
uniform sampler2D alb : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D nrm : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D aux : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D berma_a : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D ruido : filter_linear_mipmap, repeat_enable;
uniform sampler2D alb2 : source_color, filter_linear_mipmap_anisotropic, repeat_enable;   // passeio: blocos
uniform sampler2D nrm2 : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D alb3 : source_color, filter_linear_mipmap_anisotropic, repeat_enable;   // passeio: lajetas
uniform sampler2D nrm3 : filter_linear_mipmap_anisotropic, repeat_enable;
uniform float escala = 3.0;
varying flat float estilo;
void vertex() { estilo = COLOR.r; }
float hs(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
void fragment() {
	vec2 p = UV; float d = length(VERTEX); vec3 a = texture(alb, p / escala).rgb; vec3 n = texture(nrm, p / escala).xyz * 2.0 - 1.0;
	vec3 r = texture(ruido, p / 23.0).rgb; float ro = clamp(n.z * 0.5 + 0.5, 0.0, 1.0), sp = 0.45; n.z = 1.0; n.y = -n.y;
	if (tipo == 1) {
		vec3 x = texture(aux, p / 24.0).rgb, x2 = texture(aux, p.yx / 83.0 + 0.3).rgb;
		a = mix(a, texture(alb, p.yx / 11.0 + 0.4).rgb, 0.35 + 0.25 * smoothstep(10.0, 60.0, d));
		a *= 0.80 + 0.55 * x2.g; a = mix(a, a * vec3(1.22, 1.18, 1.10), smoothstep(0.55, 0.85, x.g));
		vec2 cel = floor(p / 8.0), q = fract(p / 8.0) * 8.0; float hh = hs(cel);
		if (hh < 0.16) { vec2 c = vec2(2.5) + 3.0 * vec2(hs(cel + 3.1), hs(cel + 7.7)); vec2 m = vec2(0.5 + 1.6 * hs(cel + 1.3), 0.4 + 1.2 * hs(cel + 5.9)); vec2 g = abs(q - c + (r.rg - 0.5) * 0.12) - m; float b = max(g.x, g.y); float f = smoothstep(0.02, -0.02, b); a = mix(a, a * (hh < 0.09 ? 0.52 : 1.28), f); a *= 1.0 - 0.55 * smoothstep(0.05, 0.0, abs(b)); }
		a *= 1.0 - 0.48 * x.r * (1.0 - smoothstep(30.0, 80.0, d)); n.xy *= 0.55 + x.r;
		float berma = 1.0 - COLOR.r; a = mix(a, texture(berma_a, p / 2.9).rgb * vec3(0.92, 0.84, 0.70), smoothstep(0.66, 0.96, berma + (r.g - 0.5) * 0.65) * 0.9 * (1.0 - COLOR.g)); a *= 1.0 - 0.42 * COLOR.g * smoothstep(0.78, 0.98, berma + (r.g - 0.5) * 0.2);
		ro = clamp(ro * 1.05 - 0.16 * x2.b, 0.45, 1.0);
	} else if (tipo == 3) { a = mix(a, texture(berma_a, p / 3.3).rgb * vec3(0.95, 0.86, 0.70), smoothstep(0.35, 0.7, r.r)) * (0.7 + 0.5 * r.g); }
	else if (tipo == 4) {
		if (estilo < 0.33) { float l = dot(a, vec3(0.333)); a = mix(a, vec3(l), 0.6) * vec3(1.32, 1.28, 1.18); }
		else if (estilo < 0.66) { a = texture(alb2, p / 1.9).rgb; n = texture(nrm2, p / 1.9).xyz * 2.0 - 1.0; ro = n.z * 0.5 + 0.5; n.z = 1.0; n.y = -n.y; }
		else { a = texture(alb3, p / 2.0).rgb; n = texture(nrm3, p / 2.0).xyz * 2.0 - 1.0; ro = n.z * 0.5 + 0.5; n.z = 1.0; n.y = -n.y; }
		a *= 0.72 + 0.5 * r.g; }     // calcada
	else if (tipo == 5) { a = vec3(0.36, 0.355, 0.34) * (0.55 + 0.75 * r.g) * (0.85 + 0.3 * texture(ruido, p / 1.7).b); n = vec3(0.0, 0.0, 1.0); ro = 0.9; }
	ALBEDO = a * 0.90; ROUGHNESS = ro; SPECULAR = sp;
	EMISSION = ALBEDO * luz_da_rua((INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xyz, vec3(0.0, 1.0, 0.0), 0.0);
	if (tipo != 5) { float k = (tipo == 1 ? 0.7 : 1.0) * (1.0 - smoothstep(10.0, 45.0, d)); vec3 wn = normalize(vec3(n.x * k, 0.0, n.y * k) + (INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz); NORMAL = normalize((VIEW_MATRIX * vec4(wn, 0.0)).xyz); }
}
