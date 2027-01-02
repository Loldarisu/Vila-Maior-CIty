class_name Telemovel extends Control
## Telemovel do jogador: Tab, ou B no comando. Ecra inicial, mensagens, dealer, trabalhos, locais, contactos, VilaGram, fotografias, banco e matricula.
## O jogo continua enquanto esta aberto: W A S D conduzem, as setas (ou a cruz do comando) e o rato mexem no telemovel.
## Tudo e desenhado aqui, com linhas suavizadas e sem escalar letras, para ficar nitido em qualquer resolucao. Pessoas, contas e mensagens sao inventadas.
const L := 384.0; const A := 780.0; const ECRA := Rect2(11, 11, L - 22, A - 22); const JANELA := Rect2(11, 118, L - 22, A - 200)
const FUNDO := Color(.045, .053, .066); const CARTAO := Color(.105, .117, .140); const CLARO := Color(.95, .97, .98); const SUAVE := Color(.68, .74, .79); const VERDE := Color(.50, .92, .62); const VERM := Color(1, .42, .36)
## id, nome, cor de cima, cor de baixo; os de BARRA em diante ficam na barra de baixo
const BARRA := 9
const APPS := [
	["dealer", "Dealer", Color(.23, .55, .42), Color(.05, .22, .18)], ["trabalhos", "Trabalhos", Color(1, .66, .26), Color(.92, .36, .10)], ["missoes", "Missões", Color(.98, .80, .32), Color(.80, .50, .04)], ["corridas", "Corridas", Color(.66, .42, 1), Color(.32, .14, .72)],
	["locais", "Locais", Color(.32, .76, .92), Color(.06, .40, .66)], ["rede", "VilaGram", Color(.98, .44, .40), Color(.72, .12, .20)], ["fotos", "Fotografias", Color(.50, .56, .66), Color(.22, .26, .34)], ["banco", "Banco", Color(.30, .62, 1), Color(.08, .26, .70)],
	["matricula", "Matrícula", Color(.36, .80, .78), Color(.05, .36, .46)],
	["contactos", "Contactos", Color(.42, .86, .52), Color(.08, .52, .28)], ["mensagens", "Mensagens", Color(.36, .74, 1), Color(.06, .38, .82)], ["mapa", "Mapa", Color(.28, .82, .72), Color(.03, .44, .44)], ["camara", "Câmara", Color(.46, .49, .56), Color(.16, .18, .23)]]
const REMETENTE := {taxi = "Jorge Taxista", ctt = "Ponto CTT Canedo", corrida = "Pessoal da Noite", corrida_dia = "Clube da Estrada", circuito = "Clube da Estrada", elimina = "Pessoal da Noite", arranque = "Pessoal da Noite", contra = "Clube da Estrada", velocidade = "Pessoal da Noite", drift = "Pessoal da Noite", estaciona = "Clube da Estrada", rali = "Clube da Estrada", mario = "Mário das Casas", encontro = "Pessoal da Noite", reboque = "Central de Reboques", teste = "Vendedor do Stand", raro = "Número privado"}
const POSTS := [["noite_vm", "Hoje há motores a trabalhar depois das nove. Quem aparece?"], ["terra_e_lama", "Os caminhos de Gião estão no ponto."], ["vila_maior.hoje", "Trânsito calmo na Avenida do Padrão. Aproveitem."], ["mecanico_de_bairro", "Carro a puxar para o lado depois de um toque? Passa por cá."], ["estrada_fora", "Pôr do sol visto do monte. Sem filtro."], ["clube_da_estrada", "Contrarrelógio aberto todo o dia. Tragam pneus."]]
const SETAS := {acel = KEY_UP, trava = KEY_DOWN, esq = KEY_LEFT, dir = KEY_RIGHT}
const MAX_MSG := 15; const T_AVISO := 6.0

var p; var tr: Trabalhos; var aberto := false
var pagina := "casa"; var sel := 0; var oferta := {}; var chamada := {}; var confirma := false      # chamada: {nome, o, t}
var mensagens: Array = []; var movimentos: Array = []; var aviso := []      # aviso: [quem, texto, segundos]
var corpo := Control.new(); var papel := Control.new(); var janela := Control.new(); var pag := Control.new(); var topo := Control.new()
var _abre := 0.0; var _ent := 1.0; var _rolo := 0.0; var _linhas: Array = []; var _t_linhas := 0.0; var _zonas: Array = []; var _saldo := -1; var _motivo := ""; var _prox := 45.0; var _ja := {}; var _mini := {}; var _foto := false; var _tirados: Array = []; var _dica := true; var servico := ""; var _comando := false; var _fotos_l: Array = []
var escrita := ""; var tracos := true; var _letras: Array = []      # matricula a ser escrita (sem tracos), se leva tracos, e as teclas do jogo postas de lado enquanto se escreve

func preparar(principal, trab: Trabalhos) -> void:
	p = principal; tr = trab; set_anchors_and_offsets_preset(PRESET_FULL_RECT); mouse_filter = MOUSE_FILTER_IGNORE; add_child(corpo); corpo.size = Vector2(L, A); corpo.visible = false; corpo.mouse_filter = MOUSE_FILTER_STOP; corpo.gui_input.connect(_rato)
	for c in [papel, janela, topo]: corpo.add_child(c); c.mouse_filter = MOUSE_FILTER_IGNORE; c.size = corpo.size
	janela.add_child(pag); pag.mouse_filter = MOUSE_FILTER_IGNORE; janela.clip_contents = true; papel.draw.connect(_papel); pag.draw.connect(_pagina); pag.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS; topo.draw.connect(_topo); tr.premio.connect(func(_e, _x, t): _motivo = t)
func _exit_tree() -> void: _teclas_de_escrever(false); _teclas_de_conduzir(true)
func _hora() -> String: return "%02d:%02d" % [int(p.hora), int(fmod(p.hora, 1) * 60)]
func por_ler() -> int: return mensagens.filter(func(m): return not m.lida).size()

# ------------------------------------------------------------------ mensagens e movimentos
## extra: p e nome (destino para o GPS) ou app (pagina que a mensagem abre)
func avisar(de: String, texto: String, extra := {}) -> void:
	var m := {de = de, texto = texto, hora = _hora(), lida = false}; m.merge(extra); mensagens.push_front(m); if mensagens.size() > MAX_MSG: mensagens.pop_back()
	aviso = [de, texto, T_AVISO]; if p.som: p.som.toque("passagem", 1.35)
func _tique(dt: float) -> void:
	var d := tr.dinheiro
	if _saldo >= 0 and d != _saldo:
		var v := d - _saldo; movimentos.push_front([_motivo if v > 0 and _motivo != "" else "Recebido" if v > 0 else "Pagamento", v, _hora()]); if movimentos.size() > 20: movimentos.pop_back()
	_motivo = ""; _saldo = d
	if aviso.size(): aviso[2] -= dt; queue_redraw(); if aviso[2] <= 0: aviso = []
	_prox -= dt
	if _prox <= 0: _prox = randf_range(170, 300); _novidade()
## de vez em quando alguem escreve: uma prova ou um trabalho que esta aberto, ou o dealer
func _novidade() -> void:
	if tr.ativo.size() or tr.fase != "" or tr.missoes.perseguicao.ativa(): return
	if _dica: _dica = false; avisar(Entregas.DEALER, "Tenho uma entrega para ti. Abre o telemóvel com Tab, ou B no comando.", {app = "dealer"}); return
	if randf() < .3 and tr.entregas.feitas.size() < Entregas.MISSOES.size(): avisar(Entregas.DEALER, ["Há uma encomenda à espera de quem a leve.", "Tenho clientes impacientes. Estás livre?", "Paga-se bem hoje. Fala comigo."].pick_random(), {app = "dealer"}); return
	var l := tr.marcas().filter(func(m): return REMETENTE.has(m.t) and not _ja.has(m.id) and not Turnos.HORAS.has(m.t))
	if l.is_empty(): return
	var m: Dictionary = l.pick_random(); _ja[m.id] = true; avisar(REMETENTE[m.t], "%s.%s Apareces?" % [m.titulo, " Pago até %s." % Trabalhos.eur(m.pag) if int(m.get("pag", 0)) > 0 else ""], {p = m.paragens[0].p, nome = m.titulo})
func guardar() -> Dictionary:
	var l := []
	for m in mensagens:
		var q: Dictionary = m.duplicate(); l.append(q)
		if q.has("p"): q.p = [q.p.x, q.p.y, q.p.z]
	return {msg = l, mov = movimentos.duplicate(), dica = _dica}
func ler(j: Dictionary) -> void:
	fechar_ja(); if p and p.carro: p.carro.por_matricula(p.gar.matricula())      # outro jogo gravado com o mesmo carro
	aviso = []; _saldo = -1; _prox = 45.0; _ja = {}; _dica = j.get("dica", true); movimentos = j.get("mov", []); mensagens = []
	for m in j.get("msg", []):
		var q: Dictionary = m.duplicate(); mensagens.append(q)
		if q.has("p"): q.p = Vector3(q.p[0], q.p[1], q.p[2])

