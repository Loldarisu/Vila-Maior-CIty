extends Node3D
## Arranque, ligacao entre sistemas, controlos, ceu/hora do dia, definicoes graficas e gravacao.

const ORIGEM_08 := [-29488.1830, 148920.8688]
static var MAPA := "res://mapas/" + (OS.get_environment("MAPA") if OS.has_environment("MAPA") else "vila_maior")      # MAPA=ensaio_x abre um mapa pequeno, feito por tools/build_map.py, para experimentar um sitio
const DEF := "user://definicoes.cfg"
const JOGO := "user://jogo_%d.json"; const JOGO_ANTIGO := "user://jogo.json"
var mundo: Mundo; var carro: Carro; var som: Som; var cam: Camara; var amb: WorldEnvironment; var sol: DirectionalLight3D; var ceu_mat: ShaderMaterial; var espelho: SubViewport; var vidro_esp: MeshInstance3D; var cam_esp: Camera3D
var gar := Garagem.new(); var transito := Transito.new(); var locais := Locais.new(); var achados := Achados.new(); var semaforos := Semaforos.new(); var policia := Policia.new(); var portagens := Portagens.new(); var efeitos := Efeitos.new(); var virado := 0.0; var hora := 16.4; var ritmo := 30.0; var jogando := false; var t_grava := 0.0; var fps_v := false
var ui: CanvasLayer; var hud: Control; var carrega: Control; var barra: ProgressBar; var rua: Label; var aviso: Label; var fps_l: Label; var teste: Node; var trab: Trabalhos; var menus: Menus; var mapa: MapaGrande; var painel: Painel; var esplanada: Esplanada; var operacao: Operacao; var pessoas: Pessoas; var espaco := 1; var no_inicio := true; var cabine: Array[Node] = []; var carro_atual := ""; var cortina: ColorRect; var corta_t := 0.0
var d := {qualidade = 2, abs = true, tc = true, ajuda = 1, transito = 2, abano = 1.0, rato = 1.0, auto = true, fov = 62.0, vol = .8, vol_carro = 1.0, vol_rua = 1.0, vsync = true, ritmo = true, escala = 0, ajuste = true, multas = true, saltar = true, fantasma = true}; var t_med := 0.0; var n_med := 0; var alivio := 0; var pendente := false; var q_ativa := 2; var esc_ativa := 0

func _ready() -> void:
	_teclas(); var cf := ConfigFile.new()
	if cf.load(DEF) == OK:
		for k in d: d[k] = cf.get_value("d", k, d[k])
	else: d.qualidade = _qualidade_inicial()
	RenderingServer.viewport_set_measure_render_time(get_viewport().get_viewport_rid(), true); _ambiente(); _interface(); var args := OS.get_cmdline_user_args()
	mundo = Mundo.new(); add_child(mundo); await get_tree().process_frame; await get_tree().process_frame
	mundo.abrir(MAPA); add_child(efeitos); efeitos.preparar(self); _trocar_carro(); aplicar()
	var p: Array = mundo.info.partida; carro.repor(Vector3(p[0], p[1], p[2]), p[3])
	trab = Trabalhos.new(); add_child(trab); add_child(semaforos); semaforos.preparar(mundo); add_child(transito); portagens.medir(self); trab.preparar(self); add_child(locais); locais.preparar(self); add_child(achados); achados.preparar(self); add_child(policia); policia.preparar(self); add_child(portagens); portagens.preparar(); transito.preparar(self); trab.turnos.vestir_taxi(); aplicar(); trab.aviso.connect(dizer); esplanada = Esplanada.new(); add_child(esplanada); esplanada.preparar(self); operacao = Operacao.new(); add_child(operacao); operacao.preparar(self); pessoas = Pessoas.new(); add_child(pessoas); pessoas.preparar(self)
	var mini: Minimapa = hud.get_node("mini"); mini.tex = load(MAPA + "/mapa_grande.png"); mini.volta = Volta.ler(MAPA); mini.guia.preparar(trab.rede, mundo.info.ilhas); mini.tam = float(mundo.tam); mini.trab = trab
	painel = Painel.new(); hud.add_child(painel); painel.preparar(self); mapa = MapaGrande.new(); mapa.visible = false; mapa.theme = Tema.criar(); ui.add_child(mapa); mapa.preparar(self); menus = Menus.new(); menus.visible = false; ui.add_child(menus); menus.preparar(self); ui.move_child(carrega, -1)
	mini.org = mundo.org; mini.med = mundo.med
	var cn := CaixaNegra.new(); cn.name = "CaixaNegra"; add_child(cn); cn.preparar(self); _cam(0, true)
	if args.size() and args[0].begins_with("--teste"): teste = load("res://testes/teste.gd").new(); teste.principal = self; add_child(teste)
	await _carregar_zona()
	if teste: jogar(); teste.comecar(args)
	elif args.size() and args[0] == "--retoma" and CaixaNegra.retomar() > 0: await carregar(CaixaNegra.retomar()); dizer("O jogo tinha parado e abriu outra vez onde estavas%s" % (", agora em DirectX 12" if RenderingServer.get_current_rendering_driver_name() == "d3d12" else ""))
	else: para_inicio(); assentar()

## cria o carro escolhido na garagem, na posicao do anterior
func _trocar_carro() -> void:
	if suspenso: _estado(false)
	carro_atual = _assinatura(); var ant := carro; carro = Carro.new(); add_child(carro); carro.freeze = true; carro.preparar(gar.dados_atuais(), mundo); carro.por_pecas(gar.pecas());
	if carro.capota: carro.capota.por(gar.meu().get("aberta", false) == true)
	som = Som.new(); carro.add_child(som); som.preparar(carro); efeitos.ligar(carro); carro.embateu.connect(_embate)
	for n in cabine: n.queue_free()
	cabine.clear(); _cockpit(); hud.get_node("mini").alvo = carro
	for c in hud.get_children():
		if c is Velocimetro: c.carro = carro
	if ant:
		carro.repor(ant.global_position + Vector3(0, .25, 0), ant.global_rotation.y); carro.comb = carro.d.deposito * ant.comb / ant.d.deposito; carro.dist = ant.dist; carro.dano = ant.dano; carro.zonas = ant.zonas; carro.garrafa = ant.garrafa; carro.luz = ant.luz; carro.parque = ant.parque; remove_child(ant); ant.queue_free(); _cam(cam.modo, true); assentar()
	ajudas(); carro.pintar(gar.cor(), gar.de_origem()); carro.por_jantes(gar.jante(), gar.jante_cor())
func _assinatura() -> String: var m := gar.meu(); return "%s %d%d%d%d%d%d%d" % [gar.atual, m.motor, m.travoes, m.suspensao, m.pneus, m.get("centralina", 0), m.get("nitro", 0), m.get("detetor", 0)]
## depois de mexer na garagem: troca o carro se for preciso, senao so a pintura
func atualizar_carro() -> void:
	if carro_atual != _assinatura(): _trocar_carro(); aplicar()
	else: carro.pintar(gar.cor(), gar.de_origem()); carro.por_jantes(gar.jante(), gar.jante_cor()); ver_pecas(gar.pecas())
