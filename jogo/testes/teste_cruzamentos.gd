extends RefCounted
## cruzamentos [SEGUNDOS]: o transito nao fica parado no meio dos cruzamentos, entra devagar nas ruas mais importantes, para nos STOP, arranca sem esticoes, contorna um carro acidentado, para para quem atravessa
## e ha mais ou menos carros conforme a hora. SEMENTE=n muda o acaso.
class Peoes extends Node: var a_atravessar: Array[Vector3] = []
const SITIOS := [[-195, 80], [-1615, 1990], [634, 552], [1500, 270], [-300, -900], [-528, 458], [20, 285], [590, -2730]]
func correr(t, op) -> void:
	var p = t.principal; var tr: Transito = p.transito; var c: Carro = p.carro; tr.maximo = 20; p.hora = 17.5; p.jogar()
	if OS.has_environment("SEMENTE"): tr.rng.seed = int(OS.get_environment("SEMENTE"))
	if op.size() > 1 and op[1] == "acidente": for s in SITIOS: c.repor(Vector3(s[0] + 30, p.mundo.altura(s[0] + 30, s[1] + 30), s[1] + 30), 0); await _casos(t, p, tr, c, ["contornam um carro acidentado"])
	if op.size() > 1: return
	var novo := "nos_cruz" in tr; var nos := {}      # calculados aqui, para o teste tambem correr em versoes antigas
	for n in tr.saidas:
		var k := 0; var larg := 0.0
		for x in tr.saidas[n]: var e: Dictionary = tr.rede.est[tr.rede.arcos[Vector2i(n, x)][0]]; if tr._conta(e): k += 1; larg = maxf(larg, float(e.w))
		if k >= 3: nos[n] = [tr.rede.get_point_position(n), larg * .5]
	var T := float(op[0]) if op.size() else 90.0; var onde := -1; var dentro := {}; var presos := 0; var tot := 0.0; var est := []; var ant := {}; var perto := []; var paragens := {}; var passou := 0; var parou := 0; var i := 0
	while i * .1 < T:
		var q := mini(int(i * .1 / (T / SITIOS.size())), SITIOS.size() - 1)
		if q != onde:
			onde = q; var s: Array = SITIOS[q]; c.repor(Vector3(s[0], p.mundo.altura(s[0], s[1]), s[1]), 0); var e: Dictionary = p.mundo.estrada_proxima(c.global_position); var r: Vector3 = c.global_position + Vector3(30, 0, 30); c.repor(Vector3(r.x, p.mundo.altura(r.x, r.z), r.z), 0)
			tr.repovoar(); dentro.clear(); ant.clear(); perto = nos.values().filter(func(x): return x[0].distance_to(c.global_position) < 330)
		await t.passos(12); i += 1
		for x in tr.carros:
			if not x.visible or x.solto > 0: dentro.erase(x); ant.erase(x); continue
			var no_meio := perto.any(func(n): return Vector2(n[0].x - x.global_position.x, n[0].z - x.global_position.z).length() < n[1] and absf(n[0].y - x.global_position.y) < 4)
			dentro[x] = dentro.get(x, 0.0) + .1 if no_meio and x.v < .4 else 0.0; if dentro[x] > 0: tot += .1
			if absf(dentro[x] - 4.0) < .05: presos += 1; print("  parado no meio em %s: cede %.1f obst %s a %.1f v %.1f espera %s" % [x.global_position.round(), x.cede, x.obst, x.folga, x.obst.v if x.obst is CarroIA else 0.0, x.espera])
			if ant.has(x): est.append(absf((x.v - ant[x][0]) / .1 - ant[x][1]) / .1); ant[x] = [x.v, (x.v - ant[x][0]) / .1]
			else: ant[x] = [x.v, 0.0]
			if novo and x.prox and x.prox.stop:
				var k = x.prox; var f: float = k.s - k.meia - 1.2 - 2.3 - x.s
				if f > 8: paragens[x] = [k, 99.0]
				elif paragens.has(x) and paragens[x][0] == k:
					if f > -1: paragens[x][1] = minf(paragens[x][1], x.v)
					else: passou += 1; parou += int(paragens[x][1] < .5); paragens.erase(x)
	est.sort(); print("  parados no meio de cruzamentos: %d por mais de 4 s, %.1f s ao todo; esticao mediano %.1f, 95 %% abaixo de %.1f m/s3; decisao %.3f ms" % [presos, tot, est[est.size() / 2], est[int(est.size() * .95)], tr.us / 1000.0 / tr.np])
	t.ok("ninguem fica parado no meio de um cruzamento", presos <= 1, presos)
	# o jogador para logo a seguir a um cruzamento: a fila fica antes dele, nao em cima dele
	var meio := 0.0; var casos := 0; p.hora = 17.5
	for s in SITIOS:
		c.repor(Vector3(s[0] + 30, p.mundo.altura(s[0] + 30, s[1] + 30), s[1] + 30), 0); tr.repovoar(); await t.passos(120); var v; var pn; var ss := 0.0
		for n in nos.values().filter(func(x): return x[0].distance_to(c.global_position) < 300):
			for x in tr.carros:
				if v or not x.visible or x.solto > 0 or x.acum[-1] - x.s < 120: continue
				for d in range(40, 90, 2):
					var q: Vector3 = x.caminho(d); if q.distance_to(n[0]) < 3.5 and x._dir(x.s + d).dot(x._dir(x.s + d + 12)) > .9: v = x; pn = n; ss = d + n[1] + 4.5; break
		if not v: continue
		casos += 1; var q: Vector3 = v.caminho(ss); var d: Vector3 = v._dir(v.s + ss); c.repor(q + Vector3(0, .1, 0), atan2(-d.x, -d.z)); c.alvo_trav = 1; var ult := 0.0; var ja := []      # quem ja la estava, ou nao tinha espaco para travar, quando o jogador apareceu nao conta
		for k in 200:
			await t.passos(12)
			if k < 30: for x in tr.carros: if not ja.has(x) and Vector2(pn[0].x - x.global_position.x, pn[0].z - x.global_position.z).length() < pn[1] + 4: ja.append(x)
			for x in tr.carros: if x.visible and x.solto <= 0 and x.v < .4 and not ja.has(x) and Vector2(pn[0].x - x.global_position.x, pn[0].z - x.global_position.z).length() < pn[1] + 1: ult += .1; if OS.has_environment("TRACO") and k % 15 == 0: print("   meio: %s prox %s linha %.1f cheio %.1f cede %.1f fila %.1f passa %.1f esp %s folga %.1f obst %s" % [x.global_position.round(), x.prox.p.round() if x.prox else null, x.prox.s - x.prox.meia - 3.5 - x.s if x.prox else 0.0, x.cheio, x.cede, x.fila, x.passa, x.espera, x.folga, "jogador" if x.obst == c else ("%.1v v %.1f" % [x.eixo(x.obst.global_position), x.obst.v] if x.obst is CarroIA else "-")])
		meio += ult; print("  parado depois do cruzamento %s: carros no meio %.1f s" % [pn[0].round(), ult])
	t.ok("a fila nao tapa o cruzamento", casos > 0 and meio < casos * 5.0, "%.1f s em %d sitios" % [meio, casos])
	if not novo: return
	for z in tr.stops:      # procura carros que vao passar num STOP e segue-os ate la
		if passou >= 4: break
		c.repor(Vector3(z.x + 40, p.mundo.altura(z.x + 40, z.z + 40), z.z + 40), 0)
		for tenta in 3:
			tr.repovoar(); var v; var k
			for x in tr.carros: for y in x.cruz: if not v and x.visible and y.stop and y.s - x.s > 25 and y.s - x.s < 160: v = x; k = y
			if not v: await t.passos(2); continue
			var mn := 99.0; var seg := 0.0
			while seg < 50 and v.visible and v.solto <= 0 and v.s < k.s and v.cruz.has(k): await t.passos(12); seg += .1; if k.s - v.s < 14: mn = minf(mn, v.v)
			if not v.cruz.has(k): continue      # foi reciclado: ja faz outro percurso
			if v.visible and v.s >= k.s: passou += 1; parou += int(mn < .5); print("  STOP em %s: minimo %.1f m/s" % [k.p.round(), mn])
			elif v.visible: print("  STOP em %s: nao passou, faltam %.1f m, v %.1f alvo %.1f folga %.1f cede %.1f esp %s obst %s" % [k.p.round(), k.s - v.s, v.v, v.alvo_v, v.folga, v.cede, v.espera, v.obst])
			break
	t.ok("param nos STOP", parou == passou and passou > 0, "%d de %d" % [parou, passou])
	# quem vem de uma rua menor chega devagar
	var l := PackedStringArray(); var n := []
	for h in [4.0, 8.0, 11.0, 15.0, 18.0, 21.0, 23.5]: p.hora = h; tr.repovoar(); n.append(tr.densidade()); l.append("%.1fh %d" % [h, n[-1]])
	t.ok("mais carros nas pontas, quase nenhuns de madrugada", n[0] <= 3 and n[1] >= 19 and n[4] >= 19 and n[2] < n[1] and n[6] < n[5] and n[5] < n[4], ", ".join(l))
	p.hora = 17.5
	# um carro acidentado na faixa: quem vem atras contorna
	await _casos(t, p, tr, c, ["contornam um carro acidentado", "param para quem atravessa a rua"])
