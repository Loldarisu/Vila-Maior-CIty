extends RefCounted
## Missoes das oficinas e os quatro trabalhos. --teste=turnos [oficinas|horarios|trabalhos|gravar|antigo|telemovel|textos|civic|fotos PASTA]
var t; var p; var tr: Trabalhos; var e: Encomendas; var tu: Turnos
func correr(teste, op) -> void:
	t = teste; p = t.principal; tr = p.trab; e = tr.encomendas; tu = tr.turnos; p.jogar(); p.transito.ligar(false); t.manda = true
	if op.size() and op[0] == "fotos": await fotos(op[1]); return
	if op.size() and op[0] == "ver": await ver(op[1], Array(op).slice(2)); return
	for k in (["textos", "horarios", "oficinas", "trabalhos", "gravar", "antigo", "telemovel", "civic"] if op.is_empty() else Array(op)): print("-- ", k); await call(k)
func _ir(q: Vector3) -> void: p.carro.repor(q + Vector3(0, .3, 0), 0); p.carro.alvo_acel = 0; p.carro.alvo_trav = 1; await t.passos(70)
func _serv(id: String) -> Dictionary: return tr.servicos.filter(func(s): return s.id == id)[0]
func _parar() -> void: if tr.ativo.size(): tr.desistir()
## faz o trabalho em curso ate ao fim, parando em cada marca
func _fazer() -> int:
	var n := 0
	while tr.ativo.size() and n < 30: await _ir(tr.ativo.paragens[tr.etapa].p); n += 1
	return n

func textos() -> void:
	var ps := []; var ns := 0
	for of in Encomendas.GRUPOS: for g in Encomendas.GRUPOS[of].grupos:
		for m in g.missoes: ns += 1; ps.append_array([m.pede, m.da, m.recebe]); if m.pede == m.recebe or m.n == "" or m.peca == "": ps.append(ps[0])
	var u := {}; for x in ps: u[x] = 1
	t.ok("21 missoes, sem uma fala repetida", ns == 21 and u.size() == 63, [ns, u.size()])
	var conta := {}; for of in Encomendas.GRUPOS: conta[of] = Encomendas.GRUPOS[of].grupos.map(func(g): return g.missoes.size())
	t.ok("4 no Simao e no Socipais, 3 no Carlos, 5 no Tino e no Ze", conta == {of_vm = [4], of_lobao = [4], of_fornos = [3], of_larvao = [5], of_fonte = [5]}, conta)
	for of in Encomendas.GRUPOS:
		var faz: Array = _serv(of).f.faz; var ab := []
		for g in Encomendas.GRUPOS[of].grupos: ab.append_array(g.abre)
		ab.sort(); var f2 := faz.duplicate(); f2.sort(); t.ok(of + ": as missoes abrem tudo o que a oficina faz", ab == f2, [ab, f2])
	t.ok("Vila Maior faz o mesmo que Lobao, e Canedo ja nao tem pecas", _serv("of_vm").f.faz == _serv("of_lobao").f.faz and not "pecas" in _serv("of_fonte").f.faz)
	for q in Turnos.VIAGENS + Turnos.NOITE: t.ok("viagem com destino que existe", (q.de == "" or Turnos.SITIOS.has(q.de)) and (q.para == "" or Turnos.SITIOS.has(q.para)) and (q.de != "" or q.para != ""), q.pede.left(30))
	for id in Turnos.PRATOS.keys() + Turnos.LOJAS.keys() + ["tx_jorge", "ct_canedo"]: t.ok("loja no mapa: " + id, tr.lojas.any(func(l): return l.id == id))
	t.ok("nas falas ha masculino e feminino", Turnos.fala("Obrigad{o}!", "Rui") == "Obrigado!" and Turnos.fala("Obrigad{o}!", "Rosa") == "Obrigada!")

