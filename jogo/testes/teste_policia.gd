extends RefCounted
## Multas e radares. --teste=policia lista|radar|vermelho|isento|gravar|imagens   (sem nada: tudo menos as imagens)
var t; var p; var po: Policia; var tr: Trabalhos
func correr(teste, op) -> void:
	t = teste; p = t.principal; po = p.policia; tr = p.trab; p.jogar(); tr.dinheiro = 5000; p.d.multas = true; po.aplicar()
	if p.d.transito == 0: p.transito.ligar(false)
	for k in (["lista", "radar", "vermelho", "isento", "gravar"] if op.is_empty() else Array(op)): print("-- ", k); await call(k)
func _livre(q: Vector3, nome: String) -> void:
	await t._carregado(q); var s := PhysicsShapeQueryParameters3D.new(); var f := CapsuleShape3D.new(); f.radius = .22; f.height = 2.4; s.shape = f; s.transform.origin = q + Vector3(0, 1.75, 0); s.exclude = po.get_children().map(func(c): return c.get_rid())
	var h: Array = p.get_world_3d().direct_space_state.intersect_shape(s, 4); var pior := 99.0; var de := ""
	for e in p.mundo.estradas:
		if e.c == "track" or Vector2(e.p[0][0] - q.x, e.p[0][2] - q.z).length() > 2600: continue
		for i in e.p.size() - 1:
			var c := Geometry2D.get_closest_point_to_segment(Vector2(q.x, q.z), Vector2(e.p[i][0], e.p[i][2]), Vector2(e.p[i + 1][0], e.p[i + 1][2])); var d := c.distance_to(Vector2(q.x, q.z)) - float(e.w) * .5; if d < pior: pior = d; de = e.n
	t.ok(nome + " sem nada em cima e fora da estrada", h.is_empty() and pior > .3, "%s a %.1f m do alcatrao de %s, toca em %s" % [q.round(), pior, de, h.map(func(x): return x.collider.name)])
func _ve(de: Vector3, q: Vector3, nome: String) -> void:      # quem conduz ve a placa a 45 m?
	var r := PhysicsRayQueryParameters3D.create(de + Vector3(0, 1.3, 0), q + Vector3(0, 2.7, 0)); r.exclude = [p.carro.get_rid()] + po.get_children().map(func(c): return c.get_rid()); var h: Dictionary = p.get_world_3d().direct_space_state.intersect_ray(r); t.ok(nome + " ve-se da estrada", h.is_empty(), "" if h.is_empty() else str(h.collider.name))
func lista() -> void:
	t.ok("radares todos colocados", po.radares.size() == Policia.SITIOS.size())
	for r in po.radares:
		print("   ", r.nome, " ", r.p.round(), " largura ", r.w, " limite ", r.lim); t.ok("limite igual ao da placa", r.lim == 50); await _livre(r.poste, "radar " + r.nome)
		for i in 2:
			var s := 1.0 if i == 0 else -1.0; var d: float = (r.p - r.placas[i]).dot(r.dir) * s; t.ok("placa antes do radar", d > 60, "%.0f m" % d); await _livre(r.placas[i], "placa " + r.nome)
			var e: Dictionary = p.mundo.estradas[p.mundo.estrada_proxima(r.p).i]; var a := Policia._ao_longo(po._seguida(p.mundo.estrada_proxima(r.p).i), r.p, -s * (Policia.AVISO + 40), r.dir); var o: Vector3 = a[0] + (a[1] * s).cross(Vector3.UP).normalized() * r.w * .25; _ve(o, r.placas[i], "placa")
		t.ok("longe de semaforos", p.semaforos.sinais.all(func(x): return x.linha.distance_to(r.p) > 120))
		t.ok("longe do inicio das provas", tr.provas.all(func(m): return m.paragens[0].p.distance_to(r.poste) > 25))
func _passa(q: Vector3, dir: Vector3, lado: float, kmh: float, antes := 25.0, seg := 0.0) -> int:
	var d := dir.normalized(); var o := q - d * antes + d.cross(Vector3.UP) * lado; o.y = p.mundo.altura(o.x, o.z) + .3; await t._carregado(o); p.carro.repor(o, atan2(-d.x, -d.z)); p.carro.reparar(); await t.passos(40); p.carro.linear_velocity = d * kmh / 3.6; var n := po.n
	for i in int((seg if seg > 0 else (antes + 12) / maxf(kmh / 3.6, 1)) * 120):      # velocidade certa, sem o travao do motor
		var y: float = p.carro.linear_velocity.y; p.carro.linear_velocity = d * kmh / 3.6 + Vector3(0, y, 0); await t.passos(1)
	return po.n - n
