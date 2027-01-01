extends RefCounted
## Pausa no Jardim Bar. --teste=esplanada   (com ecra: --teste=esplanada fotos PASTA)
var t; var p; var e: Esplanada; var c: Carro
func correr(teste, op) -> void:
	t = teste; p = t.principal; e = p.esplanada; c = p.carro; p.jogar(); p.transito.ligar(false); p.pessoas.ligar(false); p.trab.dinheiro = 50
	t.ok("o mapa tem a placa do Jardim Bar", e.existe)
	if not e.existe: return
	await estacionar()
	if op.size() and op[0] == "cafes": await outros_cafes(); return
	if op.size() and op[0].begins_with("fotos"): await call(op[0], op[1]); return
	for k in ["carro_parado", "sair", "paredes", "sentar", "caminhos", "cafe", "cigarro", "fino", "levantar", "menus", "teclas", "anular", "trabalho", "outros_cafes"]: print("-- ", k); await call(k)
func estacionar() -> void:
	var r: Dictionary = p.mundo.estrada_proxima(e.g(18.7, 12, 0), 40); await t._carregado(r.p); c.repor(r.p + Vector3(0, .35, 0), atan2(-r.dir.x, -r.dir.z)); c.alvo_trav = 1; await t.passos(150)
func anda(alvo: Vector3, seg := 12.0) -> bool:      # em linha reta, como quem segura o W
	var x := 0.0
	while x < seg:
		var d := alvo - e.pos; d.y = 0
		if d.length() < .12: e.quer = Vector3.ZERO; return true
		e.quer = d.normalized(); await t.passos(1); x += 1 / 120.0
	e.quer = Vector3.ZERO; return false
## do sitio onde se sai do carro ate ao lado aberto da esplanada, a volta do carro; e o contrario
func ida() -> bool: await anda(e.g(24.2, local_o(), 0)); await anda(e.g(24.2, 5.0, 0)); return await anda(e.g(23.4, 3.65, 0))
func volta() -> bool: await anda(e.g(23.4, 3.65, 0)); await anda(e.g(24.2, 5.0, 0)); await anda(e.g(24.2, local_o(), 0)); return await anda(c.global_transform * Vector3(-1.6, 0, .2))
func local_o() -> float: return e.local(c.global_transform * Vector3(-1.9, 0, 0)).y
func espera(seg: float) -> void: await t.passos(int(seg * 120))
func carro_parado() -> void:
	c.linear_velocity = Vector3(0, 0, 6); t.ok("em andamento nao se sai", not e.pode_sair()); c.linear_velocity = Vector3.ZERO; await espera(.5); t.ok("parado ao pe da esplanada pode sair", e.pode_sair() and e.linha().size() > 0)
	var q := c.global_position; c.global_position += Vector3(60, 0, 0); t.ok("longe nao aparece", not e.pode_sair()); c.global_position = q
func sair() -> void:
	var q := c.global_position; e.tecla_f(); await espera(.3); t.ok("a pe, ao lado do carro", e.estado == "pe" and e.pos.distance_to(q) < 3.5, e.pos.distance_to(q)); t.ok("motor desligado", not c.motor_ligado)
	t.ok("a camara esta a altura dos olhos", absf(p.cam.global_position.y - e.pos.y - Esplanada.OLHOS) < .1, p.cam.global_position.y - e.pos.y)
	t.ok("vai do carro ao lado aberto da esplanada", await ida(), e.local(e.pos)); t.ok("sobe para a esplanada", await anda(e.g(20.0, 3.2, 0)), e.local(e.pos)); t.ok("esta em cima do piso", absf(e.pos.y - e.chao) < .06, e.pos.y - e.chao)
	await espera(1); t.ok("o carro nao se mexeu", c.global_position.distance_to(q) < .1, c.global_position.distance_to(q))
func paredes() -> void:
	await anda(e.g(20.1, 3.2, 0)); await anda(e.g(20.1, -3, 0), 3); t.ok("nao atravessa a parede do bar", e.local(e.pos).y > .1, e.local(e.pos)); await anda(e.g(20.1, 3.2, 0))
	await anda(e.g(20.1, 9, 0), 5); t.ok("nao atravessa a guarda", e.local(e.pos).y < 6.1, e.local(e.pos)); t.ok("volta ao corredor", await anda(e.g(20.1, 3.2, 0)))
	await anda(e.g(12, 3.2, 0), 7); t.ok("nao cai do lado da churrasqueira", e.local(e.pos).x > 14.6 and absf(e.pos.y - e.chao) < .06, e.local(e.pos)); await anda(e.g(18.9, 3.2, 0)); await anda(e.g(18.9, 1.0, 0), 3); t.ok("nao atravessa uma mesa", e.local(e.pos).y > 2.4, e.local(e.pos))
