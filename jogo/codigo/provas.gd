class_name Provas extends Node3D
## Provas com partida, regras e medalha: corridas (dia e noite), circuitos com voltas, eliminacao, arranques, contrarrelogio, rali, radar de velocidade, zona de drift e estacionamento.
## O Trabalhos trata do mapa, do dinheiro e do GPS; aqui so vive a prova que esta a decorrer.
const TIPOS := ["corrida", "corrida_dia", "circuito", "elimina", "arranque", "contra", "velocidade", "drift", "estaciona", "rali", "desafio"]; const MEDALHA := ["Sem medalha", "Bronze", "Prata", "Ouro"]
var p; var tr; var lista: Array = []; var m := {}; var fase := ""; var cont := 0.0; var rivais: Array[Rival] = []; var pc: PackedVector3Array; var pc_s: PackedFloat32Array; var prog: PackedFloat32Array; var prox := 0; var t_cor := 0.0; var alvos := []; var dano0 := 0.0; var lugar := {}; var parado := 0.0; var toques := 0; var parados: Array[Node3D] = []; var s_max := 0.0; var falhou := 0.0
var der_t := 0.0; var der_p := 0.0; var der_soma := 0.0; var der_fim := 0.0; var der_ang := 0.0; signal deriva(pontos: int)
var _pos_t := 0.0; var _pos := 1
var volta_m := 0.0; var t_elim := 0.0; var saiu: Array[String] = []; var luz := 0; var t_luz := 0.0; var m0 := Vector3.ZERO; var reagiu := -1.0      # circuitos: metros de uma volta; eliminacao; semaforo dos arranques
var notas := []; var s_nota := 0.0; var fant: Fantasma; var grava := PackedFloat32Array(); var passagens := PackedFloat32Array(); var seco := 0.0
const ELIMINA := [32.0, 22.0]      # segundos ate sair o primeiro e entre os seguintes
const ESCADA := [.82, .88, .93]; const REACAO := [.42, .30, .22]      # adversario dos arranques: cada vitoria traz um melhor

## regras a usar: um desafio do Hollywood pode ser uma corrida, um arranque ou um drift
func tipo() -> String: return m.get("modo", m.get("t", ""))
func e_corrida() -> bool: return tipo() in ["corrida", "corrida_dia", "desafio", "circuito", "elimina"]
func cronometrada() -> bool: return tipo() in ["contra", "rali"]
func volta() -> int: return 1 + int(clampf(progresso_jogador() / volta_m, 0, float(m.voltas) - .001)) if volta_m > 0 else 1
func preparar(principal, trab) -> void:
	p = principal; tr = trab; var loc := {}
	var pa: Array = p.mundo.info.partida; var lg := func(l): return Vector2(l.x - pa[0], l.z - pa[2]).length()      # nomes repetidos: vale o mais perto
	for l in p.mundo.info.localidades: if not loc.has(l.n) or lg.call(l) < lg.call(loc[l.n]): loc[l.n] = l
	var base := [["vm-fagilde", "corrida", "Sprint de Vila Maior", ["Vila Maior", "Fagilde", "Gião"], 1200, 2, .84], ["framil", "corrida", "Subida a Framil", ["Fagilde", "Póvoas", "Framil"], 1800, 3, .88], ["serra", "corrida", "Travessia da floresta", ["Corga de Lobão", "Vila Maior", "Póvoas"], 2600, 3, .92], ["grande", "corrida", "Grande Volta de Vila Maior", ["Póvoas", "Canedinho", "Fagilde", "Vila Maior", "Póvoas"], 4500, 4, .96], ["lua", "corrida", "Descida da lua", ["Framil", "Póvoas", "Canedinho"], 2200, 4, .94],
		["manha", "corrida_dia", "Taça da Manhã", ["Canedinho", "Fagilde", "Vila Maior"], 900, 3, .80], ["aldeias", "corrida_dia", "Volta das aldeias", ["Gião", "Vila Maior", "Fagilde", "Póvoas"], 1500, 4, .86], ["poente", "corrida_dia", "Prémio do Poente", ["Framil", "Fagilde", "Gião"], 1300, 3, .84],
		["c-centro", "contra", "Contrarrelógio do centro", ["Vila Maior", "Fagilde"], 600, 0, .95], ["c-povoas", "contra", "Contrarrelógio das Póvoas", ["Póvoas", "Fagilde", "Vila Maior"], 900, 0, .95], ["c-lobao", "contra", "Contrarrelógio de Lobão", ["Vila Maior", "Corga de Lobão"], 800, 0, .95], ["c-canedinho", "contra", "Contrarrelógio de Canedinho", ["Canedinho", "Póvoas", "Framil"], 1000, 0, .95]]
	var ocup := []
	for c in base:
		var r := _ligar(c[3], loc)
		if r.size() < 8 or Rede.comprimento(r) < 600: print("prova sem percurso: ", c[2]); continue
		r = _afastar(r, ocup); ocup.append(r[0]); lista.append({id = c[0], t = c[1], titulo = c[2], paragens = [{p = r[0], nome = c[3][0]}, {p = r[-1], nome = c[3][-1]}], percurso = r, dist = Rede.comprimento(r), pag = c[4], rivais = c[5], pericia = c[6], via = " › ".join(PackedStringArray(c[3]))})
	_zonas(ocup); _lugares(ocup); _rali(ocup); _circuitos(ocup); _retas(ocup)      # os novos vao sempre no fim, para nao mudarem os sitios dos que ja la estavam
