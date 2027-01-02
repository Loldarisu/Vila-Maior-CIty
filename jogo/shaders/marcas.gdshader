shader_type spatial;
render_mode cull_back;
#include "res://shaders/luz_rua.gdshaderinc"
uniform sampler2D ruido : filter_linear_mipmap, repeat_enable;
uniform sampler2D aux : filter_linear_mipmap_anisotropic, repeat_enable;
varying vec3 w;
void vertex() { w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; VERTEX.y += 0.004 + 0.0006 * length((VIEW_MATRIX * vec4(w, 1.0)).xyz) ; }
void fragment() { float r = texture(ruido, w.xz / 1.3).b, r2 = texture(ruido, w.xz / 19.0).g; float x = texture(aux, w.xz / 24.0).r; float g = smoothstep(0.10, 0.45, r * 0.75 + r2 * 0.75 - x * 0.5 - 0.12 - (COLOR.r < 0.9 ? 0.16 : 0.0)); ALBEDO = mix(vec3(0.16), vec3(0.66, 0.66, 0.63), g); ROUGHNESS = 0.62; if (COLOR.r < 0.5) { ALBEDO = vec3(0.050, 0.051, 0.053) * (0.7 + 0.7 * r) * (0.8 + 0.5 * r2); ROUGHNESS = 0.9; }      // remendo de alcatrao novo
	EMISSION = ALBEDO * luz_da_rua(w, vec3(0.0, 1.0, 0.0), 0.0); }