func horarios() -> void:
	for q in [["refeicao", 18.9, false], ["refeicao", 19.0, true], ["refeicao", 23.99, true], ["refeicao", 0.0, true], ["refeicao", 1.99, true], ["refeicao", 2.0, false], ["ctt", 7.9, false], ["ctt", 8.0, true], ["ctt", 16.9, true], ["ctt", 17.0, false], ["encomenda", 6.9, false], ["encomenda", 7.0, true], ["encomenda", 20.0, false], ["taxi", 12.0, true], ["taxi", 22.0, true], ["taxi", 23.99, true], ["taxi", 0.0, true], ["taxi", 3.0, true], ["taxi", 6.9, true]]:
		p.hora = q[1]; var m := tu.oferta(q[0]); t.ok("%s as %.2f" % [q[0], q[1]], m.size() > 0 and tr.aberto(m) == q[2] and (tr.marcas().has(m)) == q[2] and (tu.impede(m) == "") == q[2], tu.impede(m))
	t.ok("taxi: 24 horas por dia, todos os dias", Turnos.horario("taxi").contains("24 horas") and range(1, 15).all(func(d): return range(24).all(func(h): return Turnos.aberto("taxi", h))), Turnos.horario("taxi"))
	p.hora = 20.0; var c := tu.oferta("ctt"); await _ir(c.paragens[0].p); tr.aceitar(); t.ok("fora de horas os CTT nao comecam", tr.ativo.is_empty() or tr.ativo.t != "ctt"); _parar()

func oficinas() -> void:
	e.ler({}); tr.dinheiro = 5000; p.gar.xp = 99999; p.hora = 10.0
	for of in Encomendas.GRUPOS:
		var s := _serv(of); var faz: Array = s.f.faz; await _ir(s.paragens[0].p); var pe := tr.perto(); p.abrir_local(pe if pe.get("t") == "oficina" else {t = "oficina", titulo = s.titulo, f = s.f, r = s.r}); await t.passos(2); var tx := _textos()
		t.ok(of + ": no inicio so repara e mostra os cadeados", p.menus.abas == ["missoes"] and tx.contains("falta") and not tx.contains("Azul Atlântico") and e.abertas(of, faz).is_empty(), tx.left(150)); p.menus.voltar(); await t.passos(3)
		for g in Encomendas.GRUPOS[of].grupos:
			for i in g.missoes.size():
				var outros: Dictionary = e.guardar(); await _ir(s.paragens[0].p); var ac := e.aceitar(of, g); var l: Dictionary = e.loja(of).l; var igual: bool = ac and tr.ativo.titulo == g.missoes[i].n and tr.ativo.paragens[1].p == l.paragens[0].p; var d0 := tr.dinheiro; await _fazer(); var k := Encomendas.chave(of, g)
				var so_este: bool = e.guardar().keys().all(func(x): return x == k or e.guardar()[x] == outros.get(x, 0)); tr.resultado = {}
				if not (igual and so_este and int(e.feitas.get(k, 0)) == i + 1 and tr.dinheiro > d0): t.ok("%s, missao %d" % [k, i + 1], false, [igual, so_este, e.feitas, tr.dinheiro - d0])
				var certo: Array = g.abre.filter(func(x): return i + 1 >= int(g.get("etapas", {}).get(x, g.missoes.size()))); if certo != g.abre.filter(func(x): return x in e.abertas(of, faz)): t.ok(k + " abriu fora de tempo", false, [i + 1, certo, e.abertas(of, faz)])
			t.ok("%s: %d missoes por ordem, ate %s, e abre %s" % [of, g.missoes.size(), e.loja(of).l.titulo, g.id], g.abre.all(func(x): return x in e.abertas(of, faz)), e.abertas(of, faz))
		p.abrir_local({t = "oficina", titulo = s.titulo, f = s.f, r = s.r}); t.ok(of + ": acabadas as missoes, o separador delas sai", not "missoes" in p.menus.abas and p.menus.abas.size() > 0, p.menus.abas); p.menus.voltar(); await t.passos(3)
	e.ler({}); var gr: Dictionary = Encomendas.GRUPOS.of_vm.grupos[0]; e.feitas["of_vm/tudo"] = 3; e.aceitar("of_vm", gr); await _ir(tr.ativo.paragens[1].p); t.ok("ja tem o aileron; as pinturas abriram a terceira", tr.etapa == 2 and "pintura" in e.abertas("of_vm", ["pintura", "pecas"]) and not "pecas" in e.abertas("of_vm", ["pintura", "pecas"])); p.carro.dano = .1; await t.passos(3); t.ok("uma peca fragil parte-se e a missao repete-se", tr.ativo.is_empty() and int(e.feitas["of_vm/tudo"]) == 3 and tr.resultado.titulo.contains("partiu"), tr.resultado); tr.resultado = {}; p.carro.reparar()
	t.ok("as casas de pneus e as que so reparam nao pedem missoes", e.fechados("of_giao").is_empty() and e.fechados("pj_jaimito").is_empty() and e.fechados("rep_industrial").is_empty())