func radar() -> void:
	po.folga = 0
	for r in po.radares:
		for s in [1.0, -1.0]:
			var g: int = tr.dinheiro; var k: int = await _passa(r.p, r.dir * s, r.w * .25, 80); t.ok("%s a 80: uma multa" % r.nome, k == 1 and tr.dinheiro == g - 60, "%d multas, %d euros" % [k, g - tr.dinheiro]); po.radares.map(func(x): x.espera = 0)
	var r: Policia.Radar = po.radares[0]
	for q in [[48, 0], [53, 0], [66, 30], [105, 120], [130, 200]]: var g: int = tr.dinheiro; r.espera = 0; await _passa(r.p, r.dir, r.w * .25, q[0], 14); t.ok("a %d km/h" % q[0], g - tr.dinheiro == q[1], "%d euros" % (g - tr.dinheiro))
	r.espera = 0; var e: Dictionary = p.mundo.estradas[p.mundo.estrada_proxima(r.p).i]; var pt := Policia._ao_longo(po._seguida(p.mundo.estrada_proxima(r.p).i), r.p, -55, r.dir); await _passa(pt[0], pt[1], r.w * .25, 60, 0, .3);      # pela estrada, que ali faz curva
	t.ok("aviso de radar em frente", po.perto.size() and po.perto.d > 20 and po.perto.d < 60, str(po.perto)); r.espera = 0; await t.passos(300)
	tr.dinheiro = 25; r.espera = 0; var k: int = await _passa(r.p, r.dir, r.w * .25, 80); t.ok("com pouco dinheiro nao fica negativo", k == 1 and tr.dinheiro == 0, tr.dinheiro); tr.dinheiro = 5000
	r.espera = 0; var n := po.n; p.carro.repor(r.p - r.dir * 60, 0); await t.passos(5); p.carro.repor(r.p + r.dir * 60, 0); p.carro.linear_velocity = r.dir * 25; await t.passos(30); t.ok("ser reposto do outro lado nao multa", po.n == n)
func _ate(s: Semaforos.Sinal, e: int, folga: float) -> void:      # avanca os tempos ate o sinal ter acabado de mudar para 'e'
	while p.semaforos._estado(s) == e: p.semaforos.passo(.1)
	while p.semaforos._estado(s) != e: p.semaforos.passo(.1)
	p.semaforos.passo(folga)
func vermelho() -> void:
	po.folga = 0; await t.passos(10)
	for s in p.semaforos.sinais:
		_ate(s, Semaforos.VERMELHO, .3); var g: int = tr.dinheiro; var k: int = await _passa(s.linha, s.dir, 0, 40, 14); t.ok("vermelho em %s" % s.linha.round(), k == 1 and g - tr.dinheiro == Policia.VERMELHO, "%d multas" % k)
		_ate(s, Semaforos.VERDE, .3); k = await _passa(s.linha, s.dir, 0, 40, 14); t.ok("verde nao multa", k == 0, k)
	var s: Semaforos.Sinal = p.semaforos.sinais[0]; _ate(s, Semaforos.AMARELO, .1); var k: int = await _passa(s.linha, s.dir, 0, 45, 14); t.ok("amarelo nao multa", k == 0, k)
	_ate(s, Semaforos.VERMELHO, .3); k = await _passa(s.linha, -s.dir, s.meia * 2, 40, 14); t.ok("quem vem do outro lado nao e multado", k == 0, k)
	_ate(s, Semaforos.VERMELHO, .3); var n := po.n; var o: Vector3 = s.linha - s.dir * 1.2; o.y = p.mundo.altura(o.x, o.z) + .3; p.carro.repor(s.linha - s.dir * 6 + Vector3(0, .3, 0), atan2(-s.dir.x, -s.dir.z)); await t.passos(60); p.carro.linear_velocity = s.dir * 3.0; p.carro.alvo_trav = 0
	for i in 400: await t.passos(1); if (p.carro.global_position - s.linha).dot(s.dir) > -1.4: p.carro.linear_velocity = Vector3.ZERO
	while p.semaforos._estado(s) == Semaforos.VERMELHO: await t.passos(10); if (p.carro.global_position - s.linha).dot(s.dir) > -1.4: p.carro.linear_velocity = Vector3.ZERO
	p.carro.linear_velocity = s.dir * 8; await t.passos(240); t.ok("parar em cima da linha e arrancar no verde nao multa", po.n == n, po.n - n)
func isento() -> void:
	var r: Policia.Radar = po.radares[0]; po.folga = 0; r.espera = 0
	var m: Dictionary = tr.provas.filter(func(x): return x.t == "contra")[0]; tr.ativo = m; var k: int = await _passa(r.p, r.dir, r.w * .25, 80); t.ok("sem multa numa prova", k == 0 and po.perto.is_empty()); tr.ativo = {}
	r.espera = 0; k = await _passa(r.p, r.dir, r.w * .25, 80); t.ok("folga logo a seguir a prova", k == 0, "%.1f s" % po.folga); await t.passos(800); r.espera = 0; k = await _passa(r.p, r.dir, r.w * .25, 80); t.ok("depois volta a multar", k == 1)
	var f: Array = tr.missoes.lista.filter(func(x): return x.t == "fuga"); if f.size(): tr.ativo = f[0]; t.ok("isento na fuga", po.isento()); tr.ativo = {}
	var tx: Array = tr.lista.filter(func(x): return x.t == "taxi"); if tx.size(): tr.ativo = tx[0]; tr.etapa = 1; t.ok("num trabalho ha multas", not po.isento()); tr.ativo = {}
	p.d.multas = false; po.aplicar(); r.espera = 0; k = await _passa(r.p, r.dir, r.w * .25, 90); var s: Semaforos.Sinal = p.semaforos.sinais[0]; _ate(s, Semaforos.VERMELHO, .3); k += await _passa(s.linha, s.dir, 0, 40, 14); t.ok("desligado: nem multa nem radar na rua", k == 0 and not po.visible and po.get_child(0).collision_layer == 0 and po.perto.is_empty()); p.d.multas = true; po.aplicar(); t.ok("ligado outra vez", po.visible and po.get_child(0).collision_layer == 2)
