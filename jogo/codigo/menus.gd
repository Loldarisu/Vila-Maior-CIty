class_name Menus extends Control
## Menu inicial (Novo Jogo, Carregar Jogo, Definicoes, Sair) e menu de pausa. Quatro espacos de gravacao.
const ESPACOS := 4; var aba := "carros"
const ABAS := [["carros", "Carros"], ["stand", "À venda"], ["melhorias", "Melhorias"], ["pintura", "Pintura"], ["jantes", "Jantes"], ["pecas", "Peças"], ["missoes", "Missões"]]
var local := {}      # garagem, oficina ou stand onde se esta; vazio so nos testes, e ai mostra tudo
var abas: Array = ABAS.map(func(q): return q[0])
func por_local(m: Dictionary) -> void:
	local = m.duplicate(); if m.t == "oficina" and m.f.has("faz"): local.f = m.f.duplicate(); local.f.faz = p.trab.encomendas.abertas(m.f.id, m.f.faz)      # so o que as missoes ja abriram
	var faz: Array = local.f.get("faz", []); abas = ["carros"] if m.t == "garagem" else ["stand"] if m.t == "stand" else ABAS.map(func(q): return q[0]).filter(func(q): return q in faz or (q == "pecas" and "vidros" in faz) or (q == "melhorias" and Garagem.MELHORIAS.any(func(x): return x[0] in faz) or (q == "missoes" and m.t == "oficina" and p.trab.encomendas.fechados(m.f.id).size() > 0)))
	aba = abas[0]; ver_cor = SEM; tipo_p = 0
var p; var pag: Dictionary = {}; var inicio := true; var atual := "raiz"; var coluna: VBoxContainer; var sub: Label; var antes := ""; var conversa := ""      # pagina aberta por uma missao: ao sair volta-se ao jogo

var lado: FichaCarro; var estado: FichaPausa; var creditos_l: Label
func preparar(principal) -> void:
	p = principal; theme = Tema.criar(); set_anchors_and_offsets_preset(PRESET_FULL_RECT); var g := GradientTexture2D.new(); g.gradient = Gradient.new(); g.gradient.colors = PackedColorArray([Color(Tema.NOITE, .95), Color(.16, .05, .20, .80), Color(.42, .10, .30, 0)]); g.gradient.offsets = PackedFloat32Array([0, .30, .62]); fundo = TextureRect.new(); fundo.texture = g; fundo.set_anchors_and_offsets_preset(PRESET_FULL_RECT); fundo.stretch_mode = TextureRect.STRETCH_SCALE; fundo.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; add_child(fundo); escuro = ColorRect.new(); escuro.color = Color(Tema.NOITE, .68); escuro.set_anchors_and_offsets_preset(PRESET_FULL_RECT); add_child(escuro)
	lado = FichaCarro.new(); lado.set_anchors_and_offsets_preset(PRESET_FULL_RECT); add_child(lado); estado = FichaPausa.new(); estado.p = p; estado.set_anchors_and_offsets_preset(PRESET_FULL_RECT); add_child(estado)
	coluna = VBoxContainer.new(); coluna.position = Vector2(96, 64); coluna.custom_minimum_size.x = 540; coluna.add_theme_constant_override("separation", 10); add_child(coluna); get_window().title = "Vila Maior City"
	creditos_l = Tema.rot("Mapa © colaboradores do OpenStreetMap · Autores e licenças em Créditos", 13, false, Color(.85, .88, .9, .8)); creditos_l.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT; add_child(creditos_l); creditos_l.set_anchors_preset(PRESET_BOTTOM_WIDE); creditos_l.offset_left = 700; creditos_l.offset_right = -20; creditos_l.offset_top = -34; creditos_l.offset_bottom = -12
var fundo: TextureRect; var escuro: ColorRect      # escuro: so nas paginas largas, de muito texto
func abrir(no_inicio: bool) -> void: inicio = no_inicio; conversa = ""; visible = true; mostrar("raiz")
func preparar_pausa() -> void: inicio = false; conversa = ""; mostrar("raiz")
## o menu desliza enquanto aparece (a: 0 a 1)
func entrar(a: float) -> void: coluna.position.x = 96 - 44 * (1 - a) * (1 - a)
func mostrar(q: String) -> void:
	atual = q; lado.visible = q == "garagem"; estado.por(q); creditos_l.visible = q == "raiz"; escuro.visible = q in ["def", "controlos", "creditos"]
	for c in coluna.get_children(): coluna.remove_child(c); c.queue_free()
	var raiz := q == "raiz"; coluna.add_child(Tema.titulo("VILA MAIOR CITY" if raiz else TITULOS[q], 76 if raiz else 46)); coluna.add_child(Tema.rot(("Santa Maria da Feira" if inicio else "Em pausa") if raiz else {novo = "Escolhe o espaço onde este jogo vai ficar guardado", carregar = "Escolhe o jogo que queres continuar", guardar = "Escolhe o espaço onde queres guardar", def = "As mudanças ficam logo guardadas", controlos = "Teclado e rato", creditos = "Quem fez as peças que este jogo usa", encontro = "Tens " + Trabalhos.eur(p.trab.dinheiro), mario = "Tens " + Trabalhos.eur(p.trab.dinheiro)}.get(q, ""), 20, false, Tema.SUAVE)); var e := Control.new(); e.custom_minimum_size.y = 34 if raiz else 12; coluna.add_child(e)
	call("_" + q)
	var bs := coluna.find_children("*", "Button", true, false).filter(func(c): return not c.disabled); var um := bs.filter(func(c): return c.toggle_mode and c.button_pressed); if um.is_empty(): um = bs.filter(func(c): return c is Cartao and c.escolhido)      # o foco comeca no separador aberto, se houver
	if bs.size(): (um[0] if um.size() else bs[0]).grab_focus()
const TITULOS := {novo = "Novo jogo", carregar = "Carregar jogo", guardar = "Guardar jogo", def = "Definições", garagem = "Garagem", controlos = "Controlos", creditos = "Créditos", encontro = "Encontro no Hollywood", mario = "Mário das Casas"}
func montra() -> bool: return visible and atual == "garagem"
func voltar() -> bool:
	if atual == "garagem": p.gar.atual = antes; p.atualizar_carro(); p.gravar()
	if conversa != "": conversa = ""; p.jogar(); return true
	if atual != "raiz": mostrar("raiz"); return true
	return false
func _bt(t: String, f: Callable, s := 23) -> Button: var b := Button.new(); b.text = t; b.alignment = HORIZONTAL_ALIGNMENT_LEFT; b.add_theme_font_size_override("font_size", s); b.pressed.connect(f); coluna.add_child(b); return b
func _ct(pai: Control, n: String, s: String, e: String, f: Callable, alt := 0.0) -> Cartao:
	var b := Cartao.new(n, s, e, alt); b.pressed.connect(f); pai.add_child(b)
	return b