func _ligar(n: Array, loc: Dictionary) -> PackedVector3Array:
	var r := PackedVector3Array()
	for i in n.size() - 1:
		if not loc.has(n[i]) or not loc.has(n[i + 1]): return PackedVector3Array()
		var a: Dictionary = loc[n[i]]; var b: Dictionary = loc[n[i + 1]]; var t: PackedVector3Array = tr.rede.tracar(Vector3(a.x, p.mundo.altura(a.x, a.z), a.z) if r.is_empty() else r[-1], Vector3(b.x, p.mundo.altura(b.x, b.z), b.z))
		if t.is_empty(): return PackedVector3Array()
		r.append_array(t)
	return _sem_voltas(r)
## tira os trocos em que o percurso vai e volta pela mesma rua
static func _sem_voltas(r: PackedVector3Array) -> PackedVector3Array:
	var q := PackedVector3Array()
	for x in Rede.limpar(r):
		if q.size() >= 2 and q[-2].distance_to(x) < .5: q.remove_at(q.size() - 1); continue
		if q.is_empty() or q[-1].distance_to(x) > .3: q.append(x)
	return q
## duas provas nao podem comecar no mesmo sitio: avanca a partida ao longo do percurso
func _afastar(r: PackedVector3Array, ocup: Array) -> PackedVector3Array:
	var q := r
	while q.size() > 8 and ocup.any(func(o): return o.distance_to(q[0]) < 45): q = _cortar(q, 30, 1e9)
	return q if Rede.comprimento(q) > 500 else r
static func _cortar(r: PackedVector3Array, de: float, ate: float) -> PackedVector3Array:
	var q := PackedVector3Array(); var x := 0.0
	for i in r.size() - 1:
		var L := r[i].distance_to(r[i + 1])
		if x + L >= de and q.is_empty(): q.append(r[i].lerp(r[i + 1], clampf((de - x) / maxf(L, .01), 0, 1)))
		if x + L >= ate: q.append(r[i].lerp(r[i + 1], (ate - x) / L)); return q
		if q.size(): q.append(r[i + 1])
		x += L
	return q
## procura nos percursos as melhores retas (radar) e as melhores sequencias de curvas (drift), espalhadas pelo mapa
func _zonas(ocup: Array) -> void:
	for z in [["velocidade", "Prova de velocidade", 620.0, 4, 500], ["drift", "Zona de drift", 640.0, 5, 800]]:
		var c := []
		for l in lista:
			if not l.has("percurso") or l.t in ["velocidade", "drift"]: continue
			var d := CarroIA.medir(l.percurso, 6.4, PackedFloat32Array([45.0]), 5.5); var x := 0.0
			while x + z[2] < d.acum[-1]:
				var i: int = d.acum.bsearch(x); var j: int = d.acum.bsearch(x + z[2]) - 1; var n := 0.0; var y := 0.0
				for k in range(i, j): var v: float = d.vel[k]; n += 1; y += minf(v, 40) if z[0] == "velocidade" else float(v > 8.5 and v < 20)
				c.append([y / n, l.percurso, x, d.pts[i]]); x += 80
		c.sort_custom(func(a, b): return a[0] > b[0]); var f := 0
		for q in c:
			if f >= z[3]: break
			if ocup.any(func(o): return o.distance_to(q[3]) < (420 if o in ocup.slice(-f) and f > 0 else 60)): continue
			var r := _cortar(q[1], q[2], q[2] + z[2]); var nome: String = tr._na_rua(r[0].x, r[0].z).get("nome", ""); f += 1; ocup.append(r[0]); lista.append({id = "%s-%d" % [z[0], f], t = z[0], titulo = "%s: %s" % [z[1], nome], paragens = [{p = r[0], nome = nome}, {p = r[-1], nome = nome}], percurso = r, dist = Rede.comprimento(r), pag = z[4], rivais = 0, pericia = 1.0, via = nome})
## trocos de rali: caminhos de terra e paralelos a volta de Vila Maior, com uma rede propria que inclui a terra. Os pontos sao de passagem.
const RALI := [["rali-1", "Rali da freguesia: Lavouras", [[-1861, 130], [-2039, 299], [-2306, 560], [-2270, 1247], [-2061, 1432]], 1200], ["rali-2", "Rali da freguesia: Moinhos", [[-1861, 130], [-2578, 170], [-2977, -126], [-3014, 435], [-2797, 813]], 1500], ["rali-3", "Rali da freguesia: Lobel", [[-1691, 22], [-1336, -90], [-1113, -520], [-1186, -865], [-1749, -902]], 1300],
	["rali-4", "Rali da Retorta", [[-2965, -1232], [-2588, -1280], [-2110, -1296], [-2316, -799], [-2576, -816]], 1700], ["rali-5", "Rali do Pinheiral", [[413, -857], [-318, -1555], [-536, -1501]], 1500], ["rali-6", "Rali de Gougêva", [[-1516, -2200], [-1204, -1506], [-1698, -1514], [-1968, -1534]], 1600]]
