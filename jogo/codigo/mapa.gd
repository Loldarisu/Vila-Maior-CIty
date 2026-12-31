class_name MapaGrande extends Control
## Mapa em ecra inteiro: zoom no cursor, arrastar, marcas de trabalhos e corridas, filtros por grupo, lista e percurso no GPS.
var p; var tr: Trabalhos; var fundo: Texture2D; var tam := 4096.0; var area := Rect2(-2048, -2048, 4096, 4096); var zoom := .5; var centro := Vector2.ZERO; var locais: Array = []; var visto := 0; var espera := 0.0; var arrasta := false; var moveu := 0.0; var sel := {}; var ponto := Vector2.INF; var ponto_n := ""; var sitios: Array = []; var sobre := {}; var filtros := {encomenda = true, refeicao = true, taxi = true, ctt = true, corrida = true, corrida_dia = true, circuito = true, elimina = true, arranque = true, contra = true, velocidade = true, drift = true, estaciona = true, rali = true, mario = true, encontro = true, reboque = true, teste = true, raro = true, fuga = true, servicos = true, posto = true, radar = true}
var lados: PanelContainer; var lista: VBoxContainer; var ficha: VBoxContainer; var cab: Label; var tela: Control; var ruas: Array = []; var antes := Vector2.ZERO
var chao: Node2D; var ch_zoom := 0.0; var ch_centro := Vector2.ZERO; var ch_vis := Rect2(); var ch_t := 0.0; var ch_z := 0.0      # camada das ruas: arrastar so a desloca, sem a desenhar outra vez
const LARG := 500.0
var volta: Volta      # o verde a volta do mapa
## filtros no cimo do mapa: cada um junta os tipos de um grupo e mostra o simbolo do primeiro
const GRUPOS := [["trabalhos", "Trabalhos", ["taxi", "refeicao", "encomenda", "ctt"]], ["corridas", "Corridas", ["corrida", "corrida_dia", "circuito", "elimina", "arranque", "contra", "velocidade", "drift", "estaciona", "rali"]], ["missoes", "Missões", ["mario", "encontro", "reboque", "teste", "raro", "fuga"]], ["servicos", "Oficinas e lojas", ["servicos"]], ["bombas", "Bombas", ["posto"]], ["radares", "Radares", ["radar"]]]
var grupos: Array = []      # grupos escolhidos; vazio mostra tudo
var barra: HBoxContainer
const RUA := {motorway = [Color(.36, .60, .92), 2.2], primary = [Color(.96, .76, .38), 1.7], secondary = [Color(.92, .84, .56), 1.5], tertiary = [Color(.93, .93, .88), 1.35], track = [Color(.52, .47, .38), .6], pedestrian = [Color(.52, .52, .52), .6]}

