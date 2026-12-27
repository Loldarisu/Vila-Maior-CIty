extends RefCounted
## Testes dos eventos: godot --headless --path jogo --fixed-fps 120 -- --teste=eventos [lista|copiloto|dia|tacas|gravar|gasolina|luzes|fantasma|hollywood|arranques]
## Com ecra, imagens em /tmp/ev_*.jpg: img_rali, img_noite, img_menus, img_circuito
var t; var p; var tr: Trabalhos; var ev: Eventos; var v: Provas
func correr(teste, op: PackedStringArray) -> void:
	Engine.max_physics_steps_per_frame = 60; t = teste; p = t.principal; tr = p.trab; ev = tr.eventos; v = tr.prova; p.jogar(); p.hora = 10.0; tr.dinheiro = 20000
	if "img_" in "".join(op): RenderingServer.render_loop_enabled = true; t.get_viewport().disable_3d = true      # o 3D so e desenhado nas fotografias; parar o ciclo todo prende o Vulkan
	for q in (op if op.size() else PackedStringArray(["lista", "copiloto", "dia", "tacas", "gravar", "gasolina", "luzes", "fantasma", "hollywood"])): await call(q)
func _ir(o: Vector3) -> void:
	var c: Carro = p.carro; c.alvo_trav = 1; c.alvo_acel = 0; c.repor(o + Vector3(0, .3, 0), 0); await t._carregado(o); await t.passos(30)
func _terra(o: Vector3) -> bool: return p.mundo.superficie(o.x, o.z) in [0, 3, 4, 5]
func _medir(m: Dictionary) -> Dictionary: return CarroIA.medir(m.percurso, 6.4, PackedFloat32Array([38.0]), 5.5)

func lista() -> void:
	var l := tr.provas.filter(func(m): return m.t in ["circuito", "elimina", "arranque"] or m.id in ["rali-4", "rali-5", "rali-6"])
	t.ok("11 provas novas", l.size() == 11, l.map(func(m): return m.id))
	for m in l:
		var q := _medir(m); var sobe := 0.0; var larg := 99.0; var salto := 0.0
		for i in q.pts.size() - 1: sobe = maxf(sobe, absf(q.pts[i + 1].y - q.pts[i].y) / maxf(q.pts[i + 1].distance_to(q.pts[i]), 1))
		for i in m.percurso.size() - 1: salto = maxf(salto, m.percurso[i].distance_to(m.percurso[i + 1]))
		for x in m.percurso:
			var e: Dictionary = p.mundo.estrada_proxima(x, 8.0)
			if e.size(): larg = minf(larg, float(p.mundo.estradas[e.i].w))
		print("   %s | %s | %.0f m, %s voltas, terra %.0f%%, largura minima %.1f, inclinacao ate %.0f%%, maior salto %.0f m, partida %s" % [m.titulo, m.paragens[0].nome, m.dist, m.get("voltas", "-"), m.get("terra", 0.0) * 100, larg, sobe * 100, salto, m.paragens[0].p.round()])
		if m.has("volta"): t.ok("volta fechada: " + m.titulo, m.volta[0].distance_to(m.volta[-1]) < 1 and absf(Rede.comprimento(m.percurso) - m.dist) < 5)
	var perto := []; var ids := {}
	for a in l:
		for b in tr.provas + tr.servicos + tr.missoes.garagens:
			if a.id != b.id and a.paragens[0].p.distance_to(b.paragens[0].p) < 24: perto.append([a.id, b.id])
	t.ok("partidas longe umas das outras e das garagens", perto.is_empty(), perto)
	for m in tr.provas: ids[m.id] = 1
	t.ok("ids sem repetidos", ids.size() == tr.provas.size(), tr.provas.size())
	p.hora = 23.0; t.ok("eliminacao e arranques de noite", tr.marcas().any(func(m): return m.t == "elimina") and not tr.marcas().any(func(m): return m.t == "circuito"))
	p.hora = 10.0; t.ok("circuitos de dia", tr.marcas().any(func(m): return m.t == "circuito") and not tr.marcas().any(func(m): return m.t in ["elimina", "arranque"]))
	t.ok("todos os tipos tem simbolo e regra", Provas.TIPOS.all(func(k): return Icones.COR.has(k) and Icones.NOME.has(k) and (k == "desafio" or MapaGrande.REGRA.has(k) and p.mapa.filtros.has(k))))