func sentar() -> void:
	var livres := 0
	for i in e.cadeiras.size(): livres += int(e.livre(e._lado(i)))
	t.ok("doze cadeiras, todas com sitio para sair", e.cadeiras.size() == 12 and livres == 12, livres)
	await anda(e.g(20.1, 3.2, 0)); var viu := {}
	for q in [[20.54, 2.0], [19.66, 2.0], [20.54, 4.4], [19.66, 4.4]]: e.olha(e.g(q[0], q[1], .5)); viu[e.perto_cadeira()] = true
	t.ok("do corredor escolhe-se a cadeira para onde se olha", viu.size() == 4 and not viu.has(-1), viu.keys()); await anda(e.g(19.66, 3.2, 0)); t.ok("ha uma cadeira ao alcance", e.perto_cadeira() >= 0 and "sentar" in e.linha().tecla, e.linha()); e.tecla_f(); await espera(1.2); t.ok("sentado", e.estado == "sentado" and p.cam.global_position.y - e.chao < 1.3, p.cam.global_position.y - e.chao)
func servir(k := "cafe") -> bool:      # espera pela senhora
	var x := 0.0
	while x < 60 and (e.a_vir != "" or e.fila.size()): await espera(.1); x += .1
	print("        servido ao fim de %.1f s" % x); return e.a_vir == "" and e.fila.is_empty() and e.tem[k] > 0
func caminhos() -> void:      # a senhora nao atravessa mesas nem cadeiras, em nenhuma das mesas
	var mau := []
	for u in [21.3, 18.9, 16.4]: for o in [2.0, 4.4]:
		var r := Senhora.caminho(u, o); var de := Vector2(Senhora.PORTA, .4)
		for a in r:
			for k in 41: var q := de.lerp(a, k / 40.0); for z in e.tapos: if q.distance_to(q.clamp(z.position, z.end)) < .24: mau.append([u, o, q])
			de = a
	t.ok("caminho livre para as seis mesas", mau.is_empty(), mau.slice(0, 3))
func cafe() -> void:
	e.gole(); await espera(.2); t.ok("sem cafe nao ha gole", e.acao == ""); p.trab.dinheiro = 0; e.tecla_f(); t.ok("sem dinheiro nao ha cafe", e.a_vir == "" and e.fila.is_empty() and p.trab.dinheiro == 0)
	p.trab.dinheiro = 50; e.tecla_f(); t.ok("o expresso custa 1 euro", p.trab.dinheiro == 49, p.trab.dinheiro); await espera(.5); t.ok("a senhora vem a sair do bar", e.senhora.visible and e.senhora.estado == "vem"); e.gole(); t.ok("antes de ela chegar nao ha cafe", e.acao == "")
	t.ok("a senhora traz o cafe", await servir()); t.ok("a chavena fica na mesa", e.servico.position.is_equal_approx(Esplanada.C_POUSO)); await espera(1)
	for i in Esplanada.BEBIDAS.cafe.goles: e.gole(); e.gole(); await espera(Esplanada.T_GOLE + .2)
	t.ok("seis goles esvaziam a chavena", e.tem.cafe == 0); e.gole(); t.ok("chavena vazia nao da mais", e.acao == "")
func cigarro() -> void:
	e.passa(); t.ok("a primeira passa acende", e.acao == "acende"); await espera(Esplanada.T_ACENDE + .2); t.ok("cigarro aceso", e.passas == Esplanada.PASSAS - 1, e.passas)
	for i in Esplanada.PASSAS - 1: e.passa(); await espera(Esplanada.T_PASSA + .2)
	t.ok("doze passas acabam o cigarro", e.passas == 0); e.passa(); t.ok("acende outro", e.acao == "acende"); await espera(Esplanada.T_ACENDE + .2)
