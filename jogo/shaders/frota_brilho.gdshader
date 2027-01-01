shader_type spatial;
render_mode blend_add, unshaded, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
// clarao das luzes do transito de noite: quatro quadrados virados para a camara, um por luz. NORMAL diz para onde aponta a luz
instance uniform vec3 luz = vec3(0.0);
varying flat vec3 tom;
void vertex() {
	vec3 c = (MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).xyz; float d = length(c); vec3 o = normalize(mat3(MODELVIEW_MATRIX) * NORMAL); float frente = clamp(dot(o, -c / max(d, .01)), 0.0, 1.0);
	bool tras = NORMAL.z > 0.0; float t = tras ? .22 + .12 * luz.y : .42; t *= 1.0 + d * (tras ? .006 : .012);      // ao longe cresce um pouco, como numa fotografia
	tom = (tras ? vec3(1.0, .03, .015) * (.5 + luz.y * 1.1) : vec3(1.0, .93, .80) * 1.1) * luz.x * pow(frente, tras ? 1.5 : 4.0) * smoothstep(1.5, 6.0, d);
	c += -c / max(d, .01) * min(.25, d * .2); c.xy += UV * t * (frente > .02 ? 1.0 : 0.0); POSITION = PROJECTION_MATRIX * vec4(c, 1.0);
}
void fragment() { float r = length(UV); float a = max(1.0 - r, 0.0); ALBEDO = tom * (a * a * a * .55 + smoothstep(.28, .0, r) * .9); }
