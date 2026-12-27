extends RefCounted
## Imagens do ecra de conducao: --teste=hud,<caso>... Grava em /tmp/hud_<caso>.png
func correr(t, op) -> void:
	var p = t.principal; var tr: Trabalhos = p.trab; p.jogar(); p.set_process(true)
	for q in op:
		var c: Carro = p.carro; p.hora = 17.4 if q != "noite" else 22.5; tr.resultado = {}; tr.dinheiro = 12480; p.gar.xp = 1100; p.painel.mostrado = 12480; p.painel.xp_m = p.gar.progresso(); c.luz = int(q == "noite"); c.zonas = [.0, .0, .0, .0]; c.dano = 0
		tr.ativo = {}; if q in ["trabalho", "rotunda"]: tr.ativo = tr.lista[0]; tr.etapa = 1; tr.resta = 161
		var sitio: Dictionary = _sitio(p, tr, q == "rotunda"); var e: Dictionary = sitio.e; var ry: float = sitio.ry; tr.ir_para(sitio.ate, tr.lista[0].paragens[1].nome)
		var lado := Vector3(cos(ry), 0, -sin(ry)); c.repor(e.p + lado * 1.6 + Vector3(0, .3, 0), ry); tr._gps(); p._cam(0, true); p.mundo.actualizar(c.global_position, true)
		while p.mundo.pedidos.size(): await t.get_tree().process_frame; p.mundo.actualizar(c.global_position, true)
		await t.passos(60); c.motor_ligado = true; if q in ["trabalho", "noite"]: c.zonas = [.3, .0, .0, .12]; c.dano = .14
		c.comb = c.d.deposito * (.62 if q != "noite" else .11); c.freeze = true; p.jogando = false; p.set_physics_process(false); c.vel = 58 / 3.6; c.rpm = c.d.rpm_max * (.72 if q != "noite" else .97); c.mudanca = 3; c.pisca = 0; c.fase = .1; p._cam(0, true)
		RenderingServer.render_loop_enabled = true
		for k in 24:
			if k < 8: p._cam(0, true)
			c.pisca = int(p.hud.get_node("mini").guia.m.get("lado", 0)); c.vel = 58 / 3.6; c.rpm = c.d.rpm_max * (.72 if q != "noite" else .97); p.hud.visible = true; p.aviso.modulate.a = 0; RenderingServer.render_loop_enabled = k > 17; await t.get_tree().process_frame
		if q in ["pausa", "mapa"]:
			RenderingServer.render_loop_enabled = false; c.freeze = false; p.jogando = true
			if q == "pausa": p.pausa()
			else: p.abrir_mapa(true)
			while p.tr_v < 1 or (p.menus if q == "pausa" else p.mapa).modulate.a < 1: await t.get_tree().process_frame
			RenderingServer.render_loop_enabled = true; for k in 3: await t.get_tree().process_frame
		await RenderingServer.frame_post_draw; t.get_viewport().get_texture().get_image().save_png("/tmp/hud_%s.png" % q); RenderingServer.render_loop_enabled = false; print("hud ", q, " ", p.hud.get_node("mini").guia.m); if p.suspenso: p.jogar(); p._estado(true)
		c.freeze = false; p.jogando = true; p.set_physics_process(true)
## estrada larga de Vila Maior com a manobra pedida entre 90 e 170 m a frente
func _sitio(p, tr: Trabalhos, rotunda: bool) -> Dictionary:
	var g := Guia.new(); g.preparar(tr.rede, p.mundo.info.ilhas); var ates: Array = p.mundo.info.localidades
	for x in p.mundo.estradas:
		if not x.c in ["primary", "secondary", "tertiary"] or x.n == "" or not rotunda and (absf(x.p[0][0] + 1600) > 900 or absf(x.p[0][2]) > 1100): continue
		var k: int = x.p.size() / 2; var a := Vector3(x.p[k][0], x.p[k][1], x.p[k][2])
		for l in ates:
			if Vector2(l.x - a.x, l.z - a.z).length() < 600: continue
			var ate := Vector3(l.x, 0, l.z); var r := tr.rede.tracar(a, ate); if r.size() < 6: continue
			var m := g.procurar(r, 0); if m.tipo != ("rotunda" if rotunda else "vira") or m.s < 90 or m.s > 170: continue
			var d := Guia._dir(r, 0, 1, 30); if d.dot(Guia._dir(r, 0, 1, 70)) < .98: continue
			return {e = {p = r[0], dir = Vector3(d.x, 0, d.y)}, ry = atan2(-d.x, -d.y), ate = ate}
	return {}