func ver_pecas(v: Array) -> void: if carro.por_pecas(v): efeitos.religar()
func _embate(_p: Vector3, _n: Vector3, f: float) -> void: if f > 1.2 and trab: trab.prova.toque()
## com o jogo parado, deixa o carro pousar nas rodas antes de o congelar
func assentar() -> void:
	carro.alvo_trav = 1; carro.freeze = false
	for i in 45: await get_tree().physics_frame
	if not jogando: carro.freeze = true

## espera que o terreno em redor do carro fique pronto, com o ecra de carregamento
func _carregar_zona() -> void:
	carrega.visible = true; barra.value = 0; var total := 0
	while true:
		mundo.actualizar(carro.global_position, true); total = maxi(total, mundo.pedidos.size()); barra.value = 100.0 * (1.0 - float(mundo.pedidos.size()) / maxf(total, 1)); await get_tree().process_frame
		if mundo.pedidos.is_empty(): break
	mundo.actualizar(carro.global_position, true); await get_tree().physics_frame; await Aquecer.tudo(self); carrega.visible = false

func _estado(joga: bool) -> void:
	_acordar()
	if not joga and esplanada: esplanada.voltar(); if operacao: operacao.acabar()
	if not joga and pendente: aplicar()
	tr_v = 0.0 if joga else 1.0; jogando = joga; _efeito_pausa(); carro.freeze = not joga or trab.fase == "contagem"; hud.visible = joga; Input.mouse_mode = Input.MOUSE_MODE_CAPTURED if joga else Input.MOUSE_MODE_VISIBLE
func jogar() -> void:
	no_inicio = false; if transito.carros.is_empty(): transito.repovoar()
	if suspenso: _retomar()
	else: _ecra(menus, false); _ecra(mapa, false); _estado(true)
func pausa() -> void:
	if not _suspender(): return
	_ecra(mapa, false, true); menus.preparar_pausa(); _ecra(menus, true, true); gravar()
func abrir_mapa(v: bool) -> void:
	if not v: jogar(); return
	if not _suspender(): return
	_ecra(menus, false, true); _ecra(mapa, true, true)

# ------------------------------------------------------------------ pausa suave
## Esc e mapa: o tempo do jogo abranda ate parar e o ecra entra por cima; ao voltar faz o contrario, e o carro segue a velocidade que levava.
## Enquanto esta suspenso Engine.time_scale e 0: nada anda (transito, adversarios, relogio, fumo) e quem precisa de tempo a serio usa dt_real.
## O motor continua a chamar a fisica, com passos de 0 segundos: por isso fica desligada (dividir por esse tempo estragava as posicoes dos carros). _acordar() volta a liga-la.
const T_PAUSA := .45; const T_VOLTA := .40; const T_ECRA := .28
var suspenso := false; var tr_v := 0.0; var dt_real := 0.0; var _relogio := 0; var _quer := {}      # tr_v: 0 a jogar, 1 parado
func parado() -> bool: return not jogando and not suspenso
func _suspender() -> bool:
	if suspenso: return true
	if not jogando: return false
	jogando = false; suspenso = true; carro.buzina = false; Input.mouse_mode = Input.MOUSE_MODE_VISIBLE; return true
func _retomar() -> void:
	suspenso = false; jogando = true; carro.freeze = trab.fase == "contagem"; hud.visible = true; get_viewport().gui_release_focus(); _ecra(menus, false, true); _ecra(mapa, false, true); Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
## sai logo da suspensao: usa-se quando o jogo muda de sitio, de carro ou de menu
func _acordar() -> void: suspenso = false; Engine.time_scale = 1.0; PhysicsServer3D.set_active(true)
func _ecra(c: Control, v: bool, suave := false) -> void:
	var era: bool = _quer.get(c, false); _quer[c] = v
	if v:
		if not c.visible: c.modulate.a = 0.0 if suave else 1.0; c.visible = true
		elif c == mapa and not era: mapa.abrir()      # ainda se estava a fechar
	if not suave: c.visible = v; c.modulate.a = 1.0
func a_fechar(c: Control) -> bool: return c.visible and not _quer.get(c, true)
func _transicao() -> void:
	var u := Time.get_ticks_usec(); dt_real = clampf((u - _relogio) / 1e6, 0, .05); _relogio = u
	if suspenso or tr_v > 0 and jogando:
		var ant := tr_v; tr_v = move_toward(tr_v, float(suspenso), dt_real / (T_PAUSA if suspenso else T_VOLTA)); Engine.time_scale = maxf(1.0 - smoothstep(0.0, 1.0, tr_v), .03) if tr_v < 1 else 0.0; PhysicsServer3D.set_active(tr_v < 1)
		if tr_v != ant: _efeito_pausa()
		if tr_v == 1 and ant < 1: hud.visible = false; if pendente: aplicar()
	for c in _quer:
		if not c.visible: continue
		var al := move_toward(c.modulate.a, float(_quer[c]), dt_real / T_ECRA)
		if al != c.modulate.a: c.modulate.a = al; if c == menus: menus.entrar(al)
		if al <= 0 and not _quer[c]: c.visible = false; c.modulate.a = 1.0
func _efeito_pausa() -> void:
	var x := tr_v if not no_inicio and not parado() else 0.0; var e := amb.environment; e.adjustment_saturation = lerpf(1.08, .62, x); e.adjustment_brightness = lerpf(1.0, .82, x); hud.modulate.a = 1.0 - smoothstep(0.0, .7, x)
## conversa ou loja de uma missao: o jogo para enquanto o menu esta aberto
func abrir_conversa(q: String) -> void:
	menus.antes = gar.atual; menus.ver = Vector2i(gar.jante(), gar.jante_cor()); menus.ver_p = gar.pecas(); _estado(false); _ecra(mapa, false); menus.inicio = false; menus.conversa = q; _ecra(menus, true, true); menus.mostrar(q)
func para_inicio() -> void: trab._limpar(); trab.missoes.arrumar(); no_inicio = true; _estado(false); _ecra(mapa, false); _cam(0, true); _ecra(menus, true); menus.abrir(true)
func novo(i: int) -> void:
	_estado(false); espaco = i; var q: Array = mundo.info.partida; _ecra(menus, false); carro.repor(Vector3(q[0], q[1], q[2]), q[3]); gar.ler({}); atualizar_carro(); carro.repor(Vector3(q[0], q[1], q[2]), q[3]); carro.reparar(); carro.comb = carro.d.deposito; carro.dist = 0; hora = 9.0; trab.ler({}); efeitos.limpar(); await _carregar_zona(); transito.repovoar(); jogar(); gravar(); dizer("Dia 1. Carrega em M para veres os trabalhos no mapa")
