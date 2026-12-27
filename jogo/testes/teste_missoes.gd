extends RefCounted
## Testes das missoes: godot --headless --path jogo --fixed-fps 120 -- --teste=missoes [lista|mario|reboque|teste|raro|encontro|fuga|corrida|gravar|perto]
var t; var p; var tr: Trabalhos; var ms: Missoes; var voltas := 0
func correr(teste, op: PackedStringArray) -> void:
	Engine.max_physics_steps_per_frame = 60; t = teste; p = t.principal; tr = p.trab; ms = tr.missoes; p.jogar(); p.hora = 10.0
	for q in (op if op.size() else PackedStringArray(["lista", "mario", "reboque", "teste", "raro", "encontro", "fuga", "corrida", "gravar"])): await call(q)
func _ir(o: Vector3, d := Vector3.ZERO) -> void:
	var c: Carro = p.carro; if d == Vector3.ZERO: d = tr.rede.perto(o).get("dir", Vector3.FORWARD)
	c.alvo_trav = 1; c.alvo_acel = 0; c.repor(o + Vector3(0, .3, 0), atan2(-d.x, -d.z)); await t._carregado(o); await t.passos(60)
func _m(tipo: String) -> Dictionary: return ms.lista.filter(func(m): return m.t == tipo)[0]
## conduz ate ao destino atual pelo percurso do GPS, com a fisica verdadeira, e para la. Devolve os segundos.
func _conduz(per: float, vmax := 25.0, cada := Callable()) -> float:
	var c: Carro = p.carro; var rt := tr.rede.tracar(c.global_position, tr.destino); var prc := CarroIA.medir(rt, 5.0, PackedFloat32Array([vmax]), 3.0); var d0: Vector3 = (prc.pts[2] - prc.pts[0]).normalized(); var s := 0.0; var n := 0; if d0.dot(-c.global_transform.basis.z) < .5: c.repor(prc.pts[0] + Vector3(0, .3, 0), atan2(-d0.x, -d0.z)); await t.passos(60)      # o piloto nao sabe inverter a marcha
	var par := 0; var e := tr.etapa; var id: String = tr.ativo.get("id", "")
	while tr.ativo.get("id", "") == id and tr.etapa == e and n < 120 * 500:
		s = t._piloto(c, prc, s, per); var falta: float = prc.acum[-1] - s; if falta < 45: c.alvo_acel = minf(c.alvo_acel, .5) if c.vel < sqrt(maxf(falta - 3, 0) * 5) else 0.0; c.alvo_trav = 1.0 if falta < 4 else clampf((c.vel - sqrt(maxf(falta - 3, 0) * 5)) * .5, 0, 1)
		await t.passos(1); n += 1; if not is_instance_valid(c): break
		if cada.is_valid(): cada.call()
		par = par + 1 if absf(c.vel) < .5 and falta > 6 else 0
		if par > 300:      # encravado num muro: repoe no percurso, como a tecla R
			par = 0; voltas += 1; var i: int = clampi(prc.acum.bsearch(s), 0, prc.pts.size() - 2); var u: Vector3 = (prc.pts[i + 1] - prc.pts[i]).normalized(); c.repor(prc.pts[i] + Vector3(0, .35, 0), atan2(-u.x, -u.z))
		if OS.has_environment("TRACO") and n % 600 == 0: print("   T %d s %.0f/%.0f em %s vel %.1f acel %.2f trav %.2f dir %.2f mud %d toca %s" % [n / 120, s, prc.acum[-1], c.global_position.round(), c.vel, c.alvo_acel, c.alvo_trav, c.alvo_dir, c.mudanca, c.get_colliding_bodies()])
	c = p.carro; c.alvo_acel = 0; c.alvo_trav = 1; return n / 120.0

func so_garagem() -> void: tr.dinheiro = 1000; p.gar.garagens = ["vm", "fagilde"]; await _garagem_de_noite()
func garagens() -> void:
	for g in ms.garagens: t.ok("%s longe das provas e dos postos" % g.titulo, (tr.provas + tr.servicos).all(func(m): return m.paragens[0].p.distance_to(g.paragens[0].p) > 24), g.paragens[0])
