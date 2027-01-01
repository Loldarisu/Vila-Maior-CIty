shader_type spatial;
render_mode cull_back, diffuse_burley;
#include "res://shaders/luz_rua.gdshaderinc"
// telhado, muro de pedra, coberturas: textura em metros x cor do vertice
global uniform sampler2D alturas : filter_linear, repeat_disable;
float chao_em(vec2 p) { vec2 q = (p - luz_rua_caixa.xy) * 0.5; return textureLod(alturas, (q + 0.5) / (0.5 / luz_rua_caixa.zw + 1.0), 0.0).r; }      // terreno, com pontos de 2 em 2 m
uniform sampler2D alb : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D nrm : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D ruido : filter_linear_mipmap, repeat_enable;
uniform vec2 escala = vec2(2.0); uniform float relevo = 0.9; uniform float rug = 0.9; uniform float metal = 0.0; uniform float ganho = 1.0; uniform float musgo = 0.5; uniform float cor_real = 0.0;      // cor_real = 1: a cor do vertice e a cor verdadeira do telhado, a textura so da o relevo e as manchas
varying float alto;
void vertex() { vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; alto = w.y - chao_em(w.xz); }
void fragment() {
	float d = length(VERTEX); vec2 p = UV / escala; vec3 tx = texture(alb, p).rgb; vec3 cr = pow(COLOR.rgb, vec3(2.2)); cr = max(mix(vec3(dot(cr, vec3(0.2126, 0.7152, 0.0722))), cr, 1.6), vec3(0.01));      // a fotografia tem sol e neblina: menos brilho (ganho) e mais saturacao dao a cor do material
	vec3 a = mix(tx * pow(COLOR.rgb, vec3(1.6)), cr * dot(tx, vec3(0.2126, 0.7152, 0.0722)) / 0.097, cor_real) * ganho; vec3 r = texture(ruido, UV / 11.0 + COLOR.a * 7.0).rgb;
	a *= 0.70 + 0.55 * r.r; a = mix(a, a * vec3(0.55, 0.60, 0.42) + vec3(0.012, 0.016, 0.004), smoothstep(0.50, 0.85, r.g) * musgo); ALBEDO = a; ROUGHNESS = clamp(texture(nrm, p).b * rug, 0.1, 1.0); METALLIC = metal; SPECULAR = 0.3;
	vec3 n = texture(nrm, p).xyz * 2.0 - 1.0; n.y = -n.y; vec3 dpx = dFdx(VERTEX), dpy = dFdy(VERTEX); vec2 ux = dFdx(UV), uy = dFdy(UV); float dt = sign(ux.x * uy.y - ux.y * uy.x); vec3 T = normalize(dpx * uy.y - dpy * ux.y + 1e-7) * dt, B = normalize(dpy * ux.x - dpx * uy.x + 1e-7) * dt;
	NORMAL = normalize(NORMAL + (T * n.x + B * n.y) * relevo * (1.0 - smoothstep(30.0, 110.0, d)));
	EMISSION = ALBEDO * luz_da_rua((INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xyz, (INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz, alto);
}