func preparar(principal) -> void:
	p = principal; tr = p.trab; tam = float(maxi(p.mundo.med.x, p.mundo.med.y)); area = Rect2(p.mundo.org, p.mundo.med); fundo = load(p.MAPA + "/mapa_grande.png"); set_anchors_and_offsets_preset(PRESET_FULL_RECT); volta = Volta.ler(p.MAPA); locais = p.mundo.info.localidades.filter(func(q): return p.mundo.no_mapa(q.x, q.z, 0))
	var l := []
	for e in p.mundo.estradas:
		var v := PackedVector2Array(); for q in e.p: v.append(Vector2(q[0], q[2]))
		var r := Rect2(v[0], Vector2.ZERO); for q in v: r = r.expand(q)
		var s: Array = RUA.get(e.c, [Color(.70, .73, .76), 1.0]); l.append({v = v, r = r.grow(4), w = float(e.w), cor = s[0], imp = s[1], n = e.n, comp = r.size.length()})
	l.sort_custom(func(a, b): return a.imp < b.imp); ruas = l
	var f := ColorRect.new(); f.color = volta.cor; f.set_anchors_and_offsets_preset(PRESET_FULL_RECT); add_child(f)
	var base := Control.new(); base.set_anchors_and_offsets_preset(PRESET_FULL_RECT); base.clip_contents = true; base.mouse_filter = MOUSE_FILTER_IGNORE; add_child(base); chao = Node2D.new(); chao.draw.connect(_desenhar_ruas); base.add_child(chao)
	tela = Control.new(); tela.set_anchors_and_offsets_preset(PRESET_FULL_RECT); tela.clip_contents = true; tela.draw.connect(_desenhar); tela.gui_input.connect(_rato); add_child(tela)
	lados = PanelContainer.new(); lados.set_anchors_and_offsets_preset(PRESET_LEFT_WIDE); lados.offset_right = LARG; lados.add_theme_stylebox_override("panel", Tema.caixa(Color(.035, .042, .052, .95), 0, 24)); add_child(lados); var v := VBoxContainer.new(); v.add_theme_constant_override("separation", 10); lados.add_child(v)
	v.add_child(Tema.rot("Mapa", 42, true)); cab = Tema.rot("", 18, false, Tema.SUAVE); v.add_child(cab); v.add_child(HSeparator.new()); var sc := ScrollContainer.new(); sc.size_flags_vertical = SIZE_EXPAND_FILL; sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED; v.add_child(sc); lista = VBoxContainer.new(); lista.size_flags_horizontal = SIZE_EXPAND_FILL; lista.add_theme_constant_override("separation", 6); sc.add_child(lista)
	ficha = VBoxContainer.new(); ficha.add_theme_constant_override("separation", 8); v.add_child(ficha); v.add_child(HSeparator.new()); v.add_child(Tema.rot("Roda do rato: zoom · Arrastar: mover\nClique numa marca ou numa rua: ver e ir para lá\nClique direito: marcar destino · Espaço: centrar no carro \nM ou Esc: fechar", 14, false, Tema.SUAVE))
	barra = HBoxContainer.new(); barra.position = Vector2(LARG + 24, 24); barra.add_theme_constant_override("separation", 8); add_child(barra); _filtros()
	if FileAccess.file_exists(p.MAPA + "/sitios.json"): sitios = JSON.parse_string(FileAccess.get_file_as_string(p.MAPA + "/sitios.json"))      # sitios para visitar: [{n, x, z}]
	visibility_changed.connect(func(): if is_visible_in_tree(): abrir())
static func _cx(c: Color, icone: bool) -> StyleBoxFlat: var b := Tema.caixa(c, 8, 11); b.content_margin_left = 48.0 if icone else 16.0; b.content_margin_right = 16; return b
func _filtros() -> void:
	for c in barra.get_children(): barra.remove_child(c); c.queue_free()
	for g in [["", "Tudo", []]] + GRUPOS:
		if g[0] == "radares" and not p.d.multas: continue
		var sim: bool = grupos.is_empty() if g[0] == "" else g[0] in grupos; var b := Button.new(); b.text = g[1]; b.toggle_mode = true; b.button_pressed = sim; b.focus_mode = FOCUS_NONE; b.add_theme_font_size_override("font_size", 19); b.add_theme_stylebox_override("normal", _cx(Color(.035, .042, .052, .88), g[0] != "")); b.add_theme_stylebox_override("hover", _cx(Color(.16, .18, .21, .95), g[0] != "")); b.add_theme_stylebox_override("pressed", _cx(Tema.REALCE, g[0] != "")); barra.add_child(b); b.pressed.connect(func(): filtrar(g[0]))
		if g[0] != "": var ic: String = "oficina" if g[0] == "servicos" else g[2][0]; b.draw.connect(func(): Icones.desenhar(b, ic, Vector2(27, b.size.y * .5), 12, false))
## escolher um grupo mostra so esse; escolher mais junta-os; tirar o ultimo, ou "Tudo", mostra tudo outra vez
func filtrar(g: String) -> void:
	if g == "": grupos = []
	elif g in grupos: grupos.erase(g)
	else: grupos.append(g)
	for x in GRUPOS: for k in x[2]: filtros[k] = grupos.is_empty() or x[0] in grupos
	if sel.has("t") and not _ve(sel): sel = {}; _ficha()
	sobre = {}; _filtros(); _lista()