## o fino: pousado na mesa depois de cada gole, cerveja a descer, segunda rodada com o vazio recolhido
func fino() -> void:
	var f: Fino = e.fino; e.pede("fino"); t.ok("o fino custa 2 euros", p.trab.dinheiro == 47, p.trab.dinheiro); e.pede("fino"); t.ok("nao se cobra duas vezes o mesmo", p.trab.dinheiro == 47); t.ok("a senhora traz o fino", await servir("fino")); t.ok("cheio, com espuma", f.nivel > Fino.CHEIO - .001 and f.espuma > .02, [f.nivel, f.espuma])
	var na_mesa := f.copo.global_position; t.ok("esta em cima da mesa", absf(na_mesa.y - e.chao - .74 - Fino.NA_BASE) < .002, na_mesa.y - e.chao); var niveis := [f.nivel]; var pousado := true; var subiu := true; var beira := true
	for i in Fino.GOLES:
		e.gole(); await espera(1.62); var lab: Vector3 = p.cam.global_transform.affine_inverse() * (f.copo.global_transform * Vector3(0, Fino.ALTO, Fino.BOCA)); beira = beira and lab.distance_to(Vector3(0, -.080, -.098)) < .004; subiu = subiu and f.copo.global_position.y > na_mesa.y + .1
		await espera(Esplanada.T_FINO - 1.62 + .15); pousado = pousado and f.copo.global_position.distance_to(na_mesa) < .0005 and f.copo.global_basis.y.y > .9999 and not e.mao_g.visible; niveis.append(f.nivel)
	t.ok("volta a mesa, direito, depois de cada gole", pousado); t.ok("a beira do copo chega a boca", beira and subiu); var desce := true
	for i in Fino.GOLES: desce = desce and niveis[i + 1] < niveis[i] - .01
	t.ok("a cerveja desce em cada gole", desce, niveis); t.ok("oito goles acabam o fino", e.tem.fino == 0 and f.nivel < Fino.VAZIO + .001); e.gole(); t.ok("copo vazio nao da mais", e.acao == "")
	e.pede("fino"); e.pede("cafe"); t.ok("pede-se fino e cafe de seguida", p.trab.dinheiro == 44); var levou := false; var x := 0.0
	while x < 60 and (e.a_vir != "" or e.fila.size()): await espera(.1); x += .1; levou = levou or e.senhora.leva(e.vazios.fino)
	t.ok("leva o copo vazio na bandeja", levou); t.ok("os dois na mesa", e.tem.fino == Fino.GOLES and e.tem.cafe == 6 and f.nivel > .14, e.tem); await espera(14); t.ok("os vazios foram para dentro", not e.vazios.fino.visible and not e.vazios.cafe.visible)
	e.olha(e.servico.global_position + Vector3.UP * .05); await espera(.1); t.ok("a olhar para a chavena bebe cafe", e.bebida() == "cafe"); e.olha(f.global_position + Vector3.UP * .05); await espera(.1); t.ok("a olhar para o fino bebe fino", e.bebida() == "fino")
func levantar() -> void:
	e.levanta(); await espera(.3); t.ok("levanta-se com o cafe ja pedido", e.estado == "pe" and e.livre(e.pos), e.estado); t.ok("sem pagar outra vez", p.trab.dinheiro == 44, p.trab.dinheiro)
	t.ok("sai da esplanada", await anda(e.g(19.66, 3.2, 0)) and await volta()); t.ok("junto ao carro pode entrar", "entrar" in e.linha().get("tecla", ""), e.linha()); e.tecla_f(); await espera(.3); t.ok("ao volante outra vez", e.estado == "" and c.motor_ligado)
func menus() -> void:
	e.tecla_f(); await ida(); await anda(e.g(19.66, 3.2, 0)); e.tecla_f(); await espera(1); t.ok("sentado de novo", e.estado == "sentado", [e.estado, e.local(e.pos), e.linha()]); p.pausa(); await t.get_tree().create_timer(.8, true, false, true).timeout; p.jogar(); await t.get_tree().create_timer(.8, true, false, true).timeout; t.ok("a pausa nao o levanta", e.estado == "sentado")
	p.para_inicio(); await espera(.2); t.ok("menu inicial acaba a pausa", e.estado == "" and not e.visible); p.jogar(); await espera(.2); e.tecla_f(); e.voltar(); t.ok("R volta ao carro", e.estado == "")
