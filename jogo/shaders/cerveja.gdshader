shader_type spatial;
render_mode cull_disabled;
// Cerveja de um fino: tudo o que fica acima do nivel e cortado. O corte mostra as faces de tras, pintadas como a superficie de cima,
// por isso o liquido fica sempre na horizontal, mesmo com o copo inclinado.
global uniform float noite;
uniform vec3 centro; uniform vec3 cima = vec3(0.0, 1.0, 0.0); uniform float espuma = 0.024;
varying vec3 w; varying vec3 o; varying float tampa;
float h1(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float ruido(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(h1(i), h1(i + vec2(1, 0)), f.x), mix(h1(i + vec2(0, 1)), h1(i + vec2(1, 1)), f.x), f.y); }
float bolhas(vec2 p) { vec2 i = floor(p); float d = 1.0; for (int a = -1; a < 2; a++) for (int b = -1; b < 2; b++) { vec2 c = i + vec2(float(a), float(b)); d = min(d, length(p - c - vec2(h1(c), h1(c + 7.3)))); } return d; }
void vertex() { w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; o = VERTEX; tampa = NORMAL.y; }
void fragment() {
	float h = dot(w - centro, cima); if (h > 0.0) discard;
	float a = atan(o.z, o.x); float e = espuma + (ruido(vec2(a * 6.0, 1.0)) - 0.5) * min(espuma, 0.004); vec3 creme = vec3(0.90, 0.82, 0.66); vec3 c; float brilho = 0.30;
	if (!FRONT_FACING || tampa > 0.8) {
		NORMAL = normalize((VIEW_MATRIX * vec4(cima, 0.0)).xyz); vec3 raio = w - CAMERA_POSITION_WORLD; vec3 sitio = tampa > 0.8 && FRONT_FACING ? w : CAMERA_POSITION_WORLD + raio * (dot(centro - CAMERA_POSITION_WORLD, cima) / min(dot(raio, cima), -0.00001)); vec2 p = (sitio - centro).xz;      // o ponto da superficie por onde o olhar passa, nao a parede do fundo
		 float b = bolhas(p * 520.0), g = bolhas(p * 190.0 + 3.0); float cobre = smoothstep(0.0035, 0.0065, espuma * 0.75 + 0.0085 * (ruido(p * 170.0) * 0.65 + ruido(p * 420.0) * 0.35 - 0.36));      // espuma fina abre em ilhas e deixa ver a cerveja
		c = mix(vec3(0.60, 0.27, 0.018), creme * (0.80 + 0.16 * smoothstep(0.1, 0.5, b) + 0.10 * smoothstep(0.05, 0.3, g)), cobre); ROUGHNESS = mix(0.08, 0.75, cobre);
	} else if (h > -e) {
		float b = bolhas(vec2(a * 14.0, o.y * 560.0)); c = creme * (0.84 + 0.18 * smoothstep(0.1, 0.55, b)); c = mix(c, vec3(0.86, 0.60, 0.22), smoothstep(0.55, 1.0, -h / max(e, 0.0001)) * 0.35); ROUGHNESS = 0.7;
	} else {
		float meio = abs(dot(NORMAL, VIEW)); c = mix(vec3(0.33, 0.11, 0.004), vec3(0.88, 0.47, 0.022), smoothstep(0.05, 0.95, meio)); c *= 0.86 + 0.20 * smoothstep(0.02, 0.12, o.y);
		for (int k = 0; k < 2; k++) { float z = 90.0 + 70.0 * float(k); vec2 q = vec2(a * (5.0 + 3.0 * float(k)), o.y * z); float col = floor(q.x); q.y -= TIME * (2.2 + 1.8 * h1(vec2(col, float(k)))); vec2 i = floor(q); float s = step(0.80, h1(i + float(k) * 31.0)); float d = length((fract(q) - vec2(0.3 + 0.4 * h1(i + 5.0), 0.5)) * vec2(1.0, 1.0)); c = mix(c, vec3(1.0, 0.86, 0.45), s * smoothstep(0.17, 0.08, d) * 0.55 * meio); }
		brilho = 0.34; ROUGHNESS = 0.22;
	}
	ALBEDO = c; EMISSION = c * brilho * mix(1.0, 0.16, noite); SPECULAR = 0.35;
}
