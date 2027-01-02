shader_type spatial;
render_mode cull_back, diffuse_burley;
#include "res://shaders/luz_rua.gdshaderinc"
// pecas pequenas: cor do vertice; alfa = brilho (0 baco, 0.6 metal, 0.9 vidro ou acrilico, 0.3 folhagem de sebe)
global uniform sampler2D alturas : filter_linear, repeat_disable;
float chao_em(vec2 p) { vec2 q = (p - luz_rua_caixa.xy) * 0.5; return textureLod(alturas, (q + 0.5) / (0.5 / luz_rua_caixa.zw + 1.0), 0.0).r; }      // terreno, com pontos de 2 em 2 m
uniform sampler2D ruido : filter_linear_mipmap, repeat_enable;
varying vec3 w; varying float ny; varying float h;
void vertex() { w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; ny = NORMAL.y; h = w.y - chao_em(w.xz); }
void fragment() {
	float b = COLOR.a; vec3 r = texture(ruido, vec2(w.x + w.z, w.y * 1.3) / 2.3).rgb; ALBEDO = pow(COLOR.rgb, vec3(2.2)) * (0.80 + 0.35 * mix(r.r, r.b, 0.4)); ROUGHNESS = mix(0.88, 0.12, b) + 0.1 * r.g; METALLIC = b > 0.5 && b < 0.85 ? 0.55 : 0.0; SPECULAR = 0.35;
	if (b > 0.85 && abs(ny) < 0.3 && dot(COLOR.rgb, vec3(1.0)) < 0.9) {       // montras e vidros escuros: interior a meia-luz e um resto de ceu, em vez de um retangulo preto
		vec3 o = normalize(w - CAMERA_POSITION_WORLD), z = w + o * 1.3; vec2 q = vec2(z.x + z.z, z.y); float e = texture(ruido, q / vec2(3.1, 1.7)).g, t = smoothstep(0.42, 0.62, e) * smoothstep(0.03, 0.06, abs(fract(z.y / 0.62) - 0.5));
		ALBEDO = ALBEDO * 0.8 + vec3(0.055, 0.050, 0.042) * t + vec3(0.030, 0.040, 0.052) * (0.4 + 0.6 * smoothstep(-0.25, 0.35, -o.y)); ROUGHNESS = 0.06; SPECULAR = 0.7;
	}
	if (b > 0.27 && b < 0.33) {       // folhagem das sebes: folhas claras a frente e vazios escuros atras
		vec2 q = abs(ny) > 0.6 ? w.xz : vec2(w.x + w.z, w.y); vec3 f = texture(ruido, q / 0.62).rgb, g = texture(ruido, q.yx / 0.27 + 0.3).rgb; float l = f.r * 0.6 + g.g * 0.4;
		ALBEDO = pow(COLOR.rgb, vec3(2.2)) * mix(vec3(0.22, 0.26, 0.20), vec3(1.55, 1.45, 1.10), smoothstep(0.32, 0.68, l)) * (0.75 + 0.5 * r.g); ROUGHNESS = 0.9; SPECULAR = 0.12; NORMAL = normalize(NORMAL + (vec3(f.g, g.b, f.b) - 0.5) * 1.1);
	}
	EMISSION = ALBEDO * luz_da_rua(w, (INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz, h);
}