# ------------------------------------------------------------------ abrir e fechar
## a pe (pausa no Jardim Bar), nos saltos de sitio e nos menus nao ha telemovel
func pode_abrir() -> bool:
	if p == null or not p.jogando or p.carrega.visible or p.a_saltar or p.no_inicio or _foto or tr.resultado.size(): return false
	if p.operacao and p.operacao.filma(): return false
	var a_pe = p.get("esplanada"); return not (a_pe and a_pe.ativa())
func abrir(v: bool) -> void:
	if aberto == v or v and not pode_abrir(): return
	aberto = v; confirma = false; chamada = {}; _teclas_de_escrever(false); _teclas_de_conduzir(not v)
	if v: aviso = []; corpo.visible = true; get_parent().move_child(self, -1); ir("casa"); tr.entregas.pedir_ofertas(); p.som.toque("passagem", 1.6)
	if p.jogando: Input.mouse_mode = Input.MOUSE_MODE_VISIBLE if v else Input.MOUSE_MODE_CAPTURED
	queue_redraw()
func fechar_ja() -> void: abrir(false); _abre = 0; corpo.visible = false; if p and p.hud: _ecra_de_conducao()
## com o telemovel aberto as setas e o A do comando deixam de conduzir
func _teclas_de_conduzir(v: bool) -> void:
	if v:
		for x in _tirados: if InputMap.has_action(x[0]): InputMap.action_add_event(x[0], x[1])
		_tirados = []; return
	if _tirados.size(): return
	for k in SETAS.keys() + ["mao"]:
		for e in InputMap.action_get_events(k):
			if e is InputEventKey and e.physical_keycode == SETAS.get(k, -1) or e is InputEventJoypadButton and k == "mao": InputMap.action_erase_event(k, e); _tirados.append([k, e])
## a escrever a matricula, todas as teclas sao letras: o carro segue sozinho ate se sair da pagina. O comando continua a conduzir
func _teclas_de_escrever(v: bool) -> void:
	for x in _letras: if InputMap.has_action(x[0]): InputMap.action_add_event(x[0], x[1])
	_letras = []; if not v: return
	for k in InputMap.get_actions():
		if String(k).begins_with("ui_"): continue
		for e in InputMap.action_get_events(k): if e is InputEventKey: InputMap.action_erase_event(k, e); _letras.append([k, e])
## o telemovel ocupa o lugar do velocimetro (a velocidade passa para ele). O dinheiro e os objetivos tambem saem, menos com a GNR atras
func _ecra_de_conducao() -> void:
	var livre := not corpo.visible
	if p.painel: p.painel.visible = livre or tr.missoes.perseguicao.ativa()
	for c in p.hud.get_children(): if c is Velocimetro: c.visible = livre and p.cam.modo != 2
func ir(q: String, s := 0) -> void:
	pagina = q; sel = s; _rolo = 0; _ent = 0; confirma = false
	if q == "matricula": var m: String = p.gar.matricula(); escrita = m.replace("-", ""); tracos = "-" in m or escrita.length() != 6; sel = TECLAS.length() + 2
	_teclas_de_escrever(aberto and _a_escrever()); _refazer(); papel.queue_redraw()
	if q == "mensagens": for m in mensagens: m.lida = true
func voltar() -> void:
	if chamada.size(): chamada = {}; ir("contactos"); return
	if confirma: confirma = false; _refazer(); return
	if pagina == "oferta": ir("dealer"); return
	if pagina in ["servico", "carreira"]: ir("trabalhos"); return
	if pagina == "oficio": ir("carreira"); return
	if pagina == "casa": abrir(false); return
	var i := APPS.map(func(a): return a[0]).find(pagina); ir("casa", maxi(i, 0))
func _abrir_app(id: String) -> void:
	match id:
		"mapa": fechar_ja(); p.abrir_mapa(true)
		"camara": _fotografar()
		_:
			if id == "fotos" or id == "rede": _fotos_l = _fotos()
			ir(id)

# ------------------------------------------------------------------ paginas: cada uma devolve as suas linhas
## k: c cartao, b botao, t texto, n numeros grandes, r barra, p publicacao, f fotografia; f = o que faz ao carregar
func _refazer() -> void: _t_linhas = .25; _linhas = [] if pagina == "casa" or chamada.size() else _da_pagina(); sel = clampi(sel, 0, maxi(_quantos() - 1, 0)); pag.queue_redraw(); topo.queue_redraw()
func _escolhas() -> Array: return _linhas.filter(func(l): return l.has("f"))
func _quantos() -> int: return TECLAS.length() + 3 if _a_escrever() else APPS.size() if pagina == "casa" else _escolhas().size()
func _km(m: Dictionary) -> String: return "a " + Guia.metros(m.paragens[0].p.distance_to(p.carro.global_position))
static func _quilometros(d: float) -> String: return ("%.1f km" % (d / 1000)).replace(".", ",")
func _de_marcas(l: Array, vazio: String) -> Array:
	var o: Vector3 = p.carro.global_position; l = l.duplicate(); l.sort_custom(func(a, b): return a.paragens[0].p.distance_squared_to(o) < b.paragens[0].p.distance_squared_to(o))
	if l.is_empty(): return [{k = "t", t = vazio}]
	return l.map(func(m): return {k = "c", ic = m.t, t = m.titulo, s = _km(m) + (" · " + String(m.paragens[0].nome) if m.has("f") else ""), d = Trabalhos.eur(m.pag) if int(m.get("pag", 0)) > 0 and not m.has("loja") else "", f = func(): _gps(m.paragens[0].p, m.titulo)})
func _da_pagina() -> Array:
	var ocup := "Acaba primeiro o que estás a fazer." if tr.ativo.size() else ""
	match pagina:
		"dealer": return _dealer()
		"oferta": return _oferta()
		"servico": return _servico()
		"trabalhos": return _trabalhos()
		"carreira": return _carreira()
		"oficio": return _oficio()
		"missoes": return _de_marcas(tr.marcas().filter(func(m): return m in tr.missoes.lista), ocup if ocup else "Não há missões a esta hora.")
		"corridas": return _de_marcas(tr.marcas().filter(func(m): return m.t in Provas.TIPOS), ocup if ocup else "Não há provas a esta hora.")
		"locais": return _de_marcas(tr.servicos + tr.lojas + tr.missoes.garagens.filter(func(g): return p.gar.tem_garagem(g.id)), "")
		"contactos": return _contactos()
		"mensagens": return mensagens.map(func(m): return {k = "m", m = m, f = func(): _da_mensagem(m)}) if mensagens.size() else [{k = "t", t = "Ainda não tens mensagens."}]
		"banco": return [{k = "n", t = "Saldo", v = Trabalhos.eur(tr.dinheiro), s = "Dívida do reboque: " + Trabalhos.eur(tr.divida) if tr.divida > 0 else "Sem dívidas"}] + (movimentos.map(func(m): return {k = "c", t = m[0], s = m[2], d = ("+" if m[1] > 0 else "") + Trabalhos.eur(m[1]), cor_d = VERDE if m[1] > 0 else VERM}) if movimentos.size() else [{k = "t", t = "Ainda não há movimentos."}])
		"fotos": return [{k = "b", t = "Tirar fotografia", f = _fotografar}] + (_fotos_l.map(func(n): return {k = "f", foto = n, f = func(): OS.shell_open(ProjectSettings.globalize_path(pasta_fotos()))}) if _fotos_l.size() else [{k = "t", t = "As fotografias que tirares ficam em Imagens, na pasta VilaMaior."}])
		"rede": return _publicacoes()
		"matricula": return [] if _a_escrever() else [{k = "t", t = "Este carro é emprestado. Só podes mudar a matrícula dos teus." if p.gar.emprestado.size() else "A mota não tem chapa de matrícula." if p.carro.mota else "Este carro não tem chapa de matrícula. Os outros têm."}]
	return []