## tipo que manda no filtro desta marca, e se esta a vista
func _ve(x: Dictionary) -> bool: return filtros.corrida if x.t == "taca" else filtros.posto if x.t == "posto" else filtros.servicos if x.has("f") else filtros.get(x.t, true)
func abrir() -> void: centro = Vector2(p.carro.global_position.x, p.carro.global_position.z); zoom = 1.0; sel = {}; ponto = Vector2.INF; ch_zoom = 0; _filtros(); _lista(); _ficha()
var t_ant := 0
func _process(_dt: float) -> void:
	if not is_visible_in_tree(): return
	var agora := Time.get_ticks_msec(); var dt := minf((agora - t_ant) / 1000.0, .1); t_ant = agora      # tempo real: com o jogo em pausa o outro pode parar
	var j := Vector2(Input.get_joy_axis(0, JOY_AXIS_LEFT_X), Input.get_joy_axis(0, JOY_AXIS_LEFT_Y)); if j.length() > .2: centro += j * dt * 700 / zoom
	var g := Input.get_joy_axis(0, JOY_AXIS_TRIGGER_RIGHT) - Input.get_joy_axis(0, JOY_AXIS_TRIGGER_LEFT); if absf(g) > .1: _zoom(1 + g * dt * 1.6, _meio())
	centro = centro.clamp(area.position, area.end); espera -= dt; _mover_ruas(dt)
	# marcas, percurso e legenda: so quando algo muda, e duas vezes por segundo para o resto
	var k := hash([centro, zoom, tela.size, sel.get("id"), sobre.get("id"), ponto, tr.destino, tr.rota.size(), filtros]); if k != visto or espera <= 0: visto = k; espera = .5; tela.queue_redraw()
func _unhandled_input(e: InputEvent) -> void:
	if not is_visible_in_tree() or p.a_fechar(self): return
	if e is InputEventKey and e.pressed and e.keycode == KEY_SPACE: centro = Vector2(p.carro.global_position.x, p.carro.global_position.z); get_viewport().set_input_as_handled()
	if e is InputEventKey and e.pressed and not e.echo and e.keycode == KEY_T and p.d.saltar and alvo() != Vector2.INF: get_viewport().set_input_as_handled(); _saltar(); return
	if e is InputEventJoypadButton and e.pressed and e.button_index == JOY_BUTTON_A: _carregar(_meio(), 60); get_viewport().set_input_as_handled()

# ------------------------------------------------------------------ coordenadas e rato
func _meio() -> Vector2: return Vector2(LARG + (tela.size.x - LARG) * .5, tela.size.y * .5)
func ecra(q: Vector2) -> Vector2: return _meio() + (q - centro) * zoom
func mundo(e: Vector2) -> Vector2: return centro + (e - _meio()) / zoom
func _zoom(f: float, e: Vector2) -> void: var a := mundo(e); zoom = clampf(zoom * f, maxf((tela.size.y - 40) / tam, .12), 6.0); centro += a - mundo(e)
func _marca(e: Vector2, r := 24.0) -> Dictionary:
	var m := {}; var d := r
	for x in tr.lista + tr.provas + tr.missoes.lista + _sitios():
		if not _ve(x): continue
		var q := ecra(Vector2(x.paragens[0].p.x, x.paragens[0].p.z)).distance_to(e); if q < d: d = q; m = x
	return m
## garagens do jogador, oficinas, stands e bombas
func _sitios() -> Array: return tr.servicos + tr.lojas + tr.missoes.garagens.filter(func(g): return p.gar.tem_garagem(g.id))
func _rato(e: InputEvent) -> void:
	if e is InputEventMouseButton:
		if e.button_index == MOUSE_BUTTON_WHEEL_UP and e.pressed: _zoom(1.18, e.position)
		elif e.button_index == MOUSE_BUTTON_WHEEL_DOWN and e.pressed: _zoom(1 / 1.18, e.position)
		elif e.button_index == MOUSE_BUTTON_LEFT:
			if e.pressed: arrasta = true; moveu = 0; antes = e.position
			else:
				arrasta = false
				if moveu < 6: _carregar(e.position)
		elif e.button_index == MOUSE_BUTTON_RIGHT and e.pressed and tr.ativo.is_empty():
			var q := mundo(e.position); var m := tr.rede.perto(Vector3(q.x, p.mundo.altura(q.x, q.y), q.y)); if not m.is_empty(): tr.ir_para(m.p, "Ponto no mapa"); sel = {}; _ficha()
	elif e is InputEventMouseMotion:
		if arrasta: centro -= e.relative / zoom; moveu += e.relative.length()
		else: sobre = _marca(e.position)
## clique: numa marca mostra-a; no resto do mapa escolhe esse ponto (outro clique no mesmo sitio larga-o)
func _carregar(e: Vector2, r := 24.0) -> void:
	var m := _marca(e, r); _escolher(m); if m.size() or not p.d.saltar or tr.ativo.size(): return
	var q := mundo(e); if p.mundo.no_mapa(q.x, q.y, 0): _por_ponto(q, "")