func _rali(ocup: Array) -> void:
	var rd := Rede.new(); rd.preparar(p.mundo.estradas, p.mundo.grelha_estr, Rect2(-3560, -2400, 4560, 4300))
	for c in RALI:
		var r := PackedVector3Array(); var pts: Array = c[2]
		for i in pts.size() - 1:
			var a: Array = pts[i]; var b: Array = pts[i + 1]; var t := rd.tracar(Vector3(a[0], p.mundo.altura(a[0], a[1]), a[1]) if r.is_empty() else r[-1], Vector3(b[0], p.mundo.altura(b[0], b[1]), b[1]))
			if t.is_empty(): r.clear(); break
			r.append_array(t)
		var q := _sem_voltas(r)
		if q.size() < 8: print("rali sem percurso: ", c[1]); continue
		q = _afastar(q, ocup); ocup.append(q[0]); var terra := 0.0; var L := Rede.comprimento(q)
		for i in q.size() - 1: if p.mundo.superficie(q[i].x, q[i].z) in [0, 2, 3, 4, 5]: terra += q[i].distance_to(q[i + 1]) / L
		lista.append({id = c[0], t = "rali", titulo = c[1], paragens = [{p = q[0], nome = "Vila Maior" if c[0] < "rali-4" else tr._lugar(q[0]).trim_prefix("Rua em ")}, {p = q[-1], nome = "Meta"}], percurso = q, dist = L, pag = c[3], rivais = 0, pericia = .95, terra = terra, via = "Vila Maior"})
## circuitos: uma volta fechada por ruas largas, repetida. De dia sao corridas; de noite sai um de cada vez (eliminacao). Os pontos sao de passagem.
const CIRCUITOS := [
	["ci-larvao", "circuito", "Circuito do Larvão", [[-1372, 163], [-1362, 376], [-1583, 271], [-1419, 97]], 1300, 3, .84, 3], ["ci-giao", "circuito", "Circuito de Gião", [[-1104, 825], [-882, 1031], [-713, 865], [-858, 564]], 1700, 3, .88, 3], ["ci-outeiro", "circuito", "Circuito do Outeiro", [[-398, 2189], [-140, 1951], [4, 2289], [-262, 2505]], 1900, 4, .91, 2],
	["el-lobao", "elimina", "Eliminação de Lobão", [[-1614, 1990], [-1600, 2257], [-1409, 2450], [-1466, 2243]], 2200, 4, .86, 5], ["el-corga", "elimina", "Eliminação da Corga", [[-1134, 2183], [-1272, 1903], [-1544, 1887], [-1433, 2041]], 2400, 4, .90, 5], ["el-giao", "elimina", "Eliminação de Gião", [[-1104, 825], [-882, 1031], [-713, 865], [-858, 564]], 2600, 4, .94, 5]]
func _circuitos(ocup: Array) -> void:
	for c in CIRCUITOS:
		var r := PackedVector3Array(); var pts: Array = c[3]
		for i in pts.size():
			var a: Array = pts[i]; var b: Array = pts[(i + 1) % pts.size()]; var t: PackedVector3Array = tr.rede.tracar(Vector3(a[0], p.mundo.altura(a[0], a[1]), a[1]) if r.is_empty() else r[-1], r[0] if i == pts.size() - 1 else Vector3(b[0], p.mundo.altura(b[0], b[1]), b[1]))
			if t.is_empty(): r.clear(); break
			r.append_array(t)
		r = _sem_voltas(r); if r.size() > 8 and r[0].distance_to(r[-1]) < 1: r.remove_at(r.size() - 1)
		if r.size() < 8 or Rede.comprimento(r) < 600: print("circuito sem percurso: ", c[2]); continue
		var n := 0
		while n < 40 and ocup.any(func(o): return o.distance_to(r[0]) < 45): var x := r[0]; r.remove_at(0); r.append(x); n += 1      # a volta e fechada: a partida pode ser em qualquer ponto
		r.append(r[0]); var L := Rede.comprimento(r); var todo := PackedVector3Array(); for k in int(c[7]): todo.append_array(r.slice(0 if k == 0 else 1))
		ocup.append(r[0]); var nome: String = tr._na_rua(r[0].x, r[0].z).get("nome", ""); lista.append({id = c[0], t = c[1], titulo = c[2], paragens = [{p = r[0], nome = nome}, {p = r[0], nome = "Meta"}], percurso = todo, volta = r, voltas = c[7], dist = L * int(c[7]), pag = c[4], rivais = c[5], pericia = c[6], via = nome})