## passa um carro (1,9 x 4,3 m) pelo eixo de cada prova nova e procura muros, casas ou troncos em cima do caminho
func livre(ids := ["rali-4", "rali-5", "rali-6", "ci-larvao", "ci-giao", "ci-outeiro", "el-lobao", "el-corga", "el-giao", "ar-lobao", "ar-toqueira"]) -> void:
	var f := BoxShape3D.new(); f.size = Vector3(1.9, .8, 4.3); var c: Carro = p.carro; p.jogando = false; c.freeze = true; var es: PhysicsDirectSpaceState3D = c.get_world_3d().direct_space_state
	for id in ids:
		var m := ev.prova(id); var q := CarroIA.medir(m.get("volta", m.percurso), 6.4, PackedFloat32Array([38.0]), 5.5); var maus := []; var ult := -999.0
		for i in range(1, q.pts.size() - 1):
			if q.acum[i] - ult > 90: ult = q.acum[i]; c.global_position = q.pts[i] + Vector3(0, .5, 0); await t._carregado(q.pts[i]); await t.passos(2)
			var d: Vector3 = (q.pts[i + 1] - q.pts[i - 1]).normalized(); var x := PhysicsShapeQueryParameters3D.new(); x.shape = f; x.collision_mask = 2; x.transform = Transform3D(Basis.looking_at(d, Vector3.UP), q.pts[i] + Vector3(0, .95, 0))
			if es.intersect_shape(x, 1).size(): maus.append("%d m em %s" % [q.acum[i], Vector2(q.pts[i].x, q.pts[i].z).round()])
		t.ok("caminho livre: " + m.titulo, maus.is_empty(), maus)
	p.jogando = true; c.freeze = false
func livre_velhas() -> void: await livre(["rali-1", "rali-2", "rali-3"])
## as notas batem certo com o percurso: lado da curva e quantidade
func copiloto() -> void:
	for m in tr.provas.filter(func(x): return x.t == "rali"):
		var q := _medir(m); var n := Copiloto.ler(q.pts, q.acum, _terra); var c := n.filter(func(x): return x.lado != 0); var maus := 0
		for x in c:
			var a := clampi(q.acum.bsearch(x.s) - 1, 1, q.pts.size() - 3); var b := clampi(q.acum.bsearch(x.fim) + 1, a + 1, q.pts.size() - 2); var u: Vector3 = q.pts[a] - q.pts[a - 1]; var w: Vector3 = q.pts[b + 1] - q.pts[b]
			if x.n > 0 and signf(Vector2(u.x, u.z).angle_to(Vector2(w.x, w.z))) != x.lado: maus += 1
		t.ok("notas de " + m.titulo, c.size() > 3 and maus <= c.size() / 12, "%d curvas em %.0f m, %d duvidosas, %d mudancas de piso: %s" % [c.size(), m.dist, maus, n.size() - c.size(), "; ".join(PackedStringArray(n.slice(0, 9).map(func(x): return "%d m %s" % [x.s, Copiloto.texto(x)])))])
	var reta := PackedVector3Array(); var ac := PackedFloat32Array()
	for i in 60: reta.append(Vector3(0, 0, -i * 4.0)); ac.append(i * 4.0)
	t.ok("a direito nao ha notas", Copiloto.ler(reta, ac, func(_o): return false).is_empty())
	var r := reta.slice(0, 20)      # reta para norte e depois 40 m de curva para nascente, com 25 m de raio
	for i in range(1, 11): var a := i * 4.0 / 25; r.append(Vector3(25 - 25 * cos(a), 0, -76 - 25 * sin(a)))
	for i in 14: r.append(r[-1] + (r[-1] - r[-2]))
	ac.resize(r.size())
	for i in range(1, r.size()): ac[i] = ac[i - 1] + r[i].distance_to(r[i - 1])
	var z := Copiloto.ler(r, ac, func(_o): return false); t.ok("curva de 25 m para nascente e uma direita 2 ou 3", z.size() == 1 and z[0].lado == 1 and z[0].n in [2, 3], z)

