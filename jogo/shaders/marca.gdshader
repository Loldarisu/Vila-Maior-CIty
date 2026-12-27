shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, cull_disabled, shadows_disabled;
// marcas de pneus: um rectangulo por troco, com o desgaste da borracha e o fim suave
void fragment() {
	float b = smoothstep(0.0, .18, UV.x) * smoothstep(1.0, .82, UV.x);
	ALBEDO = COLOR.rgb;
	ALPHA = COLOR.a * b * (.86 + .14 * sin(UV.x * 38.0)) * clamp(1.0 - (length(VERTEX) - 60.0) / 60.0, 0.0, 1.0);
}
