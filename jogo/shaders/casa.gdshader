shader_type spatial;
render_mode cull_back, diffuse_burley;
#include "res://shaders/luz_rua.gdshaderinc"
// Paredes das casas. O plano dos vaos e calculado aqui e, com as mesmas contas, em tools/ruas.py (tipo_vao): mudar um obriga a mudar o outro.
// COLOR em bytes: r = paleta + 16 * material, g = porta + 16 * garagem, b = inicio + 16 * numero de vaos com varanda, a = numero da casa.  UV2 = largura, altura + 100 * (lateral + 2 * montra)
uniform vec3 sol = vec3(0.3, 0.8, 0.5);     // direccao do sol no mundo
uniform sampler2D ruido : filter_linear_mipmap, repeat_enable;
uniform sampler2D granito_a : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D granito_n : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D reboco_a : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D reboco_n : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D reboco2_a : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D pedra_a : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D pedra_n : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D azulejo : filter_linear_mipmap_anisotropic, repeat_enable;
const vec3 PAL[16] = { vec3(.90, .885, .85), vec3(.86, .855, .835), vec3(.86, .80, .67), vec3(.84, .74, .56), vec3(.88, .83, .72), vec3(.80, .70, .60), vec3(.74, .77, .78), vec3(.84, .66, .54), vec3(.88, .82, .58), vec3(.62, .62, .60), vec3(.78, .72, .62), vec3(.72, .78, .70), vec3(.70, .50, .42), vec3(.48, .48, .47), vec3(.66, .72, .78), vec3(.80, .62, .58) };
// segunda paleta (paleta + 128): cores vistas nas ruas de Vila Maior, pela ordem de CORES em tools/vistas.py
const vec3 PAL2[16] = { vec3(.90, .69, .57), vec3(.90, .84, .64), vec3(.83, .53, .32), vec3(.56, .55, .52), vec3(.54, .56, .59), vec3(.94, .94, .92), vec3(.89, .79, .50), vec3(.80, .58, .50), vec3(.84, .75, .58), vec3(.70, .78, .62), vec3(.46, .35, .28), vec3(.76, .74, .69), vec3(.24, .25, .27), vec3(.45, .18, .15), vec3(.74, .66, .46), vec3(.62, .74, .84) };
const vec3 AZ[8] = { vec3(.10, .22, .50), vec3(.08, .34, .24), vec3(.46, .30, .10), vec3(.40, .14, .10), vec3(.12, .30, .42), vec3(.34, .34, .36), vec3(.52, .40, .14), vec3(.16, .26, .46) };
varying flat vec4 cor; varying flat vec2 dim; varying vec3 nmundo;
uint mistura(uint a) { a = (a ^ (a >> 16u)) * 0x45d9f3bu; a = (a ^ (a >> 16u)) * 0x45d9f3bu; return a ^ (a >> 16u); }
float sorte(int s, int b, int f, int k) { return float(mistura(mistura(mistura(uint(s * 7 + k)) + uint(b)) + uint(f)) & 0xffffu) / 65536.0; }
float cx(vec2 q, vec2 c, vec2 m) { vec2 g = abs(q - c) - m; return max(g.x, g.y); }
int vao(int s, int par, int b, int fl, int porta, int gar, int v0, int vn, bool lat, bool mon) {
	if (fl == 0) { if (porta == b + 1) return 1; if (gar == b + 1) return 2; if (mon) return 5; }
	float k = sorte(s, b + par * 31, fl, 1);
	if (fl > 0 && b >= v0 && b < v0 + vn) return 3;
	if (lat) return k < 0.42 ? 0 : (k < 0.62 ? 4 : 9);
	return k < 0.10 ? 4 : (k > 0.90 ? 9 : 0);
}
void vertex() { cor = COLOR; dim = UV2; nmundo = (MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz; }
void fragment() {
	vec2 p = UV; float d = length(VERTEX), px = max(fwidth(p.x) + fwidth(p.y), 0.004); vec3 N = normalize(nmundo), T = vec3(N.z, 0.0, -N.x);
	int c0 = int(cor.r * 255.0 + 0.5), c1 = int(cor.g * 255.0 + 0.5), c2 = int(cor.b * 255.0 + 0.5), s = int(cor.a * 255.0 + 0.5); int mat = (c0 >> 4) & 7; bool p2 = c0 > 127; float fs = float(s);
	float H = dim.y, L = dim.x; bool lat = false, mon = false; if (H > 50.0) { int m = int(H / 100.0 + 0.02); H -= float(m) * 100.0; lat = (m & 1) == 1; mon = m >= 2; }
	vec3 r = texture(ruido, p / vec2(9.0, 7.0) + fs * 0.13).rgb; vec3 gr = texture(granito_a, p / 2.0 + fs * 0.11).rgb;
	vec3 base = pow(p2 ? PAL2[c0 & 15] : PAL[c0 & 15], vec3(2.2)); float luz = texture(reboco_a, p / 2.6 + fs * 0.17).r / 0.34 * mix(1.0, texture(reboco2_a, p / 4.3 + fs * 0.23).r / 0.34, 0.6); luz = mix(1.0, luz, mat == 5 ? 0.45 : 0.8) * (0.86 + 0.24 * r.r) * 0.86;
	vec3 a = base * luz; vec3 rn = texture(reboco_n, p / 2.6 + fs * 0.17).xyz; vec3 nn = vec3((rn.xy * 2.0 - 1.0) * vec2(1.0, -1.0) * (mat == 5 ? 0.35 : 0.8), 1.0); float ro = clamp(rn.b, 0.72, 1.0), sp = 0.3; vec3 em = vec3(0.0);
	bool molde = mat <= 2 && sorte(s, 0, 0, 2) < 0.7; bool pedra = false;
	if (mat == 1) { a = texture(pedra_a, p / 2.4 + fs * 0.11).rgb * vec3(1.0, 0.97, 0.92); nn = texture(pedra_n, p / 2.4 + fs * 0.11).xyz * 2.0 - 1.0; nn.y = -nn.y; ro = 0.92; }
	else if (mat == 2 && p.y > 0.75) {      // azulejo de 14 cm
		vec4 z = texture(azulejo, p / 0.28); float g = z[s % 3]; vec3 tinta = pow(AZ[(s / 3) % 8], vec3(1.7)); vec3 fundo = vec3(0.60, 0.59, 0.54); float t = sorte(int(floor(p.x / 0.14)), int(floor(p.y / 0.14)), s, 5);
		a = mix(fundo, tinta, g * 0.9) * (0.90 + 0.12 * mix(t, 0.5, smoothstep(8.0, 25.0, d))) * (0.9 + 0.2 * r.r); a = mix(vec3(0.33), a, z.a); ro = mix(0.8, 0.22, z.a); nn = vec3(0.0, 0.0, 1.0); sp = 0.5;
	} else if (mat == 3 && p.y < 2.95) { a = pow(PAL[(c0 + 5) & 15], vec3(2.2)) * luz * 0.8; }
	else if (mat == 4) { vec2 q = p / vec2(0.30, 0.20); q.x += 0.5 * mod(floor(q.y), 2.0); vec2 f = abs(fract(q) - 0.5); float j = max(smoothstep(0.455, 0.48, f.x), smoothstep(0.43, 0.47, f.y)) ; float t = sorte(int(floor(q.x)), int(floor(q.y)), s, 6); a = mix(vec3(0.40, 0.17, 0.09) * (0.75 + 0.45 * t) * (0.93 + 0.07 * sin(p.y * 190.0) * (1.0 - smoothstep(4.0, 12.0, d))), vec3(0.34, 0.33, 0.31), j * (1.0 - smoothstep(25.0, 60.0, d) * 0.7)); a *= 0.8 + 0.4 * r.g; ro = 0.95; }
	// soco, cunhais de granito e faixa entre pisos
	float cunhal = (mat == 0 || mat == 2) && sorte(s, 0, 0, 3) < 0.42 ? min(p.x, L - p.x) : 9.0;
	if (mat != 1 && mat != 4 && (p.y < (mat == 2 ? 0.75 : 0.55) && sorte(s, 0, 0, 4) < 0.62 || mat == 2 && p.y < 0.75 || cunhal < 0.26 + 0.10 * step(0.5, fract(p.y / 0.62)))) { a = mat == 5 ? vec3(0.13) : gr * 0.9; pedra = mat != 5; ro = 0.85; }
	else if (mat == 0 && dim.y > 0.0 && abs(p.y - 2.95) < 0.09 && sorte(s, 0, 0, 7) < 0.35) { a = vec3(0.62, 0.61, 0.58) * luz; }
	float suj = smoothstep(1.0, 0.0, p.y) * r.g * 0.40, esc = smoothstep(0.55, 0.9, texture(ruido, vec2(p.x / 1.1 + fs, p.y / 26.0)).g) * (mat == 5 ? 0.08 : mat == 2 ? 0.06 : 0.17); float beiral = H > 0.0 ? smoothstep(0.95, 0.10, H - p.y) * 0.34 : 0.0, pe = smoothstep(0.50, 0.0, p.y) * 0.22; if (H > 0.0) suj += smoothstep(0.35, 0.0, H - p.y) * 0.10;
	if (mat != 1 && mat != 4 && mat != 5 && H > 2.0 && abs(H - p.y - 0.20) < 0.14 && sorte(s, 0, 0, 15) < 0.5) { a = mix(a, molde ? gr * 0.95 : vec3(0.66, 0.65, 0.62) * luz, smoothstep(0.14, 0.14 - px, abs(H - p.y - 0.20))); }      // cornija por baixo do beiral
	float nb = min(15.0, floor((L - 0.4) / 2.7)); float fl = floor(p.y / 2.95);
	if (H > 2.0 && nb >= 1.0 && p.y > 0.0 && (fl + 1.0) * 2.95 < H + 0.35) {
		float bw = L / nb, b = clamp(floor(p.x / bw), 0.0, nb - 1.0); int ib = int(b), ifl = int(fl), par = int(floor(L * 20.0 + 0.5));
		int t = vao(s, par, ib, ifl, c1 & 15, c1 >> 4, c2 & 15, c2 >> 4, lat, mon);
		if (t != 9) {
			vec2 q = vec2(p.x - b * bw - bw * 0.5, p.y - fl * 2.95); vec2 c = vec2(0.0, 1.62), m = vec2(0.62, 0.68); float fundo = 0.17;
			if (t == 1) { c = vec2(0.0, 1.10); m = vec2(0.52, 1.08); fundo = 0.22; } else if (t == 2) { c = vec2(0.0, 1.13); m = vec2(min(1.25, bw * 0.5 - 0.12), 1.13); fundo = 0.20; } else if (t == 3) { c = vec2(0.0, 1.10); m = vec2(0.72, 1.10); } else if (t == 4) { c = vec2(0.0, 1.76); m = vec2(0.28, 0.34); } else if (t == 5) { c = vec2(0.0, 1.22); m = vec2(bw * 0.5 - 0.16, 1.10); fundo = 0.12; }
			float v = cx(q, c, m); int cel = ib + par * 31; float k2 = sorte(s, cel, ifl, 11), k3 = sorte(s, cel, ifl, 12), k4 = sorte(s, cel, ifl, 13);
			if (molde && t != 5 && t != 4) { float f = smoothstep(px, -px, v - 0.14); a = mix(a, gr * vec3(0.98, 0.96, 0.92), f); if (f > 0.5) { pedra = true; ro = 0.85; } } else if (mat == 3 && t != 5) a = mix(a, vec3(0.66, 0.65, 0.62) * luz, smoothstep(px, -px, v - 0.11));
			float dentro = smoothstep(px, -px, v);
			if (dentro > 0.0) {
				// o caixilho esta recuado na parede: segue-se o olhar ate ao fundo do vao
				vec3 w = -(INV_VIEW_MATRIX * vec4(VIEW, 0.0)).xyz; float dn = max(-dot(w, N), 0.06); vec2 desl = vec2(dot(w, T), w.y) / dn * fundo * (1.0 - smoothstep(45.0, 90.0, d)); vec2 g = q + clamp(desl, vec2(-1.2), vec2(1.2)); float vf = cx(g, c, m);
				vec3 col; float rr = 0.5, luzv = 0.0; vec3 e2 = vec3(0.0); vec3 pvc = mat == 5 ? vec3(0.045, 0.047, 0.05) : (sorte(s, 0, 0, 8) < 0.62 ? vec3(0.70, 0.70, 0.68) : (sorte(s, 0, 0, 9) < 0.5 ? vec3(0.035, 0.09, 0.05) : vec3(0.13, 0.06, 0.03)));
				vec2 f = g - c + m;      // canto inferior esquerdo do vao
				if (vf > 0.0) { col = (molde ? gr * 0.85 : vec3(0.55, 0.54, 0.51)) * (abs(g.x - c.x) > m.x ? 0.78 : (g.y > c.y ? 0.55 : 1.0)); rr = 0.9; }      // ombreiras, padieira e peitoril por dentro
				else {
					float est = (t == 0 || t == 3) ? (k2 < 0.24 ? 1.0 : (k2 < 0.66 ? 0.12 + k3 * 0.5 : 0.0)) : (t == 4 ? step(k2, 0.3) * 0.5 : 0.0); float ripas = 1.0 - smoothstep(9.0, 28.0, d);
					if (t == 1) { vec3 por = k3 < 0.35 ? vec3(0.10, 0.045, 0.022) : pvc * 0.75; col = por; float band = step(f.y, 1.92); float pn = cx(vec2(f.x, mod(f.y, 0.62)), vec2(m.x, 0.31), vec2(m.x - 0.13, 0.22)); col *= 1.0 - 0.45 * smoothstep(0.03, 0.0, abs(pn)) * band; col = mix(vec3(0.015, 0.018, 0.02), col, max(band, smoothstep(0.05, 0.04, 2.0 * m.y - f.y))); rr = mix(0.08, 0.45, band); if (length(f - vec2(2.0 * m.x - 0.12, 1.02)) < 0.035) { col = vec3(0.6); rr = 0.25; } }
					else if (t == 2) { col = k3 < 0.45 ? vec3(0.62, 0.62, 0.60) : (k3 < 0.7 ? vec3(0.13, 0.065, 0.035) : pvc); float on = abs(fract(f.y / 0.46) - 0.5); col *= 1.0 - 0.5 * smoothstep(0.46, 0.49, on); rr = 0.4; }
					else if (f.y > 2.0 * m.y * (1.0 - est)) { col = (k4 < 0.72 ? vec3(0.62, 0.61, 0.58) : vec3(0.30, 0.22, 0.14)); if (mat == 5) col = vec3(0.10); col *= 1.0 - 0.38 * smoothstep(0.30, 0.5, abs(fract(f.y / 0.055) - 0.5)) * ripas; rr = 0.55; }
					else {
						float fx = min(f.x, 2.0 * m.x - f.x); if (t == 0 || t == 3) fx = min(fx, abs(f.x - m.x)); if (t == 5) { float nf = max(1.0, floor(m.x / 0.7)); fx = min(fx, abs(fract(f.x / (2.0 * m.x) * nf + 0.5) - 0.5) * 2.0 * m.x / nf); } float fy = min(f.y, 2.0 * m.y - f.y); float larg = t == 5 ? 0.035 : 0.055; float ca = max(smoothstep(larg + px, larg, fx), smoothstep(larg + px, larg, fy));
						vec2 z = g + vec2(dot(w, T), w.y) / dn * 0.10; float cort = (t == 0 || t == 3) && k3 > 0.35 ? smoothstep(0.30, 0.52, abs(sin(z.x * 26.0 + k4 * 9.0)) * 0.16 + abs(z.x) / m.x * 0.75) : 0.0;      // cortinas atras do vidro
						col = mix(vec3(0.010, 0.013, 0.016), vec3(0.30, 0.29, 0.26), cort * 0.55); rr = 0.05; luzv = 1.0;
						float ac = t == 5 ? step(sorte(s, 0, 0, 15), montras) : step(sorte(s, cel, ifl, 14), serao); if (t == 5) { vec2 zz = g + vec2(dot(w, T), w.y) / dn * 1.2; col = mix(col, vec3(0.16, 0.14, 0.11) * (0.5 + texture(ruido, zz / 1.9 + fs).r), 0.8); }
						e2 = ac * noite * mix(vec3(1.0, 0.62, 0.30), vec3(0.9, 0.85, 0.75), step(0.75, k2)) * (0.22 + 0.42 * cort) * 1.5;
						if (ac > 0.5 && noite > 0.0 && t != 5) {      // sala atras do vidro: uma caixa com paredes, chao, teto e candeeiro, e um movel ao fundo
							vec2 o = g - c, e = vec2(dot(w, T), w.y) / dn, lim = vec2(e.x > 0.0 ? 1.9 + k4 : -1.9 - k2, e.y > 0.0 ? 1.0 : -1.55), h = (lim - o) / (abs(e) * sign(lim) + sign(lim) * 0.001); float fdo = 2.4 + k3, pf = min(fdo, min(h.x, h.y)); vec3 q = vec3(o + e * pf, pf);
							float sup = pf >= fdo ? 0.95 : (h.x < h.y ? 0.72 : (e.y > 0.0 ? 1.15 : 0.40)); if (pf >= fdo && q.y < -0.55 + 0.9 * k4 && abs(q.x - k2 + 0.5) < 0.5 + 0.4 * k3) sup = 0.30; vec3 lp = q - vec3(0.0, 0.7, fdo * 0.5);
							e2 *= mix(sup * (0.55 + 1.5 / (1.0 + 1.1 * dot(lp, lp))), 0.72 + 0.40 * abs(sin(z.x * 26.0 + k4 * 9.0)), cort);
						}
						col = mix(col, pvc, ca); rr = mix(rr, 0.4, ca); e2 *= 1.0 - ca; luzv *= 1.0 - ca;
					}
					// sombra do vao no caixilho, com o sol verdadeiro
					float sn = dot(sol, N); float som = 0.0; if (sn > 0.02) { vec2 o = g + vec2(dot(sol, T), sol.y) / sn * fundo; som = smoothstep(-0.015, 0.015, cx(o, c, m)); }
					float oc = smoothstep(0.16, 0.0, -vf) * 0.35; col *= (1.0 - 0.52 * som) * (1.0 - oc);
				}
				a = mix(a, col, dentro); ro = mix(ro, rr, dentro); em = e2 * dentro; sp = mix(sp, luzv > 0.5 ? 0.9 : 0.35, dentro); suj *= 1.0 - dentro; esc *= 1.0 - dentro; if (dentro > 0.5) { pedra = false; nn = vec3(0.0, 0.0, 1.0); }
			} else if (t != 1 && t != 2) esc += 0.16 * smoothstep(1.0, 0.0, (c.y - m.y - q.y)) * step(q.y, c.y - m.y) * smoothstep(0.10, 0.0, abs(abs(q.x) - m.x)) * step(0.3, r.b);      // escorridos nos cantos do peitoril
		}
	}
	if (pedra) { nn = texture(granito_n, p / 2.0 + fs * 0.11).xyz * 2.0 - 1.0; nn.y = -nn.y; }
	a = mix(a, vec3(0.085, 0.085, 0.06), clamp(suj + esc, 0.0, 0.7));
	a *= (1.0 - beiral) * (1.0 - pe);      // luz que nao chega debaixo do beiral nem ao pe da parede
	ALBEDO = a; ROUGHNESS = ro; METALLIC = 0.0; SPECULAR = sp; EMISSION = em + a * luz_da_rua((INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xyz, N, p.y);
	float kn = 0.8 * (1.0 - smoothstep(25.0, 70.0, d)); vec3 wn = normalize(N + (T * nn.x + vec3(0.0, nn.y, 0.0)) * kn); NORMAL = normalize((VIEW_MATRIX * vec4(wn, 0.0)).xyz);
}