## arranques: retas planas e largas, lado a lado com um adversario
const RETAS := [["ar-lobao", "Arranque da Rua do Comércio", [-1437, 2486], [-1285, 2762], 900, [-1271, 2826]], ["ar-toqueira", "Arranque da Rua da Toqueira", [-697, 82], [-502, -295], 1100, [-464, -410]]]      # partida, meta, premio e onde acaba a travagem
func _retas(ocup: Array) -> void:
	for c in RETAS:
		var r: PackedVector3Array = tr.rede.tracar(Vector3(c[2][0], p.mundo.altura(c[2][0], c[2][1]), c[2][1]), Vector3(c[3][0], p.mundo.altura(c[3][0], c[3][1]), c[3][1]))
		if r.size() < 8 or Rede.comprimento(r) > r[0].distance_to(r[-1]) * 1.02: print("arranque sem reta: ", c[1]); continue
		var L := Rede.comprimento(r); var meta := r[-1]; r.append_array(tr.rede.tracar(r[-1], Vector3(c[5][0], p.mundo.altura(c[5][0], c[5][1]), c[5][1])).slice(1))
		ocup.append(r[0]); var nome: String = tr._na_rua(r[0].x, r[0].z).get("nome", ""); lista.append({id = c[0], t = "arranque", titulo = c[1], paragens = [{p = r[0], nome = nome}, {p = meta, nome = "Meta"}], percurso = r, dist = L, pag = c[4], rivais = 1, pericia = 1.0, via = nome})
## aceleracao que o carro consegue a fundo em cada m/s, pela forca do motor em cada mudanca e pelo que os pneus agarram. Da um adversario justo para qualquer carro.
static func acel_reta(d: Dictionary) -> PackedFloat32Array:
	var r := PackedFloat32Array(); var mt: float = d.massa + 75.0; var ag: float = d.aderencia * 9.81 * {frente = .51, tras = .57, integral = .68}[d.traccao]
	for v in 96:
		var f := 0.0
		for g in d.caixa:
			var k: float = g * d.final; var rpm := maxf(v / d.raio * k * 60 / TAU, 2600.0)
			if rpm > d.rpm_max: continue
			for i in d.binario.size() - 1: if rpm <= d.binario[i + 1][0]: f = maxf(f, remap(rpm, d.binario[i][0], d.binario[i + 1][0], d.binario[i][1], d.binario[i + 1][1]) * k * .88 / d.raio); break
		r.append(maxf(minf(f / mt, ag) - .5 * 1.2 * float(d.get("cx", .30)) * 2.2 * v * v / mt - .14, 0.0))
	return r
## lugares para estacionar em paralelo: retas planas e largas, longe de cruzamentos
func _lugares(ocup: Array) -> void:
	var c := []
	for i in p.mundo.estradas.size():
		var e: Dictionary = p.mundo.estradas[i]
		if e.o or int(e.s) != 1 or float(e.w) < 5.9 or not tr.rede.nos.has(i): continue
		var k := 0
		while k < e.p.size() - 1:      # junta trocos seguidos enquanto a rua continua a direito
			var a: Vector3 = tr.rede._v(e.p[k]); var n := k + 1; var u: Vector3 = (tr.rede._v(e.p[n]) - a).normalized()
			while n < e.p.size() - 1 and (tr.rede._v(e.p[n + 1]) - tr.rede._v(e.p[n])).normalized().dot(u) > .9985: n += 1
			var b: Vector3 = tr.rede._v(e.p[n]); var L := a.distance_to(b); k = n
			if L < 46 or absf(b.y - a.y) / L > .05 or not p.mundo.na_zona(a.x, a.z, 150): continue
			c.append([absf(b.y - a.y) / L - float(e.w) * .02, a, (b - a).normalized(), float(e.w), String(e.n), L])
	c.sort_custom(func(x, y): return x[0] < y[0]); var f := 0
	for q in c:
		if f >= 4: break
		var o: Vector3 = q[1] + q[2] * (q[5] * .5 - 16)
		if ocup.any(func(w): return w.distance_to(o) < (600 if f > 0 and w in ocup.slice(-f) else 50)): continue
		f += 1; ocup.append(o); var dr: Vector3 = q[2]; var ld := dr.cross(Vector3.UP).normalized(); var l: Vector3 = o + dr * 22 + ld * (q[3] * .5 - 1.0); var nome: String = q[4] if q[4] != "" else tr._lugar(o); lista.append({id = "estaciona-%d" % f, t = "estaciona", titulo = "Estacionar: " + nome, paragens = [{p = o + ld * q[3] * .25, nome = nome}, {p = l, nome = nome}], dist = 22.0, pag = 400, rivais = 0, pericia = 1.0, via = nome, dir = dr, lado = ld})

