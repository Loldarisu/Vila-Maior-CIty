shader_type spatial;
render_mode cull_back, diffuse_burley, specular_schlick_ggx;
// As pessoas da vila (codigo/pessoas.gd, malhas de tools/build_gente.py). Uma malha por corpo e por distancia, todas as pessoas num MultiMesh: os ossos mexem-se aqui e o processador so escreve 8 numeros por pessoa.
// INSTANCE_CUSTOM: x = pose + 32 * pose seguinte, y = passagem entre as duas, z = fase do passo, w = quanto anda (0 parado, 1 a passo, 2 a correr)
// COLOR da instancia: r = pele + 8 * cabelo, g = cor de cima, b = cor de baixo, a = pecas ligadas (bits, ver PECA no build_gente) + 4096 * variante
uniform vec3 ombro = vec3(.188, 1.405, .005);
uniform vec3 anca = vec3(.088, .915, .005);
uniform float joelho = .49;
uniform float pe = .085;
uniform float cot = .275;
uniform float mao = .255;
uniform float cinta = 1.03;
uniform float pesc = 1.475;
uniform float curva = 0.0;      // costas dobradas dos mais velhos
varying flat vec4 vcor;
varying vec3 cor_v;
varying vec3 repouso;
varying float rug;
varying float padrao;

// nenhuma pele nem roupa mais escura do que isto: a sombra do jogo apagava a pessoa e ficavam so os olhos
const vec3 PELE[6] = vec3[](vec3(.72,.46,.34), vec3(.78,.53,.41), vec3(.64,.39,.27), vec3(.82,.58,.47), vec3(.55,.335,.23), vec3(.42,.25,.17));
const vec3 CAB[6] = vec3[](vec3(.050,.040,.035), vec3(.080,.048,.032), vec3(.12,.066,.032), vec3(.28,.17,.075), vec3(.40,.39,.38), vec3(.66,.65,.63));
const vec3 CIMA[20] = vec3[](vec3(.085,.100,.190), vec3(.720,.720,.700), vec3(.330,.085,.085), vec3(.100,.200,.130), vec3(.170,.170,.180), vec3(.131,.131,.150), vec3(.280,.400,.560), vec3(.480,.370,.250), vec3(.420,.200,.100), vec3(.360,.390,.270), vec3(.540,.460,.220), vec3(.340,.110,.210), vec3(.640,.450,.470), vec3(.110,.280,.350), vec3(.280,.200,.140), vec3(.440,.450,.480), vec3(.660,.590,.480), vec3(.085,.140,.360), vec3(.620,.660,.720), vec3(.200,.085,.110));
const vec3 BAIXO[10] = vec3[](vec3(.085,.085,.150), vec3(.120,.180,.290), vec3(.134,.134,.150), vec3(.180,.170,.160), vec3(.360,.300,.220), vec3(.150,.123,.095), vec3(.150,.160,.110), vec3(.240,.320,.430), vec3(.105,.105,.150), vec3(.400,.390,.380));

mat3 rx(float a) { float c = cos(a), s = sin(a); return mat3(vec3(1,0,0), vec3(0,c,s), vec3(0,-s,c)); }
mat3 ry(float a) { float c = cos(a), s = sin(a); return mat3(vec3(c,0,-s), vec3(0,1,0), vec3(s,0,c)); }
mat3 rz(float a) { float c = cos(a), s = sin(a); return mat3(vec3(c,s,0), vec3(-s,c,0), vec3(0,0,1)); }

// o que define uma pose: coxas, joelhos, tronco, cabeca, maos (no referencial do tronco, a contar do ombro), cotovelos e ferramenta
struct Pose { vec2 coxa; vec2 joelho; vec2 abre; vec3 tronco; vec3 cabeca; vec3 md; vec3 me; vec3 cd; vec3 ce; float desce; float chao; vec3 fo; vec3 fr; };
float vai(float t, float a, float b) { return smoothstep(a, a + .5, t) - smoothstep(b - .5, b, t); }      // sobe em a, desce em b