func _por_ponto(q: Vector2, n: String, centrar := false) -> void:
	var e: Dictionary = p.mundo.estrada_para(q); if e.is_empty(): return
	sel = {}; ponto = q if n else Vector2(e.p.x, e.p.z); var rua := String(p.mundo.estradas[e.i].n); ponto_n = n if n else rua if rua else "Estrada sem nome"; if centrar: centro = q; zoom = maxf(zoom, 1.4)
	_ficha()
func alvo() -> Vector2: return Vector2(sel.paragens[0].p.x, sel.paragens[0].p.z) if sel.size() else ponto
func _saltar() -> void:
	if p.pode_saltar(): p.saltar(alvo())
func _escolher(m: Dictionary, centrar := false) -> void:
	sel = m; ponto = Vector2.INF; if centrar and m.size(): centro = Vector2(m.paragens[0].p.x, m.paragens[0].p.z); zoom = maxf(zoom, .9)
	_ficha()

# ------------------------------------------------------------------ painel
var vez := 0      # cada lista nova tem um numero: a que ainda se estava a fazer para
func _lista() -> void:
	vez += 1
	for c in lista.get_children(): lista.remove_child(c); c.queue_free()
	cab.text = "Dia %d · %02d:%02d · %s · Nível %d" % [tr.dia, int(p.hora), int(fmod(p.hora, 1) * 60), Trabalhos.eur(tr.dinheiro), p.gar.nivel()]
	var gs := []
	for noite in [false, true]: var q := tr.missoes.lista.filter(func(m): return (m.t in Missoes.DE_NOITE) == noite); if q.size(): gs.append(["Missões da noite" if noite else "Missões do dia", q, tr.aberto(q[0]), tr.horario(q[0])])
	for m in tr.lista: gs.append([Icones.NOME[m.t], [m], tr.aberto(m), tr.horario(m)])
	for k in Provas.TIPOS: var q := tr.provas.filter(func(m): return m.t == k); if q.size(): gs.append([Icones.NOME[k], q, tr.aberto(q[0]), tr.horario(q[0])])
	gs.sort_custom(func(a, b): return int(a[2]) > int(b[2])); var ev: Eventos = tr.eventos; var ta := ev.disponiveis().map(func(t): return ev.ficha(t)); if ta.size(): gs.push_front(["Taças", ta, true, ""])
	var hj := ev.hoje(); if hj.size(): gs.push_front(["Prova do dia" + (": prémio a dobrar" if ev.dobra(hj) else " (já ganhaste)"), [hj], tr.aberto(hj), tr.horario(hj)])
	gs = gs.filter(func(g): return g[1].is_empty() and filtros.encomenda or g[1].any(_ve)); if not filtros.servicos: gs = gs.filter(func(g): return not g[1].any(func(m): return m.has("f")))
	if filtros.servicos: gs.append(["Garagens, oficinas e stands", _sitios().filter(func(m): return m.t != "posto" and m.t != "loja" and (m.t != "oficina" or m.f.has("faz"))), true, ""]); gs.append(["Lojas e restaurantes", tr.lojas, true, ""])
	if filtros.posto: gs.append(["Bombas", _sitios().filter(func(m): return m.t == "posto"), true, ""])
	if p.d.saltar and sitios.size() and grupos.is_empty():
		var b := Button.new(); b.text = "Sítios para visitar (%d)" % sitios.size(); b.add_theme_font_size_override("font_size", 18); lista.add_child(b); var cx := VBoxContainer.new(); cx.visible = false; lista.add_child(cx); b.pressed.connect(func(): cx.visible = not cx.visible)
		for s in sitios: var x := Button.new(); x.text = s.n; x.clip_text = true; x.alignment = HORIZONTAL_ALIGNMENT_LEFT; x.add_theme_font_size_override("font_size", 16); x.pressed.connect(func(): _por_ponto(Vector2(s.x, s.z), s.n, true)); cx.add_child(x)
		lista.add_child(Control.new())
	if gs.is_empty(): lista.add_child(Tema.rot("Os radares estão marcados no mapa.", 16, false, Tema.SUAVE))
	_encher(gs, vez)
