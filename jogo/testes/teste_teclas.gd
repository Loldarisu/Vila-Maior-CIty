extends RefCounted
## Nenhuma tecla nem botao do comando pode fazer duas coisas ao mesmo tempo. --teste=teclas
## Primeiro ve a lista de teclas; depois carrega nelas a serio, com eventos iguais aos do teclado e do comando, e conta o que mudou.
var t; var p; var e: Esplanada; var tele: Telemovel
const JUNTAS := [["nitro", "sobe"]]      # so se usam em situacoes diferentes; ver _conduzir()
func correr(teste, _op) -> void:
	t = teste; p = t.principal; e = p.esplanada; tele = p.trab.tele; p.jogar(); p.transito.ligar(false); p.trab.dinheiro = 50
	var antes: Dictionary = p.d.duplicate()      # algumas teclas gravam as definicoes: ficam como estavam, senao estraga os testes seguintes
	for k in ["lista", "no_carro", "telemovel", "matricula", "resultados", "bar", "bar_no_comando", "bar_na_mota"]: print("-- ", k); await call(k)
	p.d = antes; p.guardar_def()
func tecla(k: int, seg := .05) -> void:
	for v in [true, false]: var x := InputEventKey.new(); x.physical_keycode = k; x.keycode = k; x.pressed = v; Input.parse_input_event(x); Input.flush_buffered_events(); await espera(seg)
func botao(b: int, seg := .05) -> void:
	for v in [true, false]: var x := InputEventJoypadButton.new(); x.button_index = b; x.pressed = v; Input.parse_input_event(x); Input.flush_buffered_events(); await espera(seg)
func espera(seg: float) -> void: await t.passos(maxi(int(seg * 120), 3))
func a_jogar() -> bool: return p.jogando and not p.suspenso
func estado() -> Dictionary:
	var c: Carro = p.carro; return {luz = c.luz, pisca = c.pisca, motor = c.motor_ligado, cam = p.cam.modo, auto = p.d.auto, tc = p.d.tc, fps = p.fps_v, hora = snappedf(p.hora, .5), tele = tele.aberto, jogo = a_jogar(), pe = e.estado, parque = c.parque, radio = p.get("radio") != null and p.radio.ligado}
func mudou(a: Dictionary) -> Array: var b := estado(); return a.keys().filter(func(k): return a[k] != b[k]).map(func(k): return String(k))

func lista() -> void:
	var de := {}
	for a in InputMap.get_actions():
		if String(a).begins_with("ui_"): continue
		for x in InputMap.action_get_events(a):
			var n: String = "tecla " + OS.get_keycode_string(x.physical_keycode) if x is InputEventKey else "botao %d" % x.button_index if x is InputEventJoypadButton else "eixo %d %d" % [x.axis, signf(x.axis_value)]
			de.get_or_add(n, []).append(String(a))
	var rep := de.keys().filter(func(n): return de[n].size() > 1 and not de[n] in JUNTAS); t.ok("cada tecla e cada botao tem uma so funcao", rep.is_empty(), rep.map(func(n): return [n, de[n]]))
func no_carro() -> void:
	p.carro.alvo_trav = 1; await espera(1)
	for q in [[KEY_Z, "parque"], [KEY_Z, "parque"], [KEY_L, "luz"], [KEY_H, "pisca"], [KEY_H, "pisca"], [KEY_COMMA, "pisca"], [KEY_COMMA, "pisca"], [KEY_I, "motor"], [KEY_I, "motor"], [KEY_C, "cam"], [KEY_G, "auto"], [KEY_G, "auto"], [KEY_K, "tc"], [KEY_K, "tc"], [KEY_F3, "fps"], [KEY_F3, "fps"], [KEY_TAB, "tele"], [KEY_TAB, "tele"]]: var a := estado(); await tecla(q[0]); var m := mudou(a); t.ok("tecla %s so muda: %s" % [OS.get_keycode_string(q[0]), q[1]], m == [q[1]], m)
	for q in [[JOY_BUTTON_DPAD_UP, ["luz"]], [JOY_BUTTON_DPAD_DOWN, ["pisca"]], [JOY_BUTTON_DPAD_DOWN, ["pisca"]], [JOY_BUTTON_DPAD_LEFT, ["pisca"]], [JOY_BUTTON_DPAD_LEFT, ["pisca"]], [JOY_BUTTON_DPAD_RIGHT, ["pisca"]], [JOY_BUTTON_DPAD_RIGHT, ["pisca"]], [JOY_BUTTON_Y, ["cam"]], [JOY_BUTTON_B, ["tele"]], [JOY_BUTTON_B, ["tele"]], [JOY_BUTTON_A, []], [JOY_BUTTON_X, []], [JOY_BUTTON_LEFT_STICK, []], [JOY_BUTTON_RIGHT_STICK, []]]: var a := estado(); await botao(q[0]); var m := mudou(a); t.ok("botao %d do comando so muda: %s" % [q[0], q[1]], m == q[1], m)
	await botao(JOY_BUTTON_START); t.ok("Start abre a pausa", not a_jogar()); await botao(JOY_BUTTON_B); t.ok("na pausa o B nao abre o telemovel", not tele.aberto); await botao(JOY_BUTTON_START); await espera(.6); t.ok("Start fecha a pausa", a_jogar())