func _dealer() -> Array:
	var e := tr.entregas; var cab := {k = "r", t = "Confiança do " + Entregas.DEALER, v = e.confianca, m = Entregas.MAX_CONF}
	if e.em_curso():
		var m := tr.ativo; var g := tr.missoes.perseguicao.ativa(); var r := [{k = "n", t = m.titulo, v = Trabalhos.eur(m.pag + e.bonus), s = "Despista a GNR primeiro" if g else "O tempo conta quando tiveres a encomenda" if tr.etapa == 0 else ("Tempo: %d:%02d" if tr.resta >= 0 else "Atrasado %d:%02d") % [int(absf(tr.resta)) / 60, int(absf(tr.resta)) % 60], cor_s = VERM if g or tr.resta < 0 else SUAVE}]
		for i in m.paragens.size(): r.append({k = "e", t = m.paragens[i].nome, feito = i < tr.etapa, agora = i == tr.etapa})
		r.append({k = "b", t = "Mostrar no GPS", f = func(): _gps(m.paragens[tr.etapa].p, m.paragens[tr.etapa].nome)})
		r.append({k = "b", t = "Carrega outra vez para desistir" if confirma else "Desistir da entrega", cor = VERM, fraco = not confirma, f = _desistir}); return r
	if tr.ativo.size(): return [cab, {k = "t", t = "Acaba primeiro o que estás a fazer. Eu espero."}]
	if e.a_gerar or e.ofertas.is_empty(): e.pedir_ofertas(); return [cab, {k = "t", t = "O %s está a escrever…" % Entregas.DEALER}]
	var l := e.livres(); var r := [cab]
	for m in l:
		var q := Entregas.missao(m.tipo); var falta := int(q.conf) - e.confianca
		r.append({k = "c", ic = "dealer", t = m.titulo, s = "Precisas de confiança %d" % q.conf if falta > 0 else "%s · %s" % [_quilometros(m.dist), "GNR certa" if m.risco >= 1 else "risco " + Entregas.risco_txt(m.risco)], cor_s = SUAVE if falta > 0 else Entregas.risco_cor(m.risco), d = Trabalhos.eur(e.paga(m)), apagado = falta > 0, f = func(): oferta = m; ir("oferta")})
	if l.is_empty(): r.append({k = "t", t = "Por hoje é tudo. Amanhã há mais."})
	return r
## os quatro trabalhos, com o horario de cada um; a meio de um, as paragens que faltam
func _trabalhos() -> Array:
	var a := tr.ativo
	if a.size() and (a.t in Turnos.HORAS or a.t == "peca"):
		var q: Dictionary = a.paragens[tr.etapa]; var r := [{k = "n", t = a.titulo, v = Trabalhos.eur(a.pag), s = q.passo}]
		for o in tr.carreira.linhas(): r.append({k = "l", t = o[0], v = "✓" if o[1] > 0 else "✗", cor = VERDE if o[1] > 0 else VERM})
		for i in range(1, a.paragens.size()): if not a.paragens[i].get("surpresa", false) or i <= tr.etapa: r.append({k = "e", t = a.paragens[i].nome, feito = i < tr.etapa, agora = i == tr.etapa})
		r.append({k = "b", t = "Mostrar no GPS", f = func(): _gps(q.p, q.nome)}); r.append({k = "b", t = "Carrega outra vez para desistir" if confirma else "Desistir", cor = VERM, fraco = not confirma, f = _desistir}); return r
	if a.size(): return [{k = "t", t = "Acaba primeiro o que estás a fazer."}]
	return tr.lista.map(func(m):
		var ab := tr.aberto(m); var longe: bool = m.get("remoto", false)
		return {k = "c", ic = m.t, t = m.titulo, s = (("Mensagem nova" if longe else "Começa " + _km(m)) if ab else "Das " + tr.horario(m)), d = Trabalhos.eur(m.pag), apagado = not ab, f = func(): servico = m.t; ir("servico")}) + [{k = "c", ic = "taca", t = "A tua carreira", s = "Níveis, avaliações e ganhos", f = func(): ir("carreira")}]
## estatisticas: o total em cima e um cartao por oficio, que abre os pormenores
var oficio := ""
func _carreira() -> Array:
	var c := tr.carreira; var t := c.total()
	return [{k = "n", t = "Ganho em trabalhos", v = Trabalhos.eur(t.ganho), s = "%d %s · %s" % [t.n, "trabalho" if t.n == 1 else "trabalhos", _quilometros(t.km * 1000)]}] + (Carreira.OFICIOS + ["peca"]).map(func(k): return {k = "c", ic = k, t = Carreira.NOME[k], s = "%s · nível %d" % [c.posto(k), c.nivel(k)] if k != "peca" else "%d feitas" % c.de(k).n if c.de(k).n != 1 else "1 feita", d = c.media(k) if k != "peca" else "", f = func(): oficio = k; ir("oficio")})
func _oficio() -> Array:
	var c := tr.carreira; var k := oficio; var d := c.de(k); var r := [{k = "l", t = "Feitos", v = str(d.n)}, {k = "l", t = "Quilómetros", v = _quilometros(d.km * 1000)}, {k = "l", t = "Ganho", v = Trabalhos.eur(d.ganho), cor = VERDE}]
	if k == "peca":
		for of in Encomendas.GRUPOS: var n: int = Encomendas.GRUPOS[of].grupos.reduce(func(a, g): return a + g.missoes.size(), 0); r.append({k = "l", t = Encomendas.quem(of), v = "%d de %d" % [n - tr.encomendas.total(of), n]})
		return [{k = "t", t = "Missões das oficinas", cor = CLARO}] + r + [{k = "b", t = "Voltar", fraco = true, f = voltar}]
	var n := c.nivel(k); r.append_array([{k = "l", t = "Avaliação média", v = c.media(k) + (" de 5" if d.avaliados else "")}, {k = "l", t = "Bons serviços seguidos", v = str(d.serie)}, {k = "l", t = "Melhor série", v = str(d.melhor)}, {k = "l", t = "Largados a meio", v = str(d.largados)}]); if n > 1: r.append({k = "l", t = "Aumento", v = "+%d %%" % roundi((c.aumento(k) - 1) * 100), cor = VERDE})
	var falta: int = Carreira.PONTOS[n] - d.pts if n < Carreira.MAX_NIVEL else 0
	return [{k = "r", t = c.posto(k), v = n, m = Carreira.MAX_NIVEL}] + r + [{k = "t", t = "Chegaste ao topo deste trabalho." if falta == 0 else "Faltam %d pontos para subires. Cada serviço com 4,5 ou mais vale 2." % falta if falta > 1 else "Falta 1 ponto para subires."}, {k = "b", t = "Voltar", fraco = true, f = voltar}]
func _servico() -> Array:
	var m := tr.turnos.oferta(servico); if m.is_empty(): return [{k = "t", t = "Este serviço já não está disponível."}]
	var imp := tr.turnos.impede(m); var r := [{k = "n", t = m.titulo, v = Trabalhos.eur(m.pag), s = m.get("txt", Turnos.REGRA[m.t])}, {k = "l", t = "Percurso", v = _quilometros(m.dist)}, {k = "l", t = "Dificuldade", v = m.get("dif", "Fácil")}, {k = "l", t = "Horário", v = tr.horario(m)}]
	if m.get("remoto", false): for i in range(1, m.paragens.size()): if not m.paragens[i].get("surpresa", false): r.append({k = "e", t = m.paragens[i].nome, feito = false, agora = i == 1})
	if imp != "": r.append({k = "t", t = imp + ".", cor = VERM})
	elif m.get("remoto", false): r.append({k = "b", t = "Aceitar", f = func(): if tr.turnos.aceitar(m): abrir(false); p.som.toque("premio")})
	else: r.append({k = "b", t = "Ir para lá", f = func(): _gps(m.paragens[0].p, m.titulo)})
	r.append({k = "b", t = "Agora não", fraco = true, f = voltar}); return r
func _oferta() -> Array:
	var e := tr.entregas; var m := oferta; var q := Entregas.missao(m.tipo); var n := int(q.clientes); var imp := e.impede(m)
	var r := [{k = "n", t = m.titulo, v = Trabalhos.eur(e.paga(m)), s = q.txt}, {k = "l", t = "Percurso", v = _quilometros(m.dist)}, {k = "l", t = "Clientes", v = str(n)}, {k = "l", t = "Tempo", v = Trabalhos.tempo(m.tempo).get_slice(".", 0)}, {k = "l", t = "Risco de GNR", v = Entregas.risco_txt(m.risco).left(1).to_upper() + Entregas.risco_txt(m.risco).substr(1), cor = Entregas.risco_cor(m.risco)}, {k = "t", t = "Vai buscar a encomenda e leva-a %s. Para o carro em cada marca. Se a GNR te apanhar, perdes tudo e pagas multa." % ("ao cliente" if n == 1 else "aos %d clientes" % n)}]
	if imp != "": r.append({k = "t", t = imp + ".", cor = VERM})
	else: r.append({k = "b", t = "Aceitar", f = _aceitar})
	r.append({k = "b", t = "Agora não", fraco = true, f = voltar}); return r
func _aceitar() -> void: if tr.entregas.aceitar(oferta): abrir(false); p.som.toque("premio")
func _desistir() -> void:
	if not confirma: confirma = true; _refazer(); return
	confirma = false; tr.desistir(); abrir(false)
