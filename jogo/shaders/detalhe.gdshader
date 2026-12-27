shader_type spatial;
render_mode cull_back, diffuse_burley;
// pecas pequenas: cor do vertice; alfa = brilho (0 baco, 0.6 metal, 0.9 vidro ou acrilico, 0.3 folhagem de sebe)
uniform sampler2D ruido : filter_linear_mipmap, repeat_enable;
varying vec3 w; varying float ny;
void vertex() { w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; ny = NORMAL.y; }
void fragment() {
	float b = COLOR.a; vec3 r = texture(ruido, vec2(w.x + w.z, w.y * 1.3) / 2.3).rgb; ALBEDO = pow(COLOR.rgb, vec3(2.2)) * (0.80 + 0.35 * mix(r.r, r.b, 0.4)); ROUGHNESS = mix(0.88, 0.12, b) + 0.1 * r.g; METALLIC = b > 0.5 && b < 0.85 ? 0.55 : 0.0; SPECULAR = 0.35;
	if (b > 0.27 && b < 0.33) {       // folhagem das sebes: folhas claras a frente e vazios escuros atras
		vec2 q = abs(ny) > 0.6 ? w.xz : vec2(w.x + w.z, w.y); vec3 f = texture(ruido, q / 0.62).rgb, g = texture(ruido, q.yx / 0.27 + 0.3).rgb; float l = f.r * 0.6 + g.g * 0.4;
		ALBEDO = pow(COLOR.rgb, vec3(2.2)) * mix(vec3(0.22, 0.26, 0.20), vec3(1.55, 1.45, 1.10), smoothstep(0.32, 0.68, l)) * (0.75 + 0.5 * r.g); ROUGHNESS = 0.9; SPECULAR = 0.12; NORMAL = normalize(NORMAL + (vec3(f.g, g.b, f.b) - 0.5) * 1.1);
	}
}