func carregar(i: int) -> void:
	var j := ler_espaco(i)
	if j.is_empty(): return
	var og: Array = j.get("origem", ORIGEM_08); j.p[0] += og[0] - mundo.info.origem_epsg3763[0]; j.p[2] -= og[1] - mundo.info.origem_epsg3763[1]      # o centro do mapa mudou depois da 0.8
	_estado(false); var v := int(j.get("v", 1)); espaco = i; _ecra(menus, false); gar.ler(j.get("garagem", {meus = {vale = {}, estrela = {}}} if v == 2 else {meus = {vale = {}}})); atualizar_carro(); var ch: float = mundo.altura(j.p[0], j.p[2]); var al: float = ch + .1 if v < 4 and absf(j.p[1] - ch) < 4 else maxf(j.p[1], ch); carro.repor(Vector3(j.p[0], al + .2, j.p[2]), j.ry); carro.parque = j.get("parque", false) == true; carro.reparar(); efeitos.limpar(); carro.comb = clampf(j.comb, 0, carro.d.deposito); carro.dist = j.dist; carro.dano = j.dano; carro.zonas = [j.dano, j.dano, 0.0, 0.0] if not j.has("zonas") else j.zonas; hora = j.hora; trab.ler(j.get("trab", {}), v); await _carregar_zona(); transito.repovoar(); jogar(); _carros_saidos()
## carros que deixaram de haver no jogo: entrega o dinheiro e explica o que aconteceu
func _carros_saidos() -> void:
	if gar.saidos.is_empty(): return
	trab.dinheiro += gar.devolver_dinheiro; var t := []
	for q in gar.saidos: t.append("%s passou a %s" % q if q[1] else "%s saiu do jogo" % q[0])
	dizer(". ".join(t) + ". Recebeste %s €" % Trabalhos.num(gar.devolver_dinheiro), 9.0); gar.saidos = []; gar.devolver_dinheiro = 0
func avancar_hora(h: float) -> void:
	if h <= hora: trab.dia += 1; trab.novo_dia(); trab.missoes.novo_dia()
	hora = h

# ------------------------------------------------------------------ controlos
func _teclas() -> void:
	var T := {acel = [KEY_W, KEY_UP], trava = [KEY_S, KEY_DOWN], esq = [KEY_A, KEY_LEFT], dir = [KEY_D, KEY_RIGHT], mao = [KEY_SPACE], sobe = [KEY_E, KEY_SHIFT], desce = [KEY_Q, KEY_CTRL], camara = [KEY_C], luzes = [KEY_L], pisca_e = [KEY_COMMA], pisca_d = [KEY_PERIOD], quatro = [KEY_H], buzina = [KEY_B], repor = [KEY_R], mapa = [KEY_M], caixa = [KEY_G], hora = [KEY_T], fps = [KEY_F3], gravar = [KEY_F5], motor = [KEY_I], tras = [KEY_V], tracao = [KEY_K], nitro = [KEY_N], aceitar = [KEY_F], capota = [KEY_P], parque = [KEY_Z], empinar = [KEY_X]}
	var B := {mao = JOY_BUTTON_A, sobe = JOY_BUTTON_RIGHT_SHOULDER, desce = JOY_BUTTON_LEFT_SHOULDER, camara = JOY_BUTTON_Y, luzes = JOY_BUTTON_DPAD_UP, pisca_e = JOY_BUTTON_DPAD_LEFT, pisca_d = JOY_BUTTON_DPAD_RIGHT, quatro = JOY_BUTTON_DPAD_DOWN, buzina = JOY_BUTTON_LEFT_STICK, repor = JOY_BUTTON_BACK, tras = JOY_BUTTON_RIGHT_STICK, aceitar = JOY_BUTTON_X}
	for k in T:
		InputMap.add_action(k, .05)
		for c in T[k]: var e := InputEventKey.new(); e.physical_keycode = c; InputMap.action_add_event(k, e)
		if B.has(k): var e := InputEventJoypadButton.new(); e.button_index = B[k]; InputMap.action_add_event(k, e)
	for x in [["acel", JOY_AXIS_TRIGGER_RIGHT, 1.0], ["trava", JOY_AXIS_TRIGGER_LEFT, 1.0], ["esq", JOY_AXIS_LEFT_X, -1.0], ["dir", JOY_AXIS_LEFT_X, 1.0]]: var e := InputEventJoypadMotion.new(); e.axis = x[1]; e.axis_value = x[2]; InputMap.action_add_event(x[0], e)

## o ultimo aparelho usado, para os avisos mostrarem a tecla ou o botao certo
var comando := false
func _input(e: InputEvent) -> void:
	if e is InputEventJoypadButton or e is InputEventJoypadMotion and absf(e.axis_value) > .4: comando = true
	elif e is InputEventKey or e is InputEventMouseButton: comando = false
## avisos escritos para o teclado ("F para entrar"): com o comando na mao mostram o botao
func dica(txt: String) -> String: return "X" + txt.substr(1) if comando and txt.begins_with("F para") else txt

func _unhandled_input(e: InputEvent) -> void:
	if carro == null or carrega.visible: return
	if e.is_action_pressed("ui_cancel") or (e is InputEventJoypadButton and e.pressed and e.button_index == JOY_BUTTON_START):
		if jogando: pausa()
		elif _quer.get(mapa, false): jogar()
		elif menus.visible and not menus.voltar() and not no_inicio: jogar()
		return
	if e.is_action_pressed("mapa") and jogando and esplanada.ativa(): dizer("Volta ao carro para abrir o mapa"); return
	if e.is_action_pressed("mapa") and (jogando or _quer.get(mapa, false)): abrir_mapa(jogando); return
	if not jogando: return
	if esplanada.ativa() and not ["hora", "fps", "gravar"].any(func(k): return e.is_action_pressed(k)): esplanada.tecla(e); return
	if e is InputEventMouseMotion: cam.rato(e.relative)
	if e.is_action_pressed("camara"): _cam((cam.modo + 1) % 4)
	if e.is_action_pressed("luzes"): carro.luz = (carro.luz + 1) % 3
	if e.is_action_pressed("pisca_e"): carro.pisca = 0 if carro.pisca == -1 else -1
	if e.is_action_pressed("pisca_d"): carro.pisca = 0 if carro.pisca == 1 else 1
	if e.is_action_pressed("quatro"): carro.pisca = 0 if carro.pisca == 2 else 2
	if e.is_action_pressed("caixa"): d.auto = not d.auto; carro.auto = d.auto; dizer("Caixa automática" if d.auto else "Caixa manual: E sobe, Q desce"); guardar_def()
	if e.is_action_pressed("tracao"): d.tc = not d.tc; ajudas(); guardar_def(); dizer("Controlo de tração ligado" if d.tc else "Controlo de tração desligado: veículo livre")
	if e.is_action_pressed("capota") and carro.capota: dizer(carro.capota.mudar()); if gar.emprestado.is_empty(): gar.meu().aberta = carro.capota.aberta
	if e.is_action_pressed("parque"): _parque(not carro.parque)
	if e.is_action_pressed("motor"): carro.motor_ligado = not carro.motor_ligado
	if e.is_action_pressed("hora"): avancar_hora(fmod(hora + 1.0, 24.0)); dizer("%02d:%02d" % [int(hora), int(fmod(hora, 1) * 60)])
	if e.is_action_pressed("fps"): fps_v = not fps_v; fps_l.visible = fps_v
	if e.is_action_pressed("gravar"): gravar(); dizer("Progresso gravado")
	if e.is_action_pressed("aceitar"):      # F: ao pe do Jardim Bar sai do carro; depois o que houver para aceitar; sem nada, faz fumo nos carros com fumo_preto enquanto estiver carregada
		if operacao.tecla_f(): pass
		elif esplanada.pode_sair(): esplanada.sai()
		elif trab.ha_que_aceitar() or carro.d.get("fumo_preto", 0.0) <= 0: trab.aceitar()
		elif d.qualidade == 0: dizer("Na qualidade Baixa não há fumo")
		else: carro.pede_fumo = true
	if e.is_action_pressed("repor") and not trab.fase in ["contagem", "luzes"]: _repor_estrada()
	if not carro.auto:
		if e.is_action_pressed("sobe"): carro.mudar(carro.mudanca + 1)
		if e.is_action_pressed("desce"): carro.mudar(carro.mudanca - 1)