func _contactos() -> Array:
	var r := [["Corvo", "Entregas às escondidas", "dealer", "dealer"]]; r[0][0] = Entregas.DEALER; var b := tr.bomba_perto(); if b.size(): r.append(["Reboque", "Leva-te às bombas · " + Trabalhos.eur(b.preco), "reboque", "reboque"])
	r.append_array([["Oficina mais próxima", "Marca no GPS", "oficina", "oficina"], ["Bombas mais próximas", "Marca no GPS", "posto", "posto"], ["Mário das Casas", "Casas e garagens", "mario", "mario"], ["Pessoal da Noite", "Corridas depois das nove", "noite", "corrida"]]); if tr.destino != Vector3.INF and tr.ativo.is_empty(): r.append(["Apagar o GPS", tr.destino_nome, "gps", "destino"])
	return r.map(func(c): return {k = "c", ic = c[3], t = c[0], s = c[1], f = func(): _ligar(c[0], c[2])})
func _da_mensagem(m: Dictionary) -> void:
	if m.has("tipo"): servico = m.tipo
	if m.has("app"): ir(m.app)
	elif m.has("p"): _gps(m.p, m.nome)
func _gps(q: Vector3, nome: String) -> void:
	if tr.ativo.size() and not ((tr.entregas.em_curso() or tr.ativo.t in Turnos.HORAS or tr.ativo.t == "peca") and q == tr.ativo.paragens[tr.etapa].p): p.dizer("Acaba primeiro o que estás a fazer"); return
	tr.ir_para(q, nome); p.dizer("GPS: " + nome); abrir(false)

# ------------------------------------------------------------------ matricula
const TECLAS := "1234567890QWERTYUIOPASDFGHJKLZXCVBNM"; const FILAS := [10, 10, 9, 7, 2, 1]      # depois das letras: tracos, apagar e guardar
func _a_escrever() -> bool: return pagina == "matricula" and p.gar.emprestado.is_empty() and p.carro.chapas.size() > 0
func _escrita() -> String: return "%s-%s-%s" % [escrita.left(2), escrita.substr(2, 2), escrita.right(2)] if tracos and escrita.length() == 6 else escrita
func _tecla_mat(i: int) -> void:
	var n := TECLAS.length()
	if i < n: if escrita.length() < Garagem.TAM_MATRICULA: escrita += TECLAS[i]
	if i == n: tracos = not tracos
	if i == n + 1: escrita = escrita.left(-1)
	if i == n + 2:
		if not p.gar.por_matricula(_escrita()): p.dizer("Escreve pelo menos uma letra ou um número"); return
		p.carro.por_matricula(p.gar.matricula()); p.gravar(); p.som.toque("premio"); p.dizer("Matrícula nova: " + Chapa.texto(p.gar.matricula())); voltar()
	pag.queue_redraw()
static func _fila(i: int) -> Vector2i:      # x: fila, y: lugar na fila
	for f in FILAS.size():
		if i < FILAS[f]: return Vector2i(f, i)
		i -= FILAS[f]
	return Vector2i.ZERO
static func _rect_tecla(i: int) -> Rect2:
	var q := _fila(i); var n: int = FILAS[q.x]; var w := JANELA.size.x - 28; var g := 4.0 if q.x < 4 else 10.0; var lt := (w - 9 * g) / 10 if q.x < 4 else (w - (n - 1) * g) / n
	return Rect2(14 + (w - n * lt - (n - 1) * g) / 2 + q.y * (lt + g), 176 + q.x * 60 + (8 if q.x > 3 else 0), lt, 52)
func _mexer_teclas(d: Vector2i) -> void:
	var q := _fila(sel); var ini := func(f: int) -> int: return FILAS.slice(0, f).reduce(func(a, b): return a + b, 0)
	if d.x != 0: sel = ini.call(q.x) + posmod(q.y + d.x, FILAS[q.x]); return
	var x := _rect_tecla(sel).get_center().x; var f := posmod(q.x + d.y, FILAS.size()); var a: int = ini.call(f); sel = a
	for i in range(a, a + FILAS[f]): if absf(_rect_tecla(i).get_center().x - x) < absf(_rect_tecla(sel).get_center().x - x): sel = i
func _desenhar_matricula(c: CanvasItem) -> void:
	var w := JANELA.size.x - 28; Chapa.desenhar(c, Rect2(14, 14, w, 0), _escrita()); _tx(c, Vector2(L / 2 - JANELA.position.x, 122), p.carro.d.nome, 20, CLARO, 2, 1, w)
	_tx(c, Vector2(L / 2 - JANELA.position.x, 150), "Até 8 letras ou números", 17, SUAVE, 1, 1, w)
	for i in _quantos():
		var r := _rect_tecla(i); var e := i == sel; var n := TECLAS.length(); _zonas.append([Rect2(r.position + JANELA.position, r.size), i]); var apag := i == n and escrita.length() != 6
		if i == n + 2: _caixa(c, r, Tema.REALCE.darkened(0.0 if e else .28), 16, CLARO, 2 if e else 0)
		else: _caixa(c, r, CARTAO.lerp(Tema.REALCE, .3) if e else CARTAO, 10 if i < n else 16, Tema.REALCE, 2 if e else 0)
		_tx(c, Vector2(r.get_center().x, r.get_center().y + 8), TECLAS[i] if i < n else ["Pontos: " + ("sim" if tracos else "não"), "Apagar", "Guardar"][i - n], 22 if i < n else 20, Color(CLARO, .4) if apag else CLARO, 2, 1)

# ------------------------------------------------------------------ chamadas
func _ligar(nome: String, o: String) -> void:
	if o == "gps": tr.limpar_destino(); p.dizer("GPS apagado"); abrir(false); return
	chamada = {nome = nome, o = o, t = 0.0}; _ent = 0; _refazer(); papel.queue_redraw(); p.som.toque("passagem", .8)
func _atendeu() -> void:
	var o: String = chamada.o; chamada = {}; var c: Vector3 = p.carro.global_position; ir("contactos")
	match o:
		"dealer": ir("dealer")
		"reboque":
			if absf(p.carro.vel) > 2: p.dizer("Para o veículo antes de chamares o reboque"); return
			if tr.fase != "" or tr.missoes.perseguicao.ativa(): p.dizer("Agora o reboque não consegue chegar aí"); return
			var b := tr.bomba_perto(); if b.size(): abrir(false); tr._servico({t = "posto", reboque = true, preco = b.preco, bomba = b.m, dist = b.d})
		_:
			var l: Array = tr.servicos.filter(func(m): return m.t == o) if o in ["oficina", "posto"] else tr.marcas().filter(func(m): return m.t == "mario" if o == "mario" else m.t in Trabalhos.SO_NOITE or m.t == "encontro")
			if tr.ativo.size(): p.dizer("Acaba primeiro o que estás a fazer"); return
			if l.is_empty(): p.dizer("Só depois das nove da noite" if o == "noite" else "Ninguém atende. Tenta de dia"); return
			l.sort_custom(func(a, b): return a.paragens[0].p.distance_squared_to(c) < b.paragens[0].p.distance_squared_to(c)); _gps(l[0].paragens[0].p, l[0].titulo)

# ------------------------------------------------------------------ fotografias
static func pasta_fotos() -> String: var r := OS.get_system_dir(OS.SYSTEM_DIR_PICTURES); return (r if r != "" else "user:/") + "/VilaMaior"
func _fotos() -> Array:
	var d := DirAccess.open(pasta_fotos()); if d == null: return []
	var l := Array(d.get_files()).filter(func(f): return f.get_extension() in ["jpg", "png"]); l.sort(); l.reverse(); return l.slice(0, 20)
func _publicacoes() -> Array:      # as tuas fotografias no meio de publicacoes inventadas
	var r := []; var k: int = tr.dia
	for i in 6:
		if i < _fotos_l.size(): r.append({k = "p", conta = "tu", t = "Vila Maior vista por ti.", foto = _fotos_l[i], g = 12 + absi(hash(_fotos_l[i])) % 240})
		var q: Array = POSTS[(i + k) % POSTS.size()]; r.append({k = "p", conta = q[0], t = q[1], foto = "", g = 20 + absi(hash([q[0], k])) % 900})
	return r
## a miniatura le-se noutra tarefa: uma fotografia grande prendia o jogo
func _miniatura(n: String) -> Texture2D:
	if not _mini.has(n): _mini[n] = null; WorkerThreadPool.add_task(_ler_miniatura.bind(n, pasta_fotos() + "/" + n))
	return _mini[n]
func _ler_miniatura(n: String, f: String) -> void:
	var im := Image.load_from_file(f); if im == null or im.is_empty(): return
	var w := mini(im.get_height() * 16 / 9, im.get_width()); im = im.get_region(Rect2i((im.get_width() - w) / 2, 0, w, im.get_height())); im.resize(620, 349, Image.INTERPOLATE_LANCZOS); _por_miniatura.call_deferred(n, im)
