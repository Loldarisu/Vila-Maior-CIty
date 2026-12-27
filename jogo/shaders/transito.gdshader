shader_type spatial;
render_mode cull_back, diffuse_burley, specular_schlick_ggx;
// carros do transito: uma so superficie; COLOR.a diz o que cada zona e (ver tools/build_traffic.py)
instance uniform vec4 cor : source_color = vec4(.5, .5, .5, 1.0);
instance uniform vec3 luz = vec3(0.0);   // x medios, y travao, z pisca (negativo = esquerda)
varying float lado;
bool e(float a, float b) { return abs(a - b) < .06; }
void vertex() { lado = VERTEX.x; }
void fragment() {
	float a = COLOR.a; ALBEDO = COLOR.rgb; ROUGHNESS = .6; METALLIC = 0.0; SPECULAR = .5;
	if (e(a, .85)) { ALBEDO = cor.rgb; ROUGHNESS = .28; METALLIC = .35; CLEARCOAT = 1.0; CLEARCOAT_ROUGHNESS = .05; }
	else if (e(a, .25)) { ROUGHNESS = .06; SPECULAR = .8; }
	else if (e(a, .70)) { ROUGHNESS = .15; EMISSION = vec3(1.0, .96, .88) * (.5 + luz.x * 11.0); }
	else if (e(a, .55)) { ROUGHNESS = .2; EMISSION = vec3(1.0, .02, .01) * (luz.x * 1.6 + luz.y * 7.0); }
	else if (e(a, .40)) { ROUGHNESS = .2; EMISSION = vec3(1.0, .38, .03) * step(.0, lado * luz.z) * abs(luz.z) * 7.0; }
}