func lista() -> void:
	garagens()
	var falta := {}; var soma := 0
	for d in range(1, 31):
		tr.dia = d; tr.novo_dia(); var u := Time.get_ticks_usec(); ms.novo_dia(); soma += Time.get_ticks_usec() - u
		for k in Missoes.TIPOS: if not ms.lista.any(func(m): return m.t == k): falta[k] = falta.get(k, 0) + 1
	print("   missoes de um dia: %.0f ms" % (soma / 30000.0)); t.ok("30 dias com todas as missoes", falta.is_empty(), falta); tr.dia = 1; tr.novo_dia(); ms.novo_dia()
	for m in ms.lista: print("   %s | %s | %.1f km, %d s, %d €" % [m.titulo, " > ".join(PackedStringArray(m.paragens.map(func(q): return q.nome))), m.dist / 1000, m.tempo, m.pag])
	t.ok("os quatro desafios tem percurso", ms.destinos.size() == 4, ms.destinos.keys().map(func(k): return "%s %.1f km" % [k, Rede.comprimento(ms.destinos[k]) / 1000])); t.ok("garagens numa rua", ms.garagens.size() == 4)
	p.hora = 10.0; t.ok("de dia so missoes de dia", tr.marcas().all(func(m): return not m.t in Missoes.DE_NOITE)); p.hora = 23.0; t.ok("a noite so missoes da noite", tr.marcas().filter(func(m): return m.t in Missoes.DE_NOITE).size() == 3 and not tr.marcas().any(func(m): return m.t in ["mario", "teste", "reboque"])); p.hora = 10.0
func mario(de := 0) -> void:
	ms.etapa_mario = de; p.gar.garagens = []; ms.novo_dia(); p.hora = 9.0
	for k in range(ms.etapa_mario, 3):
		var m := _m("mario"); await _ir(m.paragens[0].p); tr.aceitar(); t.ok("abre a conversa %d" % (k + 1), p.menus.visible and p.menus.atual == "mario" and not p.jogando); await t.passos(3); var b: Array = p.menus.coluna.get_children().filter(func(q): return q is Button and q.text == "Aceitar"); b[0].pressed.emit(); t.ok("servico %d comeca" % (k + 1), p.jogando and tr.ativo.get("t") == "mario"); var d0 := tr.dinheiro; var seg := 0.0
		while tr.ativo.size(): var e := tr.etapa; seg += await _conduz(.72); if tr.ativo.size() and tr.etapa == e: break
		t.ok("servico %d do Mario" % (k + 1), ms.etapa_mario == k + 1 and tr.dinheiro > d0, "%.0f s de %.0f, +%d €, brusco %.1f, %s" % [seg, m.tempo, tr.dinheiro - d0, ms.brusco, tr.resultado.get("titulo")]); tr.resultado = {}
	t.ok("primeira garagem ganha", p.gar.garagens == ["vm"] and p.gar.lugares() == p.gar.base + 2); var x := _m("mario"); print("   hora %.1f" % p.hora); p.hora = 10.0; await _ir(x.paragens[0].p); tr.dinheiro = 10000; tr.aceitar(); await t.passos(3); t.ok("loja de garagens", p.menus.atual == "mario" and p.menus.visible); p.menus._garagem_nova("fagilde"); p.menus._garagem_nova("giao"); t.ok("compra uma e nao chega para a outra", p.gar.garagens == ["vm", "fagilde"] and tr.dinheiro == 1000, tr.dinheiro); p.menus.voltar(); t.ok("sair volta ao jogo", p.jogando and not p.menus.visible)
	await _garagem_de_noite(); return
func _garagem_de_noite() -> void:
	p.hora = 23.0; p.carro.dano = .3; await _ir(ms.garagens[2].paragens[0].p); var pt := tr.perto(); tr.aceitar(); t.ok("garagem abre e nao repara", pt.get("t") == "garagem" and p.carro.dano > .29 and tr.dinheiro == 1000 and p.menus.atual == "garagem", pt.get("titulo")); p.menus.voltar(); t.ok("sair da garagem", p.jogando)
	var meus: Dictionary = p.gar.meus; p.gar.meus = {vale = p.gar._novo()}; p.gar.garagens = []; p.gar.base = 3; p.gar.xp = 99999; var n := 0; for f in Garagem.CARROS: if p.gar.comprar_carro(f.id, 999999) >= 0: n += 1
	t.ok("sem garagem ha 3 lugares", n == 2 and p.gar.razao.begins_with("Não tens lugar"), n); p.gar.garagens = ["vm", "fagilde", "giao"]; for f in Garagem.CARROS: p.gar.comprar_carro(f.id, 999999)
	t.ok("com as tres cabem todos", p.gar.meus.size() == Garagem.CARROS.size()); p.gar.meus = meus; p.gar.atual = meus.keys()[0]; p.atualizar_carro()