func dia() -> void:
	var visto := {}
	for d in range(1, 61): tr.dia = d; visto[ev.hoje().id] = 1
	t.ok("a prova do dia varia", visto.size() > 12, visto.size()); tr.dia = 3; var m := ev.hoje(); t.ok("igual ao longo do dia", ev.hoje().id == m.id and ev.dobra(m))
	tr.medalhas = {}; tr.recordes = {}; tr.divida = 0; var d0 := tr.dinheiro
	tr.ativo = m; v.m = m; tr.fim_prova(m, 3, "x", -1, false, 0, 60); t.ok("ouro paga a dobrar", tr.dinheiro - d0 == m.pag * 2, tr.dinheiro - d0)
	d0 = tr.dinheiro; tr.ativo = m; v.m = m; tr.fim_prova(m, 3, "x", -1, false, 0, 60); t.ok("so uma vez por dia", tr.dinheiro - d0 == int(m.pag * .35) and not ev.dobra(m)); tr.resultado = {}; tr.dia = 1; ev.dobrou = 0

func tacas() -> void:
	t.ok("tres tacas com provas que existem", ev.disponiveis().size() == 3)
	for tc in Eventos.TACAS:
		for pos in [1, 5, 0]:      # sempre primeiro, sempre ultimo, nunca acaba
			ev.ganhas = {}; ev.inscrever(tc.id); tr.medalhas = {}; tr.recordes = {}; tr.divida = 0; ev.dobrou = tr.dia; var d0 := tr.dinheiro; var certa := true
			for k in 3:
				var m := ev.entrar(ev.prova(tc.provas[k])); certa = certa and m.has("taca") and ev.ficha(tc).prova.id == m.id; tr.ativo = m; v.m = m; v.saiu = []; v.pc_s = PackedFloat32Array([0.0, 1.0]); v.prox = 2; v.alvos = [100.0, 80.0, 70.0]
				if m.t == "rali": tr.fim_prova(m, 0, "x", [-1.0, 50.0, 0, 0, 0, 300.0][pos], false, 0, 50); continue
				for i in 4: var r := Rival.new(); r.nome = Eventos.PILOTOS[i]; r.acabou = 40.0 + i if pos == 5 else -1.0; v.add_child(r); v.rivais.append(r)
				tr.fim_prova(m, 0, "x", -1, false, pos, 50)
			var l: Array = tr.resultado.linhas.filter(func(x): return "final" in x[0])
			t.ok("%s, lugar %d" % [tc.n, pos], certa and ev.atual.is_empty() and l.size() == 1 and tr.dinheiro - d0 == (tc.premio[0] if pos == 1 else 0) and int(ev.ganhas[tc.id]) == (1 if pos == 1 else 5), "%s, +%d €" % [l, tr.dinheiro - d0]); tr.resultado = {}
	ev.ganhas = {}; ev.dobrou = 0; tr.medalhas = {}; tr.recordes = {}; var r1 := ev.prova("rali-1"); t.ok("os tempos do rali repetem-se no mesmo dia", ev.tempos(r1, [100.0, 80.0, 70.0]) == ev.tempos(r1, [100.0, 80.0, 70.0]))

func gravar() -> void:
	ev.inscrever("terra"); ev.atual.etapa = 1; ev.atual.pontos = {"Tu": 7, "Nelo": 10}; ev.ganhas = {vila = 2}; ev.dobrou = 4; var j = JSON.parse_string(JSON.stringify(tr.guardar()))
	ev.ler({}); t.ok("sem taca depois de limpar", ev.atual.is_empty() and ev.ganhas.is_empty()); tr.ler(j)
	t.ok("gravar e ler a taca", ev.atual.id == "terra" and ev.atual.etapa == 1 and ev.tabela()[0] == ["Nelo", 10] and ev.tabela()[1] == ["Tu", 7] and int(ev.ganhas.vila) == 2 and ev.dobrou == 4, ev.atual); t.ok("a proxima e a segunda do rali", ev.e_da_taca(ev.prova("rali-4")))
	tr.ler({dia = 4, dinheiro = 777}); t.ok("jogo da 0.15 abre sem tacas", ev.atual.is_empty() and ev.dobrou == 0 and tr.dinheiro == 777); tr.ler({eventos = {atual = {id = "nao-ha", etapa = 9}}}); t.ok("taca estragada e ignorada", ev.atual.is_empty()); tr.dinheiro = 20000