## leva o carro para a estrada mais proxima de um ponto do mapa, parado e virado para o sentido da rua. E uma ajuda para experimentar o jogo; desliga-se em Definicoes
var a_saltar := false
func pode_saltar() -> bool: return d.saltar and not operacao.ativa() and not a_saltar and not no_inicio and trab.ativo.is_empty() and trab.fase == "" and not trab.missoes.perseguicao.ativa()
func saltar(q: Vector2) -> bool:
	if not pode_saltar(): return false
	var e: Dictionary = mundo.estrada_para(q)
	if e.is_empty(): dizer("Não há estrada aí perto"); return false
	a_saltar = true; _ecra(menus, false); _ecra(mapa, false); _estado(false); transito.ligar(false); efeitos.limpar()
	var dr: Vector3 = e.dir; var o: Vector3 = Vector3(q.x, e.p.y, q.y) - e.p; var w := float(mundo.estradas[e.i].w); var lado := dr.cross(Vector3.UP).normalized()
	if not mundo.estradas[e.i].o and o.dot(lado) < 0: dr = -dr; lado = -lado      # fica na faixa do lado em que se carregou
	var ao := atan2(-dr.x, -dr.z); var onde: Vector3 = e.p + lado * w * (.25 if w > 4 and not mundo.estradas[e.i].o else 0.0) + Vector3(0, .35, 0); carro.repor(onde, ao); carro.freeze = true
	await _carregar_zona(); if not _cabe(onde, ao): onde = e.p + Vector3(0, .35, 0)      # ha muros e casas em cima da berma: ai fica ao meio da rua
	carro.repor(onde, ao); _cam(cam.modo, true); transito.ligar(true); transito.repovoar(); a_saltar = false; virado = 0; jogar(); corte(); gravar()
	var n := String(mundo.estradas[e.i].n); dizer(n if n else "Estrada sem nome"); return true

## ha espaco para o carro e para sair a andar uns metros?
func _cabe(q: Vector3, ry: float) -> bool:
	var f := BoxShape3D.new(); f.size = Vector3(2.1, .9, 11); var x := PhysicsShapeQueryParameters3D.new(); x.shape = f; x.collision_mask = 2; var b := Basis(Vector3.UP, ry); x.transform = Transform3D(b, q + Vector3(0, 1.0, 0) - b.z * 3); return get_world_3d().direct_space_state.intersect_shape(x, 1).is_empty()
## leva o carro sem gasolina para as bombas, com o ecra a escurecer
func rebocar(m: Dictionary) -> void:
	a_saltar = true; _estado(false); transito.ligar(false); efeitos.limpar(); var o: Vector3 = m.paragens[0].p + Vector3(0, .35, 0); carro.repor(o, m.r); carro.freeze = true
	await _carregar_zona(); carro.repor(o, m.r); _cam(cam.modo, true); transito.ligar(true); transito.repovoar(); a_saltar = false; virado = 0; jogar(); corte()
## garagem, oficina ou stand onde o carro esta parado
func abrir_local(m: Dictionary) -> void: menus.por_local(m); abrir_conversa("garagem")
var _seco := Vector3.INF      # ultimo sitio numa rua, para onde se volta depois de cair ao rio
func _repor_estrada(de := Vector3.INF) -> void:
	var e := mundo.estrada_proxima(carro.global_position if de == Vector3.INF else de, 90.0)
	var v: Provas = trab.prova
	if trab.fase == "prova" and v.pc.size() > 1:      # numa prova volta ao percurso, virado para o sentido certo
		var i := clampi(v.prog.bsearch(minf(v.progresso_jogador(), v.pc_s[v.prox] - 8)), 0, v.pc.size() - 2); i = _sitio_livre(v, i); e = mundo.estrada_proxima(v.pc[i], 20); if e.size(): e.dir = (v.pc[i + 1] - v.pc[i]).normalized(); carro.repor(v.pc[i] + Vector3(0, .35, 0), atan2(-e.dir.x, -e.dir.z)); dizer("Veículo reposto no percurso"); return
	if e.is_empty(): var p: Array = mundo.info.partida; carro.repor(Vector3(p[0], p[1], p[2]), p[3]); return
	var dr: Vector3 = e.dir; if dr.dot(-carro.global_transform.basis.z) < 0: dr = -dr
	var lado := dr.cross(Vector3.UP).normalized(); var q: Vector3 = e.p + lado * float(mundo.estradas[e.i].w) * (0.0 if mundo.estradas[e.i].o else .25); carro.repor(q + Vector3(0, .35, 0), atan2(-dr.x, -dr.z)); dizer("Veículo reposto na estrada")

## ponto do percurso sem nenhum carro em cima: procura 40 m para a frente (nunca alem da passagem seguinte) e depois 40 m para tras
func _sitio_livre(v: Provas, i: int) -> int:
	var outros: Array = (v.rivais + v.parados + transito.carros).filter(func(o): return is_instance_valid(o) and o.visible); var livre := func(k: int): return not outros.any(func(o): return o.global_position.distance_to(v.pc[k]) < 6.5)
	var k := i
	while k < v.pc.size() - 2 and v.prog[k] < minf(v.prog[i] + 40, v.pc_s[v.prox] - 4):
		if livre.call(k): return k
		k += 1
	k = i
	while k > 0 and v.prog[k] > v.prog[i] - 40:
		if livre.call(k): return k
		k -= 1
	return i