func reboque() -> void:
	p.hora = 10.0; var m := _m("reboque"); await _ir(m.paragens[0].p, m.dir); await t.passos(80); t.ok("carro avariado a vista", ms.avariado != null); tr.aceitar(); t.ok("engatado", tr.ativo.get("t") == "reboque" and ms.avariado.carro == p.carro); var d := [99.0, 0.0, 0.0, 0.0]; var c: Carro = p.carro; var fundo := [0.0]
	var seg := await _conduz(.8, 15.0, func():
		if ms.avariado == null: return
		var g: Vector3 = c.global_position + c.global_transform.basis.z * 2.2 - ms.avariado.global_position; g.y = 0; d[0] = minf(d[0], g.length()); d[1] = maxf(d[1], g.length()); d[2] = maxf(d[2], c.vel * 3.6); d[3] = maxf(d[3], rad_to_deg(c.global_transform.basis.z.angle_to(ms.avariado.global_transform.basis.z))))
	t.ok("reboque entregue", tr.resultado.get("total", 0) > 0 and ms.avariado == null, "%.1f km em %.0f s de %.0f, corda %.2f a %.2f m, angulo max %.0f, ate %.0f km/h, +%s €" % [m.dist / 1000, seg, m.tempo, d[0], d[1], d[3], d[2], tr.resultado.get("total")]); tr.resultado = {}; ms.feitas = []; ms.novo_dia()
	m = _m("reboque"); await _ir(m.paragens[0].p, m.dir); tr.aceitar(); tr.ativo.tempo = 900.0; tr.resta = 900.0
	for k in 1800:
		if tr.ativo.is_empty(): break
		if k % 60 == 0: c.repor(m.paragens[0].p + Vector3(0, .3, 0), atan2(-m.dir.x, -m.dir.z))
		c.linear_velocity = -c.global_transform.basis.z * 24; await t.passos(1)
	t.ok("depressa demais a corda parte", tr.resultado.get("titulo") == "A corda partiu" and ms.avariado == null, tr.resultado.get("titulo")); tr.resultado = {}; ms.feitas = []; ms.novo_dia()
	m = _m("reboque"); await _ir(m.paragens[0].p, m.dir); tr.aceitar(); await t.passos(20); c.mudanca = -1; c.alvo_trav = 0; c.alvo_acel = .5; c.alvo_dir = .4; await t.passos(700); var g2: Vector3 = ms.avariado.global_position - c.global_position; t.ok("aguenta marcha atras", is_finite(g2.x) and g2.length() < 8, "%.1f m" % g2.length()); c.mudanca = 1; c.alvo_dir = 0; tr.desistir(); t.ok("desistir tira o reboque", tr.ativo.is_empty() and ms.avariado == null)
