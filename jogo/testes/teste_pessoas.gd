extends RefCounted
## As pessoas da vila. --teste=pessoas   (com ecra: --teste=pessoas fotos PASTA; numeros de varios sitios: --teste=pessoas conta)
var t; var p; var g: Pessoas
func correr(teste, op) -> void:
	t = teste; p = t.principal; g = p.pessoas; p.jogar(); p.transito.ligar(false)
	if op.size(): await call(op[0], op.slice(1)); return
	if OS.has_environment("SO"): await call(OS.get_environment("SO")); return
	for k in ["horas", "fechado", "rotinas", "lugares", "foge"]: print("-- ", k); await call(k)
func cafe(n: String) -> Vector3:
	for s in sitios(): if s[0] == n: return s[1]
	return Vector3.ZERO
func horas() -> void:
	var n := {}; var custo := 0.0; var mau := []; var parados := []; var vistos := 0
	for h in [3.0, 8.5, 13.0]:
		await vai(cafe("Docinho"), h); g.us = 0; g.np = 0
		for k in 12:
			await t.passos(60)
			for x in g.vivas:
				if x.est == Pessoas.PARADO and x.faz == Pessoas.DENTRO: parados.append(x.pos)
				if x.cad >= 0 or x.passa or x.d2 > 10000: continue
				vistos += 1; var q: Vector3 = x.pos + x.desv
				if not g._livre(q) or absf(g._solo(q) - q.y) > .35: mau.append("%s %s %.2f est %d faz %d ponto %d de %d livre %s" % [q.snappedf(.1), x.sitio.tipo if x.sitio else "rua", g._solo(q) - q.y, x.est, x.faz, x.ip, x.rota.c.size() if x.rota else 0, g._livre(q)])
		n[h] = g.vivas.size(); custo = maxf(custo, float(g.us) / g.np)
	var casas: Array = g._casas.values().filter(func(s): return s.pronto and not s.mau and s.parede); var novas: Array = casas.filter(func(s): return s.medida == Vector2(1.0, 2.1) and s.irma == null and g._portas_perto(Vector2(s.porta.x, s.porta.z), 6).size()); t.ok("entram pela porta que a casa ja tem", casas.size() >= 10 and novas.is_empty(), "%d casas, %d com porta a mais" % [casas.size(), novas.size()])
	t.ok("lojas com a entrada ja procurada", g._entradas.size() >= 120, g._entradas.size())
	t.ok("de madrugada ha muito menos gente do que de manha", n[3.0] * 2 < n[8.5] and n[8.5] >= 10, n); t.ok("ninguem dentro de paredes nem no ar", mau.size() <= vistos * .03, "%d de %d %s" % [mau.size(), vistos, mau.slice(0, 9)]); t.ok("ninguem parado sem nada para fazer", parados.is_empty(), parados.slice(0, 3)); t.ok("custa pouco ao processador", custo < 1500, "%.0f us por imagem" % custo); t.ok("nunca passa do limite", g.vivas.size() <= g.maximo, g.vivas.size())
func fechado() -> void:
	t.ok("horas certas", not Horarios.aberto("Docinho", 3) and Horarios.aberto("Docinho", 9) and Horarios.aberto("Jardim Bar", 1) and not Horarios.aberto("Ritual", 5)); await vai(cafe("Docinho"), 3.5); t.ok("cafe fechado, ninguem sentado", not g.vivas.any(func(x): return x.est == Pessoas.SENTA and x.sitio.tipo == "cafe"))
	p.esplanada._escolher(); t.ok("o jogador nao e servido com o cafe fechado", p.esplanada.fechado()); p.hora = 9.0; t.ok("e volta a ser as nove", not p.esplanada.fechado())
func _retrato() -> Dictionary:
	var d := {}; for k in g.cels: for i in g.cels[k].gente.size(): var x = g.cels[k].gente[i]; d[[k, i]] = [x.agenda.map(func(e): return [snappedf(e[0], .001), e[2]]), x.corpo, x.cor]
	return d