## poucos botoes por imagem, para o mapa abrir sem soluco
const POR_IMAGEM := 6
func _encher(gs: Array, v: int) -> void:
	var n := 0
	for g in gs:
		var h := HBoxContainer.new(); lista.add_child(h); var a := Tema.rot(g[0], 20, true); a.size_flags_horizontal = SIZE_EXPAND_FILL; h.add_child(a); h.add_child(Tema.rot("Aberto" if g[2] else g[3], 14, false, Icones.COR.destino if g[2] else Tema.SUAVE))
		if g[1].is_empty(): lista.add_child(Tema.rot("Já fizeste todos. Há mais amanhã.", 15, false, Tema.SUAVE))
		for m in g[1]:
			n += 1
			if n % POR_IMAGEM == 0:
				await get_tree().process_frame
				if v != vez: return
			var b := Cartao.new(m.titulo, _detalhe(m), Trabalhos.eur(m.pag) if not m.has("loja") and int(m.get("pag", 0)) > 0 else "", 62); b.icone = m.t; b.tam = 19; b.tam_sub = 16; b.modulate.a = 1.0 if g[2] else .55; b.pressed.connect(func(): _escolher(m, true)); lista.add_child(b)
			if int(tr.medalhas.get(m.get("id"), 0)) > 0: b.medalha = Painel.METAL[int(tr.medalhas[m.id])]
		lista.add_child(Control.new())
func _detalhe(m: Dictionary) -> String:
	if m.t == "taca": return ("Prova %d de 3" % (tr.eventos.atual.etapa + 1) if tr.eventos.atual.get("id") == m.taca.id else "Ganha" if tr.eventos.ganhas.get(m.taca.id, 9) == 1 else "Três provas")
	return m.paragens[0].nome if m.dist < 1 else "%s · %.1f km" % [m.paragens[0].nome, m.dist / 1000] if m.t != "estaciona" else "Entre dois carros"
const REGRA := {corrida = "Chega primeiro à meta.", corrida_dia = "Chega primeiro à meta.", circuito = "Várias voltas ao mesmo percurso. Chega primeiro.", elimina = "De tempos a tempos sai quem for em último. Sê o que fica.", arranque = "Espera pelo verde e ganha a reta. Cada vitória traz um adversário melhor.", contra = "Faz o percurso no menor tempo.", velocidade = "Passa na meta o mais depressa que conseguires.", drift = "Junta pontos com o carro a deslizar. Bater anula o drift.", rali = "Contra o relógio, com terra pelo caminho. O copiloto avisa as curvas.", estaciona = "Estaciona em paralelo, depressa e sem tocar nos outros."}
func _ficha() -> void:
	for c in ficha.get_children(): c.queue_free()
	var bt := func(t: String, f: Callable): var b := Button.new(); b.text = t; b.add_theme_font_size_override("font_size", 19); b.pressed.connect(f); ficha.add_child(b); return b
	if tr.ativo.size(): ficha.add_child(Tema.rot("Em curso: " + tr.ativo.titulo, 18, true)); bt.call("Desistir", func(): tr.desistir(); _lista(); _ficha()); return
	if sel.is_empty() and ponto != Vector2.INF:
		var n := Tema.rot(ponto_n, 22, true); n.autowrap_mode = TextServer.AUTOWRAP_WORD; ficha.add_child(n); if p.d.saltar: _bt_saltar(bt)
		bt.call("Marcar destino", func(): var m := tr.rede.perto(Vector3(ponto.x, p.mundo.altura(ponto.x, ponto.y), ponto.y)); if m.size(): tr.ir_para(m.p, ponto_n); ponto = Vector2.INF; _ficha())
		bt.call("Voltar", func(): ponto = Vector2.INF; _ficha()); return
	if sel.is_empty():
		if tr.destino != Vector3.INF: ficha.add_child(Tema.rot("Destino: %s (%.1f km)" % [tr.destino_nome, tr.dist_rota() / 1000], 17)); bt.call("Apagar percurso", func(): tr.limpar_destino(); _ficha())
		bt.call("Avançar para a noite (21:00)" if not tr.de_noite() else "Avançar para a manhã (08:00)", func(): p.avancar_hora(21.0 if not tr.de_noite() else 8.0); _lista(); _ficha()); return
	if sel.t == "taca": _ficha_taca(bt); return
	ficha.add_child(Tema.rot(sel.titulo, 24, true, Icones.COR[sel.t])); var tx: String = _oficina(sel) if sel.has("f") else Turnos.REGRA[sel.t] + "\nInício: %s\n%.1f km · até %s" % [sel.paragens[0].nome, sel.dist / 1000, Trabalhos.eur(sel.pag * 1.3)] if Turnos.HORAS.has(sel.t) else "%s\n%s%s\nPrémio até %s\nMelhor marca: %s (%s)" % [REGRA[sel.t], _detalhe(sel), " · %d adversários" % sel.rivais if sel.rivais > 0 else "", Trabalhos.eur(sel.pag), Trabalhos.marca_txt(sel.t, tr.recordes.get(sel.id, -1.0)), Provas.MEDALHA[int(tr.medalhas.get(sel.id, 0))].to_lower()] if sel.t in Provas.TIPOS else _missao(sel) if sel.t in Missoes.TIPOS else "Início: %s\n%s: %s\n%.1f km · %s · %s" % [sel.paragens[0].nome, "Entregas" if sel.paragens.size() > 2 else "Destino", ", ".join(PackedStringArray(sel.paragens.slice(1).map(func(q): return q.nome))), sel.dist / 1000, Trabalhos.tempo(sel.tempo).get_slice(".", 0) + " min", Trabalhos.eur(sel.pag)]
	var l := Tema.rot(tx, 16); l.autowrap_mode = TextServer.AUTOWRAP_WORD; ficha.add_child(l); if not tr.aberto(sel): ficha.add_child(Tema.rot("Só entre as " + tr.horario(sel), 16, false, Color(1, .6, .45)))
	if p.d.saltar: _bt_saltar(bt)
	bt.call("Traçar percurso", func(): tr.ir_para(sel.paragens[0].p, sel.titulo); _ficha()); bt.call("Voltar", func(): sel = {}; _ficha())