func _voltar() -> void: var b := _bt("Voltar", voltar, 20); b.size_flags_horizontal = SIZE_SHRINK_BEGIN; b.custom_minimum_size.x = 180; b.alignment = HORIZONTAL_ALIGNMENT_CENTER

func _raiz() -> void:
	if inicio:
		var ult := -1; var quando := 0
		for i in ESPACOS: var j := p.ler_espaco(i + 1) as Dictionary; if j.size() and int(j.get("quando", 1)) > quando: quando = int(j.get("quando", 1)); ult = i + 1
		if ult > 0: _ct(coluna, "Continuar", _resumo(p.ler_espaco(ult)), "", func(): p.carregar(ult), 88).linha("continuar")
		_ct(coluna, "Novo jogo", "", "", func(): mostrar("novo"), 62).linha("novo")
		_ct(coluna, "Carregar jogo", "", "", func(): mostrar("carregar"), 62).linha("carregar").disabled = ult < 0
	else: _ct(coluna, "Continuar", "Voltar à estrada", "", p.jogar, 88).linha("continuar"); _ct(coluna, "Mapa", "", "", func(): p.abrir_mapa(true), 62).linha("mapa"); _ct(coluna, "Guardar jogo", "", "", func(): mostrar("guardar"), 62).linha("guardar"); _ct(coluna, "Carregar jogo", "", "", func(): mostrar("carregar"), 62).linha("carregar")
	_ct(coluna, "Definições", "", "", func(): mostrar("def"), 62).linha("def"); _ct(coluna, "Controlos", "", "", func(): mostrar("controlos"), 62).linha("controlos"); _ct(coluna, "Créditos", "", "", func(): mostrar("creditos"), 62).linha("creditos")
	if not inicio: _ct(coluna, "Menu inicial", "", "", func(): p.gravar(); p.para_inicio(), 62).linha("inicio")
	_ct(coluna, "Sair para o Windows", "", "", func(): p.gravar(); get_tree().quit(), 62).linha("sair")
func _texto(t: String, s := 19, c := Color(.95, .97, .98)) -> void: var l := Tema.rot(t, s, false, c); l.autowrap_mode = TextServer.AUTOWRAP_WORD; l.custom_minimum_size.x = 540; coluna.add_child(l)
## donos dos carros parados no Hollywood: escolhe-se a aposta e carrega-se em quem se quer desafiar
var aposta := 0; var modo := -1      # modo escolhido; -1 e o da noite
func _encontro() -> void:
	var ms: Missoes = p.trab.missoes; var di: int = p.trab.dinheiro; aposta = mini(aposta, Missoes.APOSTAS.size() - 1); while aposta > 0 and Missoes.APOSTAS[aposta] > di: aposta -= 1
	var te := ms.tema(); var mo := modo if modo >= 0 else te; var chave: String = Missoes.MODOS[mo][0]
	_texto("Hoje é %s: quem ganhar leva mais metade da aposta." % Missoes.MODOS[te][2].to_lower(), 18, Tema.SUAVE); var hm := HBoxContainer.new(); coluna.add_child(hm)
	for i in Missoes.MODOS.size(): var b := Button.new(); b.text = Missoes.MODOS[i][1] + (" (hoje)" if i == te else ""); b.toggle_mode = true; b.button_pressed = i == mo; b.custom_minimum_size.x = 168; b.pressed.connect(func(): modo = i; mostrar("encontro"); _focar(i)); hm.add_child(b)
	_texto(["Quem chegar primeiro à meta ganha.", "Uma reta na Rua do Comércio. Sai no verde, não antes.", "Faz mais pontos do que ele, a deslizar. Bater anula o drift."][mo], 15, Tema.SUAVE); var h := HBoxContainer.new(); coluna.add_child(h)
	for i in Missoes.APOSTAS.size(): var b := Button.new(); b.text = Trabalhos.eur(Missoes.APOSTAS[i]); b.toggle_mode = true; b.button_pressed = i == aposta; b.disabled = Missoes.APOSTAS[i] > di; b.custom_minimum_size.x = 124; b.pressed.connect(func(): aposta = i; mostrar("encontro"); _focar(i + 3)); h.add_child(b)
	for d in Missoes.DONOS:
		var v := int(ms.vencidos.get(d.id, 0)); var tx: String = d.txt + ("\nAté %s, %.1f km" % [d.destino[-1], Rede.comprimento(ms.destinos[d.id]) / 1000] if chave == "desafio" and ms.destinos.has(d.id) else "")
		var b := _ct(coluna, "%s · %s" % [d.n, Garagem.ficha(d.carro).n], tx, "" if v == 0 else "ganhaste 1 vez" if v == 1 else "ganhaste %d vezes" % v, func(): conversa = ""; p.jogar(); modo = -1; ms.desafiar(d, Missoes.APOSTAS[aposta], chave), 90 if tx.contains("\n") else 66); b.etq_cor = FichaCarro.VERDE; b.disabled = Missoes.APOSTAS[aposta] > di or not ms.pode(chave, d)
	if di < Missoes.APOSTAS[0]: _texto("Precisas de pelo menos %s para apostar." % Trabalhos.eur(Missoes.APOSTAS[0]), 16, Color(1, .6, .45))
	var rei := int(ms.vencidos.get("rei", 0)); var br := _ct(coluna, "Rei do Hollywood", "Contra os quatro. Entrada %s, prémio %s" % [Trabalhos.eur(Missoes.REI_ENTRADA), Trabalhos.eur(Missoes.REI_PREMIO)] if ms.rei_aberto() else "Primeiro ganha uma vez a cada um dos quatro", "" if rei == 0 else "és tu", func(): conversa = ""; p.jogar(); modo = -1; ms.desafiar_rei()); br.disabled = not ms.rei_aberto() or di < Missoes.REI_ENTRADA
	_bt("Ir embora", func(): modo = -1; voltar(), 20)