func rotinas() -> void:
	await vai(cafe("Docinho"), 9.0); await t.passos(900); var a := _retrato(); var c := g._cel(p.carro.global_position.x, p.carro.global_position.z); await vai(cafe("Ritual"), 9.0); await t.passos(400); t.ok("as pessoas de longe sao esquecidas", not g.cels.has(c)); await vai(cafe("Docinho"), 9.0); await t.passos(900); var b := _retrato()
	t.ok("quem volta encontra as mesmas pessoas com a mesma rotina", a.size() > 40 and a.keys().all(func(k): return not b.has(k) or b[k] == a[k]) and a.keys().filter(func(k): return b.has(k)).size() > 60, "%d %s" % [a.size(), a.keys().filter(func(k): return b.has(k) and b[k] != a[k]).slice(0, 3).map(func(k): return [k, a[k], b[k]])])
	var dia := 0; var total := 0
	for k in g.cels: for x in g.cels[k].gente: total += 1; dia += int(x.agenda.any(func(e): return e[1] != x.agenda[0][1]))
	t.ok("todos saem de casa e voltam", dia >= total * .97, "%d de %d" % [dia, total]); var x0 = null
	for x in g.vivas: if x.est == Pessoas.ANDA and x.sitio == null and x.rota and x.ip < x.rota.c.size() - 12: x0 = x; break
	t.ok("ha quem ande na rua", x0 != null)
	if x0: var q: Vector3 = x0.pos; await t.passos(600); var v: float = x0.pos.distance_to(q) / 5.0; t.ok("anda a passo de gente", v > .5 and v < 1.8, "%.2f m/s" % v)
func lugares() -> void:
	for n in ["Ritual", "Docinho", "Jardim Bar"]:
		var i: int = p.esplanada.sitios.map(func(s): return s.n).find(n); var cheio := 0; var livre := true
		for h in [8.6, 10.5, 13.3, 18.2]:
			await vai(cafe(n), h); await t.passos(500); var m := {}; for j in p.esplanada.sitios[i].cad.size(): var k: Vector2 = p.esplanada.sitios[i].cad[j].m; m[k] = m.get(k, false) or g.ocupada(i, j)
			livre = livre and m.values().has(false); cheio = maxi(cheio, g.vivas.filter(func(x): return x.cad >= 0 and x.est == Pessoas.SENTA and x.sitio.cad[x.cad].dele.x == i).size())
		t.ok("%s: ha clientes sentados e uma mesa livre para o jogador" % n, cheio > 0 and livre, cheio)
## o carro vai direito a quem anda na rua, a 30 km/h: tem de sair da frente
func foge() -> void:
	await vai(cafe("Docinho"), 9.0); await t.passos(200); var mal := 0; var n := 0; var c: Carro = p.carro
	for x in g.vivas.duplicate():
		if x.est == Pessoas.SENTA or n >= 6 or not x.vivo: continue
		g._ult = Vector3.INF; n += 1; var f: Vector3 = Vector3(-sin(x.ang), 0, -cos(x.ang)); c.freeze = true; var pior := 9.0
		for k in 300:
			var o: Vector3 = x.pos + f * (18 - k / 120.0 * 8.3); c.global_transform = Transform3D(Basis.looking_at(-f), Vector3(o.x, x.pos.y + .3, o.z)); c.linear_velocity = -f * 8.3; await t.passos(1); if not x.vivo: break
			var q: Vector3 = c.global_transform.affine_inverse() * (x.pos + x.desv); if absf(q.z) < 2.1: pior = minf(pior, absf(q.x))
		mal += int(pior < .9); print("      passou a %.2f m" % pior)
	t.ok("fogem do carro", n >= 3 and mal == 0, "%d de %d" % [mal, n]); c.freeze = false