func teste() -> void:
	p.hora = 10.0; tr.resultado = {}; var c: Carro = p.carro; c.comb = 21.5; c.dano = .031; c.zonas = [.05, 0.0, .02, 0.0]; var meu: String = p.gar.atual; var m := _m("teste"); await _ir(m.paragens[0].p); tr.aceitar(); await t.passos(60); c = p.carro
	t.ok("carro emprestado", p.gar.atual == m.carro and c.dano == 0 and p.gar.emprestado.size() > 0 and p.gar.guardar().atual == meu, m.titulo); var e: Dictionary = ms.estado_carro(); t.ok("grava-se o carro do jogador", absf(e.comb - 21.5) < .01 and is_equal_approx(e.dano, .031), "%.4f L, dano %.4f" % [e.comb, e.dano]); var seg := 0.0
	while tr.ativo.size(): var et := tr.etapa; seg += await _conduz(.75); if tr.ativo.size() and tr.etapa == et: break
	c = p.carro; t.ok("teste de carro entregue", tr.resultado.get("total", 0) > 0 and tr.ativo.is_empty(), "%.1f km em %.0f s de %.0f, %d toques, %d voltas, %s" % [m.dist / 1000, seg, m.tempo, ms.toques, voltas, tr.resultado]); t.ok("o carro do jogador volta como estava", p.gar.atual == meu and p.gar.emprestado.is_empty() and absf(c.comb - 21.5) < .2 and absf(c.dano - .031) < .001, "%.1f L, dano %.3f" % [c.comb, c.dano]); tr.resultado = {}; ms.feitas = []; ms.novo_dia()
	m = _m("teste"); await _ir(m.paragens[0].p); tr.aceitar(); await t.passos(10); tr.dinheiro = 5000; p.carro.bater(Vector3(0, .5, -2), Vector3(0, 0, 1), 9.0); await t.passos(10); t.ok("estragar o carro acaba o teste", tr.resultado.get("titulo") == "Carro estragado" and p.gar.atual == meu and tr.dinheiro < 5000, tr.dinheiro); tr.resultado = {}
func raro() -> void:
	p.hora = 23.0; tr.resultado = {}; var meu: String = p.gar.atual; var m := _m("raro"); await _ir(m.paragens[0].p); tr.aceitar(); await t.passos(60); var d0 := tr.dinheiro; var seg := await _conduz(.9, 32.0); var tq := ms.toques
	t.ok("carro raro entregue", tr.resultado.get("total", 0) > 0 and p.gar.atual == meu, "%s, %.1f km em %.0f s de %.0f, %d toques, +%d €" % [m.titulo, m.dist / 1000, seg, m.tempo, tq, tr.dinheiro - d0]); tr.resultado = {}; ms.feitas = []; ms.novo_dia()
	m = _m("raro"); await _ir(m.paragens[0].p); tr.aceitar(); await t.passos(10); for k in 2: p.carro.bater(Vector3(0, .5, -2), Vector3(0, 0, 1), 2.0); await t.passos(5)
	await _ir(m.paragens[1].p); await t.passos(30); t.ok("dois toques custam 30%", tr.resultado.get("total") == int(m.pag) - int(m.pag * .3), "%s de %d" % [tr.resultado.get("total"), m.pag]); tr.resultado = {}
func encontro() -> void:
	p.hora = 23.0; tr.resultado = {}; var m := _m("encontro"); await _ir(m.paragens[0].p, Vector3(-1, 0, 0)); await t.passos(120); t.ok("quatro carros no encontro", ms.carros_enc.size() == 4, ms.carros_enc.map(func(b): return "%.1f m" % b.global_position.distance_to(p.carro.global_position)))
	tr.aceitar(); t.ok("abre o encontro", p.menus.visible and p.menus.atual == "encontro"); tr.dinheiro = 300; p.menus.aposta = 3; p.menus.mostrar("encontro"); t.ok("aposta nunca passa do dinheiro", Missoes.APOSTAS[p.menus.aposta] == 250, Missoes.APOSTAS[p.menus.aposta]); p.menus.voltar(); ms.perseguicao.forcar = 1; tr.dinheiro = 5000
	for d in Missoes.DONOS:
		var d0 := tr.dinheiro; var v0 := int(ms.vencidos.get(d.id, 0)); p.carro.reparar(); p.carro.comb = 40; var ganho := 750 if ms.tema() == 0 else 500; ms.desafiar(d, 500); var q := await _corre()
		var g: bool = tr.resultado.get("titulo") == "Ganhaste a aposta"; t.ok("desafio " + d.n, tr.dinheiro == d0 + (ganho if g else -500) and int(ms.vencidos.get(d.id, 0)) == v0 + int(g), "%s em %.0f s (%d voltas a estrada), dinheiro %d" % [tr.resultado.get("titulo"), q[0], q[1], tr.dinheiro]); tr.resultado = {}
	ms.perseguicao.forcar = -1; tr.dinheiro = 50; t.ok("sem dinheiro nao ha desafio", not ms.desafiar(Missoes.DONOS[0], 100) and tr.ativo.is_empty()); await _ir(tr.provas[0].paragens[0].p); await t.passos(120); t.ok("longe, o encontro sai", ms.carros_enc.is_empty())