## taca: o que e, a classificacao se ja estiver a decorrer, e o caminho para a proxima prova
func _ficha_taca(bt: Callable) -> void:
	var ev: Eventos = tr.eventos; var t: Dictionary = sel.taca; var minha: bool = ev.atual.get("id") == t.id; ficha.add_child(Tema.rot(t.n, 24, true, Icones.COR.taca)); var tx: String = t.txt
	if minha: tx = "\n".join(PackedStringArray(ev.tabela().map(func(x): return "%s · %d" % x)))
	else: tx += "\n" + "\n".join(PackedStringArray(t.provas.map(func(q): return "· " + ev.prova(q).titulo))) + "\nPrémios: %s, %s e %s" % t.premio.map(Trabalhos.eur)
	if ev.ganhas.has(t.id): tx += "\nMelhor lugar: %d.º" % int(ev.ganhas[t.id])
	var l := Tema.rot(tx, 16); l.autowrap_mode = TextServer.AUTOWRAP_WORD; ficha.add_child(l)
	if minha:
		ficha.add_child(Tema.rot("A seguir: " + sel.prova.titulo, 17, true)); if not tr.aberto(sel): ficha.add_child(Tema.rot("Só entre as " + tr.horario(sel), 16, false, Color(1, .6, .45)))
		if p.d.saltar: _bt_saltar(bt)
		bt.call("Traçar percurso", func(): tr.ir_para(sel.paragens[0].p, sel.prova.titulo); _ficha()); bt.call("Desistir da taça", func(): ev.sair(); _escolher(ev.ficha(t)); _lista())
	else: bt.call("Inscrever-me" if ev.atual.is_empty() else "Trocar para esta taça", func(): ev.inscrever(t.id); _escolher(ev.ficha(t), true); _lista())
	bt.call("Voltar", func(): sel = {}; _ficha())
func _bt_saltar(bt: Callable) -> void:
	var b: Button = bt.call("Teletransportar para aqui (T)", _saltar); b.disabled = not p.pode_saltar(); if b.disabled: b.text = "Teletransporte: só depois da fuga à GNR"
## o que se faz numa oficina e quantas missoes faltam para abrir cada parte
func _oficina(m: Dictionary) -> String:
	var t: String = m.txt
	for g in tr.encomendas.fechados(m.id): t += "\nMissões: " + Encomendas.faltam_txt(tr.encomendas.faltam(m.id, g))
	return t
func _missao(m: Dictionary) -> String:
	var t: String = tr.missoes.texto(m) + "\nInício: " + m.paragens[0].nome
	if m.paragens.size() > 1: t += "\nDepois: %s\n%.1f km · %s min" % [", ".join(PackedStringArray(m.paragens.slice(1).map(func(q): return q.nome))), m.dist / 1000, Trabalhos.tempo(m.tempo).get_slice(".", 0)]
	return t + ("" if m.has("loja") else "\nPagamento até " + Trabalhos.eur(m.pag))
