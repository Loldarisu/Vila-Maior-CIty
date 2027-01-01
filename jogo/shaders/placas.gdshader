shader_type spatial;
render_mode cull_back, diffuse_burley;
#include "res://shaders/luz_rua.gdshaderinc"
// sinais e placas de rua; COLOR = tom, COLOR.a = 1 na frente (retrorrefletora), 0 nas costas
uniform sampler2D atlas : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
void fragment() {
	vec4 t = texture(atlas, UV); if (t.a < 0.5) discard; vec3 c = COLOR.a > 0.5 ? t.rgb : COLOR.rgb;
	ALBEDO = c * 0.85; ROUGHNESS = 0.45; SPECULAR = 0.4; float d = length(VERTEX); float farol = smoothstep(0.86, 0.985, -VERTEX.z / d) * max(dot(NORMAL, VIEW), 0.0);      // retrorrefletora: devolve os farois a quem vem de frente
	EMISSION = c * COLOR.a * noite * (0.05 + 0.75 * farol) * smoothstep(130.0, 12.0, d) + ALBEDO * luz_da_rua((INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xyz, (INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz, 2.0);
}