var _ni := false
## travao de estacionamento: tecla Z, ou o A do comando seguro com o carro parado. Solta-se com a mesma tecla, com um toque no A ou ao arrancar
const T_PARQUE := .6; var _seguro := 0.0; var _a_antes := false
func _parque(v: bool) -> void:
	if v and carro.linear_velocity.length() > 1.5: dizer("Para o veículo para puxares o travão de estacionamento"); return
	carro.parque = v; dizer("Travão de estacionamento puxado" if v else "Travão de estacionamento solto")
	if not v: som.toque("travao_mao", .2)
func _parque_comando(dt: float) -> void:
	var a := Input.is_action_pressed("mao") and Input.is_joy_button_pressed(0, JOY_BUTTON_A); var novo := a and not _a_antes; _a_antes = a
	if not a: _seguro = 0
	elif novo and carro.parque: _parque(false); _seguro = -INF      # este toque so solta: para voltar a prender e preciso carregar outra vez
	elif carro.linear_velocity.length() > .6 or carro.alvo_acel > .1: _seguro = minf(_seguro, 0)
	elif not carro.parque:
		_seguro += dt
		if _seguro >= T_PARQUE: _parque(true)
func _conduzir(dt: float) -> void:
	if teste and teste.manda or esplanada.ativa(): return
	var a := Input.get_action_strength("acel"); var t := Input.get_action_strength("trava"); var s := Input.get_action_strength("dir") - Input.get_action_strength("esq"); carro.mao = 1.0 if Input.is_action_pressed("mao") else 0.0; carro.buzina = Input.is_action_pressed("buzina")
	var ni := Input.is_action_pressed("nitro") or (carro.auto and Input.is_action_pressed("sobe") and not Input.is_physical_key_pressed(KEY_E))      # na caixa automatica o botao de subir mudancas esta livre
	if not ni: carro.pede_nitro = false
	elif not _ni and carro.garrafa > .15:
		carro.pede_nitro = true
		if carro.d.get("nitro", 0.0) > 0 and carro.acel > .5 and carro.vel > 4: som.toque("passagem", .75)
	_ni = ni
	if not Input.is_action_pressed("aceitar"): carro.pede_fumo = false
	if carro.auto:      # travar parado engata a marcha-atras
		if t > .1 and a < .05 and carro.vel < .6 and carro.mudanca > 0: carro.mudanca = -1
		elif a > .1 and carro.mudanca == -1 and carro.vel > -.6: carro.mudanca = 1
		if carro.mudanca == -1: var x := a; a = t; t = x
	if carro.auto and a < .02 and absf(carro.vel) < .4: t = maxf(t, .35)      # segura o carro parado (auto-hold)
	_parque_comando(dt)
	if carro.parque and a > .3 and carro.mudanca != 0 and carro.motor_ligado and carro.comb > 0: _parque(false)      # arrancar solta-o, para ninguem ficar preso
	carro.alvo_acel = a; carro.alvo_trav = t; carro.guiar(s, dt, absf(Input.get_joy_axis(0, JOY_AXIS_LEFT_X)) > .06)

# ------------------------------------------------------------------ camaras
func _cam(m: int, seco := false) -> void:
	cam.usar(m); carro.interior.visible = m == 2 or (carro.capota != null and carro.capota.x > 0); for c in hud.get_children(): if c is Velocimetro: c.visible = m != 2
	vidro_esp.visible = d.qualidade > 0; espelho.render_target_update_mode = SubViewport.UPDATE_ALWAYS if m == 2 and d.qualidade > 0 else SubViewport.UPDATE_DISABLED
	if not seco: dizer(["Câmara exterior", "Câmara exterior afastada", "Câmara interior", "Câmara no capô"][m])

func _cockpit() -> void:
	var q := SubViewport.new(); q.size = Vector2i(640, 220); q.disable_3d = true; q.render_target_update_mode = SubViewport.UPDATE_ALWAYS; add_child(q); var fundo := ColorRect.new(); fundo.color = Color(.01, .012, .015); fundo.size = q.size; q.add_child(fundo); var m := Mostrador.new(); m.quadrante = true; m.carro = carro; m.size = q.size; q.add_child(m)
	var mi := MeshInstance3D.new(); var qm := QuadMesh.new(); qm.size = Vector2(.32, .11); mi.mesh = qm; var mt := StandardMaterial3D.new(); mt.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; mt.albedo_texture = q.get_texture(); mi.material_override = mt; cabine.append_array([q, mi]); mi.position = carro.v3("quadrante", Vector3(-.36, .925, -.537)); mi.scale = Vector3.ONE * (carro.d.quadrante[3] / .32 if carro.d.has("quadrante") else 1.0); mi.rotation.x = -.244; carro.interior.add_child(mi)
	if carro.d.get("sem_quadrante", false): mi.visible = false; q.render_target_update_mode = SubViewport.UPDATE_DISABLED      # tem agulha a serio no modelo (mota.gd)
	espelho = SubViewport.new(); espelho.size = Vector2i(512, 140); espelho.world_3d = get_world_3d(); add_child(espelho); cam_esp = Camera3D.new(); cam_esp.fov = 15; cam_esp.cull_mask &= ~2; cam_esp.near = .8; cam_esp.far = 600; espelho.add_child(cam_esp)
	var me := MeshInstance3D.new(); var qe := QuadMesh.new(); qe.size = Vector2(.226, .058); me.mesh = qe; var me_m := StandardMaterial3D.new(); me_m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; me_m.albedo_texture = espelho.get_texture(); me_m.uv1_scale = Vector3(-1, 1, 1); me.material_override = me_m; cabine.append(espelho); me.position = carro.v3("retrovisor", Vector3(0, 1.275, -.234)); carro.interior.add_child(me); vidro_esp = me
	var l := OmniLight3D.new(); l.position = Vector3(0, 1.15, .1); l.omni_range = 1.6; l.light_energy = .12; l.light_specular = .1; carro.interior.add_child(l)