## as mesmas teclas e botoes que o jogador usa
func _tecla(k: int) -> void: var x := InputEventKey.new(); x.physical_keycode = k; x.pressed = true; p._unhandled_input(x); await espera(.1)
func _botao(b: int) -> void: var x := InputEventMouseButton.new(); x.button_index = b; x.pressed = true; p._unhandled_input(x); await espera(.1)
func teclas() -> void:
	await _tecla(KEY_F); t.ok("F sai do carro", e.estado == "pe"); await _tecla(KEY_M); t.ok("M a pe nao abre o mapa", p.jogando and e.estado == "pe")
	await ida(); await anda(e.g(20.4, 3.2, 0)); e.olha(e.g(16, 3.2, 1.6)); var q := e.pos; t.manda = false; Input.action_press("acel"); await espera(1); Input.action_release("acel"); t.manda = true; var d := e.local(e.pos) - e.local(q); t.ok("W anda para onde se olha", d.x < -1.4 and absf(d.y) < .2, d); t.ok("W nao mexe o carro", c.linear_velocity.length() < .1)
	await anda(e.g(19.66, 3.2, 0)); e.olha(e.g(19.66, 2, .5)); await _tecla(KEY_F); t.ok("F senta", e.estado == "sentado"); var ru := e.rumo; var mv := InputEventMouseMotion.new(); mv.relative = Vector2(100, 0); p._unhandled_input(mv); t.ok("o rato vira a cabeca para a direita", e.rumo < ru)
	await _tecla(KEY_F); t.ok("F pede o cafe", e.pediu); await servir(); await _botao(MOUSE_BUTTON_LEFT); t.ok("botao esquerdo bebe", e.acao == "gole"); await espera(3); await _botao(MOUSE_BUTTON_RIGHT); t.ok("botao direito fuma", e.acao == "acende"); await espera(4)
	await _tecla(KEY_F); t.ok("com cafe na mesa, F nao cobra outro", e.estado == "sentado" and e.fila.is_empty() and e.a_vir == ""); await _tecla(KEY_SHIFT); t.ok("Shift nao pede nada", e.fila.is_empty() and e.a_vir == ""); await _tecla(KEY_E); t.ok("E pede um fino", "fino" in e.fila + [e.a_vir]); await _tecla(KEY_R); t.ok("R levanta", e.estado == "pe"); await _tecla(KEY_R); t.ok("R volta ao carro", e.estado == "" and p.hud.get_node("mini").visible)
func anular() -> void:      # levantar antes de ela chegar devolve o dinheiro; pedir outra vez logo a seguir tambem funciona
	p.trab.dinheiro = 10; e.sai(); await ida(); await anda(e.g(19.66, 3.2, 0)); e.olha(e.g(19.66, 4.4, .5)); e.tecla_f(); await espera(.5); e.tecla_f(); await espera(3); e.levanta(); t.ok("levantar anula e devolve o dinheiro", e.estado == "pe" and p.trab.dinheiro == 10 and e.a_vir == "" and e.senhora.estado == "volta", [p.trab.dinheiro, e.senhora.estado]); await espera(.3); e.olha(e.g(19.66, 4.4, .5)); e.tecla_f(); await espera(.3); e.tecla_f(); t.ok("pede outra vez", p.trab.dinheiro == 9 and e.fila == ["cafe"]); t.ok("e servido na mesa de fora", await servir()); await espera(14); t.ok("a senhora voltou para dentro", not e.senhora.visible); e.voltar()
	t.ok("depois de sair nao fica ninguem", not e.senhora.visible and p.trab.dinheiro == 9)
func trabalho() -> void:
	p.trab.ativo = {t = "taxi", titulo = "x", paragens = [{p = Vector3.ZERO}, {p = Vector3.ZERO}]}; t.ok("a meio de um trabalho nao se sai", not e.pode_sair()); p.trab.ativo = {}