# ------------------------------------------------------------------ desenho
func _vista() -> Rect2: return Rect2(mundo(Vector2(LARG, 0)), Vector2(tela.size.x - LARG, tela.size.y) / zoom)
## desenhar as ruas todas custa muito: a camada e feita com folga a volta e so se repete ao sair dela ou quando o zoom assenta
func _mover_ruas(dt: float) -> void:
	var vis := _vista().intersection(area); ch_t = ch_t + dt if zoom == ch_z and zoom != ch_zoom else 0.0; ch_z = zoom      # so conta com o zoom ja parado
	if ch_zoom <= 0 or not ch_vis.encloses(vis) or ch_t > .15 or zoom / ch_zoom > 2 or zoom / ch_zoom < .5:
		ch_zoom = zoom; ch_centro = centro; ch_vis = _vista().grow(maxf(tela.size.x, tela.size.y) * .3 / zoom); ch_t = 0; chao.queue_redraw()
	chao.position = ecra(ch_centro); chao.scale = Vector2.ONE * zoom / ch_zoom
func _desenhar_ruas() -> void:
	if ch_zoom <= 0: return
	var c := chao; var f := Tema.fonte(); var z := ch_zoom; var t := Transform2D(0, Vector2.ONE * z, 0, -ch_centro * z); if volta.tex: c.draw_texture_rect(volta.tex, Rect2(t * volta.area.position, volta.area.size * z), false)
	c.draw_texture_rect(fundo, Rect2(t * area.position, area.size * z), false)
	for passo in 2:      # contorno escuro e depois a rua
		for r in volta.ruas:      # as que saem do mapa: vao-se apagando
			if not ch_vis.intersects(r.r): continue
			var s: Array = RUA.get(r.c, [Color(.70, .73, .76), 1.0]); var w := maxf(r.w * z, s[1] * clampf(1.2 + z, 1.3, 2.6)); c.draw_polyline_colors(t * r.v, r.escuro if passo == 0 else r.cores, w + 2.5 if passo == 0 else w, true)
		for r in ruas:
			if not ch_vis.intersects(r.r) or (r.imp < .8 and z < .5): continue
			var w := maxf(r.w * z, r.imp * clampf(1.2 + z, 1.3, 2.6)); c.draw_polyline(t * r.v, Color(.06, .075, .09) if passo == 0 else r.cor, w + 2.5 if passo == 0 else w, true)
	if z <= 1.1: return
	var ja := {}
	for r in ruas:
		if r.n == "" or r.comp * z < 130 or not ch_vis.intersects(r.r): continue
		var m: int = r.v.size() / 2; var a: Vector2 = t * r.v[maxi(m - 1, 0)]; var b: Vector2 = t * r.v[mini(m + 1, r.v.size() - 1)]; var q: Vector2 = r.v[m] * z / 420; var k := "%s%d_%d" % [r.n, floori(q.x), floori(q.y)]
		if ja.has(k): continue
		ja[k] = 1; var an := (b - a).angle(); if absf(an) > PI / 2: an += PI
		var w := f.get_string_size(r.n, HORIZONTAL_ALIGNMENT_LEFT, -1, 15).x; c.draw_set_transform((a + b) / 2, an); c.draw_string_outline(f, Vector2(-w / 2, 5), r.n, HORIZONTAL_ALIGNMENT_LEFT, -1, 15, 5, Color(.05, .06, .08, .9)); c.draw_string(f, Vector2(-w / 2, 5), r.n, HORIZONTAL_ALIGNMENT_LEFT, -1, 15, Color(.92, .94, .96)); c.draw_set_transform(Vector2.ZERO)
