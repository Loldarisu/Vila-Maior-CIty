shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;
// ponto de luz de cada candeeiro, visto ao longe: cresce com a distancia para nao desaparecer entre dois pontos do ecra
global uniform float noite;
varying float forca;
void vertex() {
	vec3 o = MODEL_MATRIX[3].xyz; vec3 cam = INV_VIEW_MATRIX[3].xyz; float d = distance(o, cam); forca = noite * smoothstep(18.0, 70.0, d) * exp(-d * 0.0007) * (1.0 - smoothstep(2600.0, 3200.0, d));
	float s = forca < 0.01 ? 0.0 : 0.35 + min(d, 1600.0) * 0.0042; vec3 w = o + (INV_VIEW_MATRIX[0].xyz * VERTEX.x + INV_VIEW_MATRIX[1].xyz * VERTEX.y) * s + normalize(cam - o) * 0.6; POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(w, 1.0);
}
void fragment() { float r = length(UV - 0.5) * 2.0; float a = pow(max(1.0 - r, 0.0), 3.0) + 2.5 * smoothstep(0.22, 0.05, r); ALBEDO = COLOR.rgb * a * forca; }