func _mario() -> void:
	var ms: Missoes = p.trab.missoes; var g: Garagem = p.gar; var di: int = p.trab.dinheiro
	if ms.etapa_mario < 3:
		var m: Dictionary = ms.lista.filter(func(x): return x.t == "mario")[0]
		_texto(["Olá! Tenho uns clientes para ver duas casas e estou sem carro. Levas-mos lá? Conduz com calma, que eles assustam-se.", "Ainda bem que vieste! As chaves de uma casa ficaram em Fagilde e o dono já está à espera em Framil.", "Hoje é dia de escritura. Leva os compradores a Gião e trá-los de volta. Se correr bem, tenho uma surpresa para ti."][ms.etapa_mario]); _texto("Serviço %d de 3 · %.1f km · %s" % [ms.etapa_mario + 1, m.dist / 1000, Trabalhos.eur(m.pag)], 17, Tema.SUAVE)
		_ct(coluna, "Aceitar", "", "", func(): conversa = ""; p.jogar(); ms.iniciar(m), 60).destaque(); _bt("Agora não", voltar, 20); return
	_texto("Bem-vindo de volta! Cada garagem dá-te lugar para mais carros. Tens %d carros e %d lugares." % [g.meus.size(), g.lugares()])
	for q in Garagem.GARAGENS:
		if q.id == "casa": continue
		var tem: bool = q.id in g.garagens; var b := _ct(coluna, q.n, "Mais %d lugares" % q.lugares, "é tua" if tem else Trabalhos.eur(q.preco), func(): _garagem_nova(q.id)); b.icone = "garagem"; b.disabled = tem or q.preco > di
	_bt("Ir embora", voltar, 20)
func _garagem_nova(id: String) -> void:
	var x: int = p.gar.comprar_garagem(id, p.trab.dinheiro)
	if x >= 0: p.trab.dinheiro -= x; p.som.toque("premio"); p.gravar()
	mostrar("mario")
func _nivel(j: Dictionary) -> int: var g := Garagem.new(); g.ler(j.get("garagem", {})); return g.nivel()
func _resumo(j: Dictionary) -> String: return "Dia %d, %02d:%02d · %s · nível %d · %.0f km" % [int(j.get("trab", {}).get("dia", 1)), int(j.hora), int(fmod(j.hora, 1) * 60), Trabalhos.eur(int(j.get("trab", {}).get("dinheiro", 500)) * (1 if int(j.get("v", 1)) > 2 else 10)), _nivel(j), float(j.dist) / 1000]
func _espaco(i: int, f: Callable, usado := "") -> Cartao:
	var j: Dictionary = p.ler_espaco(i)
	if j.is_empty(): return _ct(coluna, "Espaço %d" % i, "Vazio", "", f, 76)
	var q := Time.get_datetime_dict_from_unix_time(int(j.get("quando", 0)) + int(Time.get_time_zone_from_system().bias) * 60); var b := _ct(coluna, "Espaço %d%s" % [i, usado], _resumo(j), "%02d/%02d às %02d:%02d" % [q.day, q.month, q.hour, q.minute], f, 76); b.etq_cor = Tema.SUAVE; return b
func _novo() -> void:
	for i in range(1, ESPACOS + 1):
		var cheio: bool = p.ler_espaco(i).size() > 0; var b := _espaco(i, func(): pass)
		b.pressed.connect(func():
			if cheio and not b.has_meta("ok"): b.set_meta("ok", 1); b.por("Espaço %d" % i, "Carrega outra vez para apagar este jogo e começar um novo"); return
			p.novo(i))
	_voltar()
func _carregar() -> void:
	for i in range(1, ESPACOS + 1): _espaco(i, func(): p.carregar(i)).disabled = p.ler_espaco(i).is_empty()
	_voltar()
func _guardar() -> void:
	for i in range(1, ESPACOS + 1): _espaco(i, func(): p.espaco = i; p.gravar(); mostrar("guardar"); _focar(i - 1), " (atual)" if i == p.espaco else "")
	_voltar()
func _controlos() -> void:
	var h := HBoxContainer.new(); h.add_theme_constant_override("separation", 56); coluna.add_child(h)
	for gr in [[["Ao volante", [["W A S D ou setas", "Conduzir"], ["Espaço", "Travão de mão, para iniciar o drift"], ["Z", "Travão de estacionamento; no comando, segura o A parado"], ["W + S parado", "Queimar pneu; larga o S para arrancar"], ["E e Q", "Subir e descer mudança"], ["G", "Caixa automática ou manual"], ["K", "Ligar e desligar o controlo de tração"], ["N", "Nitro, se o tiveres montado"], ["R", "Repor o carro na estrada"]]], ["Ver em volta", [["C", "Mudar de câmara"], ["V ou rato", "Olhar para trás ou em redor"]]]],
		[["O carro", [["L", "Luzes"], [", e .", "Piscas"], ["H", "Quatro piscas"], ["B", "Buzina"], ["I", "Ligar e desligar o motor"], ["P", "Abrir e fechar a capota (Honda S2000)"], ["F", "Deitar fumo preto (Golf 3 e Golf IV)"]]], ["O jogo", [["F", "Aceitar, abastecer, entrar, ou sair do carro ao pé de um café"], ["M", "Mapa"], ["Esc", "Pausa"], ["T", "Avançar uma hora"], ["F3", "Mostrar o desempenho"], ["F5", "Gravação rápida"]]]]]:
		var v := VBoxContainer.new(); v.add_theme_constant_override("separation", 7); h.add_child(v)
		for x in gr:
			v.add_child(Tema.rot(x[0], 20, true, Tema.REALCE))
			for k in x[1]:
				var l := HBoxContainer.new(); l.add_theme_constant_override("separation", 16); v.add_child(l); var cx := PanelContainer.new(); cx.custom_minimum_size.x = 176; cx.add_theme_stylebox_override("panel", _tecla()); var t := Tema.rot(k[0], 16, true); t.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; cx.add_child(t); l.add_child(cx); l.add_child(Tema.rot(k[1], 18))
			var e := Control.new(); e.custom_minimum_size.y = 10; v.add_child(e)
	_texto("Na caixa automática, o Shift também liga o nitro.", 16, Tema.SUAVE); _voltar()
static func _tecla() -> StyleBoxFlat: var b := Tema.caixa(Color(.86, .74, 1, .13), 4, 5); b.border_color = Color(1, 1, 1, .22); b.border_width_bottom = 3; return b

