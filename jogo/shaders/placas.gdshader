shader_type spatial;
render_mode cull_back, diffuse_burley;
// sinais e placas de rua; COLOR = tom, COLOR.a = 1 na frente (retrorrefletora), 0 nas costas
global uniform float noite;
uniform sampler2D atlas : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
void fragment() {
	vec4 t = texture(atlas, UV); if (t.a < 0.5) discard; vec3 c = COLOR.a > 0.5 ? t.rgb : COLOR.rgb;
	ALBEDO = c * 0.85; ROUGHNESS = 0.45; SPECULAR = 0.4; EMISSION = c * COLOR.a * noite * 0.10 * smoothstep(120.0, 15.0, length(VERTEX));
}
