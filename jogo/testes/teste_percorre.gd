extends RefCounted
## percorre [PARTE DE [X Z RAIO]] ou percorre PARTE DE perto X,Z X,Z...: o carro do jogador, com a fisica verdadeira, faz todas as ruas e caminhos do mapa, cada um uma vez, pela faixa da direita. Os sitios onde bate, fica preso, cai, salta ou sai da rua ficam no registo.
## As ruas ligam-se umas as outras enquanto houver uma vizinha por fazer; quando nao ha, o carro e posto no inicio da seguinte. Sem transito.
const DT := 1 / 120.0
var t; var p; var m: Mundo; var c: Carro; var casos := []; var km := 0.0; var de_novo := -1.0; var ritmo := .85      # ritmo: depois de um toque repete-se o sitio devagar; so conta como defeito da rua se voltar a tocar
func _eixo(e: Dictionary, inv: bool) -> PackedVector3Array:
	var v: Array = e.p.map(func(q): return Vector3(q[0], q[1], q[2])); if inv: v.reverse()
	# a direita, mas com 90 cm entre o carro e a berma; perto das pontas e nas curvas fechadas vem ao meio, como quem abre a curva para nao tocar na esquina
	var o := PackedVector3Array(); var f: float = clampf(e.w / 2.0 - 1.9, 0, e.w / 4.0) if not e.o else 0.0; var q := PackedVector3Array()
	for i in v.size() - 1: var n := maxi(1, int(v[i].distance_to(v[i + 1]) / 3.0)); for k in n: q.append(v[i].lerp(v[i + 1], float(k) / n))
	q.append(v[-1])
	for i in q.size():
		var d: Vector3 = q[mini(i + 1, q.size() - 1)] - q[maxi(i - 1, 0)]; d.y = 0; var u := q[i] - q[maxi(i - 3, 0)]; var w := q[mini(i + 3, q.size() - 1)] - q[i]; var curva := absf(Vector2(u.x, u.z).angle_to(Vector2(w.x, w.z))) if i > 0 and i < q.size() - 1 else 0.0
		o.append(q[i] + d.normalized().cross(Vector3.UP) * f * clampf(mini(i, q.size() - 1 - i) / 4.0, 0, 1) * (1.0 - smoothstep(.35, .8, curva)))
	return o
func _caso(que: String, e: Dictionary, extra := "") -> void: casos.append(que); print("  CASO %s em (%.1f, %.1f) %s, %s, largura %.1f, a %.0f km/h %s" % [que, c.global_position.x, c.global_position.z, e.n if e.n != "" else "sem nome", e.c, e.w, c.vel * 3.6, extra])
func corre(teste, op) -> void:
	t = teste; p = t.principal; m = p.mundo; c = p.carro; c.auto = true; p.jogar(); p.hora = 14.0; p.transito.ligar(false); var qual := int(op[0]) if op.size() else 0; var de := int(op[1]) if op.size() > 1 else 1
	var ids := []
	for i in m.estradas.size():
		var e: Dictionary = m.estradas[i]; var a: Array = e.p[e.p.size() / 2]; var q := Vector2(a[0], a[2]); if e.c == "pedestrian" or not m.no_mapa(q.x, q.y, 20): continue
		if op.size() > 3 and op[2] == "perto":
			if not Array(op.slice(3)).any(func(o): var w: PackedStringArray = o.split(","); return e.p.any(func(b): return Vector2(b[0], b[2]).distance_to(Vector2(float(w[0]), float(w[1]))) < 12)): continue
		elif op.size() > 4: if q.distance_to(Vector2(float(op[2]), float(op[3]))) > float(op[4]): continue
		ids.append([floori(q.x / 700.0) * 100 + floori(q.y / 700.0), i])
	ids.sort(); var por := {}; var nos := {}; var n0 := ids.size()
	for k in ids.size(): if k * de / maxi(n0, 1) == qual: por[ids[k][1]] = true
	for i in por: for n in [int(m.estradas[i].a), int(m.estradas[i].b)]: if not nos.has(n): nos[n] = []
	for i in por: nos[int(m.estradas[i].a)].append(i); nos[int(m.estradas[i].b)].append(i)
	var total := por.size()
	while por.size():
		var i: int = por.keys()[0]; var rota := PackedVector3Array(); var lim := PackedFloat32Array(); var quem := []; var inv := false
		while i >= 0 and quem.size() < 12:
			por.erase(i); var e: Dictionary = m.estradas[i]; var x := _eixo(e, inv); rota.append_array(x); for k in x.size(): lim.append(clampf(float(e.v) / 3.6, 7, 25) if int(e.s) != 3 else 8.0)
			quem.append(i); var no := int(e.a if inv else e.b); i = -1
			for j in nos.get(no, []):
				if not por.has(j) or int(m.estradas[j].a) != no and m.estradas[j].o: continue
				var iv: bool = int(m.estradas[j].a) != no; var y := _eixo(m.estradas[j], iv); var u := x[-1] - x[maxi(x.size() - 2, 0)]; var w := y[1] - y[0]
				if Vector2(u.x, u.z).normalized().dot(Vector2(w.x, w.z).normalized()) > .1: i = j; inv = iv; break      # curvas mais apertadas do que 85 graus: recomeca na outra rua
		await _faz(rota, lim, quem)
	var n := {}; for k in casos: n[k] = n.get(k, 0) + 1
	print("  %d ruas, %.1f km conduzidos; casos: %s" % [total, km, n]); t.ok("percorre sem ficar preso nem cair", n.get("PRESO", 0) + n.get("QUEDA", 0) == 0, n)