# ------------------------------------------------------------------ ceu e hora
func _ambiente() -> void:
	amb = WorldEnvironment.new(); var e := Environment.new(); amb.environment = e; e.background_mode = Environment.BG_SKY; e.sky = Sky.new(); ceu_mat = ShaderMaterial.new(); ceu_mat.shader = load("res://shaders/ceu.gdshader"); ceu_mat.set_shader_parameter("ruido", load("res://texturas/ruido.png")); e.sky.sky_material = ceu_mat; e.sky.process_mode = Sky.PROCESS_MODE_INCREMENTAL; e.sky.radiance_size = Sky.RADIANCE_SIZE_256
	e.ambient_light_source = Environment.AMBIENT_SOURCE_SKY; e.tonemap_mode = Environment.TONE_MAPPER_AGX; e.tonemap_white = 6; e.glow_enabled = true; e.glow_intensity = .55; e.glow_bloom = .02; e.glow_hdr_threshold = 1.3; e.fog_enabled = true; e.fog_aerial_perspective = .55; e.fog_sky_affect = 0; e.adjustment_enabled = true; e.adjustment_contrast = 1.06; e.adjustment_saturation = 1.08; add_child(amb)
	sol = DirectionalLight3D.new(); sol.shadow_enabled = true; sol.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS; sol.directional_shadow_max_distance = 260; sol.directional_shadow_split_1 = .05; sol.directional_shadow_split_2 = .15; sol.directional_shadow_split_3 = .42; sol.directional_shadow_blend_splits = true; sol.light_angular_distance = 0; sol.shadow_blur = 1.0; sol.shadow_bias = .07; sol.shadow_normal_bias = 2.2; sol.shadow_opacity = .96; sol.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF; add_child(sol)
	cam = Camara.new(); cam.p = self; cam.far = 14000; cam.current = true; cam.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF; add_child(cam)

func _ceu() -> void:
	# posicao do sol: latitude 41, declinacao de meia-estacao
	var ha := (hora - 13.3) / 24.0 * TAU; var la := deg_to_rad(41); var de := deg_to_rad(6); var alt := asin(sin(la) * sin(de) + cos(la) * cos(de) * cos(ha)); var az := atan2(-sin(ha) * cos(de), cos(la) * sin(de) - sin(la) * cos(de) * cos(ha)); var ds := Vector3(sin(az) * cos(alt), sin(alt), -cos(az) * cos(alt)); var g := rad_to_deg(alt)
	var dia := smoothstep(-8.0, 6.0, g); var nt := 1.0 - smoothstep(-6.0, 3.0, g); var por := exp(-pow((g - 2.0) / 9.0, 2)); var c_sol := Color(1, .96, .90).lerp(Color(1, .50, .22), clampf(1 - g / 22.0, 0, 1) * .85); var lua := ds.y < -.04; var dl := Vector3(.35, .75, .45).normalized() if lua else ds
	sol.look_at_from_position(dl * 10, Vector3.ZERO, Vector3.UP if absf(dl.y) < .98 else Vector3.RIGHT); sol.light_color = Color(.55, .68, 1) if lua else c_sol; sol.light_energy = .17 * nt if lua else 3.0 * smoothstep(-1.0, 14.0, g)
	var hz := Color(.60, .71, .84).lerp(Color(.95, .60, .38), por * .75) * dia + Color(.013, .017, .028) * nt; var ze := Color(.13, .29, .62).lerp(Color(.14, .18, .38), por * .6) * dia + Color(.0045, .0068, .0155) * nt; var e := amb.environment
	for k in {zenite = ze, horizonte = hz, sol_cor = c_sol * maxf(dia, .02), escuro = nt, sol_dir = ds, nuvens = .46}.keys(): ceu_mat.set_shader_parameter(k, {zenite = ze, horizonte = hz, sol_cor = c_sol * maxf(dia, .02), escuro = nt, sol_dir = ds, nuvens = .46}[k])
	e.ambient_light_energy = lerpf(1.45, 2.4, nt); e.fog_light_color = hz; e.fog_light_energy = 1.0; e.fog_density = lerpf(.00022, .0006, nt) + por * .00025; e.fog_sun_scatter = .15 * dia; e.volumetric_fog_density = lerpf(.0010, .0065, nt); e.volumetric_fog_albedo = Color(.9, .93, 1); e.tonemap_exposure = lerpf(1.0, 1.35, nt); mundo.luzes_publicas(carro.global_position, smoothstep(.35, .9, nt))

## o sol anda devagar: refazer o ceu, a neblina e a luz umas dez vezes por segundo chega, em vez de em todas as imagens. Os candeeiros acompanham o carro, por isso de noite sao vistos sempre
var _hora_ceu := -1.0
func _ceu_se_mudou() -> void:
	if absf(hora - _hora_ceu) > .0008: _hora_ceu = hora; _ceu()
	elif mundo.noite > .02: mundo.luzes_publicas(carro.global_position, mundo.noite)

func aplicar() -> void:
	if vidro_esp: _cam(cam.modo, true)
	var q: int = d.qualidade; var e := amb.environment; var v := get_viewport(); e.ssao_enabled = q >= 1; e.ssao_radius = 1.4; e.ssao_intensity = 2.0; e.ssr_enabled = q >= 3; e.ssil_enabled = q >= 3; e.sdfgi_enabled = q >= 3; e.sdfgi_use_occlusion = true; e.sdfgi_cascades = 4; e.volumetric_fog_enabled = q >= 2; e.volumetric_fog_length = 90
	v.msaa_3d = [Viewport.MSAA_DISABLED, Viewport.MSAA_DISABLED, Viewport.MSAA_2X, Viewport.MSAA_4X][q]; v.scaling_3d_mode = Viewport.SCALING_3D_MODE_FSR2 if q < 2 or d.escala > 0 else Viewport.SCALING_3D_MODE_BILINEAR; q_ativa = q; esc_ativa = d.escala; alivio = 0; pendente = false; _escala(); v.use_taa = q >= 2 and d.escala == 0; if v.scaling_3d_mode == Viewport.SCALING_3D_MODE_FSR2: v.msaa_3d = Viewport.MSAA_DISABLED
	mundo.raio = [700, 1000, 1400, 2000][q]; mundo.densidade_erva([0, 95, 150, 190][q]); mundo.mat_imp.set_shader_parameter("fim", [700.0, 1000.0, 1500.0, 2200.0][q]); sol.directional_shadow_max_distance = [110, 170, 260, 340][q]; sol.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS if q == 0 else DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS; RenderingServer.directional_shadow_atlas_set_size([2048, 3072, 4096, 6144][q], true); carro.sonda.visible = q >= 2; for l in carro.farois: l.shadow_enabled = q >= 1
	var vs := DisplayServer.VSYNC_ENABLED if d.vsync else DisplayServer.VSYNC_DISABLED; if DisplayServer.window_get_vsync_mode() != vs: DisplayServer.window_set_vsync_mode(vs)
	Engine.max_fps = 0; t_cad = -4; n_cad = 0; g_cad = 0; j_cad = 0; calma = 1; print("Graficos: qualidade %d, escala %d, automatico %s, vsync %s, ritmo %s" % [q, d.escala, d.ajuste, d.vsync, d.ritmo]); volumes(); ajudas(); transito.maximo = [0, 7, 14, 20][d.transito]; if q == 0: transito.maximo = mini(transito.maximo, 9)
	if pessoas: pessoas.maximo = Pessoas.MAXIMO[q]