func gravar() -> void:
	po.n = 3; po.total = 180; tr.dinheiro = 444; var j: Dictionary = JSON.parse_string(JSON.stringify(tr.guardar())); po.n = 0; po.total = 0; tr.ler(j); t.ok("multas gravadas", po.n == 3 and po.total == 180 and tr.dinheiro == 444); j.erase("multas"); tr.ler(j); t.ok("jogo da 0.12 abre", po.n == 0 and tr.dinheiro == 444)
func _foto(n: String) -> void:
	await t._carregado(p.carro.global_position); RenderingServer.render_loop_enabled = true; for i in 5: await t.get_tree().process_frame
	await RenderingServer.frame_post_draw; t.get_viewport().get_texture().get_image().save_jpg("/tmp/policia_%s.jpg" % n, .9); print("imagem ", n); RenderingServer.render_loop_enabled = false
func _olhar(de: Vector3, a: Vector3) -> void: p.set_process(false); p.cam.global_position = de; p.cam.look_at(a); p.cam.fov = 50; p._ceu()
func imagens() -> void:
	p.hora = 11.0; p.hud.visible = true; tr.dinheiro = 2400
	for i in po.radares.size():
		var r: Policia.Radar = po.radares[i]; var e: Dictionary = p.mundo.estradas[p.mundo.estrada_proxima(r.p).i]; var a := Policia._ao_longo(po._seguida(p.mundo.estrada_proxima(r.p).i), r.p, -Policia.AVISO - 16, r.dir); var d: Vector3 = a[1]; p.carro.repor(a[0] + d.cross(Vector3.UP) * r.w * .25 + Vector3(0, .3, 0), atan2(-d.x, -d.z)); await t.passos(40); await _foto("placa_%d" % i)
		a = Policia._ao_longo(e.p, r.p, -17, r.dir); d = a[1]; p.carro.repor(a[0] + d.cross(Vector3.UP) * r.w * .25 + Vector3(0, .3, 0), atan2(-d.x, -d.z)); await t.passos(40)
		if i == 0: p.carro.linear_velocity = d * 3; await t.passos(20); po.multar(60, "Excesso de velocidade", "78 km/h, o limite é 50"); p.painel.clarao = 0
		await _foto("radar_%d" % i)
func mapa() -> void: p.hora = 11.0; p.abrir_mapa(true); p.mapa.zoom = .3; p.mapa.centro = Vector2(-900, 300); await _foto("mapa")
func definicoes() -> void: p.pausa(); p.menus.mostrar("def"); await _foto("definicoes")
func noite() -> void:
	p.hora = 22.5; var r: Policia.Radar = po.radares[0]; var e: Dictionary = p.mundo.estradas[p.mundo.estrada_proxima(r.p).i]; var a := Policia._ao_longo(po._seguida(p.mundo.estrada_proxima(r.p).i), r.p, -Policia.AVISO - 16, r.dir); var d: Vector3 = a[1]; p.carro.luz = 1; p.carro.repor(a[0] + d.cross(Vector3.UP) * r.w * .25 + Vector3(0, .3, 0), atan2(-d.x, -d.z)); await t.passos(40); await _foto("noite")
## com ecra e AQUECE=1: ver radar e placa pela primeira vez nao pode obrigar a preparar materiais
func preparados() -> void:
	p.hora = 11.0; var r: Policia.Radar = po.radares[0]; po.visible = false; var maus := 0
	for q in [r.poste, r.placas[0]]:
		po.visible = false; RenderingServer.render_loop_enabled = false; p.carro.repor(r.p - r.dir * 60 + Vector3(0, .3, 0), 0); await t._carregado(q); _olhar(q + (r.p - q).normalized() * 3 - r.dir * 7 + Vector3.UP * 1.8, q + Vector3.UP * 2.2); RenderingServer.render_loop_enabled = true
		for i in 5: await t.get_tree().process_frame
		var a: Array = t._prep(); po.visible = true
		for i in 4: await t.get_tree().process_frame
		var b: Array = t._prep(); print("   preparou ", range(5).map(func(i): return b[i] - a[i])); maus += b[3] - a[3]
	t.ok("radares sem nada por preparar", maus == 0, maus)