## parte o percurso onde sai do mapa: na ponta o jogo faz o carro voltar para tras
func _faz(rota: PackedVector3Array, lim: PackedFloat32Array, quem: Array) -> void:
	var r := PackedVector3Array(); var l := PackedFloat32Array()
	for k in rota.size() + 1:
		if k < rota.size() and m.no_mapa(rota[k].x, rota[k].z, 62): r.append(rota[k]); l.append(lim[k]); continue
		if r.size() > 1: await _troco(r, l, quem)
		r = PackedVector3Array(); l = PackedFloat32Array()
func _troco(rota: PackedVector3Array, lim: PackedFloat32Array, quem: Array) -> void:
	var prc := CarroIA.medir(rota, 2.6, lim, 2.5); var fim: float = prc.acum[-1]; if fim < 9: return
	var s := 0.0; var par := 0.0; var antes := 0.0; var tt := 0.0; await _poe(prc, 0); var fora := 0.0; var salto := 0.0; var zz := 0; var adiante := 0.0; var lim_t := fim / 2.0 + 90; de_novo = -1; ritmo = .85
	while s < fim - 7 and tt < lim_t:
		s = t._piloto(c, prc, s, ritmo); await t.passos(1); tt += DT; zz += 1
		if zz % 60 == 0 and m.pedidos.size(): m.actualizar(c.global_position, true); while m.pedidos.size(): await p.get_tree().process_frame
		var g := c.global_position; var e: Dictionary = m.estradas[quem[0]]
		if de_novo >= 0 and s > de_novo + 12: de_novo = -1; ritmo = .85
		if c.dano > .004:
			e = _rua(g, quem); var outra := de_novo >= 0; _caso("TOQUE" if outra else "toque 1", e, "dano %.3f, toca em %s" % [c.dano, c.get_colliding_bodies().map(func(b): return str(b.get_parent().name))]); c.reparar()
			if outra: adiante = maxf(s, adiante) + 18; s = minf(adiante, fim - 7); de_novo = -1; ritmo = .85
			else: de_novo = s; ritmo = .4; s = maxf(s - 14, 0)
			antes = s; par = 0; await _poe(prc, s); continue
		if tt > 1 and absf(c.acel_g.y) > 2.5 and tt - salto > 2: salto = tt; _caso("PANCADA", _rua(g, quem), "%.1f g" % absf(c.acel_g.y))
		var i: int = clampi(prc.acum.bsearch(s), 0, prc.pts.size() - 1); var d: float = Vector2(g.x - prc.pts[i].x, g.z - prc.pts[i].z).length()
		if g.y < prc.pts[i].y - 2.5: _caso("QUEDA", _rua(g, quem), "%.1f m abaixo da rua" % (prc.pts[i].y - g.y)); adiante = maxf(s, adiante) + 20; s = minf(adiante, fim - 7); await _poe(prc, s); continue
		if c.global_transform.basis.y.y < .3: _caso("CAPOTOU", _rua(g, quem)); adiante = maxf(s, adiante) + 20; s = minf(adiante, fim - 7); await _poe(prc, s); continue
		if d > 9 and tt - fora > 5: fora = tt; _caso("FORA", _rua(g, quem), "%.0f m da faixa" % d)
		if s > antes + .5: antes = s; par = 0
		else: par += DT
		if par > 6 or d > 25:
			var outra := de_novo >= 0; _caso("PRESO" if outra else "preso 1", _rua(g, quem), "rumo %.0f, toca em %s" % [rad_to_deg(c.rotation.y), c.get_colliding_bodies().map(func(b): return str(b.get_parent().name))])
			if outra: adiante = maxf(s, adiante) + 20; s = minf(adiante, fim - 7); de_novo = -1; ritmo = .85
			else: de_novo = s; ritmo = .4; s = maxf(s - 14, 0)
			antes = s; par = 0; await _poe(prc, s)
	if tt >= lim_t: _caso("DEMORA", _rua(c.global_position, quem), "%.0f de %.0f m" % [s, fim])
	km += fim / 1000
func _rua(g: Vector3, quem: Array) -> Dictionary: var e: Dictionary = m.estrada_para(Vector2(g.x, g.z)); return m.estradas[e.i] if e.has("i") else m.estradas[quem[0]]
func _poe(prc: Dictionary, s: float) -> void:
	var i: int = clampi(prc.acum.bsearch(s), 0, prc.pts.size() - 2); var d: Vector3 = prc.pts[i + 1] - prc.pts[i]; var q: Vector3 = prc.pts[i]; c.freeze = true; c.reparar(); c.repor(q + Vector3(0, .35, 0), atan2(-d.x, -d.z)); await t._carregado(q); c.freeze = false; c.repor(q + Vector3(0, .35, 0), atan2(-d.x, -d.z)); await t.passos(40); c.reparar()