func vai(q: Vector3, hora: float) -> void: var r: Dictionary = p.mundo.estrada_proxima(q, 60); q = r.p if r else q; await t._carregado(q); p.carro.repor(q + Vector3(0, .35, 0), atan2(-r.dir.x, -r.dir.z)); p.hora = hora; g.repovoar(); await t.passos(250)
func sitios() -> Array: var l := []; l.append_array(p.esplanada.sitios.map(func(s): return [s.n, s.o0])); return l
func conta(_op) -> void:
	var nomes := ["parado", "anda", "senta"]
	for s in sitios():
		if _op.size() and s[0] != _op[0]: continue
		for h in [8.5, 10.5, 13.0, 17.5, 21.2]:
			await vai(s[1], h); var n0: int = g.np; g.us = 0; var c := {}; await t.passos(200)
			for x in g.vivas: var k := "%s %s" % [nomes[x.est], "%s%s" % [x.sitio.tipo, x.faz if x.est == 0 else ""] if x.sitio else "rua"]; c[k] = c.get(k, 0) + 1
			print("%s %4.1f h  %d pessoas  %.0f us  %s" % [s[0], h, g.vivas.size(), float(g.us) / maxi(g.np - n0, 1), c])
			for k in g.cels: for s2 in g.cels[k].sitios: if s2.cad.size(): var d: Array = g.cels[k].gente.filter(func(x): return x.agenda[g._seg(x)][1] == s2 and x.agenda[g._seg(x)][2] >= 4); print("      %s: %d deviam estar sentados, %d a vista, %d sentados, mau %s" % [s2.nome, d.size(), d.filter(func(x): return x.vivo).size(), s2.cad.filter(func(c): return c.quem != null).size(), s2.mau])
		var tipos := {}; for k in g.cels: for s2 in g.cels[k].sitios: var q: Array = tipos.get_or_add(s2.tipo, [0, 0, 0, 0]); q[0] += 1; q[1] += int(s2.pronto); q[2] += int(s2.mau); q[3] += s2.cad.size()
		print("   sitios [total, vistos, maus, cadeiras]: ", tipos); var rm := 0; for r in g._rotas.values(): rm += int(r.mau)
		print("   rotas %d, mas %d; gente %d" % [g._rotas.size(), rm, g.cels.values().reduce(func(a, k): return a + k.gente.size(), 0)])
## fotos PASTA sitio hora [dist altura angulo]: com ecra, a olhar para o sitio. Com o nome de um tipo ("cafe") usa o sitio desse tipo mais perto
func fotos(op) -> void:
	t.ceu_simples(); var nome: String = op[1]; var h := float(op[2]); var o := Vector3.ZERO
	for s in sitios(): if s[0] == nome: o = s[1]
	if "," in nome: o = Vector3(float(nome.get_slice(",", 0)), 0, float(nome.get_slice(",", 1)))
	await vai(o, h); await t.passos(240); var v: Array = g.vivas.duplicate(); print("vivas ", v.size())
	if op.size() > 4 and op[4] == "porta":      # espera que alguem esteja a passar numa porta
		for n in 900:
			await t.passos(4); v = g.vivas.filter(func(z): return z.passa and z.passa.tem_porta and z.passa.abre > .7 and (not (op.size() > 5) or z.passa.tipo == op[5])); if v.size(): break
	p.set_process(false); p.set_physics_process(false); p.hud.visible = false; p.painel.visible = false; p.carro.freeze = true
	if op.size() > 4: v = v.filter(func(z): return (z.sitio.tipo if z.sitio else "rua") == op[4] or op[4] == "porta" or op[4] == "senta" and z.est == Pessoas.SENTA)
	for k in mini(int(op[3]) if op.size() > 3 else 3, v.size()):      # de frente para os grupos mais diferentes
		v.sort_custom(func(a, b): return v.filter(func(z): return z.pos.distance_to(a.pos) < 9).size() > v.filter(func(z): return z.pos.distance_to(b.pos) < 9).size()); var x = v[0]; var f := Vector3(-sin(x.ang), 0, -cos(x.ang)).rotated(Vector3.UP, .6); var q: Vector3 = x.pos + f * 6.5
		for a in [0.0, .8, -.8, 1.6, -1.6, 2.6]: var w: Vector3 = x.pos + f.rotated(Vector3.UP, a) * 6.5; w.y = g._solo(w); if absf(w.y - x.pos.y) < 1.5 and g._raio(w + Vector3.UP * 1.9, x.pos + Vector3.UP * 1.3).is_empty(): q = w; break
		p.cam.global_position = q + Vector3.UP * 1.9; p.cam.look_at(x.pos + Vector3.UP * .9); p.cam.fov = 60; p.amb.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; p.amb.environment.ambient_light_color = Color(.55, .62, .72); p.amb.environment.ambient_light_energy = .5 if h > 7 and h < 19 else .1; p.mundo.actualizar(p.cam.global_position, true); for z in g.vivas: z.d2 = z.pos.distance_squared_to(p.cam.global_position)
		g._desenha(); RenderingServer.render_loop_enabled = true; for n in 4: await t.get_tree().process_frame
		t.get_viewport().get_texture().get_image().save_png("%s/%s_%s_%s%d.png" % [op[0], nome.replace(" ", ""), op[2], op[4] if op.size() > 4 else "", k]); print("foto ", k, " ", x.sitio.tipo if x.sitio else "rua", " ", x.pos); RenderingServer.render_loop_enabled = false; v = v.filter(func(z): return z.pos.distance_to(x.pos) > 12)
		if v.is_empty(): break
