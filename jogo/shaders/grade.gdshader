shader_type spatial;
render_mode cull_disabled;
void fragment() { float w = max(fwidth(UV.x) * 0.7, 0.0); float b = step(abs(fract(UV.x / 0.12) - 0.5) * 0.12, 0.010 + w * 0.35) + step(0.94, UV.y) + step(UV.y, 0.07) * step(0.03, UV.y); if (b < 0.5) discard; ALBEDO = pow(COLOR.rgb, vec3(2.2)); ROUGHNESS = 0.5; METALLIC = 0.4; }
