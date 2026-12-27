extends RefCounted
## Pausa suave: Esc e mapa abrandam ate parar, nada anda enquanto o menu esta aberto e o carro volta com a velocidade que levava.
var t; var p
func tecla(k: int) -> void:
	for v in [true, false]: var e := InputEventKey.new(); e.physical_keycode = k; e.keycode = k; e.pressed = v; Input.parse_input_event(e)
	Input.flush_buffered_events()
func espera(f: Callable) -> int:      # ms ate acontecer; -1 se nao acontecer em 3 s
	var u := Time.get_ticks_msec()
	while not f.call():
		if Time.get_ticks_msec() - u > 3000: return -1
		await t.get_tree().process_frame
	return Time.get_ticks_msec() - u
func quadros(ms: int) -> void: var u := Time.get_ticks_msec(); while Time.get_ticks_msec() - u < ms: await t.get_tree().process_frame
func correr(teste, _op) -> void:
	t = teste; p = t.principal; p.d.transito = 2; p.aplicar(); p.jogar(); await t.passos(60); p._repor_estrada(); p.transito.repovoar(); await t.passos(60); t.manda = true; var c: Carro = p.carro
	for caso in [["Esc", KEY_ESCAPE, p.menus], ["mapa", KEY_M, p.mapa]]:
		p._repor_estrada(); await t.passos(60); c.alvo_trav = 0; c.linear_velocity = -c.global_transform.basis.z * 14.0; await t.passos(30); var v0 := c.vel; var hora: float = p.hora
		var a := Time.get_ticks_usec(); tecla(caso[1]); var us := Time.get_ticks_usec() - a; t.ok(caso[0] + ": o ecra abre logo", caso[2].visible and not p.jogando and p.suspenso, "%.1f ms" % (us / 1000.0))
		await t.get_tree().process_frame; t.ok("  nao para de repente", Engine.time_scale > .8, "tempo a %.2f" % Engine.time_scale)
		var antes: Vector3 = c.global_position; var ult := 1.0; var desce := true; var u := Time.get_ticks_msec()
		while Engine.time_scale > 0 and Time.get_ticks_msec() - u < 3000: await t.get_tree().process_frame; desce = desce and Engine.time_scale <= ult; ult = Engine.time_scale
		t.ok("  abranda sempre ate parar", desce and Engine.time_scale == 0, "%d ms, andou %.1f m" % [Time.get_ticks_msec() - u, c.global_position.distance_to(antes)])
		var pos := {c: c.global_position}; for q in p.transito.carros: if q.visible: pos[q] = q.global_position
		hora = p.hora; await quadros(700); var m := 0.0; for q in pos: m = maxf(m, q.global_position.distance_to(pos[q]))
		t.ok("  em pausa nada anda", m < .001 and p.hora == hora and pos.size() > 3, "%d carros, %.3f m" % [pos.size(), m]); t.ok("  ecra completo e HUD escondido", caso[2].modulate.a == 1 and not p.hud.visible)
		var v1 := c.vel; tecla(caso[1]); t.ok("  volta ao jogo", p.jogando and not p.suspenso); var ms := await espera(func(): return p.tr_v == 0 and not caso[2].visible); await t.passos(2)
		t.ok("  acabou a volta", ms > 0 and Engine.time_scale == 1 and p.hud.visible and p.hud.modulate.a == 1, "%d ms" % ms); t.ok("  mantem a velocidade", absf(c.vel - v0) < 3 and v1 > 5, "%.0f km/h antes, %.0f em pausa, %.0f depois" % [v0 * 3.6, v1 * 3.6, c.vel * 3.6])
	# mudar de ideias a meio, e carregar muitas vezes seguidas
	tecla(KEY_ESCAPE); await quadros(150); tecla(KEY_ESCAPE); t.ok("Esc a meio volta para tras", p.jogando); await quadros(700); t.ok("  e fica a jogar", p.tr_v == 0 and Engine.time_scale == 1 and not p.menus.visible)
	for k in 11: tecla([KEY_ESCAPE, KEY_M][k % 2]); await quadros(40)
	await quadros(700); t.ok("teclas seguidas: estado certo", p.suspenso != p.jogando and (Engine.time_scale == 0) == p.suspenso and int(p.menus.visible) + int(p.mapa.visible) == int(p.suspenso), "jogando %s" % p.jogando)
	if p.suspenso: p.jogar(); await quadros(600)
	p.pausa(); await quadros(600); p.abrir_mapa(true); await quadros(500); t.ok("do menu para o mapa", p.mapa.visible and not p.menus.visible and p.suspenso); p.pausa(); await quadros(500); t.ok("  Mapa e menu outra vez", p.menus.visible and not p.mapa.visible)
	p.gar.atual = "estrela"; p.atualizar_carro(); t.ok("trocar de carro em pausa acorda o jogo", Engine.time_scale == 1 and p.parado()); await t.passos(60); p.jogar(); await t.passos(5); t.ok("  e joga", p.jogando and not p.carro.freeze and not p.menus.visible)
	p.pausa(); await quadros(600); p.para_inicio(); await t.passos(5); t.ok("menu inicial a partir da pausa", Engine.time_scale == 1 and p.carro.freeze and p.menus.inicio and p.menus.modulate.a == 1 and p.amb.environment.adjustment_brightness == 1.0)
	p.jogar(); await t.passos(5); var pr: Dictionary = p.trab.provas.filter(func(x): return x.t == "contra")[0]; p.carro.repor(pr.paragens[0].p + Vector3(0, .3, 0), 0); await t.passos(60); p.trab.aceitar(); await t.passos(10); t.ok("contagem da prova", p.trab.fase == "contagem"); var ct: float = p.trab.prova.cont
	p.abrir_mapa(true); await quadros(700); t.ok("  a contagem para com o mapa", p.trab.prova.cont > ct - .5, "%.2f s" % (ct - p.trab.prova.cont)); p.trab.desistir(); p.jogar(); await quadros(600); t.ok("  desistir no mapa deixa conduzir", not p.carro.freeze and p.jogando and p.trab.ativo.is_empty())