# ------------------------------------------------------------------ partida
## percorre o percurso com o carro atual conduzido pelo computador: devolve [segundos, velocidade final]. Serve para medalhas justas em qualquer carro.
func simular(prc: PackedVector3Array, per: float, chao := 1.0) -> Array:
	var d: Dictionary = p.carro.d; var q := CarroIA.medir(prc, 6.4 * chao, PackedFloat32Array([60.0]), 5.5); var f: float = d.get("rival", 1.0) ** 2; per *= sqrt(d.get("rival", 1.0)); var s := 0.0; var v := 0.0; var t := 0.0; var i := 0
	while s < q.acum[-1] - 6 and t < 1500:
		while i < q.acum.size() - 2 and q.acum[i + 1] < s: i += 1
		var al: float = q.vel[i] * per; v = move_toward(v, al, .1 * (3.3 * f * clampf(1.25 - v / 48.0, .2, 1) if al > v else 7.0)); v = maxf(v, .5); s += v * .1; t += .1
	return [t, v]
func comecar(x: Dictionary) -> void:
	m = x; fase = "contagem"; cont = 4.0; prox = 1; t_cor = 0; dano0 = p.carro.dano; toques = 0; parado = 0; der_soma = 0; der_t = 0; der_p = 0; alvos = []; _pos = 1; p.transito.ligar(false); p.corte()
	volta_m = m.dist / m.voltas if m.has("voltas") else 0.0; t_elim = ELIMINA[0]; saiu = []; luz = 0; reagiu = -1.0; notas = []; s_nota = 0; seco = 0; grava = PackedFloat32Array(); passagens = PackedFloat32Array(); var tp := tipo()
	if tp == "estaciona": _montar_lugar()
	else:
		var q := CarroIA.medir(m.percurso, 6.4, PackedFloat32Array([110.0 if tp == "arranque" else 38.0]), 5.5); pc = q.pts; prog = q.acum; pc_s = PackedFloat32Array([0.0]); var y := 260.0
		if not tp in ["velocidade", "arranque"]:
			while y < prog[-1] - 120: pc_s.append(y); y += 260
		pc_s.append(m.dist if tp == "arranque" else prog[-1] - 6); var f: float = {frente = .45, integral = .8, tras = 1.0}[p.carro.d.traccao]
		match tp:
			"contra", "rali": var t: float = simular(m.percurso, m.pericia, lerpf(1.0, p.carro.agarra(3) ** 2, m.get("terra", 0.0)))[0]; alvos = [t * 1.32 + 3, t * 1.15 + 3, t * 1.03 + 3]
			"velocidade": var v: float = simular(m.percurso, 1.0)[1] * 3.6; alvos = [round(v * .74), round(v * .86), round(v * .96)]
			"drift" when m.has("meta"): alvos = [m.meta]      # pontos do adversario
			"drift": alvos = [round(m.dist * 1.4 * f), round(m.dist * 3.2 * f), round(m.dist * 5.6 * f)]
		if e_corrida() or tp == "arranque": _rivais()
		if tp == "rali": notas = Copiloto.ler(pc, prog, func(o): return p.mundo.superficie(o.x, o.z) in [0, 3, 4, 5])
		if cronometrada(): _por_fantasma()
		var dr := (pc[4] - pc[1]).normalized(); m0 = pc[2] + (dr.cross(Vector3.UP).normalized() * 2.0 if tp == "arranque" else Vector3.ZERO); m0.y = maxf(m0.y, p.mundo.altura(m0.x, m0.z)); p.carro.repor(m0 + Vector3(0, .25, 0), atan2(-dr.x, -dr.z)); tr.destino = pc[-1]; tr.destino_nome = "Meta"; tr.rota = m.get("volta", pc)
		if tp == "arranque": cont = 1.6
	p.carro.freeze = true; p.cam.usar(p.cam.modo)