## Ritual e Docinho: do carro parado na rua chega-se a pe a cada mesa, senta-se, pede-se, levanta-se e volta-se
func outros_cafes() -> void:
	t.ok("ha tres cafes", e.sitios.map(func(s): return s.n) == ["Jardim Bar", "Ritual", "Docinho"], e.sitios.map(func(s): return s.n))
	for i in range(1, e.sitios.size()):
		await parar_em(i); var n: String = e.nome; t.ok("%s: parado na rua pode sair" % n, e.pode_sair() and e.linha().titulo == n and e.qual == i, [e.nome, c.global_position.distance_to(e._centro())])
		p.trab.dinheiro = 50; var q := c.global_position; e.tecla_f(); await espera(.3); t.ok("%s: a pe" % n, e.estado == "pe"); if e.estado != "pe": continue
		var livres := 0; for k in e.cadeiras.size(): livres += int(e.livre(e._lado(k)))
		t.ok("%s: todas as cadeiras com sitio para sair" % n, livres == e.cadeiras.size(), "%d de %d" % [livres, e.cadeiras.size()]); var chega := caminho(e.pos)
		t.ok("%s: do carro chega-se a todas as cadeiras" % n, chega.size() == e.cadeiras.size(), chega.keys())
		for k in chega:
			e.pos = chega[k]; e.olha(e.g(e.cadeiras[k].u, e.cadeiras[k].o, .5)); if e.perto_cadeira() < 0: t.ok("%s: cadeira %d ao alcance" % [n, k], false); continue
			e.senta(k); await espera(.1); var frente: Vector3 = e.mesa.global_position - e.pos; frente.y = 0; if frente.normalized().dot(-Basis(Vector3.UP, e.rumo).z) < .95 or absf(e.mesa.global_position.y - e.pos.y - e.tampo) > .05: t.ok("%s: cadeira %d virada para a mesa" % [n, k], false, [frente, e.mesa.global_position.y - e.pos.y])
			e.levanta(); await espera(.05); if not caminho(e.pos, true).has(-1): t.ok("%s: da cadeira %d volta-se ao carro" % [n, k], false, e.pos)
		await _serve(n); e.voltar(); t.ok("%s: volta ao carro, que nao se mexeu" % n, e.estado == "" and c.global_position.distance_to(q) < .1)
## a Graca no Ritual e o Fernando no Docinho: ha caminho para todas as cadeiras, saem pela porta, a mao acompanha o que pousam, levam os vazios e voltam para dentro
func _serve(n: String) -> void:
	var s: Empregado = e.senhora; var quem: String = {Ritual = "A Graça", Docinho = "O Fernando"}[n]; t.ok("%s: serve %s" % [n, quem], s.g.n == quem and s.onde_serve == n); var mau := []; var us := 0
	for k in e.cadeiras.size():
		e.senta(k); await espera(.05); var c: Dictionary = e.cadeiras[k]; var o := e.local(e.mesa.global_transform * Esplanada.C_POUSO); var t0 := Time.get_ticks_usec(); var r := s._caminho_ate(c.m.x, c.m.y, o); us = maxi(us, Time.get_ticks_usec() - t0); if r.is_empty(): mau.append("cadeira %d sem caminho" % k); e.levanta(); continue
		for i in range(1, r.size()): for j in 41: var q: Vector2 = r[i - 1].lerp(r[i], j / 40.0); for z in e.tapos: if q.distance_to(q.clamp(z.position, z.end)) < .18: mau.append([k, q])
		for w in [Esplanada.C_POUSO, Esplanada.F_POUSO]: if r[-1].distance_to(e.local(e.mesa.global_transform * w)) > .86: mau.append("cadeira %d longe" % k)
		e.levanta()
	t.ok("%s: caminho livre para servir em todas as cadeiras" % n, mau.is_empty(), [mau.slice(0, 3), "%d us no pior" % us]); p.trab.dinheiro = 50
	e.senta(0); t.ok("%s: antes de pedir nao ha ninguem" % n, not s.visible); e.tecla_f(); t.ok("%s: pede o cafe e paga" % n, e.pediu and p.trab.dinheiro == 49); await espera(.1); t.ok("%s: aparece a porta, de bandeja" % n, s.visible and s.estado == "vem" and s.aqui.distance_to(s.g.porta) < 1.0, s.aqui); t.ok("%s: o aviso diz quem vem" % n, quem in e.linha().titulo, e.linha().titulo); e.gole(); t.ok("%s: sem cafe na mesa nao bebe" % n, e.acao == "")
	var r := await _segue("cafe"); t.ok("%s: o cafe chega a mesa" % n, r.chegou and e.tem.cafe == 6, r); t.ok("%s: a folha da porta abriu" % n, r.porta > .9, r.porta); t.ok("%s: a mao vai com a chavena" % n, r.mao < .05, r.mao); t.ok("%s: fala" % n, r.fala in s.g.falas.cafe, r.fala); t.ok("%s: pes no chao" % n, r.chao < .12, r.chao)
	e.gole(); await espera(Esplanada.T_GOLE + .2); t.ok("%s: bebe" % n, e.tem.cafe == 5); for k in 5: e.gole(); await espera(Esplanada.T_GOLE + .2)
	var x := 0.0; while s.visible and x < 60: await espera(.2); x += .2
	t.ok("%s: volta para dentro e a porta fecha" % n, not s.visible); await espera(1); t.ok("%s: porta fechada" % n, s._abre < .01, s._abre)
	e.pede("cafe"); e.pede("fino"); t.ok("%s: paga os dois" % n, p.trab.dinheiro == 46, p.trab.dinheiro); r = await _segue("cafe"); t.ok("%s: leva a chavena vazia" % n, r.chegou and r.levou, r); r = await _segue("fino"); t.ok("%s: traz tambem o fino" % n, r.chegou and e.tem.fino == Fino.GOLES and r.mao < .05, r)
	e.levanta(); await espera(.2); p.trab.dinheiro = 10; var livre := 0.0; while s.visible and livre < 60: await espera(.2); livre += .2
	e.senta(0); e.pede("cafe"); await espera(2.5); e.levanta(); t.ok("%s: levantar anula, devolve o dinheiro e volta para tras" % n, p.trab.dinheiro == 10 and s.estado == "volta", [p.trab.dinheiro, s.estado]); x = 0; while s.visible and x < 60: await espera(.2); x += .2
	t.ok("%s: nao fica ninguem na rua" % n, not s.visible)