func _corre() -> Array:
	var c: Carro = p.carro; var prc := CarroIA.medir(tr.ativo.percurso, 6.2, PackedFloat32Array([55.0]), 5.0); var s := 0.0; var n := 0; var pr := 0; var rep := 0; c.alvo_trav = 0
	while tr.ativo.size() and n < 120 * 500:
		await t.passos(1); n += 1; if tr.fase != "prova": continue
		s = t._piloto(c, prc, s, sqrt(c.d.aderencia / 1.04) * .98); pr = pr + 1 if absf(c.vel) < 1 else 0
		if tr.prova.falhou < -5.9 or pr > 300: pr = 0; rep += 1; c.linear_velocity = Vector3.ZERO; p._repor_estrada(); s = minf(s, tr.prova.pc_s[tr.prova.prox])
	return [n / 120.0, rep]
## parado em todas as localidades: a GNR tem de chegar sempre
func parado() -> void:
	p.hora = 23.0; var g := ms.perseguicao; var maus := []; var pior := 0.0
	for nome in ["Vila Maior", "Canedinho", "Gião", "Framil", "Corga de Lobão", "Póvoas", "Fagilde", "Outeiro", "Mouchão"]:
		for d in [0, 2]:
			var o: Vector3 = ms._local(nome).p; await _ir(o, tr.rede.perto(o).get("dir", Vector3.FORWARD) * (1 if d == 0 else -1)); tr.resultado = {}; ms.feitas = []; var m := _m("fuga").duplicate(true); m.paragens[0].p = o; ms.iniciar(m); if g.carros.size() < 2 or g.carros[0].global_position.distance_to(g.carros[1].global_position) < 6: maus.append([nome, d, "um em cima do outro"])
			var n := 0
			while g.ativa() and n < 120 * 40: await t.passos(1); n += 1
			pior = maxf(pior, n / 120.0); if tr.resultado.get("titulo") != "Apanhado pela GNR": maus.append([nome, d, n / 120.0, tr.resultado.get("titulo")]); g.parar()
	t.ok("parado em 9 sitios, virado para os dois lados: apanhado", maus.is_empty(), "%s, o mais demorado %.0f s" % [maus, pior])
func fuga() -> void:
	p.hora = 23.0; tr.resultado = {}; ms.feitas = []; ms.novo_dia(); tr.dinheiro = 3000; var g := ms.perseguicao; var m := _m("fuga"); await _ir(m.paragens[0].p); tr.aceitar(); await t.passos(5); t.ok("dois carros da GNR atras", g.carros.size() == 2 and g.carros[0].global_position.distance_to(g.carros[1].global_position) > 6 and tr.ativo.get("t") == "fuga", g.carros.map(func(q): return "%.0f m" % q.global_position.distance_to(p.carro.global_position))); var n := 0
	while g.ativa() and n < 120 * 60: await t.passos(1); n += 1
	t.ok("parado: apanhado", tr.resultado.get("titulo") == "Apanhado pela GNR" and tr.dinheiro == 2760 and tr.ativo.is_empty(), "%.0f s, %d €" % [n / 120.0, tr.dinheiro]); tr.resultado = {}
	await fugir([.70, .80, .88, .95, 1.0])
	t.ok("transito volta", p.transito.ligado)