func _rivais() -> void:
	var cores := [Color(.55, .02, .02), Color(.75, .75, .74), Color(.02, .08, .35), Color(.85, .42, .02)]; var igual: String = "punto" if p.gar.pintura_fixa() or Garagem.ficha(p.gar.atual).has("origem") else p.gar.atual; var modelos := [igual, "vale", "supra" if p.carro.d.rival > 1.12 else "golf3", igual]      # um carro de pintura unica nao se repete nos rivais
	if tipo() == "arranque":      # ao lado, com um carro que acelera como o do jogador
		var n := int(m.get("grau", mini(int(tr.medalhas.get(m.id, 0)), 2))); var o: Dictionary = m.get("dono", {}); var d := Garagem.dados(o.get("carro", modelos[n])); var v := Rival.new(); add_child(v); v.preparar(p.mundo, load(d.modelo), Garagem.CORES[o.cor][1] if o.size() else cores[n], d, m.percurso, 1.0, -2.0, prog[2], o.get("n", Eventos.PILOTOS[n])); v.meia = 2.4; v.pericia = m.get("ritmo", ESCADA[n]); v.reacao = REACAO[n]; v.reta = acel_reta(p.carro.d); rivais.append(v); return
	if m.has("donos"):      # final do Hollywood: os quatro, cada um no seu carro
		for i in m.donos.size(): var o: Dictionary = m.donos[i]; var d := Garagem.dados(o.carro); d.rival = float(p.carro.d.rival); var v := Rival.new(); add_child(v); v.preparar(p.mundo, load(d.modelo), Garagem.CORES[o.cor][1], d, m.percurso, m.pericia + .015 * i, -1.25 if i % 2 == 0 else 1.25, 22.0 + 7.0 * (i / 2) + 3.0 * (i % 2), o.n); rivais.append(v)
		return
	if m.has("dono"):      # desafio do encontro: um so adversario, com o carro dele
		var o: Dictionary = m.dono; var d := Garagem.dados(o.carro); d.rival = float(p.carro.d.rival); var v := Rival.new(); add_child(v); v.preparar(p.mundo, load(d.modelo), Garagem.CORES[o.cor][1], d, m.percurso, m.pericia, -1.25, 22.0, o.n); rivais.append(v); return
	for i in int(m.rivais):
		var d: Dictionary = Garagem.dados(modelos[i]); d.rival = float(p.carro.d.rival); var v := Rival.new(); add_child(v); v.preparar(p.mundo, load(d.modelo), cores[i], d, m.percurso, m.pericia + .03 * i, -1.25 if i % 2 == 0 else 1.25, 22.0 + 7.0 * (i / 2) + 3.0 * (i % 2), Eventos.PILOTOS[i]); rivais.append(v)
func _montar_lugar() -> void:
	var c: Carro = p.carro; var o: Vector3 = m.paragens[1].p; var comp := 6.9; lugar = {p = o, dir = m.dir, lado = m.lado, comp = comp, larg = 2.3}; pc = PackedVector3Array(); prog = PackedFloat32Array(); pc_s = PackedFloat32Array(); alvos = [90.0, 50.0, 28.0]
	for s in [-1, 1]:
		var q: Vector3 = o + m.dir * s * (comp * .5 + 2.3); q.y = p.mundo.altura(q.x, q.z); var b := StaticBody3D.new(); b.collision_layer = 2; var cs := CollisionShape3D.new(); var bx := BoxShape3D.new(); bx.size = Vector3(1.76, 1.4, 4.25); cs.shape = bx; cs.position.y = .75; b.add_child(cs); add_child(b); b.global_transform = Transform3D(Basis.looking_at(m.dir, Vector3.UP), q); b.reset_physics_interpolation(); p.transito.vestir(b, 0 if s < 0 else 1); parados.append(b)
	var i: Vector3 = m.paragens[0].p; c.repor(Vector3(i.x, p.mundo.altura(i.x, i.z) + .25, i.z), atan2(-m.dir.x, -m.dir.z)); tr.destino = o; tr.destino_nome = "Lugar"; tr.rota = PackedVector3Array(); cont = 2.0
func limpar() -> void:
	for r in rivais: r.queue_free()
	for b in parados: b.queue_free()
	if fant: fant.queue_free(); fant = null
	rivais.clear(); parados.clear(); notas = []; volta_m = 0; m = {}; fase = ""; lugar = {}; p.transito.ligar(true)

# ------------------------------------------------------------------ decorrer
func progresso_jogador() -> float:
	if pc.is_empty(): return 0.0
	var c: Vector3 = p.carro.global_position; var k := 1e9; var r := 0.0; var de := maxi(0, prog.bsearch(pc_s[prox - 1]) - 6); var ate := mini(pc.size(), prog.bsearch(pc_s[mini(prox, pc_s.size() - 1)]) + 8)
	for i in range(de, ate): var d := c.distance_squared_to(pc[i]); if d < k: k = d; r = prog[i]
	return r
func posicao() -> int:
	var s := progresso_jogador(); var n := 1
	for r in rivais: if not r.fora and (r.acabou >= 0 or r.s > s): n += 1
	return n
## nomes do primeiro ao ultimo, neste instante; os eliminados ficam atras, o ultimo a sair a frente dos outros
func classificacao() -> Array:
	var l := [[Eventos.EU, 1e7 if prox >= pc_s.size() else progresso_jogador()]] if not Eventos.EU in saiu else []
	for r in rivais: if not r.nome in saiu: l.append([r.nome, 1e8 - r.acabou if r.acabou >= 0 else r.s])
	l.sort_custom(func(a, b): return a[1] > b[1]); var q := l.map(func(x): return x[0]); var f := saiu.duplicate(); f.reverse(); return q + f