## quem fez o que: obrigatorio pelas licencas CC BY e ODbL. O inventario completo esta em docs/LICENCAS.md
const CREDITOS := [
	["Mapa", "© colaboradores do OpenStreetMap (ODbL) · Overture Maps · Microsoft ML Buildings (ODbL) · OpenAddresses e INE (CC BY 4.0) · ESA WorldCover (CC BY 4.0) · Copernicus DEM GLO-30, © DLR e Airbus, fornecido pela União Europeia e pela ESA · Ortofotos 2021 da Direção-Geral do Território, usadas só para medir. Mapa recortado, alisado e completado para o jogo; os dados continuam sob ODbL (openstreetmap.org/copyright)."],
	["Carros", "A180, A45 e Supra: Lexyc16 (CC BY-NC 4.0) · Leon: BloxBloger (CC BY-NC 4.0) · Skyline R34: Blue3D (CC BY 4.0) · Moto KTM: Motocross 3D (CC BY 4.0) · Delta: TARANTULA (CC BY 4.0) · M2: Manuel Contento (CC BY 4.0) · S2000: mc010699 (CC BY 4.0) · Mini: cenobyte (CC BY 4.0) · Polo: a partir do modelo de Starchy (CC BY-NC 4.0). Modelos do Sketchfab, todos alterados para o jogo. Os outros carros foram feitos de raiz para o jogo."],
	["Sons", "Motor do Golf IV: gravado para o jogo no carro verdadeiro · Motores do A180, 118d, Golf 3, Leon e A45: Soundholder (CC BY 3.0) · Punto: dobroide (CC BY 4.0) · M2: ikbenraar (CC BY 4.0) · Famel: JustinBW (CC BY 4.0) · Corsa: jackthemurray, Canidio: thepodcastdoctor, S2000: MPooman, Delta: ulose2piranha (CC0). Gravações do Freesound, cortadas e alteradas para o jogo · Pneus: SSE Library, USC e Sunset Editorial (CC0) · Embates: Kenney e outros (CC0) · Arranque e travão de mão: OpenGameArt (CC0) · Pássaros, grilos e vento: felix.blume, Freesound (CC0). Os outros sons foram gerados para o jogo."],
	["Plantas, texturas e letra", "Poly Haven e ambientCG (CC0) · Letra dos ecrãs: Barlow, The Barlow Project Authors (SIL OFL 1.1) · Letra das placas: Liberation Sans (SIL OFL 1.1)."],
	["Motor do jogo", "Godot Engine 4.8, © Juan Linietsky, Ariel Manzur e colaboradores do Godot (licença MIT, godotengine.org/license)."],
	["Nota", "Este jogo não é comercial: não pode ser vendido nem usado para ganhar dinheiro. As marcas pertencem aos seus donos, que não têm ligação ao projeto."]]
func _creditos() -> void:
	for q in CREDITOS:
		coluna.add_child(Tema.rot(q[0], 20, true, Tema.REALCE)); var l := Tema.rot(q[1], 17); l.autowrap_mode = TextServer.AUTOWRAP_WORD; l.custom_minimum_size.x = 1060; coluna.add_child(l)
	_voltar()

# ------------------------------------------------------------------ definicoes: tres separadores, uma linha a explicar cada opcao
var aba_d := "graficos"
const ABAS_D := [["graficos", "Gráficos"], ["conducao", "Condução"], ["som", "Som"]]
func _linha(t: String, ex: String, c: Control) -> void:
	var cx := PanelContainer.new(); cx.add_theme_stylebox_override("panel", Tema.caixa(Color(.80, .66, 1, .075), 4, 10)); cx.custom_minimum_size.x = 1080; coluna.add_child(cx); var h := HBoxContainer.new(); h.add_theme_constant_override("separation", 24); cx.add_child(h); var v := VBoxContainer.new(); v.add_theme_constant_override("separation", 0); v.size_flags_horizontal = SIZE_EXPAND_FILL; v.alignment = BoxContainer.ALIGNMENT_CENTER; h.add_child(v)
	v.add_child(Tema.rot(t, 20, true)); var l := Tema.rot(ex, 16, false, Tema.SUAVE); l.autowrap_mode = TextServer.AUTOWRAP_WORD; v.add_child(l); c.size_flags_vertical = SIZE_SHRINK_CENTER; h.add_child(c)
func _botoes(t: String, ex: String, its: Array, qual: int, f: Callable) -> void:
	var h := HBoxContainer.new(); h.add_theme_constant_override("separation", 6); var g := ButtonGroup.new()
	for i in its.size(): var b := Button.new(); b.text = its[i]; b.toggle_mode = true; b.button_group = g; b.button_pressed = i == qual; b.custom_minimum_size.x = 420.0 / its.size() - 6; b.add_theme_font_size_override("font_size", 18); b.pressed.connect(func(): f.call(i)); h.add_child(b)
	_linha(t, ex, h)
func _escolha(t: String, ex: String, k: String, its: Array) -> void: _botoes(t, ex, its, int(p.d[k]), func(i): p.d[k] = i; p.d.ajuste = p.d.ajuste and not k in ["qualidade", "escala"]; p.aplicar(); p.guardar_def(); _repor_def())
func _liga(t: String, ex: String, k: String, f := Callable()) -> void: _botoes(t, ex, ["Desligado", "Ligado"], int(p.d[k]), func(i): p.d[k] = i == 1; f.call() if f.is_valid() else p.aplicar(); p.guardar_def())
func _regua(t: String, ex: String, k: String, a: float, b: float, s: float, mostra: Callable, f := Callable()) -> void:
	var h := HBoxContainer.new(); h.custom_minimum_size.x = 414; var q := HSlider.new(); q.min_value = a; q.max_value = b; q.step = s; q.value = p.d[k]; q.custom_minimum_size.y = 30; q.size_flags_horizontal = SIZE_EXPAND_FILL; q.size_flags_vertical = SIZE_SHRINK_CENTER; h.add_child(q); var l := Tema.rot(mostra.call(q.value), 18, true); l.custom_minimum_size.x = 84; l.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT; h.add_child(l)
	q.value_changed.connect(func(x): p.d[k] = x; l.text = mostra.call(x); p.guardar_def(); if f.is_valid(): f.call()); _linha(t, ex, h)