func _segue(k: String) -> Dictionary:
	var s: Empregado = e.senhora; var r := {chegou = false, porta = 0.0, mao = 0.0, fala = "", levou = false, chao = 0.0, seg = 0.0}
	while r.seg < 80 and (e.tem[k] == 0 or e.a_vir == k):
		await t.passos(6); r.seg += .05; r.porta = maxf(r.porta, s._abre); r.levou = r.levou or s.leva(e.vazios[k]); if s.fala != "": r.fala = s.fala
		if s.estado in ["vem", "volta"] and s.aqui.y > s.g.porta.y + .6: r.chao = maxf(r.chao, absf(s.global_position.y - e.solo(s.global_position + Vector3.UP * .1)))
		if s.estado == "serve" and s.tipo == k and not s._deu and s.t - s._atraso() > .55:
			var m: Vector3 = s._n.antebraco.global_transform * Vector3(0, -s.br2, 0); r.mao = maxf(r.mao, m.distance_to(s.global_transform * (s.to_local(s.peca.global_position) + Senhora.PEGAS[k])))
	r.chegou = e.tem[k] > 0; return r
func parar_em(i: int) -> void:
	var s: Dictionary = e.sitios[i]; var o: Vector3 = s.o0 + s.eu * s.meio.x + s.en * s.meio.y; var r: Dictionary = p.mundo.estrada_proxima(o, 40); await t._carregado(r.p); c.repor(r.p + Vector3(0, .35, 0), atan2(-r.dir.x, -r.dir.z)); c.alvo_trav = 1; await t.passos(150)
## espalha-se em quadrados de 25 cm com as regras de quem anda (_tenta): devolve de onde se alcanca cada cadeira, ou {-1: ...} ao chegar ao carro
func caminho(de: Vector3, ao_carro := false) -> Dictionary:
	const L := .25; var antes := e.pos; var fila := [de]; var visto := {Vector2i.ZERO: true}; var r := {}; var i := 0; var onde := [Vector2i.ZERO]
	while i < fila.size() and i < 20000:
		var a: Vector3 = fila[i]; var k: Vector2i = onde[i]; i += 1; e.pos = a
		if ao_carro and e.perto_carro(): r[-1] = a; break
		if not ao_carro:
			for j in e.cadeiras.size(): if not r.has(j) and absf(a.y - e.chao) < .45 and Vector2(e.cadeiras[j].u, e.cadeiras[j].o).distance_to(e.local(a)) < Esplanada.ALCANCE * .8: r[j] = a
			if r.size() == e.cadeiras.size(): break
		for d in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
			if visto.has(k + d): continue
			e.pos = a
			if e._tenta(Vector3(d.x * L, 0, d.y * L)): visto[k + d] = true; fila.append(e.pos); onde.append(k + d)
	e.pos = antes; return r