func telemovel() -> void:
	tele.abrir(true); await espera(.3); var a := estado()
	for b in [JOY_BUTTON_DPAD_UP, JOY_BUTTON_DPAD_DOWN, JOY_BUTTON_DPAD_LEFT, JOY_BUTTON_DPAD_RIGHT]: await botao(b)
	t.ok("com o telemovel aberto a cruz nao mexe nas luzes nem nos piscas", mudou(a).is_empty(), mudou(a)); tele.fechar_ja(); t.ok("fechado, o A volta a ser o travao de mao", InputMap.action_get_events("mao").size() == 2 and InputMap.action_get_events("acel").size() == 3)
func matricula() -> void:      # as motas nao tem chapa: a pagina so mostra um aviso e as teclas continuam a conduzir
	if p.carro.mota: return
	tele.abrir(true); tele.ir("matricula"); await espera(.3); var a := estado()
	for k in [KEY_Z, KEY_L, KEY_H, KEY_C, KEY_I, KEY_G, KEY_K]: await tecla(k)
	t.ok("a escrever a matricula as letras nao mexem no carro", mudou(a).is_empty(), mudou(a)); tele.fechar_ja(); await espera(.3)
func resultados() -> void:
	p.trab.resultado = {titulo = "Teste", linhas = [], total = 0}; p.painel.visible = false; await botao(JOY_BUTTON_B); t.ok("B nos resultados nao abre a pausa", a_jogar()); await espera(.5)
	if not a_jogar(): p.jogar(); await espera(.6)
	await botao(JOY_BUTTON_X); t.ok("X fecha os resultados", p.trab.resultado.is_empty()); p.trab.resultado = {}; p.painel.visible = true
func estacionar() -> void:
	var r: Dictionary = p.mundo.estrada_proxima(e.g(18.7, 12, 0), 40); await t._carregado(r.p); p.carro.repor(r.p + Vector3(0, .35, 0), atan2(-r.dir.x, -r.dir.z)); p.carro.alvo_trav = 1; await t.passos(150)
func bar() -> void:
	await estacionar(); p.carro.d.fumo_preto = 1.0; tele.abrir(true); await espera(.3); await tecla(KEY_F)
	t.ok("F ao pe do bar sai do carro e nao faz fumo", e.estado == "pe" and not p.carro.pede_fumo); t.ok("ao sair, o telemovel fecha-se e devolve as teclas", not tele.aberto and InputMap.action_get_events("mao").size() == 2)
	var a := estado()
	for k in [KEY_Z, KEY_L, KEY_H, KEY_C, KEY_I, KEY_G, KEY_K, KEY_TAB, KEY_B, KEY_E]: await tecla(k)
	t.ok("a pe, as teclas do carro nao fazem nada", mudou(a).is_empty(), mudou(a)); await tecla(KEY_R); t.ok("R volta ao carro", e.estado == ""); p.carro.d.erase("fumo_preto")
func bar_no_comando() -> void:
	await botao(JOY_BUTTON_X); t.ok("X sai do carro", e.estado == "pe"); var a := estado()
	for b in [JOY_BUTTON_DPAD_UP, JOY_BUTTON_DPAD_LEFT, JOY_BUTTON_Y, JOY_BUTTON_RIGHT_SHOULDER, JOY_BUTTON_B]: await botao(b)
	t.ok("a pe, os botoes do carro nao fazem nada e o B nao abre a pausa", mudou(a).is_empty(), mudou(a)); await espera(.6)
	if not a_jogar(): p.jogar(); await espera(.6)
	e.senta(0); await espera(.2); await botao(JOY_BUTTON_X); t.ok("X pede o cafe", e.pediu and e.estado == "sentado"); var x := 0
	while e.tem.cafe == 0 and x < 400: x += 1; await espera(.1)
	await botao(JOY_BUTTON_A); t.ok("A bebe", e.acao == "gole"); await espera(Esplanada.T_GOLE + .2); await botao(JOY_BUTTON_Y); t.ok("Y fuma, sem mudar a camara", e.acao == "acende" and p.cam.modo == 0); await espera(Esplanada.T_ACENDE + .2)
	t.ok("o ecra mostra os botoes do comando", e.linha().is_empty() or not "Botão" in e.linha().titulo + e.linha().txt); await botao(JOY_BUTTON_BACK); t.ok("Back levanta da cadeira", e.estado == "pe" and a_jogar()); await botao(JOY_BUTTON_BACK); t.ok("Back volta ao carro", e.estado == "")
func bar_na_mota() -> void:
	t.ok("ao volante ve-se o condutor", p.carro.condutor == null or p.carro.condutor.visible); await tecla(KEY_F); t.ok("a pe, o carro fica vazio", e.estado == "pe" and (p.carro.condutor == null or not p.carro.condutor.visible))
	if p.carro.mota: t.ok("a pe, a mota fica sem piloto", not p.carro.mota.piloto.visible and not p.carro.mota.membros.visible and not p.carro.mota.capacete.visible)
	await tecla(KEY_R); await espera(.1); t.ok("de volta, o condutor aparece", p.carro.condutor == null or p.carro.condutor.visible)
	if p.carro.mota: t.ok("de volta, o piloto aparece", p.carro.mota.membros.visible)