## peso PASTA sitio hora: triangulos e chamadas de desenho com e sem pessoas, do mesmo ponto
func peso(op) -> void:
	await vai(cafe(op[1]), float(op[2])); await t.passos(240); p.set_process(false); p.set_physics_process(false); var r := {}; p.cam.global_position = p.carro.global_position + Vector3(0, 2.2, 0) + p.carro.global_transform.basis.z * 5; p.cam.look_at(p.carro.global_position + Vector3.UP); RenderingServer.render_loop_enabled = true
	for com in [true, false]:
		g.visible = com; for n in 2: await t.get_tree().process_frame
		r[com] = [RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME), RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME)]
	print("foto peso %d pessoas, com %s, sem %s (triangulos, chamadas)" % [g.vivas.size(), r[true], r[false]])
## portas: que portas usam as casas e lojas, e que lojas ficam sem entrada
func portas(_op) -> void:
	for n in ["Docinho", "Jardim Bar", "Ritual"]:
		var c := {}; var mas := []
		await vai(cafe(n), 8.6); await t.passos(1500)
		for s in g._casas.values() + g.cels.values().reduce(func(a, k): return a + k.sitios, []):
			if not s.pronto: continue
			var k: String = ("casa" if s.tipo == "casa" else "loja") + (" ma" if s.mau else " sem porta" if not s.parede else " porta do mapa" if s.medida != Vector2(1.0, 2.1) else " empregado" if s.empregado else " porta nova"); c[k] = c.get(k, 0) + 1
			if s.mau or k == "loja porta nova": mas.append("%s %s %s %s" % [k, s.nome, s.porta.round(), s.n.snappedf(.1)])
		print(n, " ", c, "\n   ", "\n   ".join(mas))
## lojas [parte de]: a entrada de todas as lojas do mapa. LOJA ma: fica sem pessoas
func lojas(op) -> void:
	var l := []; for k in g._sit: l.append_array(g._sit[k])
	l.sort_custom(func(a, b): return a[0].x < b[0].x); var c := {}; var d := l.size() * int(op[0]) / int(op[1]); var f := l.size() * (int(op[0]) + 1) / int(op[1]); g.ligar(false)
	for a in l.slice(d, f):
		var q := Vector3(a[0].x, a[0].y, a[0].z); var r: Dictionary = p.mundo.estrada_proxima(q, 60); p.carro.freeze = true; p.carro.global_position = (r.p if r else q) + Vector3(0, 1, 0); await t._carregado(p.carro.global_position); await t.passos(4)
		for n in 60:
			if g._mapa_pronto(q): break
			await t.passos(4)
		var s := Pessoas.Sitio.new(); s.nome = a[1]; s.tipo = a[2]; s.n = Vector3(sin(a[0].r), 0, cos(a[0].r)); s.porta = q; 
		if op.size() > 2: _procura(s, op[2]); continue
		g._ver_sitio(s); var k := "ma" if s.mau else "porta do mapa" if s.medida != Vector2(1.0, 2.1) else "empregado" if s.empregado else "porta nova"; c[k] = c.get(k, 0) + 1
		print("LOJA %s | %s %s %s pronto %s" % [k, s.nome, q.round(), g._portas_perto(Vector2(q.x, q.z), 9).size(), g._mapa_pronto(q)])
	if op.size() > 2: FileAccess.open(op[2], FileAccess.WRITE).store_string(JSON.stringify(_feitas))
	print("LOJA total ", c)