## o ajuste automatico pode ter mudado: volta a escrever a pagina e deixa o foco onde estava
func _repor_def() -> void: var i := coluna.find_children("*", "Button", true, false).find(get_viewport().gui_get_focus_owner()); mostrar("def"); if i >= 0: _focar(i)
func _def() -> void:
	var ab := HBoxContainer.new(); coluna.add_child(ab)
	for i in ABAS_D.size(): var q: Array = ABAS_D[i]; var b := _aba(ab, q[1], aba_d == q[0], func(): aba_d = q[0]; mostrar("def"); _focar(i)); b.custom_minimum_size.x = 170
	var pc := func(x): return "%d%%" % roundi(x * 100)
	match aba_d:
		"graficos":
			_escolha("Qualidade", "Sombras, reflexos, erva e distância a que se vê. Cada nível tira FPS; a Ultra é só para placas muito fortes.", "qualidade", ["Baixa", "Média", "Alta", "Ultra"])
			_escolha("Fluidez com FSR 2", "Desenha a imagem mais pequena e aumenta-a. O jogo fica mais fluido e um pouco menos nítido.", "escala", ["Desligado", "Qualidade", "Rápido"])
			_liga("Ajuste automático", "Baixa a qualidade sozinho quando o jogo fica lento. Desliga-se quando escolhes tu a qualidade.", "ajuste")
			_liga("Sincronizar com o ecrã (VSync)", "Evita cortes na imagem quando a câmara roda depressa.", "vsync")
			_liga("Ritmo certo", "Em ecrãs rápidos limita os FPS a metade ou a um terço do ecrã, para a imagem andar sempre ao mesmo passo.", "ritmo")
			_regua("Campo de visão", "Mais alto mostra mais estrada dos lados e dá mais sensação de velocidade.", "fov", 45.0, 90.0, 1.0, func(x): return "%d°" % int(x))
			_regua("Sensibilidade da câmara", "Quanto a câmara roda quando mexes o rato. Não muda nada no comando.", "rato", .2, 3.0, .1, pc)
			if OS.has_feature("windows") or p.teste != null: _botoes("DirectX 12", "A forma mais segura de usar a placa gráfica. Desligado usa o Vulkan, que já fez a imagem parar. Muda quando reabrires o jogo.", ["Desligado", "Ligado"], int(CaixaNegra.tem_dx12()), func(i): p.dizer("Fecha e abre o jogo para mudar" if CaixaNegra.usar_dx12(i == 1) else "Não consegui gravar na pasta do jogo"))
		"conducao":
			_regua("Movimento da câmara", "Quanto a câmara abana e se inclina com o carro. A zero fica quieta.", "abano", 0.0, 1.5, .1, pc)
			_escolha("Ajudas à condução", "Completas seguram o carro. Desportivas deixam derrapar e amparam. Desligadas, é tudo contigo.", "ajuda", ["Completas", "Desportivas", "Desligadas"])
			_liga("Caixa automática", "O carro muda sozinho. Desligada, usas E e Q. Também muda com a tecla G.", "auto")
			_liga("ABS", "Não deixa as rodas bloquear a travar, para poderes virar ao mesmo tempo.", "abs")
			_liga("Controlo de tração", "Corta a força quando as rodas patinam. Também muda com a tecla K.", "tc")
			_escolha("Trânsito", "Quantos carros andam na estrada. Menos carros também deixam o jogo mais leve.", "transito", ["Nenhum", "Pouco", "Normal", "Muito"])
			_liga("Multas e radares", "Pagas se passares no vermelho ou depressa demais num radar.", "multas", func(): p.policia.aplicar())
			_liga("Carro-fantasma", "Nas provas contra o relógio, mostra a tua melhor volta a correr contigo.", "fantasma", func(): pass)
			_liga("Teletransporte no mapa", "Deixa saltar para qualquer sítio do mapa.", "saltar", func(): pass)
		"som":
			_regua("Volume geral", "Todos os sons do jogo.", "vol", 0.0, 1.0, .05, pc, p.volumes)
			_regua("O teu carro", "Motor, pneus, travões e buzina.", "vol_carro", 0.0, 1.0, .05, pc)
			_regua("Rua e trânsito", "Os outros carros, os pássaros, o vento e o sino.", "vol_rua", 0.0, 1.0, .05, pc)
	_voltar()
## separador: so letras, com um traco por baixo do que esta aberto
func _aba(pai: Control, t: String, sim: bool, f: Callable) -> Button:
	var b := Button.new(); for e in [["normal", Color(1, 1, 1, .16), 2], ["hover", Color.WHITE, 2], ["pressed", Tema.REALCE, 4], ["hover_pressed", Tema.REALCE, 4]]: var x := Tema.caixa(Color(.80, .66, 1, .10 if e[2] == 4 else 0.0), 0, 11); x.border_color = e[1]; x.border_width_bottom = e[2]; b.add_theme_stylebox_override(e[0], x)
	for e in ["font_pressed_color", "font_hover_pressed_color"]: b.add_theme_color_override(e, Color.WHITE)
	b.add_theme_color_override("font_color", Tema.SUAVE); b.text = t; b.toggle_mode = true; b.button_pressed = sim; b.pressed.connect(f); pai.add_child(b); return b