func _por_miniatura(n: String, im: Image) -> void: _mini[n] = ImageTexture.create_from_image(im); pag.queue_redraw()
func _fotografar() -> void:
	if _foto: return
	_foto = true; fechar_ja(); p.hud.visible = false
	for i in 2: await RenderingServer.frame_post_draw
	var im: Image = get_viewport().get_texture().get_image(); p.hud.visible = p.jogando or p.suspenso; _foto = false; if im == null or im.is_empty(): return
	DirAccess.make_dir_recursive_absolute(pasta_fotos()); var f := "%s/foto_%s.jpg" % [pasta_fotos(), Time.get_datetime_string_from_system().replace(":", "-")]
	WorkerThreadPool.add_task(func(): im.convert(Image.FORMAT_RGB8); _guardada.call_deferred(im.save_jpg(f, .92)))
func _guardada(e: int) -> void: p.dizer("Fotografia guardada em Imagens, VilaMaior" if e == OK else "Não foi possível guardar a fotografia")

# ------------------------------------------------------------------ teclas, comando e rato
func _input(e: InputEvent) -> void: if tecla(e): get_viewport().set_input_as_handled()
## devolve true se a tecla ficou no telemovel
func tecla(e: InputEvent) -> bool:
	if not (e is InputEventKey or e is InputEventJoypadButton) or not e.is_pressed(): return false
	var b: int = e.button_index if e is InputEventJoypadButton else -1; var k: int = e.physical_keycode if e is InputEventKey else 0; var eco: bool = e is InputEventKey and e.echo
	_comando = b >= 0
	if not aberto:
		if (k == KEY_TAB or b == JOY_BUTTON_B) and not eco and pode_abrir(): abrir(true); return true
		return false
	if k == KEY_TAB:
		if not eco: abrir(false)
		return true
	if _a_escrever() and k > 0 and not k in [KEY_ESCAPE, KEY_ENTER, KEY_KP_ENTER, KEY_UP, KEY_DOWN, KEY_LEFT, KEY_RIGHT]:
		var n := TECLAS.length()
		if k == KEY_BACKSPACE:
			if escrita == "" and not eco: voltar()
			else: _tecla_mat(n + 1)
			return true
		var u: String = String.chr(e.unicode).to_upper() if e.unicode > 0 else ""; if u != "" and not eco and u in TECLAS: _tecla_mat(TECLAS.find(u)); sel = n + 2      # depois de escrever, Enter guarda
		return u != ""
	if k == KEY_M: fechar_ja(); return false      # o mapa abre como sempre
	if k in [KEY_ESCAPE, KEY_BACKSPACE] or b == JOY_BUTTON_B:
		if not eco: voltar()
		return true
	if b == JOY_BUTTON_START: fechar_ja(); return false
	if k in [KEY_ENTER, KEY_KP_ENTER] or b == JOY_BUTTON_A:
		if not eco: _usar(sel)
		return true
	var d := Vector2i(int(k == KEY_RIGHT or b == JOY_BUTTON_DPAD_RIGHT) - int(k == KEY_LEFT or b == JOY_BUTTON_DPAD_LEFT), int(k == KEY_DOWN or b == JOY_BUTTON_DPAD_DOWN) - int(k == KEY_UP or b == JOY_BUTTON_DPAD_UP))
	if d == Vector2i.ZERO: return false
	if chamada.is_empty(): _mexer(d)
	return true
func _mexer(d: Vector2i) -> void:
	var n := _quantos(); if n == 0: _rolo = maxf(_rolo + d.y * 80, 0); pag.queue_redraw(); return
	if pagina == "casa":
		var y := posmod((sel / 4 if sel < BARRA else 3) + d.y, 4); var x := (sel % 4 if sel < BARRA else sel - BARRA); var fila: int = [4, 4, BARRA - 8, 4][y]; sel = [0, 4, 8, BARRA][y] + (posmod(x + d.x, fila) if d.x != 0 else mini(x, fila - 1))
	elif _a_escrever(): _mexer_teclas(d)
	elif d.x < 0: voltar(); return
	else: sel = posmod(sel + d.y + d.x, n)
	pag.queue_redraw()
func _usar(i: int) -> void:
	if chamada.size(): voltar(); return
	if i < 0 or i >= _quantos(): return
	if pagina == "casa": _abrir_app(APPS[i][0]); return
	if _a_escrever(): _tecla_mat(i); return
	(_escolhas()[i].f as Callable).call(); if aberto: _refazer()
func _rato(e: InputEvent) -> void:
	corpo.accept_event(); if not aberto or not (e is InputEventMouse): return
	var i := -1; for z in _zonas: if z[0].has_point(e.position) and (pagina == "casa" or JANELA.has_point(e.position)): i = z[1]
	if e is InputEventMouseMotion: if i >= 0 and i != sel: sel = i; pag.queue_redraw()
	if not (e is InputEventMouseButton and e.pressed): return
	match e.button_index:
		MOUSE_BUTTON_WHEEL_DOWN: _alvo_rolo(80)
		MOUSE_BUTTON_WHEEL_UP: _alvo_rolo(-80)
		MOUSE_BUTTON_RIGHT: voltar()
		MOUSE_BUTTON_LEFT:
			if chamada.size() or e.position.y > A - 44 or pagina != "casa" and e.position.y < JANELA.position.y: voltar()
			elif i >= 0: sel = i; _usar(i)
static var _px := 1.0      # um pixel do ecra na medida do desenho: em janela pequena vale mais do que 1
var _livre := 0.0      # depois da roda do rato a lista fica onde a deixaram
func _alvo_rolo(d: float) -> void: _rolo += d; _livre = 1.0; pag.queue_redraw()

func _process(_dt: float) -> void:
	if p == null or p.carro == null or p.painel == null: return
	var dt: float = p.dt_real
	if not p.jogando:
		if corpo.visible: fechar_ja()
		if aviso.size() and not p.suspenso: aviso = []; queue_redraw()
		return
	_tique(dt)
	if aberto and tr.resultado.size(): abrir(false)      # o resultado ve-se sempre
	if chamada.size(): chamada.t += dt; pag.queue_redraw(); if chamada.t > 1.8: _atendeu()
	if not corpo.visible: return
	_px = maxf(1.0 / maxf(get_viewport().get_screen_transform().get_scale().x, .1), .5) * 1.15
	_abre = move_toward(_abre, float(aberto), dt * (3.6 if aberto else 5.0)); if _abre <= 0 and not aberto: corpo.visible = false; _ecra_de_conducao(); return
	var t := 1 - pow(1 - _abre, 3); corpo.position = Vector2(size.x - L - 28, lerpf(size.y + 30, size.y - A - 28, t)).round(); corpo.modulate.a = clampf(_abre * 3, 0, 1); _ecra_de_conducao()
	if _ent < 1: _ent = move_toward(_ent, 1, dt * 5.5); pag.queue_redraw()
	_livre = maxf(_livre - dt * .1, 0); _t_linhas -= dt; if _t_linhas <= 0: _refazer()
	var e := 1 - pow(1 - _ent, 3); pag.modulate.a = e; pag.position = Vector2(0, (1 - e) * 22).round()

# ------------------------------------------------------------------ desenho: formas suavizadas
static func _caixa(c: CanvasItem, r: Rect2, cor: Color, raio: float, borda := Color.TRANSPARENT, esp := 0) -> void:
	var b := StyleBoxFlat.new(); b.bg_color = cor; b.set_corner_radius_all(int(raio)); b.corner_detail = 16; b.anti_aliasing_size = _px * .8
	if esp > 0: b.border_color = borda; b.set_border_width_all(esp)
	c.draw_style_box(b, r)
## poligono com a borda suavizada; as cores podem mudar de ponto para ponto
static func _forma(c: CanvasItem, v: PackedVector2Array, cs: PackedColorArray) -> void:
	c.draw_polygon(v, cs); var f := v.duplicate(); f.append(v[0]); var g := cs.duplicate(); g.append(cs[0])
	if cs.size() == 1: c.draw_polyline(f, cs[0], _px, true)
	else: c.draw_polyline_colors(f, g, _px, true)
static func _pol(c: CanvasItem, v: Array, cor: Color) -> void: _forma(c, PackedVector2Array(v), PackedColorArray([cor]))
static func _redondo(r: Rect2, raio: float, n := 14) -> PackedVector2Array:
	var v := PackedVector2Array()
	for q in [[r.position + Vector2(raio, raio), PI], [Vector2(r.end.x - raio, r.position.y + raio), PI * 1.5], [r.end - Vector2(raio, raio), 0.0], [Vector2(r.position.x + raio, r.end.y - raio), PI * .5]]:
		for i in n: v.append(q[0] + Vector2.from_angle(q[1] + i * PI * .5 / (n - 1)) * raio)
	return v
static func _degrade(c: CanvasItem, r: Rect2, a: Color, b: Color, raio: float) -> void:
	var v := _redondo(r, raio); var cs := PackedColorArray()
	for q in v: cs.append(a.lerp(b, clampf((q.y - r.position.y) / r.size.y, 0, 1)))
	_forma(c, v, cs)
