extends RefCounted
## Teste do som, em tempo real: godot --headless --path jogo -- --teste=som [PASTA [carro|rua]]   (sem --fixed-fps)
## Conduz por varias situacoes, grava a mistura final e verifica que cada som aparece quando deve. CARRO=0..5
var T; var p; var c: Carro; var s: Som; var grava := AudioEffectRecord.new(); var pasta := ""
func correr(teste, op: PackedStringArray) -> void:
	T = teste; p = T.principal; c = p.carro; s = p.som; pasta = op[0] if op.size() else ""; Engine.max_fps = 60; p.d.vol = .8; p.jogando = true; p.set_process(true)
	AudioServer.add_bus_effect(0, grava); var m: Mundo = p.mundo; var amb: Ambiente = p.get_node("Ambiente"); var alt := m.alt.duplicate(); var sup := m.sup.duplicate()
	print("  motor: ", s.tipo, ", camadas ", s.cam.size(), ", leitores ", s.get_child_count() + amb.get_child_count())
	var usados := {}; var maus := []
	for f in Garagem.CARROS: var k := Som.tipo_de(Garagem.dados(f.id)); if usados.has(k): maus.append("%s = %s" % [f.id, usados[k]]); usados[k] = f.id
	T.ok("cada carro tem um motor so dele", maus.is_empty(), "%d carros %s" % [Garagem.CARROS.size(), maus])
	if op.size() < 2 or op[1] != "rua": await _carro(m)
	if op.size() < 2 or op[1] != "carro": m.alt = alt; m.sup = sup; await _rua(m, amb)
## numa pista plana virtual
func _carro(m: Mundo) -> void:
	m.alt.fill(500.0); m.sup.fill(1); m.process_mode = Node.PROCESS_MODE_DISABLED
	for b in m.blocos.values(): if b.perto: m._perto(b, false)
	p.cam.modo = 0; c.auto = true; c.repor(Vector3(0, 500.1, 1900), 0); c.alvo_trav = .3; await _seg("1_ralenti", 3); T.ok("ao ralenti ouve-se o motor", _motor() > .02, _motor()); T.ok("ao ralenti nao ha pneus nem vento", _vol("rolar_asfalto") < .01 and _vol("vento_carro") < .01 and _vol("chiar_frente") < .01)
	c.alvo_trav = 0; c.alvo_acel = 1; var g := await _seg("2_acelerar", 11, true); T.ok("o som do motor nao falha a acelerar", g > .5, "volume minimo/maximo %.2f" % g); T.ok("rolamento e vento com a velocidade", _vol("rolar_asfalto") > .2 and _vol("vento_carro") > .1, "%.0f km/h" % (c.vel * 3.6))
	c.alvo_acel = 0; await _seg("3_largar_gas", 3); T.ok("valvula do turbo ao largar o gas, menos no gasoleo", (s.contas.get("valvula", 0) > 0) == (Som.TIPOS[s.tipo].valvula > 0), s.contas.get("valvula", 0)); T.ok("estouros so nos desportivos", (_n("estouro") > 0) == (Som.TIPOS[s.tipo].estouros > 0), _n("estouro"))
	c.alvo_trav = 1; await _seg("4_travar", 2.2); T.ok("ABS", s.contas.get("abs", 0) > 3, s.contas.get("abs", 0)); await _espera(4); T.ok("parado: travoes e pneus calados", _vol("travar") < .01 and _vol("rolar_asfalto") < .01)
	c.repor(Vector3(0, 500.1, 1500), 0); c.linear_velocity = Vector3(0, 0, -19)
	for r in c.rodas: r.w = 19 / c.d.raio
	c.mudanca = 2; c.alvo_trav = 0; c.alvo_acel = .6; c.alvo_dir = .9; await _espera(.4); c.mao = 1; var mx := 0.0; _inicio()
	for k in 180: await p.get_tree().process_frame; mx = maxf(mx, maxf(_vol("chiar_tras"), _vol("chiar_frente")))
	c.mao = 0; _fim("5_derrapar"); T.ok("o chiar ouve-se por baixo do arrastar", mx > .1 and mx < .3, mx); T.ok("borracha a arrastar", _vol("derrapar_asfalto") > .2 or mx > .15, _vol("derrapar_asfalto")); T.ok("chiar sem subir de tom", s.p.chiar_tras.pitch_scale < 1 and s.p.chiar_frente.pitch_scale < 1); T.ok("travao de mao", s.contas.get("travao_mao", 0) == 1)
	for q in [[3, "rolar_terra", "6_terra"], [2, "rolar_paralelo", "7_paralelo"], [4, "rolar_erva", "8_erva"]]: m.sup.fill(q[0]); c.repor(Vector3(0, 500.1, 1500), 0); c.linear_velocity = Vector3(0, 0, -14); c.we = 200; c.alvo_dir = 0; c.alvo_acel = .3; c.mudanca = 2; await _seg(q[2], 2.5); T.ok("piso " + q[1], _vol(q[1]) > .2 and _vol("rolar_asfalto") < .02, _vol(q[1]))
	m.sup.fill(1); var n0 := _n("suspensao"); c.repor(Vector3(0, 501.0, 1500), 0); c.linear_velocity = Vector3(0, 0, -10); await _seg("9_salto", 1.5); T.ok("pancada da suspensao ao aterrar", _n("suspensao") > n0, _n("suspensao") - n0)
	_inicio(); c.bater(Vector3(0, .5, -2), Vector3(0, 0, 1), 2.0); await _espera(.8); c.bater(Vector3(0, .5, -2), Vector3(0, 0, 1), 9.0); await _espera(1.2); _fim("10_embates"); T.ok("embate leve e forte", _n("embate_leve") >= 1 and _n("embate_forte") == 1); c.reparar(); T.ok("reparar nao soa a embate", _n("embate_forte") == 1)
	c.alvo_acel = 1; c.repor(Vector3(0, 500.1, 1900), 0); p.cam.modo = 2; await _seg("11_dentro", 6); T.ok("dentro do carro o som fica abafado", (AudioServer.get_bus_effect(AudioServer.get_bus_index("Rua"), 0) as AudioEffectFilter).cutoff_hz < 1500); p.cam.modo = 0