func gasolina() -> void:
	p.hora = 10.0; var m := ev.prova("ci-giao"); await _ir(m.paragens[0].p); p.carro.comb = 1.0; tr.aceitar(); t.ok("pouca gasolina: avisa e nao comeca", tr.ativo.is_empty()); tr.aceitar(); t.ok("a segunda comeca", tr.ativo.get("id") == m.id)
	v.cont = .05; await t.passos(20); p.carro.comb = 0; p.carro.alvo_acel = 0; p.carro.alvo_trav = 1; await t.passos(420)
	t.ok("sem gasolina a prova acaba", tr.ativo.is_empty() and tr.resultado.get("titulo") == "Ficaste sem gasolina" and v.rivais.is_empty(), tr.resultado.get("titulo")); tr.resultado = {}; await t.passos(2); t.ok("e pode chamar o reboque", tr.perto().has("reboque")); p.carro.comb = 40

func luzes() -> void:
	p.hora = 23.0; var c: Carro = p.carro
	for id in ["ar-lobao", "ar-toqueira"]:
		var m := ev.prova(id); c.comb = 40; await _ir(m.paragens[0].p); tr.aceitar(); c.alvo_trav = 0; c.alvo_acel = 0; var n := 0
		while v.fase == "contagem" and n < 600: await t.passos(1); n += 1
		t.ok("semaforo vermelho: " + m.titulo, v.fase == "luzes" and not c.freeze and v.luz == 0); var o := c.global_position; c.alvo_trav = 1; await t.passos(100); var d: float = o.distance_to(v.rivais[0].global_position)
		t.ok("lado a lado e parado", absf(d - 4) < .8 and o.distance_to(c.global_position) < .3, "%.1f m, mexeu %.2f" % [d, o.distance_to(c.global_position)]); c.alvo_trav = 0; c.alvo_acel = 1; n = 0
		while tr.ativo.size() and n < 600: await t.passos(1); n += 1
		t.ok("sair antes do verde e falsa partida", tr.resultado.get("titulo") == "Falsa partida" and int(tr.medalhas.get(id, 0)) == 0, tr.resultado.get("titulo")); tr.resultado = {}

## o carro escolhido contra os tres adversarios de cada reta, sempre a fundo e a sair 0,25 s depois do verde
func arranques() -> void:
	p.hora = 23.0; var c: Carro = p.carro
	for id in ["ar-lobao", "ar-toqueira"]:
		for g in ([0] if OS.has_environment("SO_UM") else [0, 1, 2]):
			var m := ev.prova(id); c.comb = 40; c.reparar(); await _ir(m.paragens[0].p); tr.medalhas[id] = g; tr.aceitar(); c.alvo_acel = 0; var n := 0; var u: Vector3 = m.paragens[1].p - m.paragens[0].p; var vm := 0.0; var rv := 0.0; var falta := 0.0; var prc := CarroIA.medir(m.percurso, 6.4, PackedFloat32Array([110.0]), 5.5); var ld := u.cross(Vector3.UP).normalized() * 2.0
			while tr.ativo.size() and n < 9000:
				if v.fase == "luzes": c.alvo_trav = 1
				if v.fase == "prova" and v.t_cor > .25: c.alvo_acel = 1; c.alvo_trav = 0
				var o := c.global_position; var k := 0; var md := 1e9
				for i in prc.pts.size(): var dd: float = prc.pts[i].distance_squared_to(o); if dd < md: md = dd; k = i
				var al: Vector3 = c.global_transform.affine_inverse() * (prc.pts[mini(k + 5 + int(c.vel * .15), prc.pts.size() - 1)] + ld); c.guiar(clampf(atan2(al.x, -al.z) * 3, -1, 1), 1 / 120.0, false); vm = maxf(vm, c.vel)
				if v.rivais.size(): rv = v.rivais[0].acabou; falta = (v.rivais[0].global_position - c.global_position).dot(u.normalized())
				var dn: float = c.dano; await t.passos(1); n += 1
				if c.dano > dn + .02: print("      bateu a %.0f km/h aos %.1f s em %s, a %.1f m do eixo, em %s" % [c.vel * 3.6, v.t_cor, c.global_position.round(), sqrt(md), c.get_colliding_bodies().map(func(q): return q.name + "/" + str(q.get_parent().name))])
			print("   %s %s nivel %d: %s, %.2f s ate %.0f km/h, rival a %+.0f m (%.2f s), dano %.2f" % [c.d.nome, id, g + 1, tr.resultado.get("titulo"), v.t_cor, vm * 3.6, falta, rv, c.dano]); t.ok("acaba", not tr.resultado.get("titulo", "Tempo esgotado") in ["Tempo esgotado", "Falsa partida"]); tr.resultado = {}

