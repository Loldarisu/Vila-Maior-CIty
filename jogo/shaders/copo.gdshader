shader_type spatial;
render_mode blend_mix, cull_disabled, depth_draw_never;
// Vidro do fino: quase transparente, com reflexo nas margens, embaciado ate onde ha cerveja fria e com restos de espuma por onde ela ja passou.
uniform float nivel = 0.146; uniform float cheio = 0.146; uniform float suor = 0.6; uniform float passo = 0.016;
varying vec3 o;
float h1(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float ruido(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(h1(i), h1(i + vec2(1, 0)), f.x), mix(h1(i + vec2(0, 1)), h1(i + vec2(1, 1)), f.x), f.y); }
void vertex() { o = VERTEX; }
void fragment() {
	float a = atan(o.z, o.x); float r = length(o.xz); float m = pow(1.0 - abs(dot(NORMAL, VIEW)), 3.0); float al = mix(0.04, 0.42, m); vec3 c = vec3(0.80, 0.88, 0.88); float base = 1.0 - smoothstep(0.010, 0.015, o.y); al = max(al, base * 0.30); al = max(al, smoothstep(0.1485, 0.1505, o.y) * 0.45);
	float frio = suor * smoothstep(nivel + 0.004, nivel - 0.010, o.y) * smoothstep(0.004, 0.022, o.y); al = max(al, frio * (0.10 + 0.14 * ruido(vec2(a * 9.0, o.y * 260.0))));
	vec2 g = vec2(a * 11.0, o.y * 400.0); vec2 i = floor(g); float gota = step(0.70, h1(i)) * smoothstep(0.34, 0.22, length(fract(g) - vec2(0.35 + 0.3 * h1(i + 3.0), 0.5))); al = max(al, gota * frio * 0.60);
	float x = (o.y - nivel) / passo; float anel = smoothstep(0.62, 0.95, 1.0 - abs(fract(x + 0.12 * ruido(vec2(a * 3.0, 2.0))) - 0.15)); float n = ruido(vec2(a * 7.0, o.y * 230.0)) * 0.6 + ruido(vec2(a * 17.0, o.y * 520.0)) * 0.4;
	float renda = smoothstep(0.50, 0.72, n * 0.72 + anel * 0.34) * step(nivel, o.y) * smoothstep(cheio + 0.001, cheio - 0.004, o.y); c = mix(c, vec3(0.93, 0.89, 0.78), renda); al = max(al, renda * 0.34);
	ALBEDO = c; ALPHA = al; ROUGHNESS = mix(0.05, 0.6, max(renda, frio * 0.4)); SPECULAR = 0.65;
}