## os canais do carro e da rua leem d.vol_carro e d.vol_rua em som.gd, a cada imagem
func volumes() -> void: AudioServer.lock(); AudioServer.set_bus_volume_db(0, linear_to_db(maxf(d.vol, .001))); AudioServer.unlock()
## ajudas a conducao: 0 completas, 1 desportivas (deixam derrapar e amparam), 2 desligadas
func ajudas() -> void: carro.abs_on = d.abs; carro.livre = d.ajuda == 2 or not d.tc; carro.tc_on = not carro.livre; carro.esc_on = not carro.livre; carro.solto = d.ajuda == 1 or carro.livre; carro.auto = d.auto
func guardar_def() -> void:
	var cf := ConfigFile.new()
	for k in d: cf.set_value("d", k, d[k])
	cf.save(DEF)
func gravar() -> void:
	if teste or no_inicio or trab.fase != "": return
	var f := FileAccess.open(JOGO % espaco, FileAccess.WRITE); f.store_string(JSON.stringify(estado()))
func estado() -> Dictionary:
	var q := carro.global_position; var c := trab.missoes.estado_carro(); return {v = 4, quando = int(Time.get_unix_time_from_system()), p = [q.x, q.y, q.z], origem = mundo.info.origem_epsg3763, ry = carro.global_rotation.y, comb = c.comb, dist = c.dist, dano = c.dano, zonas = c.zonas, parque = carro.parque, garagem = gar.guardar(), hora = hora, trab = trab.guardar()}.duplicate(true)
func ler_espaco(i: int) -> Dictionary:
	var f := JOGO % i
	if not FileAccess.file_exists(f): 
		if i != 1 or not FileAccess.file_exists(JOGO_ANTIGO): return {}
		f = JOGO_ANTIGO       # jogo gravado pela versao 0.1
	var j = JSON.parse_string(FileAccess.get_file_as_string(f)); return j if j is Dictionary and j.has("p") else {}

# ------------------------------------------------------------------ ajuste automatico da qualidade
func _qualidade_inicial() -> int:
	var n := RenderingServer.get_video_adapter_name().to_lower()
	if RenderingServer.get_video_adapter_type() != RenderingDevice.DEVICE_TYPE_DISCRETE_GPU: return 0
	for x in ["4080", "4090", "5080", "5090", "5070 ti", "4070 ti", "7900", "9070"]:
		if x in n: return 3
	for x in ["1050", "1060", "1650", "1660", "2050", "mx", "570", "580", "6400", "6500"]:
		if x in n: return 1
	return 2
## mede 6 s de conducao; abaixo de 52 FPS reduz so a resolucao interna, que nao obriga a placa a preparar materiais novos.
## O resto (FSR 2, sombras, nevoeiro, suavizacao) fica marcado e muda na pausa: feito a conduzir, prendia o jogo varios segundos.
func _ajustar(dt: float) -> void:
	if not d.ajuste or teste or dt > .5: return
	t_med += dt; n_med += int(t_med > 0)
	if t_med < 6: return
	var f := n_med / t_med; t_med = 0; n_med = 0
	if f <= 52: aliviar()
func aliviar() -> void:
	if alivio > 1: return
	alivio += 1; t_med = -4; _escala(); print("Ajuste automatico: resolucao interna %.2f" % get_viewport().scaling_3d_scale)
	if pendente: return
	if d.escala == 0: d.escala = 1
	elif d.qualidade > 0: d.qualidade -= 1
	elif d.escala == 1: d.escala = 2
	else: d.ajuste = false; return
	pendente = true; guardar_def()
## Num ecra de 240 Hz com o jogo a 174 FPS, umas imagens ficam um ciclo do ecra e outras dois: ve-se como solucos, mesmo com a media alta.
## E sem limite a placa grafica fica sempre a 100 %: qualquer outro programa a usa-la prende uma imagem. Quando nao se chega ao ritmo do ecra passa-se para metade ou um terco dele, desde que fique em 80 ou mais
## No registo de 30/12 uma descida curta a 96 FPS punha o limite em 80 e ele nunca mais subia. Agora so desce abaixo de 80 % do limite, e volta a subir:
## ao fim de 10 s se a placa tiver folga, ou de 60 s para experimentar. Se tiver de descer outra vez, espera o dobro ate tentar de novo
var t_cad := 0.0; var n_cad := 0; var g_cad := 0.0; var j_cad := 0; var calma := 1
func _cadencia(dt: float) -> void:
	if not d.ritmo or teste or dt > .5: return
	t_cad += dt; if t_cad > 0: var v := get_viewport().get_viewport_rid(); n_cad += 1; g_cad += maxf(RenderingServer.viewport_get_measured_render_time_gpu(v), RenderingServer.viewport_get_measured_render_time_cpu(v) + RenderingServer.get_frame_setup_time_cpu() + 2.0)
	if t_cad < 5: return
	var f := n_cad / t_cad; var g := g_cad / maxi(n_cad, 1); t_cad = 0; n_cad = 0; g_cad = 0; var n := passo_cad(DisplayServer.screen_get_refresh_rate(DisplayServer.window_get_current_screen()), f, Engine.max_fps, g)
	if n != Engine.max_fps: print("Ritmo das imagens: %d por segundo, estava a %.0f FPS e %.1f ms por imagem" % [n, f, g]); Engine.max_fps = n; t_cad = -2
## uma medida de 5 s: devolve o limite a usar a seguir
func passo_cad(ecra: float, f: float, atual: int, g: float) -> int:
	j_cad += 1; var n := cadencia(ecra, f, atual, g); if n == atual and atual > 0 and ecra / atual > 2.5 and j_cad >= 3 * calma: n = cadencia(ecra, f, atual, 0.0)
	if atual > 0 and (n == 0 or n > atual) and j_cad * 2 < calma: return atual
	if n > 0 and (atual == 0 or n < atual): calma = mini(calma * 2, 16)
	if n != atual: j_cad = 0
	return n
## f: FPS medidos; atual: limite posto (0 nenhum); g: ms que cada imagem custa. Devolve o limite que serve
static func cadencia(ecra: float, f: float, atual: int, g := 99.0) -> int:
	if ecra < 100: return atual
	if atual == 0: var n := roundi(ecra / ceilf(ecra * .8 / f)); return n if f < ecra * .8 and n >= 80 else 0
	var k := roundi(ecra / atual); var menos := roundi(ecra / (k + 1))
	if f < atual * .8: return menos if menos >= 80 else atual
	if k > 1 and f > atual * .97 and g < .9 * 1000.0 * (k - 1) / ecra: return roundi(ecra / (k - 1)) if k > 2 else 0
	return atual
func _escala() -> void: get_viewport().scaling_3d_scale = [.67, .85, 1.0, 1.0][q_ativa] * [1.0, .77, .67][esc_ativa] * [1.0, .85, .72][alivio]