func ponto(s: float) -> Vector3: return pc[clampi(prog.bsearch(s), 0, pc.size() - 1)]
func passo(dt: float) -> void:
	_deriva(dt)
	if m.is_empty(): return
	if fase == "contagem":
		var a := ceili(cont); cont -= dt
		if ceili(cont) != a and cont > 0: tr.aviso.emit(str(ceili(cont))); p.som.toque("pisca", .7)
		if cont <= 0 and tipo() == "arranque": fase = "luzes"; p.carro.freeze = false; t_luz = 0; cont = randf_range(2.4, 4.0); m0 = p.carro.global_position; tr.aviso.emit("Espera pelo verde"); return
		if cont <= 0:
			fase = "prova"; p.carro.freeze = false; tr.aviso.emit("PARTIDA!" if m.t != "estaciona" else "Estaciona entre os dois carros"); p.som.toque("passagem", 1.3)
			for r in rivais: r.ativo = true
		return
	if fase == "luzes": _luzes(dt); return
	t_cor += dt; seco = seco + dt if p.carro.comb <= 0 and absf(p.carro.vel) < 1 else 0.0
	if seco > 2: _fim(0, "Ficaste sem gasolina"); return
	if tipo() == "arranque": _arranque(dt); return
	if m.t == "estaciona": _estacionar(dt); return
	if rivais.size():
		var s := progresso_jogador(); var todos: Array = [p.carro]; todos.append_array(rivais); todos.append_array(tr.missoes.perseguicao.carros)
		for r in rivais: r.passo(dt, s, todos); if r.acabou < 0 and r.s >= prog[-1] - 6: r.acabou = t_cor
		_pos_t -= dt; if _pos_t < 0: _pos_t = .25; _pos = posicao()
	if tipo() == "elimina" and _eliminar(dt): return
	if cronometrada(): _marcar()
	if cronometrada() and t_cor > alvos[0] * 1.6 or m.t == "velocidade" and t_cor > 90 or tipo() == "drift" and t_cor > m.dist / 8 + 35: _fim(0, "Tempo esgotado"); return
	if ponto(pc_s[prox]).distance_to(p.carro.global_position) < (9.0 if m.t == "velocidade" else 13.0 if prox == pc_s.size() - 1 else 20.0):
		prox += 1; p.som.toque("passagem", 1.0)
		if prox >= pc_s.size(): _chegada()
		elif cronometrada(): passagens.append(t_cor); tr.passagem.emit(prox - 1, t_cor)
		elif e_corrida(): tr.passagem.emit(prox - 1, t_cor)
	elif e_corrida() or cronometrada():      # passou ao lado de um ponto: diz como voltar
		falhou = falhou + dt if progresso_jogador() > pc_s[prox] + 20 and ponto(pc_s[prox]).distance_to(p.carro.global_position) > 40 else 0.0
		if falhou > 1.0: falhou = -6.0; tr.aviso.emit("Falhaste uma passagem: R volta ao percurso")
func _chegada() -> void:
	match tipo():
		"contra", "rali": _gravar_fantasma(); _fim(_medalha(t_cor, false), "Tempo " + Trabalhos.tempo(t_cor), t_cor, false)
		"velocidade": var v: float = absf(p.carro.vel) * 3.6; _fim(_medalha(v, true), "%.0f km/h no radar" % v, v, true)
		"drift" when m.has("meta"): _fechar_deriva(); _fim(0, "%s pontos contra %s" % [Trabalhos.num(der_soma), Trabalhos.num(m.meta)], der_soma, true, 1 if der_soma >= m.meta else 2)
		"drift": _fechar_deriva(); _fim(_medalha(der_soma, true), "%s pontos" % Trabalhos.num(der_soma), der_soma, true)
		_:
			var pos := 1
			for r in rivais: if r.acabou >= 0: pos += 1
			_fim(maxi(0, 4 - pos), "%d.º lugar" % pos, t_cor, false, pos)
func _medalha(v: float, maior: bool) -> int:
	var n := 0
	for i in 3: if (v >= alvos[i] if maior else v <= alvos[i]): n = i + 1
	return n
func _fim(med: int, texto: String, valor := -1.0, maior := false, pos := 0) -> void: var x := m; tr.fim_prova(x, med, texto, valor, maior, pos, t_cor)

# ------------------------------------------------------------------ eliminacao
## sai o ultimo de tempos a tempos. Devolve true quando a prova acaba
func _eliminar(dt: float) -> bool:
	for r in rivais.duplicate(): if r.fora and r.global_position.distance_to(p.carro.global_position) > 130: rivais.erase(r); r.queue_free()      # ja encostado e longe da vista
	t_elim -= dt; if t_elim > 0: return false
	t_elim = ELIMINA[1]; var l := classificacao().filter(func(n): return not n in saiu)
	if l[-1] == Eventos.EU: saiu.append(Eventos.EU); _fim(maxi(0, 4 - l.size()), "Eliminado em %d.º" % l.size(), -1, false, l.size()); return true
	saiu.append(l[-1]); p.som.toque("pisca", .6)
	for r in rivais: if r.nome == l[-1]: r.fora = true
	if l.size() == 2: _fim(3, "Último a ficar", -1, false, 1); return true
	tr.aviso.emit("%s fora. Restam %d" % [l[-1], l.size() - 1]); return false

