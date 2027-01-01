shader_type spatial;
render_mode cull_back, diffuse_burley, specular_schlick_ggx;
// carros do transito e estacionados: um so material para todos. Cada carro e um quadro das duas imagens (ver tools/build_frota.py)
uniform sampler2DArray imagem : source_color, filter_linear_mipmap_anisotropic, repeat_disable;      // rgb cor com sombra dos cantos, a pintura
uniform sampler2DArray forma : filter_linear_mipmap_anisotropic, repeat_disable;      // rg relevo, b luz, a vidro
instance uniform vec4 cor : source_color = vec4(.5, .5, .5, .5);      // a: metalizado
instance uniform vec3 luz = vec3(0.0);   // x medios, y travao, z pisca (negativo = esquerda)
instance uniform vec2 quem = vec2(0.0);      // x numero da matricula, y 1 se leva condutor
varying vec3 po;
varying vec3 olho;
varying flat float quadro;
varying flat float banco;
void vertex() {
	po = VERTEX; quadro = UV2.x; banco = UV2.y; olho = transpose(mat3(MODEL_MATRIX)) * (CAMERA_POSITION_WORLD - MODEL_MATRIX[3].xyz);
	if (quadro > 15.0) UV += vec2(mod(quem.x, 2.0) * .5, floor(quem.x * .5) * .125);
}
bool bola(vec3 o, vec3 d, vec3 c, vec3 r) { vec3 p = (o - c) / r; vec3 q = d / r; float b = dot(p, q); float a = dot(q, q); return b < 0.0 && b * b > a * (dot(p, p) - 1.0); }
// bancos, encostos de cabeca e condutor vistos pelos vidros: contas na propria janela, sem malha nem transparencia
vec3 dentro(vec3 o, vec3 d) {
	float alto = fract(quadro) * 4.0; bool furgao = alto > 1.2; vec3 r = vec3(.012); float x = abs(o.x) < .2 ? sign(d.x + .001) : sign(o.x);
	for (int i = 0; i < 2; i++) { float l = i == 0 ? x : -x;
		if (l < 0.0 && quem.y > .5) {
			if (bola(o, d, vec3(-.36, alto + .20, banco - .10), vec3(.085, .12, .10))) return vec3(.20, .125, .09);
			if (bola(o, d, vec3(-.36, alto - .13, banco - .06), vec3(.24, .22, .14))) return vec3(.05, .065, .10); }
		if (bola(o, d, vec3(l * .36, alto + .13, banco + .10), vec3(.115, .078, .045)) || bola(o, d, vec3(l * .36, alto - .24, banco + .08), vec3(.25, .30, .09))) return vec3(.022, .022, .024);
		if (!furgao && (bola(o, d, vec3(l * .36, alto + .08, banco + .98), vec3(.115, .07, .05)) || bola(o, d, vec3(l * .30, alto - .28, banco + .98), vec3(.32, .30, .10)))) return vec3(.018, .018, .019); }
	float t = ((d.x > 0.0 ? .66 : -.66) - o.x) / (abs(d.x) < .001 ? .001 : d.x); vec3 s = o + d * t;      // sai pela janela do outro lado?
	float tz = ((d.z > 0.0 ? banco + 1.5 : banco - 1.0) - o.z) / (abs(d.z) < .001 ? .001 : d.z); if (tz < t) s = o + d * tz;
	if (furgao && (o.z > banco + .6 || s.z > banco + .4)) return r;      // atras dos bancos e caixa fechada
	return mix(r, vec3(.075, .085, .09), smoothstep(alto - .12, alto - .04, s.y) * (1.0 - smoothstep(alto + .26, alto + .34, s.y)));
}
void fragment() {
	vec3 uv = vec3(UV, floor(quadro)); vec4 c = texture(imagem, uv); vec4 f = texture(forma, uv); bool chapa = quadro > 15.0;
	if (chapa) f = vec4(.5, .5, 0.0, 0.0);
	vec3 pint = c.rgb * cor.rgb; ALBEDO = mix(c.rgb, pint, c.a); float claro = smoothstep(.25, .5, max(c.r, c.b)) * (1.0 - c.a);
	ROUGHNESS = mix(mix(.62, .25, claro), .34, c.a); METALLIC = c.a * cor.a * .6; SPECULAR = .5; CLEARCOAT = c.a; CLEARCOAT_ROUGHNESS = .04; NORMAL_MAP = vec3(f.rg, 1.0); NORMAL_MAP_DEPTH = 1.0;
	if (chapa) { ROUGHNESS = .45; EMISSION = c.rgb * luz.x * (po.z > 0.0 ? .35 : .05); }
	if (f.a > .5) { ALBEDO = dentro(po, normalize(po - olho)); ROUGHNESS = .04; SPECULAR = .75; METALLIC = 0.0; NORMAL_MAP_DEPTH = .3; }
	else if (f.b > .3) {
		float forte = smoothstep(.72, .92, f.b); float verde = c.g / max(c.r, .01);      // vermelho, laranja ou branco, pela cor da propria luz
		if (verde > .6) EMISSION = vec3(1.0, .96, .88) * mix(.9 + luz.x * 2.0, .12 + luz.x * 11.0, forte);
		else if (verde > .15) EMISSION = vec3(1.0, .36, .03) * step(0.0, po.x * luz.z) * abs(luz.z) * 7.0;
		else EMISSION = vec3(1.0, .02, .01) * (luz.x * 1.5 + luz.y * forte * 7.0);
		ROUGHNESS = .12; }
}