func _desenhar() -> void:
	var c := tela; var f := Tema.fonte(); var fn := Tema.fonte(true); var t := Transform2D(0, Vector2.ONE * zoom, 0, _meio() - centro * zoom)
	if sel.has("percurso"): _linha(sel.percurso, t, Icones.COR[sel.t])
	if tr.rota.size() > 1: _linha(tr.rota, t, Icones.COR.destino)
	for l in locais: var q := ecra(Vector2(l.x, l.z)); var s := 26 if l.c in ["village", "town"] else 19; var w := fn.get_string_size(l.n, HORIZONTAL_ALIGNMENT_LEFT, -1, s).x; c.draw_string_outline(fn, q - Vector2(w / 2, 0), l.n, HORIZONTAL_ALIGNMENT_LEFT, -1, s, 7, Color(.04, .05, .07, .85)); c.draw_string(fn, q - Vector2(w / 2, 0), l.n, HORIZONTAL_ALIGNMENT_LEFT, -1, s, Color(1, 1, 1, .95))
	if filtros.servicos or filtros.posto:
		for m in _sitios():
			if not _ve(m): continue
			var so: bool = m.t == "oficina" and not m.f.has("faz"); if not so or zoom > .45: Icones.desenhar(c, m.t, ecra(Vector2(m.paragens[0].p.x, m.paragens[0].p.z)), 15.0 if m.id == sel.get("id") or m.id == sobre.get("id") else 9.0 if so else 12.0, false)
	if tr.ativo.is_empty():
		for m in tr.provas + tr.lista + tr.missoes.lista: if filtros[m.t]: var ab := tr.aberto(m); var q := ecra(Vector2(m.paragens[0].p.x, m.paragens[0].p.z)); Icones.desenhar(c, m.t, q, (19.0 if m.get("id") == sel.get("id") or m.get("id") == sobre.get("id") else 15.0) if ab else 10.0, ab, not ab)
	if tr.ativo.is_empty() and filtros.corrida:      # anel dourado na prova do dia e na proxima da taca
		var ev: Eventos = tr.eventos; var hj := ev.hoje(); var l := [hj] if hj.size() and ev.dobra(hj) else []; if ev.atual.size(): l.append(ev.prova(Eventos.taca(ev.atual.id).provas[ev.atual.etapa]))
		for m in l: c.draw_arc(ecra(Vector2(m.paragens[0].p.x, m.paragens[0].p.z)), 21, 0, TAU, 32, Icones.COR.taca, 3, true)
	if p.d.multas and filtros.radar: for r in p.policia.radares: Icones.desenhar(c, "radar", ecra(Vector2(r.p.x, r.p.z)), 11, false)
	if tr.destino != Vector3.INF: Icones.desenhar(c, "destino", ecra(Vector2(tr.destino.x, tr.destino.z)), 13)
	if ponto != Vector2.INF: var q := ecra(ponto); c.draw_circle(q, 13, Color(.04, .05, .07, .85), true, -1, true); c.draw_circle(q, 10, Icones.COR.destino, false, 4, true); c.draw_circle(q, 3, Icones.COR.destino, true, -1, true)
	var cp := Vector2(p.carro.global_position.x, p.carro.global_position.z); var fr: Vector3 = -p.carro.global_transform.basis.z; var q0 := ecra(cp); var an := atan2(fr.x, -fr.z); c.draw_circle(q0, 22, Color(1, .4, .15, .25), true, -1, true); c.draw_colored_polygon(PackedVector2Array([q0 + Vector2(0, -16).rotated(an), q0 + Vector2(11, 12).rotated(an), q0 + Vector2(0, 6).rotated(an), q0 + Vector2(-11, 12).rotated(an)]), Color(1, .42, .14))
	if sobre.size(): var q := ecra(Vector2(sobre.paragens[0].p.x, sobre.paragens[0].p.z)) + Vector2(24, -10); var w := fn.get_string_size(sobre.titulo, HORIZONTAL_ALIGNMENT_LEFT, -1, 20).x; var ti: String = Icones.NOME.get(sobre.t, ""); w = maxf(w, f.get_string_size(ti, HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x); c.draw_style_box(Tema.caixa(Color(.035, .042, .052, .95), 8, 0), Rect2(q - Vector2(12, 26), Vector2(w + 24, 60))); c.draw_string(fn, q, sobre.titulo, HORIZONTAL_ALIGNMENT_LEFT, -1, 20); c.draw_string(f, q + Vector2(0, 22), ti, HORIZONTAL_ALIGNMENT_LEFT, -1, 16, Icones.COR.get(sobre.t, Tema.SUAVE))
	var es := 100.0 if zoom > .9 else 500.0; var a := Vector2(tela.size.x - 40 - es * zoom, tela.size.y - 40); c.draw_line(a, a + Vector2(es * zoom, 0), Color.WHITE, 3); c.draw_string(f, a - Vector2(0, 8), "%d m" % int(es), HORIZONTAL_ALIGNMENT_LEFT, -1, 17); c.draw_string(f, Vector2(LARG + 24, tela.size.y - 20), "© colaboradores do OpenStreetMap", HORIZONTAL_ALIGNMENT_LEFT, -1, 14, Color(1, 1, 1, .6))
func _linha(r: PackedVector3Array, t: Transform2D, cor: Color) -> void:
	var v := PackedVector2Array()
	for q in r: v.append(t * Vector2(q.x, q.z))
	if v.size() > 1: tela.draw_polyline(v, Color(.03, .04, .05, .8), 10, true); tela.draw_polyline(v, cor, 6, true)