static func _bola(c: CanvasItem, q: Vector2, r: float, cor: Color) -> void: c.draw_circle(q, r, cor, true, -1, true)
static func _tx(c: CanvasItem, q: Vector2, t: String, s: int, cor := CLARO, peso := 1, al := 0, larg := -1.0) -> void:      # al: 0 esquerda, 1 centro, 2 direita
	var f := Tema.letra(peso); if larg > 0: t = corta(t, f, s, larg)
	c.draw_string(f, Vector2(q.x - f.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, s).x * .5 * al, q.y), t, HORIZONTAL_ALIGNMENT_LEFT, -1, s, cor)
static func corta(t: String, f: Font, s: int, larg: float) -> String:
	if f.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, s).x <= larg: return t
	while t.length() > 1 and f.get_string_size(t + "…", HORIZONTAL_ALIGNMENT_LEFT, -1, s).x > larg: t = t.left(-1)
	return t.strip_edges() + "…"
static func _alt(t: String, s: int, larg: float, peso := 1) -> float: return Tema.letra(peso).get_multiline_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, larg, s).y
static func _varias(c: CanvasItem, q: Vector2, t: String, s: int, larg: float, cor: Color, max_l := -1) -> void: c.draw_multiline_string(Tema.letra(1), q, t, HORIZONTAL_ALIGNMENT_LEFT, larg, s, max_l, cor)

# ------------------------------------------------------------------ desenho: aparelho
func _papel() -> void:
	var c := papel; var s := StyleBoxFlat.new(); s.bg_color = Color(.02, .023, .03); s.set_corner_radius_all(58); s.corner_detail = 24; s.border_color = Color(.44, .47, .52); s.set_border_width_all(3); s.shadow_color = Color(0, 0, 0, .42); s.shadow_size = 22; c.draw_style_box(s, Rect2(0, 0, L, A))
	if pagina != "casa" or chamada.size(): _degrade(c, ECRA, Color(.085, .098, .122), FUNDO, 48); return
	# fim de tarde nos montes: ceu, sol, tres linhas de serra, pinheiros mansos e a estrada
	var moldura := _redondo(ECRA, 48); var ceu := PackedVector2Array(); var cs := PackedColorArray()
	for q in moldura: var v := Vector2(q.x, minf(q.y, 640)); ceu.append(v); cs.append(Color(.07, .10, .22).lerp(Color(1, .56, .30), clampf(v.y / 700, 0, 1)))
	_forma(c, ceu.slice(0, 29) + PackedVector2Array([Vector2(ECRA.position.x, 640)]), cs.slice(0, 29) + PackedColorArray([cs[30]])); _bola(c, Vector2(250, 548), 64, Color(1, .80, .50, .16)); _bola(c, Vector2(250, 548), 40, Color(1, .86, .62))
	for m in [[566.0, 26.0, .9, Color(.56, .28, .32)], [606.0, 22.0, 2.6, Color(.30, .17, .26)], [650.0, 16.0, 4.4, Color(.10, .08, .15)]]:
		var v := PackedVector2Array()
		for i in 41: var x := i * L / 40; v.append(Vector2(x, m[0] - m[1] * (.6 * sin(x * .017 + m[2]) + .4 * sin(x * .041 + m[2] * 2))))
		var fim := A if m[0] > 640 else 690.0; v.append(Vector2(L, fim)); v.append(Vector2(0, fim))
		for q in Geometry2D.intersect_polygons(v, moldura): _forma(c, q, PackedColorArray([m[3]]))
	for q in [[66.0, 640.0, 92.0], [112.0, 650.0, 62.0], [318.0, 648.0, 66.0]]:
		var b := Vector2(q[0], q[1]); var h: float = q[2]; var cor := Color(.07, .06, .11); c.draw_line(b, b - Vector2(-h * .06, h), cor, h * .06, true)
		for o in [Vector2(-.26, -.92), Vector2(.02, -1.04), Vector2(.32, -.94)]: _pol(c, Array(_oval(b + o * h, Vector2(h * .30, h * .15))), cor)
static func _oval(q: Vector2, r: Vector2) -> PackedVector2Array:
	var v := PackedVector2Array()
	for i in 32: v.append(q + Vector2.from_angle(i * TAU / 32) * r)
	return v
func _topo() -> void:
	var c := topo; _tx(c, Vector2(46, 46), _hora(), 18, CLARO, 2); var v := absf(p.carro.vel) * 3.6; var larg := 112.0; _caixa(c, Rect2(L / 2 - larg / 2, 24, larg, 32), Color.BLACK, 16)
	if v > 3: _tx(c, Vector2(L / 2, 47), "%d km/h" % int(v), 19, CLARO, 2, 1)
	else: _bola(c, Vector2(L / 2 + 36, 40), 6, Color(.08, .10, .17)); _bola(c, Vector2(L / 2 + 36, 40), 2.4, Color(.20, .28, .46))
	for i in 4: _caixa(c, Rect2(L - 98 + i * 7, 43 - i * 3.5, 5, 4 + i * 3.5), CLARO, 2)
	_caixa(c, Rect2(L - 66, 33, 27, 14), Color.TRANSPARENT, 5, Color(1, 1, 1, .7), 2); _caixa(c, Rect2(L - 62, 37, 15, 6), VERDE, 2); _caixa(c, Rect2(L - 37, 37, 3, 6), Color(1, 1, 1, .7), 1); _caixa(c, Rect2(L / 2 - 62, A - 27, 124, 5), Color(1, 1, 1, .75), 3)
	if pagina == "casa" or chamada.size(): return
	var nome: String = "Entrega" if pagina == "oferta" else "Serviço" if pagina == "servico" else "Carreira" if pagina == "carreira" else Carreira.NOME[oficio] if pagina == "oficio" else APPS.filter(func(a): return a[0] == pagina)[0][1]; c.draw_polyline(PackedVector2Array([Vector2(40, 82), Vector2(31, 91), Vector2(40, 100)]), Tema.REALCE, 3.5, true); _tx(c, Vector2(54, 102), nome, 31, CLARO, 2)
	_tx(c, Vector2(L / 2, A - 46), "Cruz e A escolhem · B volta" if _comando else "Escreve no teclado · Enter guarda" if _a_escrever() else "Setas e Enter escolhem · Tab fecha", 15, Color(SUAVE, .8), 1, 1)

# ------------------------------------------------------------------ desenho: paginas
func _pagina() -> void:
	_zonas = []
	if chamada.size(): janela.position = Vector2.ZERO; janela.size = Vector2(L, A); _em_chamada(); return
	if pagina == "casa": janela.position = Vector2.ZERO; janela.size = Vector2(L, A); _casa(); return
	janela.position = JANELA.position; janela.size = JANELA.size; if _a_escrever(): _desenhar_matricula(pag); return
	var c := pag; var w := JANELA.size.x - 28; var hs := _linhas.map(func(l): return _altura(l, w - 32)); var total: float = hs.reduce(func(a, b): return a + b + 8, 0.0); var n := 0; var y := 0.0
	if _livre <= 0:      # a escolha fica sempre a vista
		for i in _linhas.size():
			if _linhas[i].has("f"):
				if n == sel:
					if n == 0: _rolo = 0
					elif y < _rolo: _rolo = y
					elif y + hs[i] + 8 - _rolo > JANELA.size.y: _rolo = y + hs[i] + 8 - JANELA.size.y
				n += 1
			y += hs[i] + 8
	_rolo = clampf(_rolo, 0, maxf(total - JANELA.size.y, 0)); n = 0; y = -_rolo
	for i in _linhas.size():
		var l: Dictionary = _linhas[i]; var r := Rect2(14, y, w, hs[i]); var esc := false
		if l.has("f"): esc = n == sel; _zonas.append([Rect2(r.position + JANELA.position, r.size), n]); n += 1
		if r.end.y > 0 and r.position.y < JANELA.size.y: _linha(c, l, r, esc)
		y += hs[i] + 8
	if total > JANELA.size.y + 4: var h := JANELA.size.y * JANELA.size.y / total; _caixa(c, Rect2(JANELA.size.x - 8, _rolo / total * JANELA.size.y, 4, h), Color(1, 1, 1, .22), 2)
static func _altura(l: Dictionary, w: float) -> float:
	match l.k:
		"c": return 74
		"b": return 56
		"t": return _alt(l.t, 19, w) + 16
		"n": return 88 + _alt(l.s, 18, w)
		"r": return 66
		"l": return 36
		"e": return 44
		"m": return 52 + _alt(l.m.texto, 18, w)
		"f": return 196
		"p": return 62 + _alt(l.t, 20 if l.foto == "" else 18, w) + (196 if l.foto != "" else 0) + 26
	return 0