func _textos() -> String: return " | ".join(PackedStringArray(p.menus.coluna.find_children("*", "Button", true, false).map(func(x): return x.text.replace("\n", " "))))

func trabalhos() -> void:
	var espera := {taxi = 9, refeicao = 7, encomenda = 5, ctt = 9}
	for dia in range(1, 9):
		tr.dia = dia; tr.novo_dia(); t.ok("dia %d: um trabalho de cada" % dia, tr.lista.map(func(m): return m.t) == ["taxi", "refeicao", "encomenda", "ctt"] and tr.lista.all(func(m): return m.paragens.size() == espera[m.t]), tr.lista.map(func(m): return "%s %.1f km %d €" % [m.t, m.dist / 1000, m.pag]))
	for m in tr.lista: print("   ", m.titulo, " | ", " > ".join(PackedStringArray(m.paragens.slice(1).map(func(q): return "%s (%s)" % [q.nome, q.passo]))))
	p.gar.xp = 0
	for k in espera:
		p.hora = 21.0 if k == "refeicao" else 10.0; var m := tu.oferta(k); var d0 := tr.dinheiro; var x0: int = p.gar.xp; var id: String = m.id
		if m.get("remoto", false): await _ir(m.paragens[-1].p); t.ok(k + " aceita-se pelo telemovel", tu.aceitar(m) and tr.destino == m.paragens[1].p)
		else: await _ir(m.paragens[0].p); tr.aceitar(); t.ok(k + " comeca no sitio certo", tr.ativo.get("t", "") == k, tr.perto().get("titulo", ""))
		var casas := {}; for q in m.paragens.slice(1): if q.get("fecha", false): casas[q.p.round()] = 1
		t.ok(k + ": entregas em sitios diferentes", casas.size() == {taxi = 4, refeicao = 3, encomenda = 3, ctt = 8}[k], casas.size())
		var n := await _fazer(); t.ok(k + " de ponta a ponta", n == m.paragens.size() - 1 and tr.dinheiro > d0 and p.gar.xp > x0 and tr.resultado.size() > 0, "%d paragens, +%d €" % [n, tr.dinheiro - d0]); tr.resultado = {}; t.ok(k + ": nasce outro a seguir", tu.oferta(k).size() > 0 and tu.oferta(k).id != id)
	for h in [10.0, 23.0, 3.0, 5.5]: await _taxi_as(h)
	p.hora = 10.0; await t.passos(5); var tx := tu.oferta("taxi"); tr.iniciar_trabalho(tx); tr.resta = -500; tr.brusco = 50; p.carro.dano = .3; tr.dano0 = 0; await _fazer(); t.ok("atrasado e batido paga menos, sem ficar a dever", tr.resultado.total >= 0 and tr.resultado.total < tx.pag, tr.resultado); tr.resultado = {}; p.carro.reparar()