## faz um rali duas vezes: na segunda ha fantasma, que tem de seguir o que se gravou
func fantasma() -> void:
	p.hora = 10.0; p.espaco = 9; var m := ev.prova("rali-6"); tr.recordes = {}; var c: Carro = p.carro
	for volta in 2:
		c.reparar(); c.comb = 40; await _ir(m.paragens[0].p); tr.aceitar(); await t.passos(2); c.alvo_trav = 0; t.ok("fantasma so na segunda", (v.fant != null) == (volta == 1)); var prc := CarroIA.medir(m.percurso, 6.2, PackedFloat32Array([55.0]), 5.0)
		var s := 0.0; var n := 0; var g: PackedFloat32Array = v.fant.passos if v.fant else PackedFloat32Array(); var pior := 0.0; var notas := v.notas.size(); var df := NAN; var par := 0
		while tr.ativo.size() and n < 120 * 400:
			await t.passos(1); n += 1
			if v.fase != "prova": continue
			s = t._piloto(c, prc, s, .84 if volta == 0 else .80); par = par + 1 if absf(c.vel) < 1 else 0
			if par > 240: par = 0; p._repor_estrada()
			if v.prox > 1 and is_nan(df): df = v.diferenca(v.prox - 1)
			if v.fant and n % 60 == 0:
				v.fant.por(v.t_cor, c.global_position); var k := int(v.t_cor / .1) * 7
				if k + 2 < g.size(): pior = maxf(pior, v.fant.global_position.distance_to(Vector3(g[k], g[k + 1], g[k + 2])))
		var fi := Fantasma.ficheiro(9, m.id)
		if volta == 0: t.ok("gravou o recorde", FileAccess.file_exists(fi) and tr.recordes.has(m.id), "%.1f s, %d notas, %d KB" % [tr.recordes.get(m.id, -1), notas, FileAccess.get_file_as_bytes(fi).size() / 1024])
		else: t.ok("o fantasma repete a volta e da a diferenca", pior < 4.5 and not is_nan(df), "ate %.1f m do gravado, primeira passagem %+.1f s, %s" % [pior, df, tr.resultado.get("titulo")])
		tr.resultado = {}
	var x := Fantasma.ficheiro(9, m.id); t.ok("recorde de outro jogo nao serve", Fantasma.ler(9, m.id, 12.3).is_empty()); var f := FileAccess.open(x, FileAccess.WRITE); f.store_string("lixo lixo lixo"); f.close(); t.ok("ficheiro estragado e ignorado", Fantasma.ler(9, m.id, tr.recordes.get(m.id, 1.0)).is_empty()); DirAccess.remove_absolute(x); p.espaco = 1