func _linha(c: CanvasItem, l: Dictionary, r: Rect2, esc: bool) -> void:
	var o := r.position; var w := r.size.x - 32; var x := o.x + 16
	if not l.k in ["t", "l", "e", "b"]: _caixa(c, r, CARTAO.lerp(Tema.REALCE, .16) if esc else CARTAO, 16, Tema.REALCE, 2 if esc else 0)
	match l.k:
		"c":
			var apag: bool = l.get("apagado", false); var tem: bool = l.has("ic"); if tem: _selo(c, l.ic, Vector2(o.x + 40, o.y + 37), 21, apag)
			var tx := x + (56.0 if tem else 0.0); var d: String = l.get("d", ""); var wd := Tema.letra(2).get_string_size(d, HORIZONTAL_ALIGNMENT_LEFT, -1, 20).x if d != "" else 0.0
			_tx(c, Vector2(tx, o.y + 32), l.t, 20, Color(CLARO, .5) if apag else CLARO, 2, 0, r.end.x - 14 - tx); _tx(c, Vector2(tx, o.y + 57), l.s, 17, l.get("cor_s", SUAVE), 1, 0, r.end.x - 14 - tx - (wd + 10 if wd > 0 else 0.0)); if d != "": _tx(c, Vector2(r.end.x - 16, o.y + 57), d, 20, Color(VERDE, .5) if apag else l.get("cor_d", VERDE), 2, 2)
		"b":
			var cor: Color = l.get("cor", Tema.REALCE); var fr: bool = l.get("fraco", false); _caixa(c, r, CARTAO.lerp(cor, .22 if esc else .06) if fr else cor.darkened(0.0 if esc else .28), 16, CLARO if esc and not fr else cor, 2 if esc else 0); _tx(c, Vector2(r.get_center().x, o.y + 35), l.t, 21, cor.lightened(.35) if fr else Color.WHITE, 2, 1, w)
		"t": _varias(c, Vector2(x, o.y + 25), l.t, 19, w, l.get("cor", SUAVE))
		"n": _tx(c, Vector2(x, o.y + 28), l.t, 19, SUAVE, 1, 0, w); _tx(c, Vector2(x, o.y + 64), l.v, 34, VERDE, 2); _varias(c, Vector2(x, o.y + 91), l.s, 18, w, l.get("cor_s", SUAVE))
		"r":
			_tx(c, Vector2(x, o.y + 28), l.t, 18, SUAVE); _tx(c, Vector2(r.end.x - 16, o.y + 28), "%d de %d" % [l.v, l.m], 18, CLARO, 2, 2); var g: float = (w - 6.0 * (l.m - 1)) / l.m
			for i in l.m: _caixa(c, Rect2(x + i * (g + 6), o.y + 42, g, 8), Icones.COR.dealer if i < l.v else Color(1, 1, 1, .12), 4)
		"l": _tx(c, Vector2(x, o.y + 25), l.t, 19, SUAVE); _tx(c, Vector2(r.end.x - 16, o.y + 25), l.v, 20, l.get("cor", CLARO), 2, 2); c.draw_line(Vector2(x, o.y + 37), Vector2(r.end.x - 16, o.y + 37), Color(1, 1, 1, .10), _px)
		"e":
			var q := Vector2(x + 11, o.y + 22); var cor := VERDE if l.feito else Tema.REALCE if l.agora else Color(1, 1, 1, .25)
			if l.feito: _bola(c, q, 11, cor); c.draw_polyline(PackedVector2Array([q + Vector2(-5, 0), q + Vector2(-1.5, 4), q + Vector2(5, -4)]), FUNDO, 2.6, true)
			else: c.draw_arc(q, 9.5, 0, TAU, 40, cor, 2.6, true); if l.agora: _bola(c, q, 4.5, cor)
			_tx(c, Vector2(x + 34, o.y + 29), l.t, 19, CLARO if l.agora else SUAVE, 2 if l.agora else 1, 0, w - 34)
		"m": _tx(c, Vector2(x, o.y + 28), l.m.de, 19, CLARO, 2, 0, w - 60); _tx(c, Vector2(r.end.x - 16, o.y + 28), l.m.hora, 16, SUAVE, 1, 2); _varias(c, Vector2(x, o.y + 53), l.m.texto, 18, w, SUAVE)
		"f": _imagem(c, l.foto, Rect2(o + Vector2(6, 6), r.size - Vector2(12, 12)))
		"p":
			_bola(c, o + Vector2(32, 30), 15, Color.from_hsv(absi(hash(l.conta)) % 100 / 100.0, .5, .75)); _tx(c, o + Vector2(32, 36), l.conta.left(1).to_upper(), 17, Color.WHITE, 2, 1); _tx(c, o + Vector2(56, 36), l.conta, 18, CLARO, 2); var y := o.y + 52
			if l.foto != "": _imagem(c, l.foto, Rect2(o.x + 10, y, r.size.x - 20, 188)); y += 196
			var s := 20 if l.foto == "" else 18; _varias(c, Vector2(x, y + 20), l.t, s, w, CLARO); var h := Vector2(x + 9, r.end.y - 18); for e in [-3.8, 3.8]: _bola(c, h + Vector2(e, -2), 4.8, VERM)
			_pol(c, [h + Vector2(-8, 0), h + Vector2(8, 0), h + Vector2(0, 8.5)], VERM); _tx(c, Vector2(x + 26, r.end.y - 11), "%d gostos" % l.g, 16, SUAVE)
func _imagem(c: CanvasItem, n: String, r: Rect2) -> void:
	var t := _miniatura(n); if t: c.draw_texture_rect(t, r, false)
	else: _caixa(c, r, Color(1, 1, 1, .06), 8)

func _centro(i: int) -> Vector2: return Vector2(L / 2 + (i % 4 - 1.5) * 84, [322, 428, 534][i / 4]) if i < BARRA else Vector2(L / 2 + (i - BARRA - 1.5) * 84, A - 88)
func _casa() -> void:
	var c := pag; _tx(c, Vector2(L / 2, 88), "Dia %d · Vila Maior" % tr.dia, 18, Color(1, 1, 1, .85), 1, 1); _tx(c, Vector2(L / 2, 156), _hora(), 76, Color.WHITE, 2, 1); var B := Rect2(28, 178, L - 56, 86); _caixa(c, B, Color(.03, .04, .07, .46), 22); var x := B.position.x + 20; var y := B.position.y
	if tr.ativo.size(): _tx(c, Vector2(x, y + 34), tr.ativo.titulo, 20, CLARO, 2, 0, B.size.x - 40); _tx(c, Vector2(x, y + 63), "Despista a GNR" if tr.missoes.perseguicao.ativa() else "%s · %s" % [Guia.metros(tr.dist_rota()), tr.destino_nome] if tr.destino != Vector3.INF else "Em curso", 18, Color(1, .74, .54), 1, 0, B.size.x - 40)
	else: _tx(c, Vector2(x, y + 30), "Saldo", 17, Color(1, 1, 1, .7)); _tx(c, Vector2(x, y + 64), Trabalhos.eur(tr.dinheiro), 32, VERDE, 2); _tx(c, Vector2(B.end.x - 20, y + 30), "Nível %d" % p.gar.nivel(), 17, Color(1, 1, 1, .7), 1, 2); _caixa(c, Rect2(B.end.x - 110, y + 52, 90, 7), Color(1, 1, 1, .2), 3); var q := 90 * clampf(p.gar.progresso(), 0, 1); if q > 6: _caixa(c, Rect2(B.end.x - 110, y + 52, q, 7), Tema.REALCE, 3)
	_caixa(c, Rect2(22, A - 134, L - 44, 92), Color(1, 1, 1, .16), 32)
	for i in APPS.size():
		var a: Array = APPS[i]; var o := _centro(i); var r := Rect2(o - Vector2(32, 32), Vector2(64, 64)); _zonas.append([r.grow(8), i]); if i == sel: _caixa(c, r.grow(6), Color(1, 1, 1, .14), 24, Color.WHITE, 3)
		_degrade(c, r, a[2], a[3], 18); glifo(c, a[0], o, 16, Color.WHITE, a[3].lerp(a[2], .4)); var n := por_ler() if a[0] == "mensagens" else tr.entregas.livres().size() if a[0] == "dealer" and tr.ativo.is_empty() else 0
		if n > 0: _bola(c, o + Vector2(28, -28), 13, FUNDO); _bola(c, o + Vector2(28, -28), 11.5, VERM.darkened(.12)); _tx(c, o + Vector2(28, -22.5), str(n), 16, Color.WHITE, 2, 1)
		if i < BARRA: _tx(c, o + Vector2(0, 54), a[1], 16, Color.WHITE, 1, 1)
	_tx(c, Vector2(L / 2, A - 146), APPS[sel][1] if sel >= BARRA else "", 17, Color.WHITE, 2, 1)
