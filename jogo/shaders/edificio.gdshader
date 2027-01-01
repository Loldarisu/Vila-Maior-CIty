shader_type spatial;
render_mode cull_back, diffuse_burley;
uniform int tipo = 1; // 1 anexo, 2 nave industrial, 3 igreja, 4 muro rebocado, 5 beirais
#include "res://shaders/luz_rua.gdshaderinc"
global uniform sampler2D alturas : filter_linear, repeat_disable;
varying vec3 w; varying float acima;
uniform sampler2D ruido : filter_linear_mipmap, repeat_enable;
uniform sampler2D granito_a : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D granito_n : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D reboco_a : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D reboco_n : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D reboco2_a : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
varying flat vec4 cor; varying flat vec2 dim;
float hs(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
float cx(vec2 q, vec2 c, vec2 m) { vec2 g = abs(q - c) - m; return max(g.x, g.y); }
void vertex() { cor = COLOR; dim = UV2; w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; acima = w.y - textureLod(alturas, ((w.xz - luz_rua_caixa.xy) * 0.5 + 0.5) / (0.5 / luz_rua_caixa.zw + 1.0), 0.0).r; }
void fragment() {
	vec2 p = UV; float d = length(VERTEX), s = floor(cor.a * 255.0); float px = max(fwidth(p.x) + fwidth(p.y), 0.004);
	vec3 r = texture(ruido, p / vec2(9.0, 7.0) + s * 0.13).rgb, rf = texture(ruido, p / 1.4 + s * 0.31).rgb; vec3 gr = texture(granito_a, p / 2.0 + s * 0.11).rgb;
	vec3 a = pow(cor.rgb, vec3(2.2)) * 0.80; a *= 0.80 + 0.32 * r.r; a *= texture(reboco_a, p / 2.6 + s * 0.17).r / 0.34 * mix(1.0, texture(reboco2_a, p / 4.3 + s * 0.23).r / 0.34, 0.8); vec3 rn = texture(reboco_n, p / 2.6 + s * 0.17).xyz; float ro = clamp(rn.b, 0.7, 1.0), me = 0.0, sp = 0.3; vec3 em = vec3(0.0); vec3 nn = vec3((rn.xy * 2.0 - 1.0) * vec2(1.0, -1.0) * 0.8, 1.0); bool pedra = false;
	float suj = smoothstep(1.1, 0.0, p.y) * r.g * 0.55; 
	if (tipo == 4) suj = smoothstep(0.5, 0.0, p.y) * 0.45 + smoothstep(0.62, 0.8, r.b) * 0.35;
	float esc = smoothstep(0.55, 0.9, texture(ruido, vec2(p.x / 1.1 + s, p.y / 26.0)).g) * 0.30;
	if (tipo == 1) { a = mix(a, vec3(0.30, 0.29, 0.27) * (0.7 + 0.5 * r.g), step(0.45, hs(vec2(s, 1.0)))); float v = cx(p, vec2(dim.x * 0.5, 1.0), vec2(min(0.9, dim.x * 0.3), 1.0)); if (hs(vec2(s, floor(dim.x * 7.0))) < 0.35 && dim.y > 0.0) a = mix(a, vec3(0.10, 0.13, 0.11), smoothstep(px, -px, v)); }
	else if (tipo == 2) {
		float perto = 1.0 - smoothstep(14.0, 55.0, d), on = cos(p.x * 25.13), ch = smoothstep(-0.45, 0.45, on); vec3 chapa = a; float cn = dim.x > 0.0 ? min(p.x, dim.x - p.x) : 9.0, alto = dim.y > 0.0 ? dim.y - p.y : 9.0;
		if (p.y < 1.1) { a = vec3(0.34) * (0.7 + 0.5 * r.g) * (1.0 - 0.35 * smoothstep(0.012 + px, 0.0, abs(fract(p.x / 5.0) - 0.5) * 5.0)); ro = 0.9; }      // murete de betao, com juntas
		else {
			a *= mix(0.95, 0.80 + 0.24 * ch, perto); nn = normalize(vec3(-sin(p.x * 25.13) * (1.0 - abs(on)) * 0.9 * perto, 0.0, 1.0)); ro = 0.48; me = 0.25;
			a *= 1.0 - 0.22 * smoothstep(0.02 + px, 0.0, abs(fract((p.y - 1.1) / 3.4) - 0.5) * 3.4) - 0.30 * smoothstep(0.05, 0.0, p.y - 1.1);      // emenda das chapas e sombra da pingadeira
			if (cn < 0.16) { a = chapa * 0.62; nn = vec3(0.0, 0.0, 1.0); }      // remate dos cantos
			if (alto < 0.24) { a = chapa * (0.50 + 0.35 * smoothstep(0.24, 0.0, alto)); nn = vec3(0.0, 0.0, 1.0); } else a *= 1.0 - 0.30 * smoothstep(0.75, 0.24, alto);      // caleira e a sombra dela
		}
		float nb = floor(dim.x / 9.0); if (nb >= 1.0 && dim.y > 0.0) { float bw = dim.x / nb, b = floor(p.x / bw); vec2 q = vec2(p.x - (b + 0.5) * bw, p.y); float k = hs(vec2(b, s)); float v = cx(q, vec2(0.0, 2.1), vec2(1.9, 2.1));
			float tb = bw * 0.5 - abs(q.x); if (tb < 0.07 && p.y > 0.25 && alto > 0.24 && b > 0.0) { a = vec3(0.40, 0.41, 0.42) * (0.55 + 0.45 * smoothstep(0.0, 0.05, tb)); nn = vec3(0.0, 0.0, 1.0); ro = 0.5; }      // tubo de queda
			if (k < 0.45) { float i = smoothstep(px, -px, v), ar = smoothstep(px, -px, v - 0.13) * (1.0 - i), f = abs(fract(q.y / 0.5) - 0.5); a = mix(a, vec3(0.20, 0.21, 0.22), ar); a = mix(a, vec3(0.42, 0.44, 0.46) * (1.0 - 0.38 * smoothstep(0.42, 0.49, f) * (1.0 - smoothstep(30.0, 70.0, d))) * (1.0 - 0.45 * smoothstep(0.35, 0.0, 4.2 - q.y)) * (1.0 - 0.25 * smoothstep(0.25, 0.0, 1.9 - abs(q.x))), i); if (i + ar > 0.5) { nn = vec3(0.0, 0.0, 1.0); ro = 0.5; me = 0.1; }
				float pt = cx(q, vec2(2.85, 1.05), vec2(0.45, 1.05)); if (bw > 7.0) { a = mix(a, vec3(0.16, 0.17, 0.18), smoothstep(px, -px, pt - 0.07)); a = mix(a, vec3(0.36, 0.38, 0.40), smoothstep(px, -px, pt)); } }      // portao de fole com aro e a porta de servico ao lado
			float w2 = cx(q, vec2(0.0, dim.y - 1.3), vec2(bw * 0.36, 0.45)); if (dim.y > 5.5) { float i = smoothstep(px, -px, w2), ar = smoothstep(px, -px, w2 - 0.08) * (1.0 - i); vec2 z = vec2(abs(fract(q.x / 1.2) - 0.5) * 1.2, abs(q.y - dim.y + 1.3)); float ca = max(smoothstep(0.56 - px, 0.57, z.x), smoothstep(0.41 - px, 0.42, z.y)) * (1.0 - smoothstep(40.0, 90.0, d)); a = mix(a, vec3(0.30, 0.31, 0.32), ar); a = mix(a, mix(vec3(0.035, 0.045, 0.055) * (1.0 + 1.6 * smoothstep(-0.45, 0.45, q.y - dim.y + 1.3) + r.b * 0.5), vec3(0.30, 0.31, 0.32), ca), i); ro = mix(ro, mix(0.08, 0.5, ca), i); me = mix(me, 0.0, i); if (i + ar > 0.5) nn = vec3(0.0, 0.0, 1.0); em = i * (1.0 - ca) * noite * vec3(0.7, 0.85, 1.0) * step(k, 0.3) * 0.9; } }
	} else if (tipo == 3) { float cn = min(p.x, dim.x - p.x); if (cn < 0.38 || p.y < 0.7 || abs(p.y - dim.y + 0.2) < 0.2) { a = gr * 0.95; pedra = true; } float nb = max(1.0, floor(dim.x / 4.5)), bw = dim.x / nb; vec2 q = vec2(p.x - (floor(p.x / bw) + 0.5) * bw, p.y - 3.6); float v = max(abs(q.x) - 0.45, q.y > 0.9 ? length(vec2(q.x, q.y - 0.9)) - 0.45 : abs(q.y) - 0.9); if (dim.y > 5.0 && dim.x > 2.5) { a = mix(a, gr, smoothstep(px, -px, v - 0.18)); float i = smoothstep(px, -px, v); a = mix(a, vec3(0.015, 0.02, 0.03), i); ro = mix(ro, 0.1, i); em = i * noite * vec3(1.0, 0.7, 0.4) * 0.5; } }
	if (pedra) nn = texture(granito_n, p / 2.0 + s * 0.11).xyz * 2.0 - 1.0; if (em.r > 0.0 || ro < 0.3) nn = vec3(0.0, 0.0, 1.0);
	if (tipo == 4 && COLOR.a < 0.25) { suj *= 0.12; esc *= 0.25; }       // casas feitas a mao: reboco limpo
	if (tipo == 4 && cor.a > 0.47 && cor.a < 0.53) {       // muro em blocos de cimento a vista
		vec2 q = p / vec2(0.5, 0.2); float fl = floor(q.y); q.x += 0.5 * mod(fl, 2.0); vec2 b = floor(q), g = abs(fract(q) - 0.5) * vec2(0.5, 0.2); float j = max(smoothstep(0.012 + px * 0.5, 0.004, 0.25 - g.x), smoothstep(0.012 + px * 0.5, 0.004, 0.1 - g.y)) * (1.0 - smoothstep(18.0, 60.0, d));
		a *= mix(0.86 + 0.26 * hs(b), 1.0, smoothstep(25.0, 60.0, d)); a = mix(a, a * 0.55, j);
	} else if (tipo == 4 && cor.a > 0.57 && cor.a < 0.63) {       // muro velho: reboco a cair, pedra a vista, musgo
		float f = smoothstep(0.50, 0.66, r.g * 0.6 + rf.b * 0.4 + 0.06 - p.y * 0.04); vec2 c = p / vec2(0.46, 0.27) + (rf.rg - 0.5) * 0.9; vec2 b = floor(c), g = abs(fract(c) - 0.5); float j = smoothstep(0.30, 0.48, max(g.x, g.y));
		a = mix(a, vec3(0.20, 0.165, 0.12) * (0.65 + 0.7 * hs(b)) * mix(1.0, 0.45, j), f * 0.85); a *= mix(vec3(1.0), vec3(0.50, 0.50, 0.42), smoothstep(0.40, 0.75, rf.r * 0.5 + r.r * 0.5)); suj = max(suj, smoothstep(0.9, 0.0, p.y) * 0.45); esc += 0.2 * r.b;
	}
	a = mix(a, vec3(0.085, 0.085, 0.06), clamp(suj + esc * (tipo == 5 ? 0.3 : 0.7), 0.0, 0.75) * (ro > 0.3 ? 1.0 : 0.0));
	ALBEDO = a; ROUGHNESS = ro; METALLIC = me; SPECULAR = sp; EMISSION = em * mix(0.25, 1.0, montras) + a * luz_da_rua(w, (INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz, acima);
	if (abs(nn.x) + abs(nn.y) > 0.001) { vec3 dpx = dFdx(VERTEX), dpy = dFdy(VERTEX); vec2 ux = dFdx(UV), uy = dFdy(UV); vec3 T = normalize(dpx * uy.y - dpy * ux.y + 1e-6), B = normalize(dpy * ux.x - dpx * uy.x + 1e-6); float dt = sign(ux.x * uy.y - ux.y * uy.x); NORMAL = normalize(NORMAL + (T * nn.x + B * nn.y) * dt * 0.8 * (1.0 - smoothstep(25.0, 70.0, d))); }
}