# ------------------------------------------------------------------ arranques
## vermelho, amarelo e verde. O carro esta solto: andar antes do verde e falsa partida, mas pode-se aquecer os pneus com W e S
func _luzes(dt: float) -> void:
	t_luz += dt; var a := luz; luz = 0 if t_luz < cont - 1.2 else 1
	if luz != a: p.som.toque("pisca", .8)
	if p.carro.global_position.distance_to(m0) > 1.2: _fim(0, "Falsa partida", -1, false, 2); return
	if t_luz < cont: return
	luz = 2; fase = "prova"; p.som.toque("passagem", 1.4)
	for r in rivais: r.ativo = true
func _arranque(dt: float) -> void:
	var fim := ponto(pc_s[-1]) - pc[2]; var u := fim.normalized(); var c: Vector3 = p.carro.global_position; var L := fim.length(); var r: Rival = rivais[0]; r.passo(dt, 0); _pos = 1 if (c - pc[2]).dot(u) > (r.global_position - pc[2]).dot(u) else 2
	if reagiu < 0 and c.distance_to(m0) > .3: reagiu = t_cor
	if r.acabou < 0 and (r.global_position - pc[2]).dot(u) > L: r.acabou = t_cor
	if (c - pc[2]).dot(u) > L:
		var g := r.acabou < 0; var ant := int(tr.medalhas.get(m.id, 0)); _fim(mini(ant + 1, 3) if g else 0, "Ganhaste o arranque" if g else "Perdeste por %.2f s" % (t_cor - r.acabou), t_cor, false, 1 if g else 2)
	elif t_cor > 60: _fim(0, "Tempo esgotado")

# ------------------------------------------------------------------ fantasma e notas do copiloto
func _por_fantasma() -> void:
	var j := Fantasma.ler(p.espaco, m.id, tr.recordes.get(m.id, -1.0)); if j.is_empty() or not p.d.fantasma: return
	fant = Fantasma.new(); add_child(fant); fant.preparar(j)
func _marcar() -> void:
	if grava.size() / 7 * Fantasma.PASSO <= t_cor: grava.append_array(Fantasma.amostra(p.carro))
	if notas.size(): s_nota = progresso_jogador()
func _gravar_fantasma() -> void:
	var rec: float = tr.recordes.get(m.id, -1.0); if rec >= 0 and t_cor >= rec: return
	grava.append_array(Fantasma.amostra(p.carro)); Fantasma.gravar(p.espaco, m.id, {carro = p.gar.atual, tempo = t_cor, passagens = passagens, passos = grava})
## diferenca para o recorde na ultima passagem, ou NAN se nao houver com que comparar
func diferenca(n: int) -> float: return t_cor - fant.passagens[n - 1] if fant and n > 0 and n <= fant.passagens.size() else NAN
func _process(_d: float) -> void:
	if fant and p.jogando: fant.por(t_cor + (Engine.get_physics_interpolation_fraction() - 1) / Engine.physics_ticks_per_second if fase == "prova" else 0.0, p.carro.global_position)

# ------------------------------------------------------------------ drift (conta tambem em passeio livre)
func _deriva(dt: float) -> void:
	var c: Carro = p.carro; var a := absf(c.beta); var ok: bool = a > .16 and a < 1.5 and c.vel > 5.5 and c.rodas[2].toca and c.rodas[3].toca and fase != "contagem"
	der_ang = lerpf(der_ang, a if ok else 0.0, dt * 6)
	if ok: der_t += dt; der_fim = .9; der_p += c.vel * minf(a, .9) * 22 * dt * multiplicador()
	elif der_t > 0: der_fim -= dt; if der_fim < 0: _fechar_deriva()
func multiplicador() -> float: return minf(1 + floorf(der_t / 1.8) * .5, 4)
func perder_deriva() -> void: if der_t > 0: der_t = 0; der_p = 0; tr.aviso.emit("Drift perdido")
func _fechar_deriva() -> void:
	if der_p > 60: der_soma += der_p; deriva.emit(int(der_p))
	der_t = 0; der_p = 0
func toque() -> void: toques += 1; perder_deriva()

# ------------------------------------------------------------------ estacionamento
## desvio do carro em relacao ao lugar: [ao longo, para o lado, graus]
func erro_lugar() -> Vector3:
	var c: Carro = p.carro; var r: Vector3 = c.global_position - lugar.p; var f := -c.global_transform.basis.z; f.y = 0; var g: Vector3 = lugar.dir; g.y = 0; var a := rad_to_deg(f.angle_to(g)); return Vector3(r.dot(lugar.dir), r.dot(lugar.lado), minf(a, 180 - a))
func dentro() -> bool: var e := erro_lugar(); return absf(e.x) < 1.25 and absf(e.y) < .55 and e.z < 11
func _estacionar(dt: float) -> void:
	parado = parado + dt if dentro() and absf(p.carro.vel) < .15 else 0.0
	if t_cor > 120: _fim(0, "Tempo esgotado"); return
	if parado > 1.2: var e := erro_lugar(); _fim(maxi(1, mini(_medalha(t_cor, false), 1 if toques > 0 else 3 if absf(e.y) < .35 and e.z < 6 else 2)), "%.1f s, %d toques" % [t_cor, toques], t_cor, false)