func fuga_a() -> void: await fugir([.70, .88])
func fuga_b() -> void: await fugir([.80, .95])
func fuga_c() -> void: await fugir([1.0])
func fugir(l: Array) -> void:
	var g := ms.perseguicao; var m: Dictionary; var n := 0; ms.feitas = []
	for per in l:
		p.hora = 21.5; tr.dia = 1; ms.novo_dia(); m = _m("fuga"); var ini := tr.rede.tracar(m.paragens[0].p, ms._local("Vila Maior").p); var d0 := (ini[mini(4, ini.size() - 1)] - ini[0]).normalized(); await _ir(m.paragens[0].p, d0); p.carro.reparar(); tr.aceitar(); var c: Carro = p.carro; c.alvo_trav = 0; n = 0; var s := 0.0; var k := 0; var alvos := ["Vila Maior", "Canedinho", "Gião", "Framil", "Corga de Lobão", "Póvoas"]; var prc := {}; var dm := 0.0; var pr := 0; var us := 0
		while g.ativa() and n < 120 * 300:
			if prc.is_empty() or s > prc.acum[-1] - 40: var r := tr.rede.tracar(c.global_position, ms._local(alvos[k % 6]).p); k += 1; if r.size() > 3 and Rede.comprimento(r) > 200: prc = CarroIA.medir(r, 6.2, PackedFloat32Array([55.0]), 5.0); s = 0.0
			s = t._piloto(c, prc, s, per * sqrt(c.d.aderencia / 1.04)); dm += g.dist; pr = pr + 1 if absf(c.vel) < 1 else 0; if pr > 240: p._repor_estrada(); pr = 0
			var u := Time.get_ticks_usec(); await t.passos(1); us = maxi(us, Time.get_ticks_usec() - u); n += 1
		print("   piloto %.2f: %s em %.0f s, distancia media %.0f m, dano %.2f, pior passo %.1f ms" % [per, tr.resultado.get("titulo"), n / 120.0, dm / n, c.dano, us / 1000.0]); t.ok("a perseguicao acaba", not g.ativa()); tr.resultado = {}; ms.feitas = []; ms.novo_dia()
## a GNR entra quase na meta: a perseguicao tem de continuar depois da corrida, e quem para e apanhado
func corrida_fim() -> void:
	p.hora = 23.0; tr.resultado = {}; tr.vitorias = 1; tr.dinheiro = 3000; var g := ms.perseguicao; g.forcar = 1; var m: Dictionary = tr.provas[0]; await _ir(m.paragens[0].p); tr.aceitar(); var v := tr.prova
	var ja := [false]; t.get_tree().physics_frame.connect(func(): if not ja[0] and v.m.size() and v.fase == "prova" and v.progresso_jogador() > v.prog[-1] - 150: ja[0] = true; g.comecar(1, 60.0))
	await _corre(); t.ok("a GNR continua depois da meta", ja[0] and g.ativa() and tr.ativo.is_empty(), tr.resultado.get("titulo")); tr.resultado = {}; p.carro.alvo_acel = 0; p.carro.alvo_trav = 1; var n := 0
	while g.ativa() and n < 120 * 60: await t.passos(1); n += 1
	t.ok("quem para depois da corrida e apanhado", tr.resultado.get("titulo") == "Apanhado pela GNR" and p.transito.ligado, "%.0f s, %s" % [n / 120.0, tr.resultado]); g.forcar = -1; tr.resultado = {}
## tempo gasto pela perseguicao: a entrada e cada passo
func peso() -> void:
	p.hora = 23.0; var g := ms.perseguicao
	for nome in ["Vila Maior", "Framil", "Fagilde", "Gião"]:
		var o: Vector3 = ms._local(nome).p; await _ir(o); var u := Time.get_ticks_usec(); g.comecar(2, 55.0); var ini := Time.get_ticks_usec() - u; var l := []; g.set_process(false)
		for k in 600:
			u = Time.get_ticks_usec(); for q in g.carros: q.passo(1 / 120.0, g.carros, k / 120.0)
			l.append(Time.get_ticks_usec() - u); await t.passos(1)
		l.sort(); print("   peso ", nome, ": entrada %.1f ms, passo medio %.2f ms, 99%% abaixo de %.1f ms, pior %.1f ms" % [ini / 1000.0, l.reduce(func(a, b): return a + b) / 600000.0, l[593] / 1000.0, l[-1] / 1000.0]); g.parar()
## com desenho e QUAL a escolha: nada do que as missoes poem no mundo pode obrigar a preparar materiais a meio do jogo
func preparados() -> void:
	p.hora = 22.0; var c: Carro = p.carro; var g := ms.perseguicao; var maus := 0
	for q in ["encontro", "gnr", "reboque"]:
		RenderingServer.render_loop_enabled = false; var m := _m("encontro" if q == "encontro" else "reboque"); await _ir(m.paragens[0].p, Vector3(-1, 0, 0)); ms._tirar_encontro(); ms.set_process(false); p.hora = 12.0 if q != "encontro" else 22.0; p.trab.set_physics_process(false); await _zonas(); RenderingServer.render_loop_enabled = true
		for i in 4: await t.get_tree().process_frame
		var a: Array = t._prep()
		if q == "encontro": ms._montar_encontro()
		elif q == "gnr": g.comecar(2, 14.0)
		else: ms.iniciar(m)
		p._cam(0, true)
		for i in 4: await t.get_tree().process_frame
		var b: Array = t._prep(); print("   preparou com ", q, " ", range(5).map(func(i): return b[i] - a[i])); maus += b[3] - a[3]; g.parar()
	t.ok("missoes sem nada por preparar", maus == 0, maus)