func fotos_cafes(pasta: String) -> void:
	RenderingServer.render_loop_enabled = true; p.hud.visible = true; p.painel.visible = true; p.hora = 11.0; p.set_process_unhandled_input(false)
	for i in [1, 2]:
		await parar_em(i); await espera(.2); await _foto(pasta, "%s_carro" % e.nome); e.tecla_f(); await espera(.2); var ch := caminho(e.pos); if ch.is_empty(): print("sem caminho"); continue
		var k: int = ch.keys()[0]; e.pos = ch[k]; e._y = e.pos.y; e._desv = Vector3.ZERO; e.olha(e._centro() + Vector3.UP * .8); await espera(.3); await _foto(pasta, "%s_a_pe" % e.nome); e.senta(k); await espera(1.0); e.pede("cafe"); await espera(.5); await _foto(pasta, "%s_mesa" % e.nome); e.voltar()
## quem serve no Ritual e no Docinho: a porta, a caminho, a servir, de corpo inteiro e a voltar. HORA escolhe a hora
func fotos_gente(pasta: String) -> void:
	RenderingServer.render_loop_enabled = false; p.hora = float(OS.get_environment("HORA")) if OS.has_environment("HORA") else 11.0; p.hud.visible = false; p.painel.visible = false; p.set_process_unhandled_input(false); t.ceu_simples(); p.d.fov = 50.0; p.get_viewport().disable_3d = true
	var quais := [1, 2] if not OS.has_environment("CAFE") else [int(OS.get_environment("CAFE"))]
	for i in quais:
		await parar_em(i); e.tecla_f(); await espera(.2); e.senta({1: 3, 2: 1}[i])
		for k in 300:
			p.mundo.actualizar(e.pos, true); p.mundo.adiantar(); await t.get_tree().process_frame
			if p.mundo.pedidos.is_empty() and k > 60: break
		await _tira(pasta, "aquece"); await _tira(pasta, "aquece"); e.pede("fino"); var s: Empregado = e.senhora; var n: String = s.modelo
		while s.aqui.y < s.g.porta.y + .15: await espera(.05)
		await _de(pasta, n + "_porta", s, Vector3(.5, 1.5, 2.6)); while s.ip < s.rota.size() - 1: await espera(.05)
		await _de(pasta, n + "_anda", s, Vector3(.9, 1.35, 2.1)); while s.estado != "serve": await espera(.05)
		await espera(1.05); e.olha(s.global_position + Vector3.UP * 1.05); p.d.fov = 70.0; await espera(.1); await _tira(pasta, n + "_sentado"); p.d.fov = 50.0; await _de(pasta, n + "_serve", s, Vector3(-1.5, 1.5, .9)); await espera(1.9); await _de(pasta, n + "_fala", s, Vector3(.55, 1.55, 1.25)); e.voltar()
## fotografa de um ponto a volta da pessoa: x para o lado, z para a frente dela
func _de(pasta: String, nome: String, s: Node3D, de: Vector3) -> void:
	p.set_process(false); var b := s.global_basis; p.cam.global_position = s.global_position + b.x * de.x - b.z * de.z + Vector3.UP * de.y; p.cam.look_at(s.global_position + Vector3.UP * (1.0 if de.z > 1.3 else 1.25)); await _tira(pasta, nome); p.set_process(true)
func _tira(pasta: String, nome: String) -> void:
	p._ceu(); RenderingServer.render_loop_enabled = true; p.get_viewport().disable_3d = false; t.get_tree().paused = true; for k in 8: await RenderingServer.frame_post_draw
	p.get_viewport().get_texture().get_image().save_jpg("%s/%s.jpg" % [pasta, nome], .9); t.get_tree().paused = false; p.get_viewport().disable_3d = true; RenderingServer.render_loop_enabled = false
func _foto(pasta: String, nome: String) -> void:      # so desenha em 3D para a imagem: sem placa grafica cada uma demora segundos (corre com SEM_3D=1)
	p.get_viewport().disable_3d = false; for k in 16: await RenderingServer.frame_post_draw
	p.get_viewport().get_texture().get_image().save_jpg("%s/%s.jpg" % [pasta, nome], .9); p.get_viewport().disable_3d = OS.has_environment("SEM_3D")