func _casos(t, p, tr: Transito, c: Carro, casos: Array) -> void:
	for caso in casos:
		var v; var a; c.repor(c.global_position, 0)
		for tenta in 60:
			if tenta % 6 == 0: tr.repovoar()
			await t.passos(60)
			for x in tr.carros: if x.visible and x.v > 5 and x.solto <= 0 and x.s > 5 and x.acum[-1] - x.s > 100 and x._dir(x.s).dot(x._dir(x.s + 60)) > .97 and not tr.carros.any(func(o): return o != x and o.visible and (o.global_position.distance_to(x.caminho(45)) < 30)) and x.cruz.all(func(k): return absf(k.s - x.s - 40) > 22): v = x; break
			if v: break
		if not v: t.ok(caso, false, "sem sitio para experimentar"); continue
		if caso.begins_with("contornam"):
			a = tr.carros.filter(func(o): return o != v and not o.visible or o.global_position.distance_to(v.global_position) > 120)[0]; a.pts = v.pts; var pos: Vector3 = v.caminho(45); var d: Vector3 = v._dir(v.s + 45)
			a.visible = true; a.freeze = false; a.process_mode = Node.PROCESS_MODE_INHERIT; a.global_transform = Transform3D(Basis.looking_at(d, Vector3.UP), pos + Vector3(0, .05, 0)); a.linear_velocity = Vector3.ZERO; a.v = 0; a.solto = 1e6; a.avaria = true
			var ql: Vector3 = pos + d.cross(Vector3.UP) * 14; c.repor(Vector3(ql.x, p.mundo.altura(ql.x, ql.z) + .1, ql.z), 0); c.alvo_trav = 1      # o jogador ao lado, a ver
			var tq := [0]; v.bateu.connect(func(_f, o): tq[0] += int(o == a)); var pas := false; var s0: float = v.s; var seg := 0.0
			while seg < 90 and not pas and v.visible: await t.passos(12); seg += .1; pas = v.s > s0 + 52; if OS.has_environment("TRACO") and int(seg * 10) % 15 == 0: print("   %.1f s: eixo %.1v v %.1f alvo %.1f lat %.1f passa %.1f fila %.1f folga %.1f obst %s espera %s" % [seg, v.eixo(a.global_position), v.v, v.alvo_v, v.lat, v.passa, v.fila, v.folga, v.obst == a, v.espera])
			print("  acidentado a %.1f m do sitio, v lat %.1f" % [a.global_position.distance_to(pos), v.lat]); t.ok(caso, pas and tq[0] == 0, "passou ao fim de %.0f s, %d toques" % [seg, tq[0]]); tr._guardar(a)
		else:
			var z := Peoes.new(); z.a_atravessar = [v.caminho(40)] as Array[Vector3]; tr.peoes = z; var mn := 1e9; var seg := 0.0; var q: Vector3 = z.a_atravessar[0]; var s0: float = v.s
			while seg < 14: await t.passos(12); seg += .1; mn = minf(mn, v.global_position.distance_to(q))
			var vp: float = v.v; z.a_atravessar.clear(); await t.passos(600); t.ok(caso, mn > 3 and vp < .3 and v.v > 1, "parou a %.1f m, depois seguiu a %.0f km/h" % [mn, v.v * 3.6]); tr.peoes = null; z.free()