func _em_chamada() -> void:
	var c := pag; var o := Vector2(L / 2, 262); var f := fmod(chamada.t, 1.0); c.draw_arc(o, 66 + 26 * f, 0, TAU, 72, Color(Tema.REALCE, .5 * (1 - f)), 3, true); _degrade(c, Rect2(o - Vector2(62, 62), Vector2(124, 124)), Color(1, .55, .28), Color(.76, .22, .08), 62); _tx(c, o + Vector2(0, 21), String(chamada.nome).left(1), 60, Color.WHITE, 2, 1)
	_tx(c, Vector2(L / 2, 384), chamada.nome, 30, CLARO, 2, 1, L - 60); _tx(c, Vector2(L / 2, 416), "A ligar" + ".".repeat(1 + int(chamada.t * 3) % 3), 20, SUAVE, 1, 1); var d := Vector2(L / 2, A - 150); _bola(c, d, 36, Color(.90, .22, .24)); for s in [-1, 1]: c.draw_line(d + Vector2(-11, -11 * s), d + Vector2(11, 11 * s), Color.WHITE, 5, true)
	_tx(c, d + Vector2(0, 64), "Desligar", 17, SUAVE, 1, 1)

## aviso que chega com o telemovel guardado: a direita, por cima do velocimetro
func _draw() -> void:
	if aviso.is_empty() or corpo.visible: return
	var a := clampf(minf(aviso[2] * 3, (T_AVISO - aviso[2]) * 4), 0, 1); var t := 1 - pow(1 - a, 3); var h := 48 + minf(_alt(aviso[1], 18, 272), 46); var r := Rect2(Vector2(size.x - 388 + (1 - t) * 40, size.y - 326 - h).round(), Vector2(360, h)); _caixa(self, r, Color(FUNDO, .90 * a), 18)
	_caixa(self, Rect2(r.position + Vector2(14, 15), Vector2(42, 42)), Color(.12, .46, .88, a), 12); glifo(self, "mensagens", r.position + Vector2(35, 36), 10.5, Color(1, 1, 1, a), Color(.12, .46, .88)); _tx(self, r.position + Vector2(72, 31), aviso[0], 19, Color(CLARO, a), 2, 0, 210); _tx(self, r.position + Vector2(344, 30), "Tab", 16, Color(Tema.REALCE, a), 2, 2); _varias(self, r.position + Vector2(72, 55), aviso[1], 18, 272, Color(SUAVE, a), 2)

# ------------------------------------------------------------------ desenho: simbolos
const GLIFO := {encomenda = "trabalhos", refeicao = "refeicao", taxi = "taxi", peca = "oficina", ctt = "mensagens", loja = "locais", oficina = "oficina", posto = "posto", stand = "locais", garagem = "garagem", mario = "garagem", dealer = "dealer", destino = "mapa", encontro = "taxi", teste = "taxi", raro = "missoes", fuga = "missoes", reboque = "oficina"}
static func _selo(c: CanvasItem, t: String, q: Vector2, r: float, apagado: bool) -> void:
	var cor: Color = Icones.COR.get(t, Color.GRAY).darkened(.18); if apagado: cor = cor.lerp(Color(.25, .27, .30), .7)
	_bola(c, q, r, cor); glifo(c, GLIFO.get(t, "corridas"), q, r * .52, Color.WHITE, cor)
## simbolo branco com meia largura 'u'; 'f' e a cor de tras, para os recortes
static func glifo(c: CanvasItem, t: String, o: Vector2, u: float, b: Color, f: Color) -> void:
	var e := func(x: float, y: float) -> Vector2: return o + Vector2(x, y) * u
	var cx := func(x: float, y: float, w: float, h: float, cor: Color, r := .16) -> void: _caixa(c, Rect2(o + Vector2(x, y) * u, Vector2(w, h) * u), cor, maxf(r * u, 1))
	var g := maxf(u * .17, 1.6)
	match t:
		"dealer": _bola(c, e.call(0, -.22), u * .84, b); _pol(c, [e.call(-.84, -.2), e.call(.84, -.2), e.call(1.12, 1.05), e.call(-1.12, 1.05)], b); _bola(c, e.call(0, -.10), u * .52, f); _bola(c, e.call(-.2, -.1), u * .09, b); _bola(c, e.call(.2, -.1), u * .09, b)
		"trabalhos": cx.call(-1.0, -.95, 2.0, 1.95, b); cx.call(-.2, -.95, .4, .85, f, .04); c.draw_line(e.call(.35, .62), e.call(.72, .62), f, g, true)
		"missoes":
			var v := []
			for i in 10: v.append(o + Vector2.from_angle(-PI / 2 + i * PI / 5) * u * (1.15 if i % 2 == 0 else .52))
			_pol(c, v, b)
		"corridas":
			c.draw_line(e.call(-.85, -1.05), e.call(-.85, 1.1), b, g * 1.2, true); cx.call(-.72, -.98, 1.75, 1.25, b, .08)
			for i in 4: for j in 3: if (i + j) % 2 == 1: c.draw_rect(Rect2(e.call(-.72 + i * .4375, -.98 + j * .4167), Vector2(.4375, .4167) * u), f)
		"locais": cx.call(-.86, -.25, 1.72, 1.25, b, .08); cx.call(-.24, .28, .48, .72, f, .06); _pol(c, [e.call(-.82, -1.0), e.call(.82, -1.0), e.call(1.08, -.3), e.call(-1.08, -.3)], b); for x in [-.36, .36]: c.draw_line(e.call(x * .8, -.98), e.call(x, -.3), f, g * .6, true)
		"rede":      # um coracao
			for x in [-.47, .47]: _bola(c, e.call(x, -.32), u * .56, b)
			_pol(c, [e.call(-.97, -.06), e.call(-.47, -.4), e.call(.47, -.4), e.call(.97, -.06), e.call(0, .98)], b)
		"fotos": cx.call(-1.05, -.85, 2.1, 1.7, b, .24); _bola(c, e.call(-.48, -.32), u * .2, f); _pol(c, [e.call(-.85, .62), e.call(-.25, -.08), e.call(.12, .32), e.call(.42, -.02), e.call(.85, .62)], f)
		"banco": _pol(c, [e.call(-1.08, -.38), e.call(0, -1.08), e.call(1.08, -.38)], b); cx.call(-.78, -.22, .36, .82, b, .05); cx.call(-.18, -.22, .36, .82, b, .05); cx.call(.42, -.22, .36, .82, b, .05); cx.call(-1.05, .74, 2.1, .3, b, .06)
		"contactos":
			var v := PackedVector2Array()
			for i in 13: v.append(o + Vector2(.62, -.62) * u + Vector2.from_angle(PI * .5 + i * PI * .5 / 12) * u * 1.42)
			c.draw_polyline(v, b, u * .40, true); for q in [v[0], v[12]]: _bola(c, q, u * .36, b)
		"mensagens": cx.call(-1.05, -.92, 2.1, 1.55, b, .5); _pol(c, [e.call(-.62, .4), e.call(-.72, 1.08), e.call(.1, .55)], b); for x in [-.48, 0.0, .48]: _bola(c, e.call(x, -.15), u * .13, f)
		"matricula": cx.call(-1.2, -.62, 2.4, 1.24, b, .22); _tx(c, e.call(0, .34), "A-1", int(u * 1.0), f, 2, 1)
		"mapa": _pol(c, [e.call(0, 1.15), e.call(-.62, .12), e.call(.62, .12)], b); _bola(c, e.call(0, -.32), u * .78, b); _bola(c, e.call(0, -.32), u * .32, f)
		"camara": cx.call(-.42, -.95, .84, .5, b, .14); cx.call(-1.08, -.68, 2.16, 1.55, b, .28); _bola(c, e.call(0, .1), u * .54, f); _bola(c, e.call(0, .1), u * .32, b)
		"refeicao":
			for x in [-.72, -.42, -.12]: c.draw_line(e.call(x, -1), e.call(x, -.3), b, g * .8, true)
			c.draw_line(e.call(-.72, -.3), e.call(-.12, -.3), b, g, true); c.draw_line(e.call(-.42, -.3), e.call(-.42, 1), b, g * 1.1, true); c.draw_line(e.call(.6, -1), e.call(.6, 1), b, g * 1.5, true)
		"taxi": _pol(c, [e.call(-.66, -.1), e.call(-.4, -.75), e.call(.4, -.75), e.call(.66, -.1)], b); cx.call(-1.05, -.15, 2.1, .75, b, .18); for x in [-.58, .58]: _bola(c, e.call(x, .6), u * .27, b)
		"oficina": c.draw_arc(o, u * .58, 0, TAU, 40, b, g * 1.9, true); for i in 6: var d := Vector2.from_angle(i * TAU / 6); c.draw_line(o + d * u * .65, o + d * u * 1.08, b, g * 1.6, true)
		"posto": cx.call(-.8, -1, 1.1, 2, b, .12); cx.call(-.58, -.74, .66, .5, f, .06); c.draw_polyline(PackedVector2Array([e.call(.3, .1), e.call(.62, .22), e.call(.62, .62), e.call(.92, .62), e.call(.92, -.4), e.call(.6, -.75)]), b, g, true)
		"garagem": _pol(c, [e.call(-1.1, -.1), e.call(0, -1.05), e.call(1.1, -.1)], b); cx.call(-.82, -.2, 1.64, 1.2, b, .06); cx.call(-.42, .25, .84, .75, f, .04)