func fotos(pasta: String) -> void:
	RenderingServer.render_loop_enabled = true; p.hud.visible = true; p.painel.visible = true; p.hora = 18.4; p.d.fov = 62.0
	var foto := func(nome: String): await RenderingServer.frame_post_draw; p.get_viewport().get_texture().get_image().save_jpg("%s/%s.jpg" % [pasta, nome], .9)
	p.set_process_unhandled_input(false)      # senao apanha as teclas de quem esta ao computador
	await espera(.5); await foto.call("0_carro"); e.tecla_f(); await espera(.2); await ida(); await anda(e.g(26.5, 6.0, 0)); e.olha(e.g(19, 2.5, 1.2)); await espera(.2); await foto.call("1_a_pe"); await anda(e.g(24.2, 5.0, 0)); await anda(e.g(19.66, 3.2, 0)); e.olha(e.g(19.66, 1.8, .4)); await espera(.2); await foto.call("2_cadeira")
	e.tecla_f(); await espera(1.2); e.tecla_f(); e.olha(e.g(19.2, .5, 1.1)); await espera(1.6); await foto.call("c_porta"); await espera(1.2); await foto.call("d_vem"); while e.senhora.estado != "serve": await espera(.05)
	e.olha(e.senhora.global_position + Vector3(0, 1.12, 0)); await espera(.9); await foto.call("e_serve"); await espera(.7); await foto.call("f_pousa"); await espera(1.0); await foto.call("g_volta"); await espera(1); e.olha(e.g(17, 2, .62)); await foto.call("3_cafe"); e.gole(); await espera(.45); await foto.call("4_pega"); await espera(.5); await foto.call("5_leva"); await espera(.45); await foto.call("6_bebe"); await espera(1.6)
	e.passa(); await espera(1.0); await foto.call("7_acende"); await espera(3.4); await foto.call("8_na_mao"); e.passa(); await espera(1.1); await foto.call("9_passa"); await espera(1.6); await foto.call("a_fumo")
	print("FPS sentado: ", Engine.get_frames_per_second()); p.hora = 21.5; await espera(1); await foto.call("b_noite")
func fotos_fino(pasta: String) -> void:      # senta-se logo, sem o caminho a pe
	RenderingServer.render_loop_enabled = true; p.hud.visible = true; p.painel.visible = true; p.hora = 18.4; p.d.fov = 62.0; p.set_process_unhandled_input(false)
	var foto := func(nome: String): await RenderingServer.frame_post_draw; p.get_viewport().get_texture().get_image().save_jpg("%s/%s.jpg" % [pasta, nome], .9)
	e.sai(); e.senta(2); e.passa(); await espera(Esplanada.T_ACENDE + .2); e.servico.visible = true; e._chicara(.5); e.servida.cafe = true; e.tem.cafe = 3
	e.olha(e.g(17, 2, .62)); e.pede("fino"); while e.senhora.estado != "serve": await espera(.05)
	e.olha(e.senhora.global_position + Vector3(0, 1.05, 0)); await espera(1.0); await foto.call("h_serve_fino"); await espera(3); e.olha(e.fino.global_position + Vector3(0, .10, 0)); await espera(.2); await foto.call("i_fino"); e.p.cam.fov = 62; e.gole(); await espera(.55); await foto.call("j_pega"); await espera(.6); await foto.call("k_leva"); await espera(.75); await foto.call("l_bebe"); await espera(2.2); await foto.call("m_pousado")
	for i in 4: e.gole(); await espera(3.85)
	await foto.call("n_meio"); e.gole(); await espera(1.95); await foto.call("o_fim"); await espera(1.9); e.gole(); await espera(3.9); e.gole(); await espera(3.9); await foto.call("q_vazio"); e.olha(e.g(18.9, 1.6, .85)); e.pede("fino"); while e.senhora.estado != "serve": await espera(.05)
	await espera(1.25); await foto.call("r_recolhe"); await espera(1.3); await foto.call("s_segundo")
	p.d.fov = 20.0; await espera(5); e.olha(e.fino.global_position + Vector3(0, .075, 0)); await espera(.3); await foto.call("t_perto"); p.hora = 21.5; await espera(.6); await foto.call("u_perto_noite"); p.d.fov = 62.0