# ------------------------------------------------------------------ garagem: o carro escolhido aparece ao vivo atras do menu
var mira := ""      # melhoria apontada: a ficha mostra o que ela muda
func _garagem() -> void:
	var g: Garagem = p.gar; var tr: Trabalhos = p.trab; var di := tr.dinheiro; coluna.get_child(0).text = local.get("titulo", "Garagem"); coluna.get_child(1).text = "%s · Nível %d" % [Trabalhos.eur(di), g.nivel()] + (" · %d de %d lugares" % [g.meus.size(), g.lugares()] if aba in ["carros", "stand"] else ""); coluna.get_child(1).add_theme_color_override("font_color", Color(.62, .96, .68))
	var ab := HBoxContainer.new(); ab.add_theme_constant_override("separation", 6); coluna.add_child(ab)
	for k in ABAS.filter(func(q): return q[0] in abas and abas.size() > 1): var b := _aba(ab, "Vidros" if k[0] == "pecas" and _tipos().size() == 1 else k[1], aba == k[0], func(): aba = k[0]; g.atual = antes; p.atualizar_carro(); ver = Vector2i(g.jante(), g.jante_cor()); ver_p = g.pecas(); ver_cor = SEM; mostrar("garagem"); _focar(ABAS.filter(func(q): return q[0] in abas).find(k))); b.custom_minimum_size.x = 104 if abas.size() < 6 else 85; b.add_theme_font_size_override("font_size", 19 if abas.size() < 6 else 17)
	var pc := ab.get_child_count(); var f := Garagem.ficha(g.atual); var meu: bool = g.meus.has(g.atual); _ficha()
	match aba:
		"carros", "stand":
			var rol := ScrollContainer.new(); rol.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED; rol.follow_focus = true; coluna.add_child(rol); var lis := VBoxContainer.new(); lis.size_flags_horizontal = SIZE_EXPAND_FILL; lis.add_theme_constant_override("separation", 8); rol.add_child(lis); var escolhido: Button      # a lista rola: o botao de comprar fica sempre no ecra
			for c in Garagem.CARROS:
				var tenho := g.meus.has(c.id)
				if not tenho and c.get("achado", false): continue      # nao esta a venda
				if (not tenho) if aba == "carros" else local.size() and not c.id in local.f.carros and not (local.f.get("id") == "st_canedo" and c.id in g.fora): continue
				var r := Garagem.resumo_de(c.id, g.meus.get(c.id, {})); var b := _ct(lis, c.n, "%.0f cv · tração %s" % [r.cv, r.tracao], "em uso" if c.id == antes else "na garagem" if tenho and aba == "carros" else "já é teu" if tenho else _preco(c.preco, c.nivel), func(): _ver_carro(c.id), 70); b.size_flags_horizontal = SIZE_EXPAND_FILL
				if tenho: b.etq_cor = Tema.REALCE if c.id == antes else FichaCarro.VERDE
				else: _cor_preco(b, c.preco, c.nivel)
				if c.id == g.atual: b.escolhido = true; escolhido = b
			rol.custom_minimum_size = Vector2(540, minf(lis.get_child_count() * 78.0, 620)); _mostrar_escolhido.call_deferred(rol, escolhido)
			if aba == "carros" and local.size(): _texto("Os carros novos compram-se nos stands. As peças montam-se nas oficinas.", 15, Tema.SUAVE)
			if not meu: _compra("Comprar por " + Trabalhos.eur(f.preco) if f.preco > 0 else "Comprar de graça", func(): _comprar(g.atual), g.pode_carro(f, di))
		"melhorias":
			var i := 0
			for m in Garagem.MELHORIAS:
				if local.size() and not m[0] in local.f.faz: continue
				var n := int(g.meu()[m[0]]); var cu := g.preco_melhoria(m[0]); var niv := Garagem.nivel_melhoria(m[0], n); var foco := pc + i; i += 1; var b := _ct(coluna, m[1], m[2], "no máximo" if cu < 0 else _preco(cu, niv), func(): mira = m[0]; _pagar(g.melhorar(m[0], di)); _focar(foco), 72); b.graus = Vector2i(n, Garagem.maximo(m[0])); b.disabled = cu < 0 or not g._pode(cu, niv, di); b.escolhido = mira == m[0]
				if cu < 0: b.etq_cor = FichaCarro.VERDE
				else: _cor_preco(b, cu, niv)
				var apontar := func(): if mira != m[0]: mira = m[0]; _ficha(); for x in coluna.get_children(): if x is Cartao: x.escolhido = x == b; x.queue_redraw()
				b.focus_entered.connect(apontar); b.mouse_entered.connect(apontar)
		"pintura" when g.pintura_fixa():
			_texto("O %s tem uma pintura única, só dele. Não se pode mudar a cor. As jantes e as peças montam-se como nos outros carros." % Garagem.ficha(g.atual).n, 18, Tema.SUAVE)
		"pintura":
			var gr := _grelha(); if ver_cor == SEM: ver_cor = int(g.meu().cor)
			var esp := Garagem.ficha(g.atual).has("origem"); if esp: pc += 1
			for i in range(-1 if esp else 0, Garagem.CORES.size()):
				var q: Array = Garagem.CORES[i] if i >= 0 else ["Pintura de origem", Garagem.ficha(g.atual).origem, 0]; var no: bool = int(g.meu().cor) == i; var b := _opcao(gr, q[0], "no carro" if no else "" if q[2] == 0 else "tua" if g.tem_cor(i) else Trabalhos.eur(q[2]), i == ver_cor, pc + i, func(): _ver_cor(i)); b.bola = [q[1].linear_to_srgb()]
				if no or g.tem_cor(i): b.etq_cor = Tema.REALCE if no else FichaCarro.VERDE
				else: _cor_preco(b, q[2], 1)
			if ver_cor != int(g.meu().cor): var pq := g.preco_cor(ver_cor); _compra("Pintar" if pq == 0 else "Comprar e pintar por " + Trabalhos.eur(pq), func(): _pagar(g.pintar(ver_cor, tr.dinheiro)), g._pode(pq, 1, di))
			_texto("Escolhe uma cor para a veres no carro. As que já pagaste ficam tuas neste carro.", 15, Tema.SUAVE)
		"jantes":
			var ja := _grelha()
			for i in Jantes.MODELOS.size():
				var q: Dictionary = Jantes.MODELOS[i]; var no := g.jante() == i; var b := _opcao(ja, q.n, "montadas" if no else "tuas" if g.tem_jante(i) else _preco(q.preco, q.nivel), ver.x == i, pc + i, func(): _ver_jante(i, int(g.meu().jantes.get(str(i), 0))))
				if no or g.tem_jante(i): b.etq_cor = Tema.REALCE if no else FichaCarro.VERDE
				else: _cor_preco(b, q.preco, q.nivel)
			coluna.add_child(Tema.rot("Cor", 18, true)); var co := _grelha()
			for i in Jantes.CORES.size():
				var q: Array = Jantes.CORES[Jantes.cor_de(ver.x, i)]; var b := _opcao(co, Jantes.CORES[i][0], "", ver.y == i, pc + Jantes.MODELOS.size() + i, func(): _ver_jante(ver.x, i), 42)
				if i > 0 or ver.x > 0: b.bola = [q[1].linear_to_srgb(), q[2].linear_to_srgb()]
			if ver != Vector2i(g.jante(), g.jante_cor()):
				var pj := g.preco_jante(ver.x, ver.y); var niv: int = 1 if g.tem_jante(ver.x) else Jantes.MODELOS[ver.x].nivel; _compra("Montar" if pj == 0 else ("Pintar por " if g.tem_jante(ver.x) else "Comprar e montar por ") + Trabalhos.eur(pj), func(): _pagar(g.por_jante(ver.x, ver.y, tr.dinheiro)), g._pode(pj, niv, di))
		"pecas": _pecas(pc, g, tr)
		"missoes": _missoes()
	var pr := tr.preco_servico("oficina")
	if (local.is_empty() or local.t == "oficina") and pr > 0: var b := _ct(coluna, "Reparar danos", "", Trabalhos.eur(pr), func(): tr.reparar(); p.gravar(); mostrar("garagem"), 48); b.icone = "oficina"; b.disabled = pr > di
	_voltar()
## missoes da oficina: o que esta fechado, com cadeado e quantas faltam, e a proxima de cada grupo
func _missoes() -> void:
	var tr: Trabalhos = p.trab; var e: Encomendas = tr.encomendas; var of: String = local.f.id; var l := e.loja(of)
	for g in e.fechados(of):
		var feitas: int = g.missoes.size() - e.faltam(of, g)
		for q in (g.abre if g.has("etapas") else [""]):      # cada funcao fechada com o seu cadeado
			var n := e.faltam_para(of, g, q); if n == 0: continue
			var c := _ct(coluna, {pintura = "Pinturas", pecas = "Peças"}.get(q, g.n), {pintura = "Pintar o carro", pecas = "Para-choques, ailerons e saias"}.get(q, _funcoes(g.abre)), Encomendas.faltam_txt(n), func(): pass, 66); c.icone = "cadeado"; c.disabled = true; c.graus = Vector2i(feitas, feitas + n)
		var m := e.proxima(of, g); _texto("%s: \"%s\"" % [Encomendas.quem(of), m.pede], 17)
		_ct(coluna, m.n, "%s · %s · %s, a %s" % [m.peca, Trabalhos.eur(e.paga(of)), l.l.titulo, Telemovel._quilometros(l.d)], "Aceitar", func(): _aceitar_missao(of, g), 66).icone = "peca"; _texto(Encomendas.objetivos(m), 16, Tema.SUAVE)
	_texto("O que está com cadeado abre com estas missões. A reparação está sempre aberta.", 15, Tema.SUAVE)