# ------------------------------------------------------------------ ciclo
func _process(dt: float) -> void:
	_transicao()
	if carro == null or carrega.visible: return
	CaixaNegra.fase = "ecra"
	if jogando:
		_ajustar(dt_real); _cadencia(dt_real); hora += dt * ritmo / 3600.0
		if hora >= 24: hora -= 24; trab.dia += 1; trab.novo_dia(); trab.missoes.novo_dia()
	var vis: Array = menus.vista(); cam.perto = vis[3]; cam.h_offset = vis[4]      # a garagem vira a camara para o que se esta a escolher
	if vis[4] != 0.0 and cam.tapada(vis):      # ha um muro desse lado: mostra o carro do outro, ou sem desvio se os dois estiverem tapados
		vis[0] = -vis[0]
		if cam.tapada(vis): vis[0] = -vis[0]; cam.h_offset = 0
	if no_inicio or menus.montra(): cam.orb = Vector2(vis[0] + sin(Time.get_ticks_msec() / 9000.0) * vis[1], vis[2]); cam.orb_t = 1
	CaixaNegra.fase = "pessoas"; pessoas.passo(dt); CaixaNegra.fase = "ecra"
	if esplanada.ativa(): esplanada.passo(dt)
	elif operacao.filma(): operacao.camara(dt)
	else: cam.passo(dt)
	if cam.modo == 2: cam_esp.global_transform = carro.get_global_transform_interpolated() * Transform3D(Basis(Vector3.UP, PI), Vector3(0, 1.22, 1.2))
	corta_t = maxf(0, corta_t - dt * 2.2); cortina.color.a = minf(corta_t, 1); _ceu_se_mudou(); mundo.relogio += dt_real
	if mundo.relogio > .1: mundo.relogio = 0; CaixaNegra.fase = "zonas do mapa"; mundo.actualizar(cam.global_position if teste else carro.global_position)
	else: CaixaNegra.fase = "malhas do mapa"; mundo.adiantar()
	CaixaNegra.fase = "som"; som.actualizar(cam.modo == 2, mundo.noite); CaixaNegra.fase = "rua e gravacao"
	if Engine.get_process_frames() % 20 == 0:
		var e := mundo.estrada_proxima(carro.global_position, 25.0); rua.text = String(mundo.estradas[e.i].n) if not e.is_empty() else ""
		if fps_v: fps_l.text = "%d FPS   GPU %.1f ms   CPU %.1f ms\n%d objectos   %.2f M triângulos   VRAM %d MB" % [Engine.get_frames_per_second(), RenderingServer.viewport_get_measured_render_time_gpu(get_viewport().get_viewport_rid()), Performance.get_monitor(Performance.TIME_PROCESS) * 1000, Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME), Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME) / 1e6, Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576]
	t_grava += dt; if t_grava > 60 and jogando: t_grava = 0; gravar()
	CaixaNegra.fase = "resto da imagem"
func _physics_process(dt: float) -> void:
	if dt > 0 and (jogando or suspenso) and carro:      # ao abrandar para a pausa o mundo ainda anda, mas os pedais ficam como estavam
		CaixaNegra.fase = "conducao"; if jogando: _conduzir(dt)
		CaixaNegra.fase = "trabalhos e provas"; trab.passo(dt); operacao.passo(dt); CaixaNegra.fase = "transito"; semaforos.passo(dt); policia.passo(dt); portagens.passo(dt); transito.passo(dt); CaixaNegra.fase = "marcas e amolgadelas"; efeitos.passo(dt); CaixaNegra.fase = "fisica (motor)"
		virado = virado + dt if carro.global_transform.basis.y.y < .45 and carro.linear_velocity.length() < 2 else 0.0
		if virado > 2.5 and not trab.fase in ["contagem", "luzes"]: virado = 0; corte(); _repor_estrada()
		if mundo.no_rio(carro.global_position):
			if not trab.fase in ["contagem", "luzes"]: corte(); _repor_estrada(_seco); dizer("O veículo caiu ao rio e voltou à estrada")
		elif mundo.superficie(int(carro.global_position.x), int(carro.global_position.z)) in [1, 2]: _seco = carro.global_position
		if carro.global_position.y < mundo.altura(carro.global_position.x, carro.global_position.z) - 3 or not mundo.no_mapa(carro.global_position.x, carro.global_position.z, 12): dizer("Limite do mapa"); var dentro := mundo.para_dentro(Vector2(carro.global_position.x, carro.global_position.z), 28); carro.global_position = Vector3(dentro.x, carro.global_position.y, dentro.y); _repor_estrada()

# ------------------------------------------------------------------ interface
## escurece um instante o ecra, para os saltos de lugar nao parecerem um erro
func corte() -> void: corta_t = 1.5
func dizer(t: String, tempo := 1.4) -> void: aviso.text = t; aviso.modulate.a = 1; var tw := create_tween(); tw.set_ignore_time_scale(); tw.tween_interval(tempo); tw.tween_property(aviso, "modulate:a", 0.0, .5)
func _rot(t: String, s: int, c := Color.WHITE) -> Label: var l := Label.new(); l.text = t; l.add_theme_font_size_override("font_size", s); l.add_theme_color_override("font_color", c); l.add_theme_color_override("font_shadow_color", Color(0, 0, 0, .7)); return l
func _interface() -> void:
	ui = CanvasLayer.new(); add_child(ui); hud = Control.new(); hud.set_anchors_preset(Control.PRESET_FULL_RECT); hud.mouse_filter = Control.MOUSE_FILTER_IGNORE; hud.visible = false; ui.add_child(hud)
	var m := Velocimetro.new(); hud.add_child(m); m.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_RIGHT, Control.PRESET_MODE_KEEP_SIZE, 28)
	var mi := Minimapa.new(); mi.name = "mini"; mi.size = Vector2(290, 290); hud.add_child(mi); mi.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_LEFT, Control.PRESET_MODE_KEEP_SIZE, 28)
	rua = _rot("", 24); rua.add_theme_font_override("font", Tema.letra(1)); rua.size = Vector2(500, 34); hud.add_child(rua); rua.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_LEFT, Control.PRESET_MODE_KEEP_SIZE, 28); rua.position.x += 304;
	aviso = _rot("", 27); aviso.add_theme_font_override("font", Tema.letra(1)); aviso.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; aviso.size = Vector2(700, 40); hud.add_child(aviso); aviso.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP, Control.PRESET_MODE_KEEP_SIZE, 60); fps_l = _rot("", 16, Color(.7, 1, .7)); fps_l.position = Vector2(20, 190); fps_l.visible = false; hud.add_child(fps_l)
	cortina = ColorRect.new(); cortina.color = Color(0, 0, 0, 0); cortina.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT); cortina.mouse_filter = Control.MOUSE_FILTER_IGNORE; ui.add_child(cortina); carrega = Paisagem.new(); barra = carrega.barra; ui.add_child(carrega)
