shader_type spatial;
render_mode cull_disabled, shadows_disabled;
void vertex() { vec3 c = (INV_VIEW_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xyz, w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; float d = length(c - w); vec3 l = normalize(cross(NORMAL, c - w)); VERTEX += l * UV.y * max(0.011, d * 0.00042); }
void fragment() { float d = length(VERTEX); if (d > 420.0) discard; ALBEDO = vec3(0.03); ROUGHNESS = 0.8; }