Pose faz(int q, float t, float k, float br) {      // t: segundos desta pessoa; k: 0 a 1, diferente em cada uma; br: comprimento do braco
	Pose p; float resp = sin(t * 1.5) * .010; float s1 = sin(t * .41 + k * 6.0); float s2 = sin(t * .73 + k * 11.0); float s3 = sin(t * 1.9 + k * 3.0);
	p.coxa = vec2(.02, -.02); p.joelho = vec2(-.05); p.abre = vec2(.03); p.tronco = vec3(-.02 + resp, .04 * s1, .012 * s2); p.cabeca = vec3(.02 * s2, .34 * s1 * smoothstep(.2, .9, abs(s1)), 0.0);
	p.md = vec3(.045, -br * .965, -.03); p.me = vec3(-.045, -br * .965, -.03); p.cd = vec3(.35, 0, 1); p.ce = vec3(-.35, 0, 1); p.desce = 0.0; p.chao = 1.0; p.fo = vec3(0, 1, -.3); p.fr = vec3(0);
	bool senta = q >= 4 && q <= 7;
	if (senta) { p.coxa = vec2(1.50 + .03 * s1, 1.46); p.joelho = vec2(-1.50 + .10 * s2, -1.38 - .15 * k); p.abre = vec2(.10 + .05 * k, .12); p.tronco = vec3(.05 + resp, .05 * s1, 0); p.chao = 0.0; p.md = vec3(-.08, -br * .62, -br * .58); p.me = vec3(.07, -br * .63, -br * .55); p.cd = vec3(.8, -.5, .5); p.ce = vec3(-.8, -.5, .5); }
	if (q == 1 || q == 6) {      // conversa: gestos por vezes, cabeca a acenar
		float g = smoothstep(.1, .6, sin(t * .5 + k * 9.0)); float g2 = smoothstep(.3, .8, sin(t * .37 + k * 5.0)); vec3 a = vec3(.02 + .05 * s3, -br * .48 + .05 * sin(t * 3.1), -br * .62 + .03 * s2); vec3 b = vec3(-.02 - .04 * s3, -br * .52 + .04 * sin(t * 2.7 + 1.0), -br * .58);
		p.md = mix(p.md, a, g); p.me = mix(p.me, b, g2); p.cd = mix(p.cd, vec3(.6, -.7, .5), g); p.ce = mix(p.ce, vec3(-.6, -.7, .5), g2); p.cabeca = vec3(.05 * sin(t * 2.2) * g, .10 * s1, .04 * s2);
	}
	if (q == 2) { p.md = vec3(-.07, -br * .30, -br * .60); p.cd = vec3(.5, -1, .3); p.cabeca = vec3(-.42 + .04 * s2, -.05, 0); p.tronco.x = -.05; p.coxa = vec2(.10, -.06); p.joelho = vec2(-.14, -.04); }
	if (q == 3) { float g = vai(mod(t + k * 9.0, 9.0), 1.0, 3.4); p.md = mix(vec3(-.03, -br * .55, -br * .55), vec3(-.125, .055, -br * .34), g); p.cd = vec3(.7, -.8, .3); p.cabeca.x = mix(p.cabeca.x, .10, g); p.cabeca.y *= 1.0 - g; }
	if (q == 5) { float g = vai(mod(t + k * 11.0, 11.0), 1.0, 3.6); p.md = mix(vec3(-.02, -br * .44, -br * .74), vec3(-.125, .060, -br * .36), g); p.cd = vec3(.8, -.7, .3); p.cabeca.x = mix(p.cabeca.x - .04, .10, g); p.cabeca.y *= 1.0 - g; }
	if (q == 7) { p.fo = vec3(0, -br * .36 + .0, -br * .66); p.fr = vec3(.45, 0, 0); p.md = vec3(-.03, -br * .42, -br * .66); p.me = vec3(.03, -br * .42, -br * .66); p.cd = vec3(.7, -.8, .2); p.ce = vec3(-.7, -.8, .2); p.cabeca = vec3(-.26, .10 * s1, 0); }
	if (q == 8) {      // varrer: o cabo roda a volta da mao de cima
		float v = sin(t * 2.6); p.tronco = vec3(-.20, .20 * v, 0); p.cabeca = vec3(-.30, -.15 * v, 0); p.coxa = vec2(.16, -.12); p.joelho = vec2(-.18, -.10); p.fo = vec3(-.10, -.10, -.34); p.fr = vec3(.42, 0.0, -.20 + .34 * v);
	}
	if (q == 9) { p.md = vec3(-.155, -br * .47, -.235); p.me = vec3(.155, -br * .50, -.215); p.cd = vec3(.9, -.7, .1); p.ce = vec3(-.9, -.7, .1); p.coxa = vec2(.07, -.05); p.joelho.x = -.10; }
	if (q == 10) { p.md = vec3(.035, -br * .80, -.115); p.me = vec3(-.035, -br * .80, -.115); p.cd = vec3(.9, 0, .8); p.ce = vec3(-.9, 0, .8); }
	if (q == 11) {      // cavar
		float v = mod(t * .62 + k, 1.0); float a = smoothstep(.0, .45, v) * (1.0 - smoothstep(.52, .68, v)); p.tronco = vec3(mix(-.72, -.20, a), .10, 0); p.cabeca = vec3(.05, 0, 0); p.coxa = vec2(.42, -.20); p.joelho = vec2(-.52, -.28); p.fo = mix(vec3(-.04, -.24, -.30), vec3(-.02, .06, -.26), a); p.fr = vec3(mix(1.00, 1.75, a), 0, 0);
	}
	if (q == 12) { float a = smoothstep(0.0, .3, 1.0); p.md = vec3(.10 + .07 * sin(t * 9.0), br * .78, -.10) * a; p.cd = vec3(1, -.4, .2); p.cabeca = vec3(.05, 0, 0); }      // acenar
	if (q == 13) { p.md = vec3(.05, -br * .74, -br * .36); p.cd = vec3(.3, -.2, 1); p.tronco.x = -.06; }      // apoiado na bengala
	if (q == 14) { p.tronco = vec3(-.30, .10 * sin(t * 2.4), 0); p.md = vec3(-.06 + .11 * sin(t * 4.8), -br * .70, -br * .55 + .05 * cos(t * 4.8)); p.cd = vec3(.9, -.3, .5); p.cabeca = vec3(-.22, 0, 0); }      // limpar uma mesa
	if (q == 15) { float g = vai(mod(t + k * 7.0, 7.0), 1.0, 3.0); p.md = mix(vec3(.05, -br * .80, -.13), vec3(-.115, .045, -br * .33), g); p.cd = vec3(.7, -.6, .5); }      // fumar
	return p;
}
Pose mistura(Pose a, Pose b, float k) {
	a.coxa = mix(a.coxa, b.coxa, k); a.joelho = mix(a.joelho, b.joelho, k); a.abre = mix(a.abre, b.abre, k); a.tronco = mix(a.tronco, b.tronco, k); a.cabeca = mix(a.cabeca, b.cabeca, k); a.md = mix(a.md, b.md, k); a.me = mix(a.me, b.me, k); a.cd = mix(a.cd, b.cd, k); a.ce = mix(a.ce, b.ce, k); a.chao = mix(a.chao, b.chao, k); a.fo = mix(a.fo, b.fo, k); a.fr = mix(a.fr, b.fr, k); return a;
}
// braco: leva a mao ao alvo, com o cotovelo para o lado de 'para'
void braco(vec3 alvo, vec3 para, out mat3 b1, out mat3 b2, out vec3 c) {
	float L = clamp(length(alvo), .12, cot + mao - .003); vec3 d = normalize(alvo); float x = (cot * cot - mao * mao + L * L) / (2.0 * L); vec3 l = normalize(para - d * dot(para, d)); c = d * x + l * sqrt(max(cot * cot - x * x, 0.0));
	vec3 y = -normalize(c); vec3 z = normalize(l - y * dot(l, y)); b1 = mat3(cross(y, z), y, z); y = -normalize(d * L - c); z = normalize(l - y * dot(l, y) + y * 1e-4); b2 = mat3(cross(y, z), y, z);
}
bool liga(int pecas, int n) { return n == 0 || (n == 10 ? (pecas & 2) == 0 : (pecas & (1 << n)) != 0); }