## um turno inteiro do taxi aquela hora, a comecar no portao do Jorge, com os clientes do dia ou da noite
func _taxi_as(h: float) -> void:
	p.hora = h; tu._troca_clientes(); var m := tu.oferta("taxi"); var noite := Turnos.de_noite(h); var lista: Array = Turnos.NOITE if noite else Turnos.VIAGENS; var falas: Array = lista.map(func(v): return v.pede); var ouve := []; for q in m.paragens: for k in q: if q[k] is String and q[k] in falas: ouve.append(q[k])
	t.ok("taxi as %02d h: clientes %s" % [int(h), "da noite" if noite else "do dia"], m.noite == noite and ouve.size() == 4, ouve.size()); await _ir(m.paragens[0].p); t.ok("taxi as %02d h: aparece no portao" % int(h), tr.perto().get("t", "") == "taxi", tr.perto().get("titulo", "")); tr.aceitar(); var d0 := tr.dinheiro; t.ok("taxi as %02d h: comeca" % int(h), tr.ativo.get("t", "") == "taxi")
	var id: String = tr.ativo.id; p.hora = 12.0 if noite else 22.0; tu._troca_clientes(); t.ok("taxi as %02d h: a hora muda e o turno em curso fica" % int(h), tr.ativo.id == id and tu.oferta("taxi").id == id); p.hora = h
	var n := await _fazer(); t.ok("taxi as %02d h: 4 clientes entregues e pago" % int(h), n == 8 and tr.dinheiro > d0 and tr.resultado.size() > 0, "%d paragens, +%d €" % [n, tr.dinheiro - d0]); tr.resultado = {}

func gravar() -> void:
	e.ler({}); e.feitas["of_vm/tudo"] = 2
	for k in ["taxi", "refeicao", "encomenda", "ctt", "peca"]:
		p.hora = 21.0 if k == "refeicao" else 10.0
		if k == "peca": e.aceitar("of_vm", Encomendas.GRUPOS.of_vm.grupos[0])
		else: tr.iniciar_trabalho(tu.oferta(k))
		await _ir(tr.ativo.paragens[1].p); var et := tr.etapa; var q: Vector3 = tr.ativo.paragens[et].p; var re := tr.resta; var di := tr.dinheiro; var j: Dictionary = JSON.parse_string(JSON.stringify(tr.guardar())); tr._limpar(); e.ler({}); tr.ler(j)
		t.ok(k + ": a meio, grava e continua", tr.ativo.get("t", "") == k and tr.etapa == et and et == 2 and tr.ativo.paragens[et].p.distance_to(q) < .1 and absf(tr.resta - re) < .1 and tr.dinheiro == di and tr.destino.distance_to(q) < .1 and int(e.feitas["of_vm/tudo"]) == 2, [tr.ativo.get("t"), tr.etapa, et])
		await _fazer(); t.ok(k + ": e acaba-se depois de carregar", tr.ativo.is_empty() and tr.resultado.size() > 0); tr.resultado = {}; e.feitas["of_vm/tudo"] = 2

## um jogo gravado na 0.41: nada se perde, as oficinas comecam fechadas e o carro fica com o que tem
func antigo() -> void:
	var g: Garagem = p.gar; g.ler(JSON.parse_string(JSON.stringify({meus = {canidio = {motor = 2, cor = 0, jante = 0, jantes = {"0": 0}}, golf = {nitro = 3, cor = 7, cores = [7]}}, atual = "golf", xp = 4000, base = 4, garagens = ["vm"], fora = []})))
	tr.ler(JSON.parse_string(JSON.stringify({dia = 6, dinheiro = 4321, feitos = 12, vitorias = 3, medalhas = {framil = 2}, restantes = ["6-0", "6-3"], missoes = {mario = 2}})), 4)
	t.ok("dinheiro, dia, medalhas e missoes", tr.dinheiro == 4321 and tr.dia == 6 and tr.feitos == 12 and int(tr.medalhas.framil) == 2 and tr.missoes.etapa_mario == 2); t.ok("carros e melhorias", int(g.meus.golf.nitro) == 3 and int(g.meus.canidio.motor) == 2 and int(g.meus.golf.cor) == 7 and "vm" in g.garagens)
	t.ok("o Civic antigo abre com a pintura de origem", int(g.meus.canidio.cor) == -1); t.ok("os quatro trabalhos aparecem", tr.lista.size() == 4); t.ok("as oficinas comecam fechadas", e.abertas("of_larvao", _serv("of_larvao").f.faz).is_empty() and e.total("of_vm") == 4)