## manobras em percursos ao acaso: --teste=guia
func guia(t) -> void:
	var p = t.principal; var tr: Trabalhos = p.trab; var g := Guia.new(); var usos := 0.0; var nu := 0; var u := Time.get_ticks_usec(); g.preparar(tr.rede, p.mundo.info.ilhas); print("preparar %.1f ms" % ((Time.get_ticks_usec() - u) / 1000.0)); var rng := RandomNumberGenerator.new(); rng.seed = 5; var n := {vira = 0, rotunda = 0, fim = 0}; var mau := 0; var perdidas := 0; var exemplos := {}
	for i in 150:
		var h := func() -> Vector3: return Vector3(rng.randf_range(-3300, 3300), 0, rng.randf_range(-3300, 3300))
		var r := tr.rede.tracar(h.call(), h.call()); if r.size() < 5: continue
		var s0 := 0.0; var total := Rede.comprimento(r); var feitas := []
		while true:
			u = Time.get_ticks_usec(); var m := g.procurar(r, s0); if s0 == 0: usos += (Time.get_ticks_usec() - u) / 1000.0; nu += 1
			n[m.tipo] += 1
			if m.tipo == "fim": mau += int(absf(m.s - total) > 1); break
			if m.s <= s0 - 60 or m.s > total or (m.tipo == "rotunda" and (m.saida < 1 or m.saida > 6)): mau += 1
			feitas.append(m); s0 = m.s + .5
			if m.tipo == "rotunda": var x := 0.0; for k in range(1, m.i + 1): x += r[k].distance_to(r[k - 1]); s0 = x + 1; exemplos[r[m.i].snapped(Vector3.ONE * 5)] = [m.saida, roundi(rad_to_deg(m.ang))]
			if feitas.size() > 200: mau += 1; break
	print(n, " exemplos ", exemplos); t.ok("manobras com sentido", mau == 0, "%d mas" % mau); t.ok("contas rapidas", usos / nu < 1.5, "%.2f ms de cada vez que o percurso muda" % (usos / nu)); t.ok("ha rotundas", n.rotunda > 10)
## peso do ecra de conducao no processador: --teste=peso
func peso(t) -> void: await medir(t.principal, t)
static func medir(p, t) -> void:
	p.jogar(); p.trab.ir_para(p.trab.lista[0].paragens[1].p, "x"); await t.passos(120); var v := {}
	for volta in 4: for q in [true, false]:
		p.hud.visible = q; var u := 0; for i in 250: var a := Time.get_ticks_usec(); await t.get_tree().process_frame; u += Time.get_ticks_usec() - a
		v[q] = v.get(q, 0.0) + u / 250000.0 / 4
	print("PESO com HUD %.2f ms, sem HUD %.2f ms, HUD %.2f ms" % [v[true], v[false], v[true] - v[false]])