func hollywood() -> void:
	p.hora = 23.0; var ms := tr.missoes; ms.perseguicao.forcar = 1; ms.vencidos = {}; var visto := {}; var h := Missoes.HOLLYWOOD
	for d in range(1, 4): tr.dia = d; visto[ms.tema()] = 1
	t.ok("tres noites diferentes", visto.size() == 3); t.ok("reta e curvas escolhidas", ms.reta.size() > 0 and ms.curvas.size() > 8, "curvas a %.0f m do Hollywood" % Vector2(ms.curvas[0].x, ms.curvas[0].z).distance_to(h)); t.ok("sem ganhar aos quatro nao ha final", not ms.rei_aberto() and not ms.desafiar_rei()); await _ir(Vector3(h.x, p.mundo.altura(h.x, h.y), h.y))
	for modo in ["arranque", "drift"]:
		for tema in [true, false]:
			tr.dia = 1
			while (Missoes.MODOS[ms.tema()][0] == modo) != tema: tr.dia += 1
			for ganha in [true, false]:
				tr.divida = 0; var d0 := tr.dinheiro; var d: Dictionary = Missoes.DONOS[1]; var v0 := int(ms.vencidos.get(d.id, 0)); p.carro.comb = 40; ms.desafiar(d, 500, modo); t.ok("aposta paga e prova certa", tr.dinheiro == d0 - 500 and v.tipo() == modo and v.rivais.size() == int(modo == "arranque")); await t.passos(5); v.fase = "prova"
				if modo == "drift": v.der_soma = 99999 if ganha else 10; v._chegada()
				else: v._fim(3 if ganha else 0, "teste", 9.0, false, 1 if ganha else 2)
				t.ok("%s%s, %s" % [modo, " na sua noite" if tema else "", "ganho" if ganha else "perdido"], tr.dinheiro - d0 == ((750 if tema else 500) if ganha else -500) and int(ms.vencidos.get(d.id, 0)) == v0 + int(ganha) and tr.resultado.total == tr.dinheiro - d0, "%d: %s" % [tr.dinheiro - d0, tr.resultado.linhas]); tr.resultado = {}
	for d in Missoes.DONOS: ms.vencidos[d.id] = 1
	var d1 := tr.dinheiro; t.ok("final aberta", ms.rei_aberto() and ms.desafiar_rei() and v.rivais.size() == 4 and v.e_corrida()); await t.passos(5); v.fase = "prova"; v._fim(3, "1.º lugar", 100.0, false, 1); t.ok("rei: entrada 1000, premio 4000", tr.dinheiro - d1 == 3000 and ms.vencidos.rei == 1 and tr.resultado.titulo == "És o Rei do Hollywood", tr.dinheiro - d1)
	tr.resultado = {}; ms.perseguicao.forcar = -1; ms.vencidos = {}; tr.dia = 1

# ------------------------------------------------------------------ provas inteiras, guiadas pelo piloto automatico
## desafio de drift, final contra os quatro e uma prova da taca com cinco carros
func inteiras() -> void:
	p.hora = 23.0; var ms := tr.missoes; ms.perseguicao.forcar = 1
	for d in Missoes.DONOS: ms.vencidos[d.id] = 1
	var h := Missoes.HOLLYWOOD; await _ir(Vector3(h.x, p.mundo.altura(h.x, h.y), h.y))
	for q in ["drift", "rei"]:
		p.carro.reparar(); p.carro.comb = 40; if q == "rei": ms.desafiar_rei()
		else: ms.desafiar(Missoes.DONOS[1], 100, "drift")
		var meta = tr.ativo.get("meta"); var r := await _corre(); t.ok("%s ate ao fim" % q, tr.resultado.size() > 0 and tr.resultado.titulo != "Ficaste sem gasolina", "%s em %.0f s, %d voltas a estrada, meta %s, %s" % [tr.resultado.get("titulo"), r[0], r[1], meta, tr.resultado.get("linhas")]); tr.resultado = {}
	ms.perseguicao.forcar = -1; p.hora = 10.0; ev.inscrever("vila"); var m := ev.prova("ci-larvao"); await _ir(m.paragens[0].p); p.carro.reparar(); p.carro.comb = 40; tr.aceitar(); t.ok("na taca correm os quatro", v.rivais.size() == 4); await _corre(); t.ok("prova da taca contou", ev.atual.get("etapa") == 1, "%s %s" % [tr.resultado.get("linhas"), ev.tabela()]); tr.resultado = {}; ev.sair(); ms.vencidos = {}