func telemovel() -> void:
	var te := tr.tele; _parar(); tr.resultado = {}; tr.dia = 3; tr.novo_dia(); te.mensagens = []; p.hora = 21.5; tu._t = 5.99; tu.passo(.1); t.ok("a Uber Eats escreve depois das 19", te.mensagens.size() == 1 and te.mensagens[0].de == "Uber Eats" and te.mensagens[0].texto.contains("3 entregas") and te.mensagens[0].texto.contains(tu.oferta("refeicao").paragens[0].nome), te.mensagens)
	tu._t = 7; tu.passo(.1); t.ok("so uma vez, e o Jorge tambem escreve de noite", te.mensagens.map(func(m): return m.de) == ["Jorge Taxista", "Uber Eats"], te.mensagens.map(func(m): return m.de)); te.mensagens.pop_front(); te.abrir(true); await t.passos(5)
	te._da_mensagem(te.mensagens[0]); te._refazer(); t.ok("a mensagem abre o servico", te.pagina == "servico" and te._linhas.any(func(l): return l.get("t") == "Aceitar"), te._linhas.map(func(l): return l.get("t"))); te._linhas.filter(func(l): return l.get("t") == "Aceitar")[0].f.call(); t.ok("e aceita-se ali", tr.ativo.get("t") == "refeicao" and not te.aberto)
	te.abrir(true); await t.passos(5); te.ir("trabalhos"); t.ok("a meio mostra as paragens", te._linhas.filter(func(l): return l.k == "e").size() == 6); te.fechar_ja(); _parar(); te.mensagens = []; p.hora = 9.0; tu._t = 7; tu.passo(.1); t.ok("de dia escreve a Amazon Prime", te.mensagens.size() == 1 and te.mensagens[0].de == "Amazon Prime", te.mensagens.map(func(m): return m.de))
	te.abrir(true); await t.passos(5); te.ir("trabalhos"); te.fechar_ja(); te.mensagens = []; for k in 2: tu._t = 7; tu.passo(.1)
	t.ok("os CTT tambem avisam, e o Jorge nao repete", te.mensagens.map(func(m): return m.de) == ["Ponto CTT Canedo"], te.mensagens.map(func(m): return m.de)); te.abrir(true); await t.passos(5); te.ir("trabalhos"); t.ok("quatro trabalhos na lista", te._linhas.size() == 4); te.fechar_ja()

func civic() -> void:
	var g: Garagem = p.gar; g.ler({}); p.atualizar_carro(); var c: Carro = p.carro; tr.dinheiro = 5000; var lar: Color = c.mats.pintura_laranja.albedo_color
	t.ok("comeca com a pintura de origem", g.de_origem() and c.mats.pintura.albedo_color == Garagem.ficha("canidio").origem)
	p.abrir_local({t = "oficina", titulo = "x", f = {id = "x", faz = ["pintura"]}, r = 0.0}); await t.passos(2); t.ok("ha botao da pintura de origem", _textos().contains("Pintura de origem")); p.menus._ver_cor(7); t.ok("ve-se a cor no carro todo", c.mats.pintura_laranja.albedo_color == Garagem.CORES[7][1]); p.menus._pagar(g.pintar(7, tr.dinheiro)); t.ok("fica pintado", int(g.meu().cor) == 7 and p.carro.mats.pintura_verde.albedo_color == Garagem.CORES[7][1])
	var h := Garagem.new(); h.ler(JSON.parse_string(JSON.stringify(g.guardar()))); t.ok("a cor nova fica gravada", int(h.meus.canidio.cor) == 7); p.menus._ver_cor(-1); p.menus._pagar(g.pintar(-1, tr.dinheiro)); t.ok("volta a de origem de graca", g.de_origem() and p.carro.mats.pintura_laranja.albedo_color.is_equal_approx(lar) and tr.dinheiro == 4750, tr.dinheiro); p.menus.voltar()