## mundo real: mata de dia, aldeia com transito, noite e sinos
func _rua(m: Mundo, amb: Ambiente) -> void:
	m.process_mode = Node.PROCESS_MODE_INHERIT; c.alvo_acel = 0; c.alvo_trav = 1; c.mao = 0; s.contas.clear(); var mata := Vector3.ZERO; var melhor := -1.0
	for i in 400: var o := Vector3(randf_range(-1500, 1500), 0, randf_range(-1500, 1500)); amb._zona(o); mata = o if amb.mata > melhor else mata; melhor = maxf(melhor, amb.mata)
	_por(mata); p.hora = 10.0; p.ritmo = 0; await _espera(6); await _seg("12_mata_dia", 5); T.ok("mata de dia: passaros e nada de grilos", amb.mata > .7 and amb.g.amb_passaros > .5 and amb.g.amb_grilos < .02, amb.g); p.hora = 23.0; await _espera(6); await _seg("13_mata_noite", 5); T.ok("noite: grilos em vez de passaros", amb.g.amb_grilos > .3 and amb.g.amb_passaros < .05, amb.g)
	var ig: Vector3 = amb.igrejas[0]; _por(ig + Vector3(40, 0, 60)); p.jogando = true; p.hora = 8.995; p.ritmo = 30.0; _inicio(); await _espera(9); _fim("14_sinos"); T.ok("o sino da as 9 horas", amb.badaladas >= 3, "%d badaladas em 9 s, igreja a %.0f m" % [amb.badaladas, ig.distance_to(c.global_position)])
	p.transito.maximo = 20; p.d.transito = 3; p.hora = 17.5; _por(Vector3(-1731, 0, 80)); p.transito.repovoar(); var viz := 0; var pico := 0.0; _inicio()
	for k in 1200: await p.get_tree().process_frame; p.transito.maximo = 20; viz = maxi(viz, amb.viz.filter(func(z): return z.de != null).size()); for z in amb.viz: pico = maxf(pico, z.vol)
	_fim("15_transito"); T.ok("ouvem-se os carros do transito", viz > 0 and pico > .9, "ate %d ao mesmo tempo" % viz)
	var us := 0
	for k in 300: var t0 := Time.get_ticks_usec(); s.actualizar(false, 0); s._physics_process(1 / 120.0); amb._process(1 / 60.0); us += Time.get_ticks_usec() - t0
	T.ok("custo por fotograma abaixo de 0,3 ms", us / 300 < 300, "%.3f ms" % (us / 300000.0)); var ant := s; p.carro_atual = ""; p.atualizar_carro(); await _espera(.5); T.ok("trocar de carro mantem um so ambiente", p.find_children("Ambiente*", "", false, false).size() == 1 and p.som != ant)
func _por(o: Vector3) -> void: c.repor(Vector3(o.x, p.mundo.altura(o.x, o.z) + .2, o.z), 0); p.mundo.actualizar(c.global_position)
func _espera(t: float) -> void: await p.get_tree().create_timer(t).timeout
func _inicio() -> void: grava.set_recording_active(true)
func _fim(n: String) -> void:
	var w := grava.get_recording(); grava.set_recording_active(false)
	if w and pasta != "": w.save_to_wav(pasta.path_join(n + ".wav"))
func _seg(n: String, t: float, motor := false) -> float:
	_inicio(); var a := 1e9; var b := 0.0; var t0 := Time.get_ticks_msec()
	while Time.get_ticks_msec() - t0 < t * 1000: await p.get_tree().process_frame; if motor and Time.get_ticks_msec() - t0 > 700: var q := _motor(); a = minf(a, q); b = maxf(b, q)
	_fim(n); return a / maxf(b, .001)
func _vol(n: String) -> float: return db_to_linear(s.p[n].volume_db)
func _motor() -> float:
	var x := 0.0
	for l in s.cam: for j in 2: x += db_to_linear(l[1 + j].volume_db)
	return x
func _n(q: String) -> int:
	var x := 0
	for k in s.contas: if k.begins_with(q): x += s.contas[k]
	return x
