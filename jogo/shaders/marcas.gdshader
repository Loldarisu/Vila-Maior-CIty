shader_type spatial;
render_mode cull_back;
uniform sampler2D ruido : filter_linear_mipmap, repeat_enable;
uniform sampler2D aux : filter_linear_mipmap_anisotropic, repeat_enable;
varying vec3 w;
void vertex() { w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; VERTEX.y += 0.004 + 0.0006 * length((VIEW_MATRIX * vec4(w, 1.0)).xyz) ; }
void fragment() { float r = texture(ruido, w.xz / 1.3).b, r2 = texture(ruido, w.xz / 19.0).g; float x = texture(aux, w.xz / 24.0).r; float g = smoothstep(0.10, 0.45, r * 0.75 + r2 * 0.75 - x * 0.5 - 0.12); ALBEDO = mix(vec3(0.16), vec3(0.66, 0.66, 0.63), g); ROUGHNESS = 0.62; EMISSION = vec3(0.0); }
