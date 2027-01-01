// Luz dos candeeiros, calculada antes por tools/povoar.py (luz_rua.bin) e somada na EMISSION de tudo o que esta fixo no mapa.
// Custa uma leitura de textura por ponto e so de noite, chega ao horizonte e dispensa luzes verdadeiras no chao e nas casas (codigo/noite.gd).
global uniform float noite;
global uniform float serao;      // parte das janelas com luz acesa, conforme a hora
global uniform float montras;      // o mesmo para as lojas
global uniform sampler2D luz_rua : filter_linear, repeat_disable;
global uniform vec4 luz_rua_caixa;      // canto noroeste e 1 / tamanho do mapa
// w: sitio no mundo; n: normal no mundo; h: altura acima do chao, em metros
vec3 luz_da_rua(vec3 w, vec3 n, float h) {
	if (noite < 0.02) return vec3(0.0);
	vec4 t = textureLod(luz_rua, (w.xz + n.xz * 1.2 - luz_rua_caixa.xy) * luz_rua_caixa.zw, 0.0); float e = t.r * t.r * 2.3; if (e < 0.0004) return vec3(0.0);
	float lado = 0.16 + 1.15 * max(dot(n.xz, t.gb * 2.0 - 1.0), 0.0); float cima = max(n.y, 0.0);
	return mix(vec3(1.0, 0.60, 0.27), vec3(1.0, 0.86, 0.66), t.a) * noite * e * mix(lado, 1.0, cima * cima) * (1.0 - smoothstep(4.8, 8.2, h));
}