func rasto() -> void:
	p.hora = 23.0; var g := ms.perseguicao; var o: Vector3 = ms._local("Vila Maior").p; await _ir(o); ms.feitas = []; var m := _m("fuga").duplicate(true); m.paragens[0].p = o; ms.iniciar(m)
	for i in 14:
		await t.passos(120); if not g.ativa(): break
		for q in g.carros: print("   ", i, " em ", q.global_position.round(), " alvo ", o.round(), " d %.0f v %.1f alvo_v %.1f s %.0f/%.0f solto %.1f dir %s" % [q.global_position.distance_to(o), q.v, q.alvo_v, q.s, q.acum[-1], q.solto, q.dir.round()], " rota ", tr.rede.tracar(q.global_position, o).size())
## custo de tracar o caminho das patrulhas, a varias distancias
func custo() -> void:
	var a: Vector3 = ms._local("Vila Maior").p
	for n in ["Fagilde", "Gião", "Framil", "Póvoas"]:
		var b: Vector3 = ms._local(n).p; var l := []
		for f in [.03, .08, .15, .3, .6, 1.0]: var u := Time.get_ticks_usec(); var r := tr.rede.tracar(a, a.lerp(b, f)); l.append("%.0f m %.1f ms" % [Rede.comprimento(r), (Time.get_ticks_usec() - u) / 1000.0])
		print("   ", n, " ", l)
func corrida() -> void:
	p.hora = 23.0; tr.resultado = {}; tr.vitorias = 1; var g := ms.perseguicao; g.forcar = 0; var m: Dictionary = tr.provas[0]; await _ir(m.paragens[0].p); tr.aceitar(); var veio := [false]; g.child_entered_tree.connect(func(_n): veio[0] = true); var q := await _corre(); t.ok("GNR aparece a meio da corrida", veio[0], "%s em %.0f s" % [tr.resultado.get("titulo"), q[0]]); tr.resultado = {}; var n := 0; p.carro.alvo_acel = 0; p.carro.alvo_trav = 1
	while g.ativa() and n < 120 * 90: await t.passos(1); n += 1
	t.ok("depois da corrida a perseguicao continua ate ao fim", not g.ativa() and p.transito.ligado, "%s %.0f s" % [tr.resultado.get("titulo", "-"), n / 120.0]); g.forcar = -1; tr.resultado = {}
func gravar() -> void:
	ms.etapa_mario = 2; ms.vencidos = {ze = 2}; ms.fugas = 3; ms.feitas = ["raro"]; p.gar.garagens = ["vm"]; var a = JSON.parse_string(JSON.stringify(tr.guardar())); var b = JSON.parse_string(JSON.stringify(p.gar.guardar())); ms.etapa_mario = 0; ms.vencidos = {}; p.gar.garagens = []; tr.ler(a); p.gar.ler(b); t.ok("gravar e ler missoes", ms.etapa_mario == 2 and int(ms.vencidos.ze) == 2 and ms.fugas == 3 and p.gar.garagens == ["vm"] and not ms.lista.any(func(m): return m.t == "raro"))
	tr.ler({dia = 4, dinheiro = 777}); var g := Garagem.new(); var ms_ := {}; for f in Garagem.CARROS.slice(0, 7): ms_[f.id] = {}
	g.ler({meus = ms_, atual = "leon", xp = 100}); t.ok("jogo antigo: abre sem missoes e fica com os carros", ms.etapa_mario == 0 and tr.dinheiro == 777 and g.meus.size() == 8 and g.lugares() == 9 and ms.lista.size() == 6, [g.meus.size(), g.lugares(), ms.lista.size()])
	p.hora = 23.0; ms.novo_dia(); var m := _m("raro"); await _ir(m.paragens[0].p); tr.aceitar(); await t.passos(10); p.gar.ler({}); p.atualizar_carro(); tr.ler({}); await t.passos(10); t.ok("carregar um jogo a meio de uma missao", tr.ativo.is_empty() and p.gar.atual == Garagem.INICIAL and p.gar.emprestado.is_empty() and ms.guardado.is_empty()); p.hora = 10.0
