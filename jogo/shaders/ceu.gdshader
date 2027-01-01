shader_type sky;
render_mode use_half_res_pass;
uniform sampler2D ruido : filter_linear_mipmap, repeat_enable;
uniform vec3 zenite : source_color = vec3(0.12, 0.28, 0.62); uniform vec3 horizonte : source_color = vec3(0.62, 0.74, 0.88); uniform vec3 sol_cor : source_color = vec3(1.0, 0.95, 0.85);
uniform float nuvens = 0.45; uniform float escuro = 0.0; uniform vec3 sol_dir = vec3(0.0, 1.0, 0.0);
float fb(vec2 p) { return texture(ruido, p).r * 0.62 + texture(ruido, p * 3.1 + 0.2).g * 0.27 + texture(ruido, p * 9.0 + 0.6).b * 0.11; }
void sky() {
	vec3 d = EYEDIR; float y = max(d.y, 0.0); vec3 c = mix(horizonte, zenite, 1.0 - exp(-y * 4.2)); float s = max(dot(d, sol_dir), 0.0);
	c += sol_cor * (pow(s, 6.0) * 0.12 + pow(s, 60.0) * 0.28) * (1.0 - escuro);
	vec4 nv = vec4(0.0);
	if (AT_HALF_RES_PASS) { if (d.y > 0.01) { vec2 p = d.xz / (d.y + 0.14) * 0.085 + TIME * 0.00035; float n = fb(p); float k = smoothstep(1.0 - nuvens - 0.02, 1.0 - nuvens + 0.24, n * 1.18); float n2 = fb(p + sol_dir.xz * 0.02); float lz = clamp(0.62 + (n - n2) * 4.0, 0.25, 1.25); nv = vec4(mix(horizonte * 0.62, sol_cor * 1.05, clamp(lz, 0.0, 1.0)) * mix(1.0, 0.035, escuro), k * smoothstep(0.01, 0.16, d.y) * 0.94); } COLOR = nv.rgb; ALPHA = nv.a; }
	else {
		if (!AT_CUBEMAP_PASS) { c += sol_cor * smoothstep(0.99985, 0.99993, s) * 30.0 * (1.0 - escuro); if (escuro > 0.3 && d.y > 0.0) { vec2 q = d.xz / (d.y + 0.25) * 6.0; float st = texture(ruido, q).a; c += vec3(smoothstep(0.9975, 1.0, st)) * escuro * 0.55 * smoothstep(0.0, 0.3, d.y); } }
		if (escuro > 0.05) {      // lua, no sitio de onde vem a luz da noite, e o clarao das terras no horizonte
			float l = dot(d, normalize(vec3(0.35, 0.75, 0.45))); if (!AT_CUBEMAP_PASS) c += vec3(0.95, 0.93, 0.84) * smoothstep(0.99990, 0.99994, l) * (0.75 + 0.35 * texture(ruido, d.xz * 7.0).g) * escuro * 1.6; c += vec3(0.05, 0.06, 0.08) * (pow(max(l, 0.0), 900.0) + 0.25 * pow(max(l, 0.0), 40.0)) * escuro;
			c += vec3(0.040, 0.026, 0.014) * exp(-y * 9.0) * escuro * (0.45 + 0.55 * texture(ruido, vec2(atan(d.x, d.z) / 6.2832, 0.3)).r);
		}
		vec4 h = HALF_RES_COLOR; c = mix(c, h.rgb, h.a); if (d.y < 0.0) c = mix(c, horizonte * 0.42, smoothstep(0.0, -0.08, d.y)); COLOR = c;
	}
}