func fotos(pasta: String) -> void:
	e.ler({}); await _ir(_serv("of_vm").paragens[0].p); p.abrir_local({t = "oficina", titulo = _serv("of_vm").titulo, f = _serv("of_vm").f, r = 0.0}); await _foto(pasta, "oficina"); p.menus.voltar(); await t.passos(5); e.aceitar("of_vm", Encomendas.GRUPOS.of_vm.grupos[0]); await _foto(pasta, "missao"); _parar()
	p.hora = 21.0; tr.tele.abrir(true); await t.passos(60); tr.tele.ir("trabalhos"); await _foto(pasta, "telemovel"); tr.tele.servico = "refeicao"; tr.tele.ir("servico"); await _foto(pasta, "servico"); tr.tele.fechar_ja(); p.hora = 10.0; tr.iniciar_trabalho(tu.oferta("ctt")); await _foto(pasta, "ctt"); _parar(); p.abrir_mapa(true); await _foto(pasta, "mapa")
func _foto(pasta: String, n: String) -> void:
	for i in 40: await t.get_tree().process_frame
	await RenderingServer.frame_post_draw; t.get_viewport().get_texture().get_image().save_jpg(pasta + "/" + n + ".jpg", .9)
## camara livre, com ecra: --teste=turnos ver PASTA nome,x,z,altura,olha_x,olha_z,olha_altura ... (alturas acima do chao). Serve para as imagens de antes e depois do mesmo angulo
func ver(pasta: String, l: Array) -> void:
	RenderingServer.render_loop_enabled = true; p.hora = float(OS.get_environment("HORA")) if OS.has_environment("HORA") else 11.0; p.hud.visible = false; var m: Mundo = p.mundo; var vp: Viewport = p.get_viewport()
	t.ceu_simples()
	for s in l:
		var a: PackedStringArray = s.split(","); var v := Array(a.slice(1)).map(func(x): return float(x)); var q := Vector3(v[3], m.altura(v[3], v[4]), v[4]); var ed: Dictionary = m.estrada_proxima(q, 90.0); await t._carregado(ed.p if ed.size() else q); p.carro.repor((ed.p if ed.size() else q) + Vector3(0, .3, 0), 0); p.carro.visible = false
		vp.disable_3d = true; p.set_process(false); var o := Vector3(v[0], m.altura(v[0], v[1]) + v[2], v[1]); var alvo := q + Vector3(0, v[5], 0); p.cam.global_position = o; p.cam.look_at(alvo, Vector3.FORWARD if Vector2(o.x - alvo.x, o.z - alvo.z).length() < 1 else Vector3.UP); p.cam.fov = 62; p.cam.h_offset = 0
		for i in 300:
			m.actualizar(q, true); m.adiantar(); await t.get_tree().process_frame
			if m.pedidos.is_empty() and i > 90: break
		p._ceu(); vp.disable_3d = false; for i in 6: await RenderingServer.frame_post_draw      # so se desenha em 3D no fim: sem placa grafica poupa minutos
		vp.get_texture().get_image().save_jpg("%s/%s.jpg" % [pasta, a[0]], .9); p.set_process(true); p.carro.visible = true
