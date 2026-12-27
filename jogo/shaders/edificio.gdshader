shader_type spatial;
render_mode cull_back, diffuse_burley;
uniform int tipo = 1; // 1 anexo, 2 nave industrial, 3 igreja, 4 muro rebocado, 5 beirais
global uniform float noite;
uniform sampler2D ruido : filter_linear_mipmap, repeat_enable;
uniform sampler2D granito_a : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D granito_n : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D reboco_a : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D reboco_n : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D reboco2_a : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
varying flat vec4 cor; varying flat vec2 dim;
float hs(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
float cx(vec2 q, vec2 c, vec2 m) { vec2 g = abs(q - c) - m; return max(g.x, g.y); }
void vertex() { cor = COLOR; dim = UV2; }
void fragment() {
	vec2 p = UV; float d = length(VERTEX), s = floor(cor.a * 255.0); float px = max(fwidth(p.x) + fwidth(p.y), 0.004);
	vec3 r = texture(ruido, p / vec2(9.0, 7.0) + s * 0.13).rgb, rf = texture(ruido, p / 1.4 + s * 0.31).rgb; vec3 gr = texture(granito_a, p / 2.0 + s * 0.11).rgb;
	vec3 a = pow(cor.rgb, vec3(2.2)) * 0.80; a *= 0.80 + 0.32 * r.r; a *= texture(reboco_a, p / 2.6 + s * 0.17).r / 0.34 * mix(1.0, texture(reboco2_a, p / 4.3 + s * 0.23).r / 0.34, 0.8); vec3 rn = texture(reboco_n, p / 2.6 + s * 0.17).xyz; float ro = clamp(rn.b, 0.7, 1.0), me = 0.0, sp = 0.3; vec3 em = vec3(0.0); vec3 nn = vec3((rn.xy * 2.0 - 1.0) * vec2(1.0, -1.0) * 0.8, 1.0); bool pedra = false;
	float suj = smoothstep(1.1, 0.0, p.y) * r.g * 0.55; 
	if (tipo == 4) suj = smoothstep(0.5, 0.0, p.y) * 0.45 + smoothstep(0.62, 0.8, r.b) * 0.35;
	float esc = smoothstep(0.55, 0.9, texture(ruido, vec2(p.x / 1.1 + s, p.y / 26.0)).g) * 0.30;
	if (tipo == 1) { a = mix(a, vec3(0.30, 0.29, 0.27) * (0.7 + 0.5 * r.g), step(0.45, hs(vec2(s, 1.0)))); float v = cx(p, vec2(dim.x * 0.5, 1.0), vec2(min(0.9, dim.x * 0.3), 1.0)); if (hs(vec2(s, floor(dim.x * 7.0))) < 0.35 && dim.y > 0.0) a = mix(a, vec3(0.10, 0.13, 0.11), smoothstep(px, -px, v)); }
	else if (tipo == 2) {
		float o = sin(p.x * 21.0) * (1.0 - smoothstep(12.0, 50.0, d)); if (p.y < 1.1) { a = vec3(0.34) * (0.7 + 0.5 * r.g); } else { a *= 0.92 + 0.10 * o; nn = normalize(vec3(cos(p.x * 21.0) * 0.35 * (1.0 - smoothstep(12.0, 50.0, d)), 0.0, 1.0)); ro = 0.48; me = 0.25; }
		float nb = floor(dim.x / 9.0); if (nb >= 1.0 && dim.y > 0.0) { float bw = dim.x / nb, b = floor(p.x / bw); vec2 q = vec2(p.x - (b + 0.5) * bw, p.y); float k = hs(vec2(b, s)); float v = cx(q, vec2(0.0, 2.1), vec2(1.9, 2.1)); if (k < 0.45) { float i = smoothstep(px, -px, v); a = mix(a, vec3(0.42, 0.44, 0.46) * (1.0 - 0.3 * smoothstep(0.42, 0.5, abs(fract(q.y / 0.5) - 0.5))), i); }
			float w2 = cx(vec2(q.x, q.y), vec2(0.0, dim.y - 1.3), vec2(bw * 0.36, 0.45)); if (dim.y > 5.5) { float i = smoothstep(px, -px, w2); a = mix(a, vec3(0.02, 0.025, 0.03), i); ro = mix(ro, 0.08, i); em = i * noite * vec3(0.7, 0.85, 1.0) * step(k, 0.3) * 0.9; } }
	} else if (tipo == 3) { float cn = min(p.x, dim.x - p.x); if (cn < 0.38 || p.y < 0.7 || abs(p.y - dim.y + 0.2) < 0.2) { a = gr * 0.95; pedra = true; } float nb = max(1.0, floor(dim.x / 4.5)), bw = dim.x / nb; vec2 q = vec2(p.x - (floor(p.x / bw) + 0.5) * bw, p.y - 3.6); float v = max(abs(q.x) - 0.45, q.y > 0.9 ? length(vec2(q.x, q.y - 0.9)) - 0.45 : abs(q.y) - 0.9); if (dim.y > 5.0 && dim.x > 2.5) { a = mix(a, gr, smoothstep(px, -px, v - 0.18)); float i = smoothstep(px, -px, v); a = mix(a, vec3(0.015, 0.02, 0.03), i); ro = mix(ro, 0.1, i); em = i * noite * vec3(1.0, 0.7, 0.4) * 0.5; } }
	if (pedra) nn = texture(granito_n, p / 2.0 + s * 0.11).xyz * 2.0 - 1.0; if (em.r > 0.0 || ro < 0.3) nn = vec3(0.0, 0.0, 1.0);
	if (tipo == 4 && COLOR.a < 0.25) { suj *= 0.12; esc *= 0.25; }       // casas feitas a mao: reboco limpo
	a = mix(a, vec3(0.085, 0.085, 0.06), clamp(suj + esc * (tipo == 5 ? 0.3 : 0.7), 0.0, 0.75) * (ro > 0.3 ? 1.0 : 0.0));
	ALBEDO = a; ROUGHNESS = ro; METALLIC = me; SPECULAR = sp; EMISSION = em;
	if (abs(nn.x) + abs(nn.y) > 0.001) { vec3 dpx = dFdx(VERTEX), dpy = dFdy(VERTEX); vec2 ux = dFdx(UV), uy = dFdy(UV); vec3 T = normalize(dpx * uy.y - dpy * ux.y + 1e-6), B = normalize(dpy * ux.x - dpx * uy.x + 1e-6); float dt = sign(ux.x * uy.y - ux.y * uy.x); NORMAL = normalize(NORMAL + (T * nn.x + B * nn.y) * dt * 0.8 * (1.0 - smoothstep(25.0, 70.0, d))); }
}