## imagens dos menus, so com os quadros precisos: --teste=menusfoto,<ecra>... Grava em /tmp/menu_<ecra>.png
func menusfoto(t, op) -> void:
	var p = t.principal; var tr: Trabalhos = p.trab; var me = p.menus; p.jogar(); p.set_process(true); t.get_viewport().disable_3d = OS.has_environment("SEM3D"); await t.passos(60); tr.dinheiro = 12480; p.gar.xp = 1100
	var of := {pecas = "of_fonte", jantes = "of_fonte", pintura = "of_vm", melhorias = "of_fornos", larvao = "of_larvao"}; var ant := ""
	for q in op:
		p.hora = 17.4; p.gar.meus = {vale = p.gar._novo(), clio = p.gar._novo()}; p.gar.atual = "vale"; p.atualizar_carro(); var onde: String = of.get(q, q)
		if q in ["inicio", "novo", "def", "conducao", "som", "creditos", "controlos"]:
			p.para_inicio()
			if q != "inicio": me.aba_d = q if q in ["conducao", "som"] else "graficos"; me.mostrar("def" if q in ["conducao", "som"] else q)
		elif q in ["pausa", "encontro", "mario"]:
			p.jogar(); p.pausa()
			if q != "pausa": me.mostrar(q)
		elif q in ["mapa", "filtro"]:
			p.jogar(); p.hora = 10.0; p.mapa.grupos = []; p.abrir_mapa(true); p.mapa.zoom = .55; p.mapa.centro = Vector2(-900, 300)
			if q == "filtro": p.mapa.filtrar("servicos")
		else:
			var m: Dictionary = (tr.servicos + tr.missoes.garagens).filter(func(x): return x.t == onde or x.id == onde)[0]
			if m.id != ant: ant = m.id; p.saltar(Vector2(m.paragens[0].p.x, m.paragens[0].p.z)); while p.a_saltar: await t.get_tree().process_frame
			p.carro.repor(m.paragens[0].p + Vector3(0, .3, 0), m.r); await t.passos(90); p.abrir_local(m)
			if q == "stand": me._ver_carro(m.f.carros[2])
			if q == "pecas": me._ver_peca(0, 3, 0)
			if q == "jantes": me.aba = "jantes"; me._ver_jante(2, 6)
			if q == "pintura": me._ver_cor(7)
			if q == "pecas" or q == "jantes": me.aba = q; me.mostrar("garagem")
		var u := Time.get_ticks_msec(); while Time.get_ticks_msec() - u < 1300: await t.get_tree().process_frame      # a passagem entre ecras anda em tempo real
		RenderingServer.render_loop_enabled = true; for k in 6: await t.get_tree().process_frame
		await RenderingServer.frame_post_draw; t.get_viewport().get_texture().get_image().save_png("/tmp/menu_%s.png" % q); RenderingServer.render_loop_enabled = false; print("menu ", q)
## contas da ficha da garagem contra os limites medidos nos testes de fisica: --teste=ficha
func ficha(t) -> void:
	var u := Time.get_ticks_usec()
	for c in Garagem.CARROS: Garagem.resumo_de(c.id, {})
	print("   resumo dos carros todos: %.1f ms" % ((Time.get_ticks_usec() - u) / 1000.0))
	for c in Garagem.CARROS: var r := Garagem.resumo_de(c.id, {}); var L: Array = t.LIM[c.id]; t.ok("velocidade de " + c.n, r.vel > L[2] - 3 and r.vel < L[3] + 12, "%.0f, medida entre %d e %d" % [r.vel, L[2], L[3]])
	var a := Garagem.resumo_de("vale", {}); for m in [["motor", "cv"], ["motor", "vel"], ["travoes", "trav"], ["pneus", "curva"], ["suspensao", "curva"]]: t.ok("%s melhora %s" % m, Garagem.resumo_de("vale", {m[0]: 1})[m[1]] > a[m[1]])
	var me = t.principal.menus; var p = t.principal; p.jogar(); p.abrir_mapa(true); var mp: MapaGrande = p.mapa; for i in 200: await t.get_tree().process_frame
	var todos := mp.lista.get_child_count(); mp.filtrar("bombas"); for i in 60: await t.get_tree().process_frame
	t.ok("so bombas", mp.filtros.posto and not mp.filtros.corrida and not mp.filtros.servicos and mp.lista.get_child_count() < todos / 3, "%d de %d linhas" % [mp.lista.get_child_count(), todos]); mp.filtrar("corridas"); t.ok("junta corridas", mp.filtros.posto and mp.filtros.corrida and not mp.filtros.taxi); mp.filtrar("bombas"); mp.filtrar("corridas"); t.ok("tirar o ultimo mostra tudo", mp.filtros.values().all(func(x): return x)); for i in 200: await t.get_tree().process_frame
	t.ok("lista completa outra vez", mp.lista.get_child_count() == todos, mp.lista.get_child_count()); for i in 3: mp._lista()
	for i in 200: await t.get_tree().process_frame
	t.ok("listas seguidas nao se misturam", mp.lista.get_child_count() == todos, mp.lista.get_child_count()); u = Time.get_ticks_usec(); mp._lista(); print("   abrir a lista: %.1f ms na primeira imagem" % ((Time.get_ticks_usec() - u) / 1000.0)); p.jogar()
	for x in ["raiz", "def", "creditos"]: me.mostrar(x); t.ok("creditos em " + x, me.coluna.find_children("*", "Button", true, false).size() > 0)
