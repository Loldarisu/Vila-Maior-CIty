shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, shadows_disabled, depth_draw_never, fog_disabled;
uniform vec4 cor : source_color = vec4(1.0, 0.7, 0.2, 1.0);
global uniform float noite;
void fragment() { float h = 1.0 - UV.y * 2.0; float b = pow(clamp(1.0 - UV.y * 1.02, 0.0, 1.0), 0.0); float y = UV.y * 2.0; float a = pow(clamp(y, 0.0, 1.0), 2.6) + smoothstep(0.93, 0.97, y) * 1.5; float o = 0.75 + 0.25 * sin(TIME * 2.5 - y * 9.0); ALBEDO = cor.rgb * a * o * mix(0.85, 0.45, noite) * b * mix(0.12, 1.0, smoothstep(8.0, 20.0, length(VERTEX))); }