void vertex() {
	vcor = COLOR; int mist = int(INSTANCE_CUSTOM.x + .5); int qa = mist % 32; int qb = mist / 32; float anda = INSTANCE_CUSTOM.w; float fase = INSTANCE_CUSTOM.z; int tudo = int(COLOR.a + .5); int pecas = tudo % 4096; float var = float(tudo / 4096) / 8.0;
	float k = fract(COLOR.g * .37 + COLOR.b * .61 + COLOR.r * .113 + var); float t = TIME + k * 50.0; float br = cot + mao; bool crianca = (pecas & 512) != 0;
	int os = int(UV.x + .5); int slot = int(UV2.x + .5); vec3 v = VERTEX; vec3 n = NORMAL; repouso = v;
	Pose p = faz(qa, t, k, br); if (INSTANCE_CUSTOM.y > .001) p = mistura(p, faz(qb, t, k, br), INSTANCE_CUSTOM.y);
	// andar por cima da pose: pernas, balanco dos bracos que nao estejam ocupados
	float w = clamp(anda, 0.0, 1.0); float corre = clamp(anda - 1.0, 0.0, 1.0); float s = sin(fase); float c = cos(fase); float A = mix(curva > 0.0 ? .29 : .345, .62, corre);      // abertura do passo; o passo por metro esta em pessoas.gd (POR_M) 
	vec2 cx = vec2(s, -s) * A + .06 * corre; vec2 jo = -vec2(max(0.0, cos(fase + .35)), max(0.0, -cos(fase + .35))) * mix(.72, 1.5, corre) - .07;
	p.coxa = mix(p.coxa, cx, w); p.joelho = mix(p.joelho, jo, w); p.abre *= 1.0 - w; p.chao = mix(p.chao, 1.0, w);
	p.tronco = mix(p.tronco, vec3(-.045 - .14 * corre + .012 * cos(2.0 * fase), -.07 * s, .02 * c), w); if (qa != 2) p.cabeca = mix(p.cabeca, vec3(.02, .05 * s, 0), w * .8);
	float livre_d = (qa == 2 || qa == 3 || qa == 13) ? 0.0 : w; vec3 bal = vec3(.02, -br * .955, -.045); vec3 dob = vec3(-.02, -br * .52, -br * .46);
	p.md = mix(p.md, mix(bal + vec3(0, .035 * abs(s), s * .165), dob + vec3(0, 0, s * .20), corre), livre_d); p.cd = mix(p.cd, vec3(.15, 0, 1), livre_d); if (qa == 13) p.md.z += s * .10 * w;
	float saco = (pecas & 32) != 0 ? .35 : 1.0; p.me = mix(p.me, mix(bal * vec3(-1, 1, 1) + vec3(0, .035 * abs(s) * saco, -s * .165 * saco), dob * vec3(-1, 1, 1) + vec3(0, 0, -s * .20), corre), w); p.ce = mix(p.ce, vec3(-.15, 0, 1), w);
	p.tronco.x -= curva * p.chao; p.cabeca.x += curva * .8 * p.chao;
	// altura da bacia: de pe, a perna mais esticada toca no chao; sentada, a do assento (46 cm)
	float f1 = anca.y - joelho; float f2 = joelho - pe; vec2 alc = vec2(f1 * cos(p.coxa.x) + f2 * cos(p.coxa.x + p.joelho.x), f1 * cos(p.coxa.y) + f2 * cos(p.coxa.y + p.joelho.y)); float desce = mix(anca.y - .535, anca.y - pe - max(alc.x, alc.y), p.chao) - corre * .05 * abs(c);
	vec3 raiz = vec3(.018 * s * w, -desce, mix(.0, 0.0, p.chao)); mat3 mb = ry(.09 * s * w); vec3 ob = vec3(0, anca.y, 0);      // bacia
	// tronco
	mat3 mt = mb * ry(p.tronco.y - .09 * s * w) * rz(p.tronco.z) * rx(p.tronco.x); vec3 ot = vec3(0, cinta - .03, 0); vec3 pt = raiz + ob + mb * (ot - ob);
	mat3 m = mb; vec3 o = ob; vec3 a = raiz + ob; mat3 mp = mb; vec3 op = ob; vec3 ap = raiz + ob;      // osso e pai: vertice = m * (v - o) + a
	bool dir = (os % 2) == 1; float lado = dir ? 1.0 : -1.0;
	if (os == 1 || os == 2 || (os >= 3 && os <= 6) || os == 14) { mp = mb; m = mt; o = ot; a = pt; }
	if (os == 2) { mp = mt; op = ot; ap = pt; o = vec3(0, pesc, .004); a = pt + mt * (o - ot); m = mt * ry(p.cabeca.y) * rz(p.cabeca.z) * rx(p.cabeca.x); if (crianca) v = o + (v - o) * 1.28; }
	else if (os >= 3 && os <= 6) {
		vec3 om = ombro * vec3(lado, 1, 1); vec3 pom = pt + mt * (om - ot); vec3 alvo = dir ? p.md : p.me; vec3 para = dir ? p.cd : p.ce; mat3 b1; mat3 b2; vec3 ct;
		if (qa == 8 || qa == 11 || qb == 8 && INSTANCE_CUSTOM.y > .5 || qb == 11 && INSTANCE_CUSTOM.y > .5) { vec3 cabo = rz(p.fr.z) * rx(p.fr.x) * vec3(0, -1, 0); vec3 cima = vec3(0, ombro.y, 0) + p.fo; vec3 q = dir ? cima : cima + cabo * .36; vec3 al = q - om; alvo = mix(alvo, al - normalize(al) * .05, 1.0 - w); para = vec3(lado * .9, -.7, .4); }
		braco(alvo, para, b1, b2, ct); mp = mt; op = om; ap = pom;
		if (os <= 4) { m = mt * b1; o = om; a = pom; } else { m = mt * b2; o = om - vec3(0, cot, 0); a = pom + mt * ct; }
	}
	else if (os >= 7 && os <= 12) {
		float q = dir ? p.coxa.x : p.coxa.y; float j = dir ? p.joelho.x : p.joelho.y; float ab = dir ? p.abre.x : p.abre.y; vec3 oa = anca * vec3(lado, 1, 1); vec3 pa = raiz + ob + mb * (oa - ob); mat3 m1 = mb * ry(-ab * lado * 1.6 * (1.0 - p.chao)) * rz(ab * lado * p.chao) * rx(q); vec3 oj = vec3(oa.x + .008 * lado, joelho, 0); vec3 pj = pa + m1 * (oj - oa); mat3 m2 = m1 * rx(j);
		if (os <= 8) { m = m1; o = oa; a = pa; op = ob; ap = raiz + ob; }
		else if (os <= 10) { mp = m1; op = oj; ap = pj; m = m2; o = oj; a = pj; }
		else { vec3 ope = vec3(oa.x + .01 * lado, pe, .012); float f = -(q + j); float pl = mix(f * .92, f, 1.0 - w); pl += w * .30 * smoothstep(.2, 1.0, dir ? -s : s) * -1.0; m = m2 * rx(pl); o = ope; a = pj + m2 * (ope - oj); mp = m; op = o; ap = a; }
	}
	else if (os == 13) { float q = mix(max(p.coxa.x, p.coxa.y) * .98, (p.coxa.x + p.coxa.y) * .5, p.chao); m = mb * rx(q); o = vec3(0, anca.y - .02, 0); a = raiz + ob + mb * (o - ob); v.z += w * s * sign(v.x) * .05 * smoothstep(anca.y, .45, v.y); if (p.chao < .5) { v.y = mix(v.y, max(v.y, joelho - .04), 1.0 - p.chao); } }
	else if (os == 14) { o = vec3(0); a = pt + mt * (vec3(0, ombro.y, 0) - ot + p.fo); m = mt * rz(p.fr.z) * rx(p.fr.x); mp = m; op = o; ap = a; if ((pecas & 2048) != 0) { a = pt + mt * (ombro - ot + p.md) ; m = mat3(1.0); mp = m; ap = a; } }
	vec3 v1 = m * (v - o) + a; vec3 v0 = mp * (v - op) + ap; v = mix(v0, v1, UV.y); n = normalize(mix(mp * n, m * n, UV.y));
	if (!liga(pecas, int(UV2.y + .5))) v = vec3(0, .5, 0);
	VERTEX = v; NORMAL = n;
	// cores
	int ip = int(COLOR.r + .5) % 8; int ic = int(COLOR.r + .5) / 8; vec3 cima = CIMA[int(COLOR.g + .5) % 20]; vec3 pele = PELE[ip]; bool manga = var > .45; bool aberto = fract(var * 4.0) > .6; rug = .88; padrao = 0.0; cor_v = vec3(.5);
	if (slot == 1) { cor_v = pele; rug = .62; } else if (slot == 2) { cor_v = CAB[ic]; rug = .55; } else if (slot == 3) { cor_v = cima; padrao = 1.0; } else if (slot == 4) cor_v = BAIXO[int(COLOR.b + .5) % 10]; else if (slot == 5) { cor_v = ip % 2 == 0 ? vec3(.05) : mix(vec3(.10, .05, .03), vec3(.45), step(.6, k)); rug = .5; }
	else if (slot == 6) { cor_v = manga ? cima : pele; padrao = manga ? 1.0 : 0.0; rug = manga ? .88 : .62; } else if (slot == 7) { cor_v = aberto ? vec3(.55, .55, .53) : cima; padrao = aberto ? 0.0 : 1.0; } else if (slot == 8) cor_v = ip % 2 == 0 ? vec3(.03, .03, .035) : vec3(.28, .03, .04);
	else if (slot == 9) { cor_v = vec3(.62, .60, .57); rug = .25; } else if (slot == 10) { cor_v = vec3(.05, .028, .016); rug = .15; } else if (slot == 11) { cor_v = pele * vec3(.84, .60, .58); rug = .5; } else if (slot == 12) { cor_v = aberto ? vec3(.55, .55, .53) : cima * .85; }
	else if (slot == 13) cor_v = vec3(.72, .71, .68); else if (slot == 14) { cor_v = vec3(.015); rug = .2; } else if (slot == 15) cor_v = vec3(.30, .17, .08); else if (slot == 16) cor_v = k > .5 ? vec3(.62, .61, .58) : vec3(.55, .20, .03); else if (slot == 17) cor_v = vec3(.42, .30, .08);
	else if (slot == 18) { cor_v = mix(vec3(.05, .055, .07), CIMA[(int(COLOR.g + .5) + 7) % 20], .35); } else if (slot == 19) { cor_v = vec3(.22, .22, .23); rug = .4; } else if (slot == 20) { cor_v = CAB[ic] * .8; } else if (slot == 21) cor_v = CIMA[(int(COLOR.g + .5) + 5) % 20];
}
void fragment() {
	vec3 c = cor_v; int g = int(vcor.g + .5);
	if (padrao > .5) { if (g % 5 == 1) c *= mix(1.0, .55, smoothstep(.42, .46, abs(fract(repouso.y * 19.0) - .5))); else if (g % 5 == 3) { float a = step(.5, fract(repouso.y * 13.0)); float b = step(.5, fract((repouso.x + repouso.z * .6) * 13.0)); c *= .62 + .22 * a + .22 * b; } }
	ALBEDO = c; ROUGHNESS = rug; SPECULAR = .35;
}
