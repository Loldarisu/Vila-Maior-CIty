shader_type spatial;
// pintura do taxi parado em casa do Jorge: preto, com o tejadilho verde. A altura e a do modelo, em metros
varying float alto;
varying float cima;
void vertex() { alto = VERTEX.y; cima = NORMAL.y; }
void fragment() {
	float t = smoothstep(1.27, 1.285, alto) * smoothstep(.35, .45, cima);
	ALBEDO = mix(vec3(.010, .010, .012), vec3(.045, .30, .20), t); ROUGHNESS = .28; METALLIC = .25; CLEARCOAT = 1.0; CLEARCOAT_ROUGHNESS = .05;
}
