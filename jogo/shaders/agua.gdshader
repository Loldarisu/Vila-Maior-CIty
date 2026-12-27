shader_type spatial;
render_mode cull_back, diffuse_burley, shadows_disabled;
// rio e albufeira: superficie opaca, com ondas pequenas que se apagam ao longe
uniform sampler2D ruido : filter_linear_mipmap, repeat_enable;
void fragment() {
	float d = length(VERTEX); vec2 p = UV; float t = TIME;
	vec2 a = texture(ruido, p / 9.0 + vec2(t * 0.012, t * 0.007)).rg - 0.5, b = texture(ruido, p / 3.7 - vec2(t * 0.017, -t * 0.011)).gr - 0.5;
	vec2 o = (a + b * 0.6) * 0.16 * (1.0 - smoothstep(60.0, 500.0, d) * 0.8);
	float m = texture(ruido, p / 130.0).r; ALBEDO = mix(vec3(0.016, 0.034, 0.026), vec3(0.030, 0.050, 0.034), m);
	ROUGHNESS = mix(0.06, 0.22, smoothstep(40.0, 600.0, d)); SPECULAR = 0.5; METALLIC = 0.0;
	NORMAL = normalize((VIEW_MATRIX * vec4(o.x, 1.0, o.y, 0.0)).xyz);
}