func _funcoes(abre: Array) -> String:
	var l := Garagem.MELHORIAS.filter(func(q): return q[0] in abre).map(func(q): return q[1].to_lower()); if "vidros" in abre: l.append("vidros")
	var t := ", ".join(PackedStringArray(l)); return t.left(1).to_upper() + t.substr(1)
func _aceitar_missao(of: String, g: Dictionary) -> void:
	p.gar.atual = antes; p.atualizar_carro(); conversa = ""; p.jogar()
	if not p.trab.encomendas.aceitar(of, g): p.dizer("Acaba primeiro o que estás a fazer")
## ficha da direita: no stand compara com o carro em uso; nas melhorias mostra o que muda na que se aponta
func _ficha() -> void:
	var g: Garagem = p.gar; var f := Garagem.ficha(g.atual); var m: Dictionary = g.meus.get(g.atual, {}); var r := Garagem.resumo_de(g.atual, m); var l := "%.0f cv · %.0f Nm · %.0f kg · tração %s" % [r.cv, r.nm, r.massa, r.tracao]
	if aba in ["carros", "stand"]:
		if g.atual != antes and g.meus.has(antes): lado.por(f.n, l, f.txt, Garagem.resumo_de(antes, g.meus[antes]), r, "Traço branco: o teu %s" % Garagem.ficha(antes).n)
		else: lado.por(f.n, l, f.txt, r)
	elif aba == "melhorias":
		var v := Garagem.MELHORIAS.filter(func(x): return (local.is_empty() or x[0] in local.f.faz) and int(m[x[0]]) < Garagem.maximo(x[0])).map(func(x): return x[0]); if not mira in v: mira = v[0] if v.size() else ""
		if mira == "": lado.por(f.n, l, "Este carro já tem aqui tudo no máximo.", r); return
		var n := m.duplicate(); n[mira] = int(m[mira]) + 1; var d := Garagem.resumo_de(g.atual, n); var igual := FichaCarro.BARRAS.all(func(b): return FichaCarro._valor(b, r[b[0]]) == FichaCarro._valor(b, d[b[0]])); var no: String = Garagem.MELHORIAS.filter(func(x): return x[0] == mira)[0][1]
		lado.por(f.n, l, "Com %s no nível %d:" % [no.to_lower(), n[mira]] if not igual else {nitro = "O nitro só dá força enquanto carregas no N, por isso não muda estas barras.", detetor = "O detetor avisa dos radares e não muda o andamento do carro."}.get(mira, "Esta melhoria sente-se nas curvas e nas travagens longas mais do que nestas barras."), r, d)
	else: lado.por("", "", "", {})      # cor, jantes e pecas so mudam o aspeto: sem ficha, ve-se o carro todo
func _preco(x: int, niv := 1) -> String: return "grátis" if x == 0 else Trabalhos.eur(x) if p.gar.nivel() >= niv else "nível %d · %s" % [niv, Trabalhos.eur(x)]
func _cor_preco(b: Cartao, x: int, niv: int) -> void: b.etq_cor = Tema.SUAVE if p.gar.nivel() < niv else Color(1, .6, .45) if x > p.trab.dinheiro else Color.WHITE
func _grelha() -> GridContainer: var g := GridContainer.new(); g.columns = 2; g.add_theme_constant_override("h_separation", 8); g.add_theme_constant_override("v_separation", 8); coluna.add_child(g); return g
## botao cheio de pagar, com o motivo por baixo quando nao da
func _compra(t: String, f: Callable, pode: bool) -> void: _ct(coluna, t, "", "", f, 58).destaque().disabled = not pode; if p.gar.razao != "" and not pode: coluna.add_child(Tema.rot(p.gar.razao, 16, false, Color(1, .6, .45)))
## tipos de peca a venda no sitio onde se esta: os vidros no Larvao e na Rua de Caracas, o resto na Rua de Caracas e em Lobao
func _tipos() -> Array:
	var faz: Array = local.get("f", {}).get("faz", []); return range(Pecas.TIPOS.size()).filter(func(i): return local.is_empty() or faz.is_empty() or (("vidros" in faz) if Pecas.TIPOS[i].id == "vidros" else "pecas" in faz))