func _corre() -> Array:
	var c: Carro = p.carro; var prc := CarroIA.medir(tr.ativo.percurso, 6.2, PackedFloat32Array([55.0]), 5.0); var s := 0.0; var n := 0; var pr := 0; var rep := 0; c.alvo_trav = 0
	while tr.ativo.size() and n < 120 * 500:
		await t.passos(1); n += 1
		if tr.fase != "prova": continue
		s = t._piloto(c, prc, s, sqrt(c.d.aderencia / 1.04) * .98); pr = pr + 1 if absf(c.vel) < 1 else 0
		if v.falhou < -5.9 or pr > 300: pr = 0; rep += 1; c.linear_velocity = Vector3.ZERO; p._repor_estrada(); s = minf(s, v.pc_s[v.prox])
	return [n / 120.0, rep]

# ------------------------------------------------------------------ imagens
func _foto(n: String) -> void:
	var w: Mundo = p.mundo; w.actualizar(p.carro.global_position, true)
	while w.pedidos.size(): await t.get_tree().process_frame; w.actualizar(p.carro.global_position, true)
	for k in 3: w.actualizar(p.carro.global_position, true)
	t.get_viewport().disable_3d = false
	for k in 5: await t.get_tree().process_frame
	await RenderingServer.frame_post_draw; t.get_viewport().get_texture().get_image().save_jpg("/tmp/ev_%s.jpg" % n, .9); t.get_viewport().disable_3d = true; print("   imagem ", n)
func _conduz(m: Dictionary, segundos: float) -> void:
	var c: Carro = p.carro; await _ir(m.paragens[0].p); tr.aceitar(); await t.passos(2); c.alvo_trav = 0; var prc := CarroIA.medir(m.percurso, 6.2, PackedFloat32Array([55.0]), 5.0); var s := 0.0
	while tr.ativo.size() and (v.fase != "prova" or v.t_cor < segundos):
		await t.passos(1)
		if v.fase == "prova": s = t._piloto(c, prc, s, .85)
func img_rali() -> void:
	p.hora = 16.0; p.espaco = 9; var m := ev.prova("rali-4"); await _conduz(m, 34.0); Fantasma.gravar(9, m.id, {carro = p.gar.atual, tempo = 200.0, passagens = PackedFloat32Array([11.0]), passos = v.grava.duplicate()}); tr.recordes[m.id] = 200.0; tr.desistir()
	await _conduz(m, 21.0); v.set_process(false); v.fant.por(v.t_cor + .9, p.carro.global_position); await _foto("rali"); tr.desistir(); DirAccess.remove_absolute(Fantasma.ficheiro(9, m.id))
func img_noite() -> void:
	p.hora = 22.0; p.carro.luz = 1; var m := ev.prova("ar-lobao"); await _ir(m.paragens[0].p); tr.aceitar()
	while v.fase != "luzes": await t.passos(1)
	p.carro.alvo_trav = 1; await t.passos(60); v.cont = 99; await _foto("arranque"); tr.desistir(); await _conduz(ev.prova("el-lobao"), 12.0); await _foto("elimina"); tr.desistir()
func img_menus() -> void:
	p.hora = 22.0; tr.dinheiro = 2400; await _ir(tr.missoes.lista.filter(func(q): return q.t == "encontro")[0].paragens[0].p); await t.passos(60); p.abrir_conversa("encontro"); await _foto("encontro"); p.menus.voltar()
	p.hora = 10.0; ev.inscrever("terra"); ev.atual.etapa = 1; ev.atual.pontos = {"Tu": 7, "Nelo": 10, "Sandra": 3, "Zé Pedro": 5, "Tó Mané": 1}; p.abrir_mapa(true); p.mapa._escolher(ev.ficha(Eventos.taca("terra")), true); p.mapa.zoom = .5; await _foto("mapa"); p.jogar()
func img_circuito() -> void: p.hora = 11.0; await _conduz(ev.prova("ci-giao"), 9.0); await _foto("circuito"); tr.desistir()
## quanto custa a rede das provas no carregamento, com a zona da 0.15 e com a de agora
func rede() -> void:
	for z in [Rect2(-3560, -1800, 3300, 3700), Rect2(-3560, -2400, 4560, 4300)]:
		var t0 := Time.get_ticks_msec(); var rd := Rede.new(); rd.preparar(p.mundo.estradas, p.mundo.grelha_estr, z); print("   rede ", z, ": ", Time.get_ticks_msec() - t0, " ms")
