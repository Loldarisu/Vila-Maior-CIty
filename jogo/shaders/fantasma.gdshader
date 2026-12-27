shader_type spatial;
render_mode unshaded, blend_add, cull_back, shadows_disabled, depth_draw_never, fog_disabled;
global uniform float noite;
void fragment() { float f = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 1.6); ALBEDO = vec3(0.30, 0.72, 1.0) * (0.05 + 0.75 * f) * mix(1.0, 0.45, noite); }