## entradas: com um ficheiro no fim, "lojas 0 3 /tmp/e0.json" procura a porta de cada loja e o caminho ate a rua numa grelha de 40 cm. Juntar os ficheiros em jogo/pessoas/entradas.json (tools/juntar_entradas.py)
var _feitas := {}
const G := .4
func _procura(s, _f: String) -> void:
	var pts := []; var q: Vector3 = s.porta; var pl := Vector2(q.x, q.z)
	for a in g._portas_perto(pl, 12): if a[1].dot(s.n) > .5: pts.append([a[0] + a[1] * .45, a[1], a[2], a[3], a[0].distance_to(q) * .5])
	var l: Vector3 = s.n.cross(Vector3.UP)
	for d in [0.0, 1.5, -1.5, 3.0, -3.0, 5.0, -5.0]:      # parede por baixo do letreiro
		for fora in [1.6, 3.5]:
			var a: Vector3 = q + l * d + s.n * fora; a.y = maxf(p.mundo.altura(a.x, a.z), q.y - 4.5); a.y = g._solo(a); var h: Dictionary = g._raio(a + Vector3.UP * 1.1, a + Vector3.UP * 1.1 - s.n * (fora + 5)); var h2: Dictionary = g._raio(a + Vector3.UP * 1.8, a + Vector3.UP * 1.8 - s.n * (fora + 5))
			if h and h2 and absf(h.normal.y) < .2 and h.position.distance_to(h2.position) < .9: var n2: Vector3 = Pessoas._plano(h.normal) * (1.0 if h.normal.dot(s.n) > 0 else -1.0); pts.append([Vector3(h.position.x, a.y, h.position.z) + n2 * .44, n2, 1.0, 2.1, 3.0 + absf(d)]); break
	for a in g._portas_perto(pl, 15): if a[1].dot(s.n) <= .5: pts.append([a[0] + a[1] * .45, a[1], a[2], a[3], 9.0 + a[0].distance_to(q)])      # letreiro num poste: a porta mais perto
	pts.sort_custom(func(a, b): return a[4] < b[4])
	for c in pts:
		var f: Vector3 = c[0]; f.y = maxf(f.y, p.mundo.altura(f.x, f.z)); f.y = g._solo(f); if absf(f.y - c[0].y) > .7 or not g._livre(f): continue
		var cam := _caminho(f, c[1]); if cam.is_empty(): continue
		var v := [f.x, f.y, f.z, c[1].x, c[1].z, c[2], c[3]]; for z in cam: v.append_array([z.x, z.y, z.z])
		_feitas[g._chave(s)] = v.map(func(x): return snappedf(x, .001)); print("LOJA feita | %s %s, %d pontos" % [s.nome, q.round(), cam.size()]); return
	print("LOJA sem caminho | %s %s %d portas" % [s.nome, q.round(), pts.size()])
func _caminho(f: Vector3, n: Vector3) -> PackedVector3Array:
	var ini := f + n * .5; ini.y = g._solo(ini); var r := PackedVector3Array(); if not g._reto(f, ini): return r
	var z := Vector2i.ZERO; var y := {z: ini.y}; var custo := {z: 0.0}; var veio := {}; var feito := {}; var aberto := [z]; var nn := 0
	while aberto.size() and nn < 5000:
		nn += 1; var m := 0; for i in aberto.size(): if custo[aberto[i]] < custo[aberto[m]]: m = i
		var k: Vector2i = aberto[m]; aberto.remove_at(m); feito[k] = true; var o := ini + Vector3(k.x * G, 0, k.y * G); o.y = y[k]; var e: Dictionary = g.rede.perto(o, 1)
		if e.size() and absf(e.p.y - o.y) < 1.5 and Vector2(e.p.x - o.x, e.p.z - o.z).length() < float(p.mundo.estradas[e.i].w) * .5 + .8:      # chegou a berma
			var l := [o]
			while veio.has(k): k = veio[k]; var w := ini + Vector3(k.x * G, 0, k.y * G); w.y = y[k]; l.append(w)
			l.reverse(); var i := 0; r.append(l[0])
			while i < l.size() - 1:
				var j := l.size() - 1
				while j > i + 1 and not g._reto(l[i], l[j]): j -= 1
				r.append(l[j]); i = j
			return r
		for d in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1), Vector2i(1, 1), Vector2i(1, -1), Vector2i(-1, 1), Vector2i(-1, -1)]:
			var b: Vector2i = k + d; if feito.has(b) or b.length() * G > 45: continue
			var c: float = custo[k] + d.length(); if custo.get(b, 1e9) <= c: continue
			if not y.has(b):
				var w := ini + Vector3(b.x * G, 0, b.y * G); w.y = o.y; w.y = g._solo(w); if not g._livre(w): feito[b] = true; continue
				y[b] = w.y
			if absf(y[b] - o.y) > .34: continue
			custo[b] = c; veio[b] = k; if b not in aberto: aberto.append(b)
	return r