## com ecra: imagens de cada missao em /tmp/missao_*.jpg
## tudo o que se ve a volta, antes de fotografar ou contar
func _zonas() -> void:
	p.mundo.actualizar(p.carro.global_position, true)
	while p.mundo.pedidos.size(): await t.get_tree().process_frame; p.mundo.actualizar(p.carro.global_position, true)
	for k in 3: p.mundo.actualizar(p.carro.global_position, true)
func _foto(n: String) -> void:
	await _zonas()
	RenderingServer.render_loop_enabled = true; for k in 8: await t.get_tree().process_frame
	await RenderingServer.frame_post_draw; t.get_viewport().get_texture().get_image().save_jpg("/tmp/missao_%s.jpg" % n, .9); RenderingServer.render_loop_enabled = false; print("   imagem ", n)
func _olhar(de: Vector3, para: Vector3) -> void: p.set_process(false); p.cam.global_transform = Transform3D(Basis(), de).looking_at(para); p.cam.fov = 55; p._ceu()
## so o ultimo servico, a garagem ganha e a loja
func mario3() -> void: await mario(2)
func imagens_dia() -> void:
	p.hora = 11.0; ms.etapa_mario = 0; ms.novo_dia(); tr.dinheiro = 2400; var m := _m("mario"); await _ir(m.paragens[0].p); await _foto("mario_marca"); tr.aceitar(); await _foto("mario_conversa"); p.menus.voltar(); ms.iniciar(m); await t.passos(30); await _foto("mario_servico"); tr.desistir(); ms.etapa_mario = 3; ms.novo_dia(); p.gar.garagens = ["vm"]; p.abrir_conversa("mario"); await _foto("mario_loja"); p.menus.voltar()
func imagens_reboque() -> void:
	p.hora = 11.0; var m := _m("reboque"); await _ir(m.paragens[0].p, m.dir); await t.passos(80); tr.aceitar(); await t.passos(900); p.cam.orb = Vector2(deg_to_rad(50), .05); p.cam.orb_t = 99; await _foto("reboque"); var q := ms.avariado.global_position; var d: Vector3 = m.dir; _olhar(q + d * 4 + d.cross(Vector3.UP) * -7 + Vector3.UP * 2.2, q + d * 3 + Vector3.UP * .5); await _foto("reboque_lado"); p.set_process(true); tr.desistir()
func imagens_mapa() -> void:
	p.abrir_mapa(true); p.mapa.sel = _m("teste"); p.mapa._ficha(); p.mapa.zoom = .3; p.mapa.centro = Vector2(-900, 700); await _foto("mapa")
func imagens_noite() -> void:
	p.hora = 22.0; tr.dinheiro = 2400; p.carro.luz = 1; var m := _m("encontro"); await _ir(m.paragens[0].p, Vector3(-1, 0, 0)); await t.passos(150); await _foto("encontro"); var h: Vector3 = m.paragens[0].p; _olhar(h + Vector3(4, 4.5, 3), h + Vector3(-9, 0, 0)); await _foto("encontro_perto"); p.set_process(true); tr.aceitar(); await _foto("encontro_menu"); p.menus.voltar()
func imagens_gnr() -> void:
	p.hora = 22.0; var m := _m("fuga"); await _ir(m.paragens[0].p); p.carro.luz = 1; tr.aceitar(); await t.passos(120 * 4); p.jogando = false; for g in ms.perseguicao.carros: g.freeze = true
	await _foto("gnr_jogo"); var g: Node3D = ms.perseguicao.carros[0]; var de := g.global_transform * Vector3(2.6, 0, -5.6); de.y = maxf(p.mundo.altura(de.x, de.z) + 1.5, g.global_position.y + 1.2); _olhar(de, g.global_position + Vector3.UP * .7); await _foto("gnr_lado"); p.hora = 12.0; _olhar(de, g.global_position + Vector3.UP * .7); await _foto("gnr_dia"); p.set_process(true); ms.perseguicao.parar()