## a cor escolhida ve-se logo no carro, mas so fica depois de paga
const SEM := -9; var ver_cor := SEM      # -1 e a pintura de origem dos carros que a tem
func _ver_cor(i: int) -> void: ver_cor = i; p.carro.pintar(Garagem.CORES[i][1] if i >= 0 else Garagem.ficha(p.gar.atual).origem, i < 0); mostrar("garagem")
## pecas: escolhe-se o tipo, o modelo e o acabamento; o que se ve no carro so fica depois de comprado
var tipo_p := 0; var ver_p: Array = []
func _pecas(n0: int, g: Garagem, tr: Trabalhos) -> void:
	if ver_p.size() != Pecas.TIPOS.size() * 2: ver_p = g.pecas()
	var tipos := _tipos(); if not tipo_p in tipos: tipo_p = tipos[0]
	var montadas := g.pecas(); var t := tipo_p; var its: Array = Pecas.TIPOS[t].itens; var m: int = ver_p[t * 2]; var li := HBoxContainer.new(); li.add_theme_constant_override("separation", 6); coluna.add_child(li)
	for i in tipos: var b := _aba(li, Pecas.TIPOS[i].n, i == t, func(): tipo_p = i; mostrar("garagem"); _focar(n0 + tipos.find(i))); b.custom_minimum_size.x = 103; b.add_theme_font_size_override("font_size", 17)
	var gr := _grelha(); var k := n0 + tipos.size()
	for i in its.size():
		var q: Dictionary = its[i]
		if q.get("no", "") == "-" and not Pecas.tem_asa(p.carro): continue
		var no: bool = montadas[t * 2] == i; var b := _opcao(gr, q.n, "em uso" if no else "" if q.preco == 0 else "tua" if g.tem_peca(t, i) else _preco(q.preco, q.nivel), m == i, k, func(): _ver_peca(t, i, int(g.meu().pecas[Pecas.TIPOS[t].id].t.get(str(i), q.get("ac", 0))))); k += 1
		if q.has("v"): b.bola = [q.v[0].linear_to_srgb()]
		if no or g.tem_peca(t, i): b.etq_cor = Tema.REALCE if no else FichaCarro.VERDE
		else: _cor_preco(b, q.preco, q.nivel)
	if its[m].has("ac"):
		coluna.add_child(Tema.rot("Acabamento", 18, true)); var co := HBoxContainer.new(); co.add_theme_constant_override("separation", 8); coluna.add_child(co)
		for i in Pecas.ACAB.size(): var b := _opcao(co, Pecas.ACAB[i][0], "", ver_p[t * 2 + 1] == i, k, func(): _ver_peca(t, m, i), 42); b.custom_minimum_size.x = 174; b.tam = 19; k += 1
	var falta := []; var di := tr.dinheiro
	for i in Pecas.TIPOS.size(): if ver_p[i * 2] != montadas[i * 2] or ver_p[i * 2 + 1] != montadas[i * 2 + 1]: falta.append(i)
	if t in falta:
		var pr := g.preco_peca(t, m, ver_p[t * 2 + 1]); var niv: int = 1 if g.tem_peca(t, m) else its[m].nivel
		_compra("Montar" if pr == 0 else ("Mudar acabamento por " if g.tem_peca(t, m) else "Comprar e montar por ") + Trabalhos.eur(pr), func(): _pagar_pecas([t]), g._pode(pr, niv, di))
	if falta.size() > 1:
		var soma := 0; var nivel := 1
		for i in falta: soma += g.preco_peca(i, ver_p[i * 2], ver_p[i * 2 + 1]); nivel = maxi(nivel, 1 if g.tem_peca(i, ver_p[i * 2]) else Pecas.TIPOS[i].itens[ver_p[i * 2]].nivel)
		var b := _ct(coluna, "Montar tudo o que estás a ver por " + Trabalhos.eur(soma), "", "", func(): _pagar_pecas(falta), 48); b.disabled = not g._pode(soma, nivel, di); if g.razao != "" and not t in falta: coluna.add_child(Tema.rot(g.razao, 16, false, Color(1, .6, .45)))
func _ver_peca(t: int, m: int, a: int) -> void: ver_p[t * 2] = m; ver_p[t * 2 + 1] = a if Pecas.TIPOS[t].itens[m].has("ac") else 0; p.ver_pecas(ver_p); mostrar("garagem")
func _pagar_pecas(ts: Array) -> void:
	var v := ver_p.duplicate(); var x := 0
	for t in ts: var c: int = p.gar.por_peca(t, v[t * 2], v[t * 2 + 1], p.trab.dinheiro - x); x += maxi(c, 0)
	_pagar(x); p.ver_pecas(v); ver_p = v      # o que ficou por comprar continua a vista
## para onde olha a camara: rumo, balanco, altura, distancia e desvio para o lado (o menu tapa a esquerda do ecra)
func vista() -> Array:
	if montra() and aba == "jantes": return [2.02, .22, .09, .80, -.2]
	if montra() and aba == "pecas": return [[.62, .22, -.06, 1.2, -.3], [2.55, .22, .06, 1.15, -.3], [1.95, .20, .06, 1.18, -.2], [.60, .22, .04, 1.15, -.3], [1.0, .30, -.02, 1.2, -.3]][tipo_p]
	if montra() and local.get("t") == "garagem": return [.62, .22, .04, 1.15, -.3]      # o carro esta de frente para o portao
	return [2.55, .35, .02, 1.18 if montra() else 1.0, .35 if montra() else 0.0]      # na garagem o carro fica entre os cartoes e a ficha
var ver := Vector2i.ZERO      # jantes a mostra no carro (modelo e cor), ainda por comprar
func _opcao(pai: Control, n: String, e: String, sim: bool, foco: int, f: Callable, alt := 50.0) -> Cartao: var b := _ct(pai, n, "", e, func(): f.call(); _focar(foco), alt); b.custom_minimum_size.x = 266; b.tam = 20; b.escolhido = sim; return b
func _ver_jante(m: int, c: int) -> void: ver = Vector2i(m, c); p.carro.por_jantes(m, c); mostrar("garagem")
## o menu e refeito a cada escolha: devolve o foco ao mesmo botao, para se percorrer a lista com o teclado ou o comando
func _focar(i: int) -> void: var bs := coluna.find_children("*", "Button", true, false); if i < bs.size(): bs[i].grab_focus()
func _mostrar_escolhido(rol: ScrollContainer, b: Button) -> void:
	await get_tree().process_frame
	if is_instance_valid(rol) and is_instance_valid(b): rol.scroll_vertical = int(maxf(0, b.position.y - 130))
func _ver_carro(id: String) -> void:
	var g: Garagem = p.gar
	if g.meus.has(id) and (local.is_empty() or local.t != "stand"): _guarda_uso(); antes = id; g.atual = id; p.atualizar_carro(); _poe_uso(id); p.gravar(); mostrar("garagem"); return
	if g.meus.has(id): g.atual = id; p.atualizar_carro(); mostrar("garagem"); return      # no stand so se ve: trocar e na garagem
	g.meus[id] = g._novo(); g.meus[id].cor = Garagem.ficha(id).get("cor", 0); g.atual = id; p.atualizar_carro(); g.meus.erase(id); mostrar("garagem")      # so para ver: nao fica na garagem
## cada carro guarda a sua gasolina e os seus danos: trocar de carro nao repara nem abastece
func _guarda_uso() -> void: var c: Carro = p.carro; if p.gar.meus.has(antes): p.gar.meus[antes].uso = [clampf(c.comb / c.d.deposito, 0, 1), c.dano] + Array(c.zonas)
func _poe_uso(id: String) -> void: var c: Carro = p.carro; var u: Array = p.gar.meus[id].uso; c.comb = c.d.deposito * u[0]; c.dano = u[1]; c.zonas = u.slice(2)
func _comprar(id: String) -> void:
	if p.gar.pode_carro(Garagem.ficha(id), p.trab.dinheiro): _guarda_uso()
	if p.gar.comprar_carro(id, p.trab.dinheiro) >= 0: _poe_uso(id); antes = id; p.trab.dinheiro -= Garagem.ficha(id).preco; p.som.toque("premio"); p.gravar()
	mostrar("garagem")
func _pagar(x: int) -> void:
	if x >= 0: p.trab.dinheiro -= x; p.atualizar_carro(); p.som.toque("premio" if x > 0 else "passagem"); p.gravar()
	mostrar("garagem")
