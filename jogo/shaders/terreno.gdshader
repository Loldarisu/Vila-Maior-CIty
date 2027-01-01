shader_type spatial;
render_mode cull_back, diffuse_burley;
#include "res://shaders/luz_rua.gdshaderinc"
global uniform sampler2D alturas : filter_linear, repeat_disable;
global uniform sampler2D rebaixo : filter_linear, repeat_disable;
global uniform sampler2D coberto : filter_linear, repeat_disable;
uniform sampler2D relva_a : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D relva_n : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D mata_a : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D mata_n : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D campo_a : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D campo_n : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D berma_a : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D berma_n : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D relva2_a : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D rocha_a : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D ruido : filter_linear_mipmap, repeat_enable;
uniform sampler2D pav_a : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D quintais : filter_linear_mipmap, repeat_disable;   // r relvado, g patio, b material, a claridade (tools/jardins.py)
uniform sampler2D calcada_a : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D blocos_a : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D lajetas_a : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec4 quintal = vec4(0.0);   // canto do primeiro quadrado e quantos quadrados ha
uniform sampler2D quintais_i : filter_nearest, repeat_disable; uniform vec4 quintal_m = vec4(1.0);   // indice dos quadrados; 1 / tamanho do mosaico, lado, margem
vec4 quintal_em(vec2 p, float lod) {
	vec2 q = (p - quintal.xy) / quintal_m.z; if (quintal.z < 1.0 || q.x < 0.0 || q.y < 0.0 || q.x >= quintal.z || q.y >= quintal.w) return vec4(0.0);
	vec3 i = texelFetch(quintais_i, ivec2(q), 0).rgb * 255.0; if (i.b < 1.0) return vec4(0.0);
	return textureLod(quintais, (floor(i.rg + 0.5) * (quintal_m.z + 2.0 * quintal_m.w) + quintal_m.w + fract(q) * quintal_m.z) * quintal_m.xy, lod);
}
uniform vec2 origem = vec2(-2048.0); uniform vec2 medida = vec2(4096.0);
instance uniform float lod = 0.0; instance uniform float desce = 0.0;      // desce: so na malha das sombras (mundo.gd)
varying vec3 w;
float h(vec2 p) { return texture(alturas, ((p - origem) * 0.5 + 0.5) / (medida * 0.5 + 1.0)).r; }
void vertex() {
	w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	ivec2 t = ivec2(round((w.xz - origem) * 0.5));
	float y = texelFetch(alturas, t, 0).r; vec2 r = texelFetch(rebaixo, t, 0).rg;
	y -= (lod < 0.5) ? r.r * 0.13 : max(r.g * (0.35 + 0.35 * lod), r.r * 0.19);
	y -= desce; VERTEX.y = y - UV2.x * (1.5 + 3.0 * lod); w.y = y;
	NORMAL = vec3(0.0, 1.0, 0.0);
}
void fragment() {
	float d = length(VERTEX);
	float e = 2.0; vec3 n = normalize(vec3(h(w.xz - vec2(e, 0.0)) - h(w.xz + vec2(e, 0.0)), 2.0 * e, h(w.xz - vec2(0.0, e)) - h(w.xz + vec2(0.0, e))));
	vec4 c = texture(coberto, (w.xz - origem) / medida); float mato = 1.0 - c.a;
	vec3 r1 = texture(ruido, w.xz / 47.0).rgb; vec3 r2 = texture(ruido, w.xz / 311.0).rgb; vec3 r3 = texture(ruido, w.xz / 9.0).rgb;
	float longe = smoothstep(18.0, 120.0, d); vec2 p1 = w.xz / 3.1, p2 = (w.xz * mat2(vec2(0.8, 0.6), vec2(-0.6, 0.8))) / 13.0;
	// cada solo em duas escalas rodadas, para nao se ver a repeticao
	vec3 ga = texture(relva_a, p1).rgb, gb = texture(relva_a, p2).rgb, gc = texture(relva2_a, p2 * 1.7).rgb; vec3 rv = mix(ga, gb, 0.35 + 0.3 * longe); rv = mix(rv, gc, smoothstep(0.35, 0.65, r1.g));
	rv *= mix(vec3(0.62, 0.84, 0.42), vec3(0.88, 0.90, 0.52), smoothstep(0.30, 0.75, r2.r * 0.6 + r1.r * 0.4)); rv = mix(rv, rv * vec3(0.82, 0.76, 0.62), mato * 0.6);
	vec3 mt = mix(texture(mata_a, p1 * 0.9).rgb, texture(mata_a, p2).rgb, 0.4) * mix(vec3(0.95, 0.80, 0.62), vec3(0.70, 0.82, 0.52), r1.b); mt = mix(mt, vec3(0.022, 0.032, 0.014), smoothstep(250.0, 1100.0, d) * 0.75);
	float ang = floor(r2.b * 4.0) * 0.8; float reg = sin((w.x * cos(ang) + w.z * sin(ang)) * 7.5) * 0.5 + 0.5; reg = mix(reg, 0.5, smoothstep(20.0, 110.0, d));
	float cult = smoothstep(0.25, 0.7, reg * 0.6 + r2.g * 0.7); vec3 cp = mix(texture(campo_a, p1).rgb * vec3(1.15, 0.92, 0.72), rv * vec3(0.9, 1.05, 0.75), cult);
	vec3 bm = mix(texture(berma_a, p1 * 0.95).rgb, texture(berma_a, p2 * 1.3).rgb, 0.4) * vec3(0.92, 0.84, 0.70);
	float tt = (r3.g - 0.5) * 0.5; float km = smoothstep(0.35, 0.65, c.r + tt * 0.6), kc = smoothstep(0.35, 0.65, c.g + tt * 0.4), kp = smoothstep(0.20, 0.45, c.b + tt * 0.35), kv = smoothstep(0.68, 0.76, c.b + tt * 0.12);     // azul: 0 vegetacao, 0.5 terra, 1 pavimento
	float prox = texture(rebaixo, ((w.xz - origem) * 0.5 + 0.5) / (medida * 0.5 + 1.0)).g; float kb = smoothstep(0.72, 0.95, prox + tt * 0.45);
	vec3 a = mix(rv, cp, kc); a = mix(a, mt, km); a = mix(a, bm, max(kp, kb)); a = mix(a, mix(texture(pav_a, p1 * 1.1).rgb, texture(pav_a, p2 * 1.4).rgb, 0.4) * mix(vec3(1.15, 1.10, 1.02), vec3(0.88, 0.84, 0.78), smoothstep(0.35, 0.65, r2.g)), kv);
	vec2 gx = dFdx(w.xz), gy = dFdy(w.xz); vec4 qt = quintal_em(w.xz, clamp(0.5 * log2(max(dot(gx, gx), dot(gy, gy)) + 1e-8), 0.0, 3.0)); float kl = smoothstep(0.38, 0.62, qt.r + tt * 0.25), kq = smoothstep(0.42, 0.58, qt.g);
	if (kl > 0.0) a = mix(a, mix(textureGrad(relva_a, w.xz / 2.3, gx / 2.3, gy / 2.3).rgb, gb, 0.25) * mix(vec3(0.50, 0.80, 0.34), vec3(0.62, 0.84, 0.40), r1.r), kl);
	if (kq > 0.0) {
		vec3 pt;
		if (qt.b < 0.17) pt = textureGrad(pav_a, w.xz / 3.0, gx / 3.0, gy / 3.0).rgb * 1.55 * mix(0.55, 1.25, qt.a);
		else if (qt.b < 0.5) pt = mix(textureGrad(calcada_a, w.xz / 0.95, gx / 0.95, gy / 0.95).rgb, vec3(0.30), 0.3) * vec3(1.45, 1.40, 1.30);
		else if (qt.b < 0.83) pt = textureGrad(blocos_a, w.xz / 1.9, gx / 1.9, gy / 1.9).rgb * 1.12;
		else pt = textureGrad(lajetas_a, w.xz / 2.0, gx / 2.0, gy / 2.0).rgb * 1.12;
		a = mix(a, pt * (0.80 + 0.40 * r3.g), kq);
	}
	float decl = smoothstep(0.80, 0.62, n.y) * (1.0 - kq); a = mix(a, texture(rocha_a, vec2(w.x + w.z, w.y * 1.3) / 5.0).rgb * vec3(0.85, 0.74, 0.60), decl * 0.85); a *= 0.78 + 0.44 * r1.r;
	ALBEDO = a * 0.80; EMISSION = ALBEDO * luz_da_rua(w, n, 0.0); SPECULAR = mix(0.25, 0.04, longe);
	vec3 nr = mix(mix(mix(texture(relva_n, p1).xyz, texture(campo_n, p1).xyz, kc * (1.0 - cult)), texture(mata_n, p1 * 0.9).xyz, km), texture(berma_n, p1 * 0.95).xyz, max(kp, kb)); ROUGHNESS = mix(clamp(nr.b, 0.70, 1.0), 1.0, longe);
	vec2 nt = nr.xy * 2.0 - 1.0; float k = (1.0 - smoothstep(25.0, 90.0, d)) * (1.0 - 0.8 * kq); n = normalize(n + vec3(nt.x, 0.0, -nt.y) * k); NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz);
}
