extends RefCounted
## Oficinas, stands, garagens e bombas. --teste=locais procura [id,x,z,raio ...]|...
var t; var p; var tr: Trabalhos; var alpendre := false; var bomba := false; var simples := false; var folga := 0.0; var casa := false      # casa: procura tambem espaco para a garagem a frente do carro
func correr(teste, op) -> void:
	t = teste; p = t.principal; tr = p.trab; p.jogar(); p.transito.ligar(false); tr.encomendas.abrir_todas()
	if op.size() and op[0] == "procura": await _procura(op.slice(1)); return
	if op.size() and op[0] == "imagens": await foto_de(Array(op).slice(1)); return
	for k in (["lista", "bombas", "oficinas", "stands", "pinturas", "clandestinas", "marzido"] if op.is_empty() else Array(op)): print("-- ", k); await call(k)
## a que distancia do alcatrao mais proximo fica o ponto (negativo = em cima dele)
func _da_rua(q: Vector3) -> float:
	var m: Mundo = p.mundo; var c := Vector2i(floori(q.x / 64.0), floori(q.z / 64.0)); var v := Vector2(q.x, q.z); var r := 99.0
	for x in range(-1, 2): for z in range(-1, 2): for e in m.grelha_estr.get(c + Vector2i(x, z), []):
		var s: Dictionary = m.estradas[e[0]]; var a: Array = s.p[e[1]]; var b: Array = s.p[e[1] + 1]
		if absf(a[1] - q.y) < 7: r = minf(r, Geometry2D.get_closest_point_to_segment(v, Vector2(a[0], a[2]), Vector2(b[0], b[2])).distance_to(v) - float(s.w) * .5)
	return r
func _toca(tf: Transform3D, tam: Vector3) -> Array:
	var s := PhysicsShapeQueryParameters3D.new(); var f := BoxShape3D.new(); f.size = tam; s.shape = f; s.transform = tf; s.exclude = [p.carro.get_rid()] + (p.locais.get_children().map(func(x): return x.get_rid()) if not casa and not bomba else []); s.collision_mask = 2; return p.get_world_3d().direct_space_state.intersect_shape(s, 4)
## desnivel do chao debaixo do carro
func _plano(q: Vector3, b: Basis) -> float:
	var a := []
	for k in [Vector3(1, 0, 2.2), Vector3(-1, 0, 2.2), Vector3(1, 0, -2.2), Vector3(-1, 0, -2.2)]: var w: Vector3 = q + b * k; a.append(p.mundo.altura(w.x, w.z))
	return maxf(maxf(absf(a[0] - a[1]), absf(a[2] - a[3])) * 2, absf(a[0] + a[1] - a[2] - a[3]) / 2)
## avalia um lugar: {} se nao serve. Tem de estar livre, quase plano, fora do alcatrao e com caminho aberto ate a rua
func avaliar(x: float, z: float, r: float) -> Dictionary:
	var m: Mundo = p.mundo; var q := Vector3(x, m.altura(x, z), z); var b := Basis(Vector3.UP, r); var pl := _plano(q, b)
	if pl > .7 - folga * .4 or _da_rua(q + b * Vector3(0, 0, 2.3)) < .5 or _da_rua(q + b * Vector3(0, 0, -2.3)) < .5 or _da_rua(q) < .9 + folga: return _nao(1)
	if _toca(Transform3D(b, q + Vector3(0, 1.3, 0)), Vector3(2.9 + folga, 1.7, 5.6 + folga)).size(): return _nao(2)
	if casa and (_toca(Transform3D(b, q + b * Vector3(0, 1.7, -6.0)), Vector3(4.8, 2.4, 6.0)).size() or _da_rua(q + b * Vector3(0, 0, -6.0)) < 3.5 or _plano(q + b * Vector3(0, 0, -6.0), b) > .8): return _nao(3)
	var ceu := PhysicsRayQueryParameters3D.create(q + Vector3(0, 14, 0), q + Vector3(0, 6.5, 0), 2); ceu.hit_from_inside = true
	if p.get_world_3d().direct_space_state.intersect_ray(ceu).size(): return _nao(4)      # debaixo de um telhado
	ceu.from.y = q.y + 6.5; ceu.to.y = q.y + 2.2
	if not alpendre and p.get_world_3d().direct_space_state.intersect_ray(ceu).size(): return _nao(5)
	if bomba and (_toca(Transform3D(b, q + b * Vector3(2.35, 1.5, 0)), Vector3(1.7, 2.2, 4.6) if not simples else Vector3(1.3, 2.0, 2.2)).size() or not simples and _toca(Transform3D(b, q + b * Vector3(1.3, 4.6, 0)), Vector3(6, 1.2, 6.6)).size() or _da_rua(q + b * Vector3(2.9, 0, 0)) < (.2 if simples else 1.2) or absf(m.altura(q.x, q.z) - m.altura((q + b * Vector3(2.4, 0, 0)).x, (q + b * Vector3(2.4, 0, 0)).z)) > .3): return _nao(6)
	var e := m.estrada_proxima(q, 45.0)
	if e.is_empty() or m.estradas[e.i].c in ["track", "path", "footway", "steps"]: return _nao(7)
	var u: Vector3 = e.p - q; var L := Vector2(u.x, u.z).length(); u = u.normalized()
	if casa and (b * Vector3.BACK).dot(Vector3(u.x, 0, u.z)) < .7: return _nao(8)      # o carro entra de frente para o portao: a rua fica atras
	var bu := Basis(Vector3.UP, atan2(-u.x, -u.z)); var ant := q.y; var d := 1.0
	while d < L:
		var w := q + u * d; w.y = m.altura(w.x, w.z)
		if absf(w.y - ant) > .22 - folga * .1 or _toca(Transform3D(bu, w + Vector3(0, 1.4, 0)), Vector3(2.7 + folga, 1.7, 1.2)).size(): return _nao(9)
		ant = w.y; d += 1.0
	return {x = snappedf(x, .1), z = snappedf(z, .1), r = snappedf(wrapf(r, -PI, PI), .001), plano = snappedf(pl, .01), rua = m.estradas[e.i].n, L = snappedf(L, .1), borda = snappedf(_da_rua(q), .1), sup = m.superficie(q.x, q.z) if m.has_method("superficie") else -1}
var porque := 0      # em que regra o ultimo lugar avaliado falhou
func _nao(k: int) -> Dictionary: porque = k; return {}
func _procura(op) -> void:
	folga = .3      # quem procura quer margem; a lista so confirma
	for o in op:
		var a: PackedStringArray = o.split(","); var X := float(a[1]); var Z := float(a[2]); var R := float(a[3]); await _pronto(Vector3(X, p.mundo.altura(X, Z), Z)); var l := []; var x := -R; casa = a.size() > 4 and a[4] == "g"; bomba = a.size() > 4 and a[4] in ["b", "s"]; simples = a.size() > 4 and a[4] == "s"; alpendre = a.size() > 4 and a[4] == "a"
		while x <= R:
			var z := -R
			while z <= R:
				if x * x + z * z <= R * R:
					var e: Dictionary = p.mundo.estrada_proxima(Vector3(X + x, p.mundo.altura(X + x, Z + z), Z + z), 45.0)
					if e.size():
						var an := atan2(-e.dir.x, -e.dir.z)
						for k in 4: var v := avaliar(X + x, Z + z, an + k * PI / 2); if v.size(): v.nota = Vector2(x, z).length() + v.plano * 12 + v.L * (2.5 if casa else .4) + (0 if k % 2 else 2); l.append(v)
				z += 1.5
			x += 1.5
		l.sort_custom(func(u, w): return u.nota < w.nota); print("   == ", a[0], " ", l.size()); var fora := []; var bons := 0
		for v in l.slice(0, 400):      # segunda volta com o carro perto: so entao os troncos das arvores tem colisao
			if fora.any(func(f): return Vector2(f.x - v.x, f.z - v.z).length() < 4): continue
			var q := Vector3(v.x, p.mundo.altura(v.x, v.z), v.z); fora.append(v); await _ir(q, v.r)
			if avaliar(v.x, v.z, v.r).is_empty() or (tr.provas + tr.missoes.lista).any(func(x): return x.paragens[0].p.distance_to(q) < 24): continue
			bons += 1; print("   ", v)
			if bons > 2 or fora.size() > 90: break

func _ir(q: Vector3, r := 0.0) -> void:
	await t._carregado(q); p.carro.alvo_acel = 0; p.carro.alvo_trav = 1; p.carro.repor(q + Vector3(0, .35, 0), r); await t.passos(90)
## muros e casas so tem colisao depois de carregados com o carro ali: medir antes disso da "livre" onde ha uma parede
func _pronto(q: Vector3) -> void:
	await _ir(q); var n := 0
	while p.mundo.pedidos.size() and n < 4000: await t.get_tree().process_frame; p.mundo.actualizar(q, true); n += 1
	await t.passos(10)
func _botao(tx: String) -> Button:
	var b: Array = p.menus.coluna.find_children("*", "Button", true, false).filter(func(x): return x.text.contains(tx)); return b[0] if b.size() else null
func _textos() -> String: return " | ".join(PackedStringArray(p.menus.coluna.find_children("*", "Button", true, false).map(func(x): return x.text.replace("\n", " "))))
## todos os lugares: livres, planos, fora do alcatrao, com caminho ate a rua, e longe das partidas das provas
func lista() -> void:
	var do_mapa: Array = p.mundo.info.get("locais_jogo", []).map(func(x): return x.id)      # nestes a entrada nao e a direito: quem a conduz e o teste 'sitios 20' a '26'
	for m in tr.servicos + tr.missoes.garagens + tr.lojas:
		var q: Vector3 = m.paragens[0].p; await _pronto(q); casa = false; alpendre = m.t == "posto"; var v := avaliar(q.x, q.z, m.r); var tocam := _toca(Transform3D(Basis(Vector3.UP, m.r), q + Vector3(0, 1.3, 0)), Vector3(2.4, 1.7, 5.0)); t.ok("%s: livre e com entrada" % m.id, v.size() > 0 or porque == 9 and m.id in do_mapa, v if v.size() else "regra %d, desnivel %.2f, a %.1f m do alcatrao, toca %s" % [porque, _plano(q, Basis(Vector3.UP, m.r)), _da_rua(q), tocam.map(func(x): return x.collider.get_class())])
		var e: Array = (tr.provas + tr.missoes.lista).filter(func(x): return x.paragens[0].p.distance_to(q) < 15).map(func(x): return x.titulo); t.ok("%s: sem partidas em cima" % m.id, e.is_empty(), e)
		await _ir(q, m.r); t.ok("%s: o carro fica parado e direito" % m.id, p.carro.linear_velocity.length() < .4 and p.carro.global_transform.basis.y.y > .97 and p.carro.global_position.distance_to(q) < 1.5, "%.2f m/s, %.2f m" % [p.carro.linear_velocity.length(), p.carro.global_position.distance_to(q)])
	var ids := []; for s in Locais.STANDS: ids.append_array(s.carros)
	t.ok("cada carro vende-se num so stand", Garagem.CARROS.all(func(c): return ids.count(c.id) == (0 if c.id in [Garagem.INICIAL, Garagem.MOTA, "xf17"] else 1)) and ids.size() == Garagem.CARROS.size() - 3)
	var fz := []; for o in Locais.OFICINAS: fz.append_array(o.get("faz", []))
	t.ok("cada coisa faz-se em duas oficinas", ["motor", "travoes", "suspensao", "pneus", "jantes", "pintura", "pecas", "vidros", "centralina", "nitro", "detetor"].all(func(k): return fz.count(k) == 2) and fz.size() == 22)
func bombas() -> void:
	var c: Carro = p.carro; tr.dinheiro = 500; tr.divida = 0
	for m in tr.servicos.filter(func(x): return x.t == "posto"):
		await _ir(m.paragens[0].p, m.r); c = p.carro; c.comb = 20; var d := tr.dinheiro; tr.aceitar(); t.ok("abastece em " + m.titulo, c.comb > c.d.deposito - .1 and tr.dinheiro < d, "%d €" % (d - tr.dinheiro)); tr.dinheiro = 500
	var po: Dictionary = tr.servicos.filter(func(x): return x.id == "po_giao")[0]; var e: Dictionary = p.mundo.estrada_proxima(po.paragens[0].p + Vector3(40, 0, 60), 60); await _ir(e.p); c.comb = 20; t.ok("na estrada nao ha gasolina", tr.perto().get("t") != "posto")
	c.comb = c.d.deposito * .16; tr._res = 2; tr.passo(.01); t.ok("sem aviso acima da reserva", tr._res == 2); c.comb = c.d.deposito * .1; tr.passo(.01); t.ok("avisa na reserva", tr._res == 1 and p.aviso.text.contains("reserva"), p.aviso.text)
	c.comb = 0; tr.passo(.01); t.ok("avisa quando acaba", p.aviso.text.contains("Ficaste sem gasolina")); var m := tr.perto(); t.ok("oferece o reboque", m.get("reboque", false) and m.preco >= 40, "%s, %d €, %.0f m" % [m.bomba.titulo, m.preco, m.dist]); var d0 := tr.dinheiro; await tr.aceitar(); await _salto(); t.ok("reboque leva as bombas e cobra", p.carro.global_position.distance_to(m.bomba.paragens[0].p) < 3 and tr.dinheiro == d0 - m.preco and p.jogando, p.aviso.text); tr.aceitar(); t.ok("e depois abastece", p.carro.comb > p.carro.d.deposito - .1)
	tr.dinheiro = 7; await _ir(e.p); p.carro.comb = 0; m = tr.perto(); await tr.aceitar(); await _salto(); var dv := tr.divida; t.ok("sem dinheiro fica fiado, com 10 litros", tr.dinheiro == 0 and p.carro.comb >= 9.99 and dv == m.preco + ceili(10 * Trabalhos.LITRO) - 7, "deve %d €" % dv)
	var l := tr._ganhar(40, 0, "x"); t.ok("metade do pagamento abate a divida", tr.dinheiro == 20 and tr.divida == dv - 20 and l.size() == 1, l); var g: Dictionary = JSON.parse_string(JSON.stringify(tr.guardar())); tr.divida = 0; tr.ler(g); t.ok("a divida fica gravada", tr.divida == dv - 20); tr._ganhar(1000, 0, "x"); t.ok("a divida acaba", tr.divida == 0 and tr.dinheiro == 1000 + 20 - (dv - 20), tr.dinheiro)
	p.hora = 10.0; var tb: Dictionary = tr.turnos.oferta("taxi"); await _ir(tb.paragens[0].p); tr.aceitar(); t.ok("trabalho em curso", tr.ativo.size() > 0); p.carro.repor(p.carro.global_position + Vector3(0, .1, 0), 0); await t.passos(30); p.carro.comb = 0; var r0 := tr.resta; m = tr.perto(); await tr.aceitar(); await _salto(); t.ok("num trabalho o reboque funciona e o tempo conta", tr.ativo.size() > 0 and p.jogando and r0 - tr.resta > 60, "%.0f s" % (r0 - tr.resta)); p.carro.comb = 20; tr.aceitar(); t.ok("num trabalho pode-se abastecer", p.carro.comb > 40 and tr.ativo.size() > 0); tr.desistir()
	var pv: Dictionary = tr.provas.filter(func(x): return x.t == "contra")[0]; await _ir(pv.paragens[0].p); tr.aceitar(); p.carro.comb = 0; t.ok("numa prova nao ha reboque", tr.fase != "" and tr.perto().is_empty()); tr.desistir(); p.carro.comb = 30
func _salto() -> void:
	while p.a_saltar: await t.get_tree().process_frame
	await t.passos(60)
func oficinas() -> void:
	tr.dinheiro = 90000; p.gar.xp = 99999; p.gar.meus = {vale = p.gar._novo(), clio = p.gar._novo()}; p.gar.atual = "vale"; p.atualizar_carro(); p.pausa(); t.ok("a garagem saiu do menu de pausa", _botao("Garagem") == null and not _textos().contains("epósito"), _textos()); p.jogar()
	var tem := {of_vm = ["Azul Atlântico", "Peças"], pj_jaimito = ["Pneus", "Jantes"], of_lobao = ["Azul Atlântico", "Peças"], of_larvao = ["Centralina", "Nitro", "Detetor", "Vidros"], of_fonte = ["Motor", "Travões", "Suspensão", "Centralina", "Nitro", "Detetor", "Vidros"], of_giao = ["Pneus", "Jantes"], of_fornos = ["Motor", "Travões", "Suspensão"]}; var todos := ["Travões", "Suspensão", "Motor", "Azul Atlântico", "Nitro", "Centralina", "Jantes"]
	for m in tr.servicos.filter(func(x): return x.t == "oficina" and x.f.has("faz")):
		await _ir(m.paragens[0].p, m.r); p.carro.dano = .1; tr.aceitar(); await t.passos(2); var tx := _textos(); t.ok("%s faz o que diz" % m.titulo, p.menus.montra() and tem[m.id].all(func(k): return tx.contains(k)) and not todos.any(func(k): return tx.contains(k) and not k in tem[m.id]), tx); var d := tr.dinheiro; var b := _botao("Reparar danos"); if b: b.pressed.emit()
		t.ok("e repara a pagar", p.carro.dano == 0 and tr.dinheiro < d and _botao("Reparar danos") == null, "%d €" % (d - tr.dinheiro)); p.menus.voltar(); t.ok("sair volta ao jogo", p.jogando)
	var s: Dictionary = tr.servicos.filter(func(x): return x.id == "rep_industrial")[0]; await _ir(s.paragens[0].p, s.r); t.ok("oficina simples sem danos nao oferece nada", tr.perto().is_empty()); p.carro.dano = .1; var d1 := tr.dinheiro; tr.aceitar(); t.ok("oficina simples repara logo", p.jogando and p.carro.dano == 0 and tr.dinheiro == d1 - 180, d1 - tr.dinheiro)
## ver uma cor nao a compra; as pagas ficam no carro e na gravacao
func pinturas() -> void:
	var g: Garagem = p.gar; tr.dinheiro = 1000; g.xp = 0; g.meus = {vale = g._novo(), clio = g._novo()}; g.atual = "vale"; p.atualizar_carro(); var of: Dictionary = tr.servicos.filter(func(x): return x.id == "of_vm")[0]; await _ir(of.paragens[0].p, of.r); tr.aceitar(); await t.passos(2)
	var tinta := func() -> Color: return p.carro.mats.pintura.albedo_color
	_botao("Laranja fogo").pressed.emit(); t.ok("a cor ve-se antes de comprar", tinta.call() == Garagem.CORES[7][1] and g.cor() == Garagem.CORES[0][1] and tr.dinheiro == 1000 and _botao("Comprar e pintar por") != null, _textos())
	p.menus.voltar(); t.ok("sair sem pagar repoe a cor", tinta.call() == Garagem.CORES[0][1]); await t.passos(5); tr.aceitar(); await t.passos(2)
	_botao("Laranja fogo").pressed.emit(); _botao("Comprar e pintar por").pressed.emit(); t.ok("comprar pinta e cobra", g.meu().cor == 7 and tr.dinheiro == 750 and tinta.call() == Garagem.CORES[7][1], tr.dinheiro)
	_botao("Violeta noite").pressed.emit(); _botao("Comprar e pintar por").pressed.emit(); t.ok("a segunda tambem se paga", g.meu().cor == 10 and tr.dinheiro == 350, tr.dinheiro)
	t.ok("a primeira continua tua", _botao("Laranja fogo").text.contains("tua"), _botao("Laranja fogo").text); _botao("Laranja fogo").pressed.emit(); _botao("Pintar").pressed.emit(); t.ok("voltar a uma cor paga e de graca", g.meu().cor == 7 and tr.dinheiro == 350, tr.dinheiro)
	tr.dinheiro = 10; _botao("Bronze").pressed.emit(); t.ok("sem dinheiro da para ver mas nao para comprar", tinta.call() == Garagem.CORES[11][1] and _botao("Comprar e pintar por").disabled); var h := Garagem.new(); h.ler(JSON.parse_string(JSON.stringify(g.guardar()))); t.ok("as pinturas ficam gravadas", h.meus.vale.cores == [7, 10] and h.meus.clio.cores == [], h.meus.vale.cores); p.menus.voltar()
func _embala(nivel: int, pede: bool) -> float:
	p.gar.meu().nitro = nivel; p.atualizar_carro(); var c: Carro = p.carro; c.auto = true; c.garrafa = 1; c.repor(Vector3(0, 500.1, 1900), 0); await t.passos(240); c.alvo_trav = 0; c.alvo_acel = 1; var n := 0
	while c.vel < 27.8 and n < 4000: c.pede_nitro = pede and c.vel > 11 and c.garrafa > 0; await t.passos(1); n += 1
	return n / 120.0
## o que se monta no Larvao: nitro, centralina, detetor e vidros
func clandestinas() -> void:
	var g: Garagem = p.gar; g.meus = {vale = g._novo()}; g.atual = "vale"; g.xp = 99999
	var ra = p.policia.radares[0]; var longe := []; for dt in [0, 1]:
		g.meu().detetor = dt; p.atualizar_carro(); p.policia.folga = 0; ra.ant = INF; var k: Carro = p.carro; var q: Vector3 = ra.p - ra.dir * 400; k.repor(q, atan2(-ra.dir.x, -ra.dir.z)); await t.passos(3); k.linear_velocity = ra.dir * 12; p.policia.passo(.01); longe.append(p.policia.perto.get("d", 0.0))
	t.ok("so o detetor avisa a 400 m", longe[0] == 0 and longe[1] > 380, longe)
	var m: Mundo = p.mundo; m.alt.fill(500.0); m.sup.fill(1); m.process_mode = Node.PROCESS_MODE_DISABLED
	for x in m.blocos.values(): if x.perto: m._perto(x, false)
	var s := await _embala(0, true); var a := await _embala(3, false); var b := await _embala(3, true); t.ok("sem garrafa a tecla nao faz nada", absf(s - a) < .15, "%.2f e %.2f s" % [s, a]); t.ok("o nitro acelera mais", b < a * .92, "0 a 100 em %.1f s, com nitro %.1f s" % [a, b])
	var c: Carro = p.carro; t.ok("a garrafa gasta-se", c.garrafa < .8, c.garrafa); c.pede_nitro = false; var ga := c.garrafa; await t.passos(600); t.ok("e volta a encher", c.garrafa > ga + .05 and c.empurra == 0, c.garrafa)
	c.repor(Vector3(0, 500.1, 1900), 0); c.garrafa = 1; await t.passos(120); t.manda = false; Input.action_press("acel"); await t.passos(400); Input.action_press("nitro"); await t.passos(60); var em := c.empurra; Input.action_release("nitro"); await t.passos(60); t.ok("a tecla liga e desliga o nitro a conduzir", em > .3 and c.empurra == 0, "%.2f, %.0f km/h" % [em, c.vel * 3.6]); Input.action_release("acel"); t.manda = true
	var d0 := Garagem.dados("vale"); var d3 := Garagem.dados("vale", {centralina = 3}); var r0 := Garagem.resumo(d0); var r3 := Garagem.resumo(d3); t.ok("a centralina da forca e gasta mais", r3.cv > r0.cv * 1.12 and d3.gasta > 1.3, "%.0f para %.0f cv" % [r0.cv, r3.cv])
func stands() -> void:
	tr.dinheiro = 90000; p.gar.xp = 99999; p.gar.meus = {vale = p.gar._novo(), clio = p.gar._novo()}; p.gar.garagens = []; p.gar.base = 3; p.gar.atual = "vale"; p.atualizar_carro()
	var ca: Dictionary = tr.missoes.garagens[0]; await _ir(ca.paragens[0].p, ca.r); var c: Carro = p.carro; c.comb = c.d.deposito * .5; c.dano = .2; tr.aceitar(); await t.passos(2); t.ok("garagem inicial aberta a todos, so com os meus carros", p.menus.montra() and _botao("Mercedes A180") != null and _botao("Clio") != null and _botao("Punto") == null, _textos())
	p.menus._ver_carro("clio"); await t.passos(5); t.ok("troca de carro, cada um com o seu deposito e danos", p.gar.atual == "clio" and p.carro.dano == 0 and p.carro.comb > p.carro.d.deposito * .99); p.menus._ver_carro("vale"); await t.passos(5); t.ok("e volta como estava", absf(p.carro.comb / p.carro.d.deposito - .5) < .01 and absf(p.carro.dano - .2) < .001); p.menus.voltar()
	var ids := []
	for m in tr.servicos.filter(func(x): return x.t == "stand"):
		await _ir(m.paragens[0].p, m.r); tr.aceitar(); await t.passos(2); ids.append(p.menus.coluna.find_children("*", "Button", true, false).size()); p.menus._ver_carro(m.f.carros[1]); await t.passos(5); t.ok("%s mostra o carro" % m.titulo, _botao("Comprar por") != null, _textos()); var n: int = p.gar.meus.size(); var d := tr.dinheiro; p.menus._comprar(m.f.carros[1]); await t.passos(5)
		if n < 3: t.ok("compra o carro e sai com ele, cheio e sem danos", p.gar.atual == m.f.carros[1] and tr.dinheiro < d and p.carro.dano == 0 and p.carro.comb > p.carro.d.deposito * .99, p.gar.atual)
		else: t.ok("sem lugar nao compra", p.gar.meus.size() == n and tr.dinheiro == d, p.gar.razao)
		p.menus.voltar(); await t.passos(5); t.ok("sair do stand com um carro meu", p.gar.meus.has(p.gar.atual) and p.jogando)
	t.ok("o carro que ficou guarda o seu estado", absf(p.gar.meus.vale.uso[1] - .2) < .001, p.gar.meus.vale.uso); var h := Garagem.new(); h.ler(JSON.parse_string(JSON.stringify(p.gar.guardar()))); t.ok("e fica gravado", absf(h.meus.vale.uso[1] - .2) < .001 and h.garagens.is_empty() and h.tem_garagem("casa"))
func _foto(n: String) -> void:
	for k in 4: await t.passos(6); p.mundo.actualizar(p.carro.global_position, true)
	RenderingServer.render_loop_enabled = true
	for k in 6: await t.get_tree().process_frame
	await RenderingServer.frame_post_draw; RenderingServer.render_loop_enabled = false; t.get_viewport().get_texture().get_image().save_jpg("/tmp/loc_%s.jpg" % n, .9); print("   imagem ", n)
## imagens id ...: cada sitio visto de fora e depois com o menu aberto; 'mapa' e 'sem' (sem gasolina)
func foto_de(ids: Array) -> void:
	p.hora = 11.0; tr.dinheiro = 12500; p.gar.xp = 1100; p.gar.meus = {vale = p.gar._novo(), clio = p.gar._novo()}; p.gar.garagens = ["vm"]; p.gar.atual = "vale"; p.atualizar_carro(); p.hud.visible = true
	for i in ids:
		if i == "mapa": p.abrir_mapa(true); p.mapa.zoom = .22; p.mapa.centro = Vector2(-900, 900); await _foto("mapa"); p.jogar(); continue
		if i == "nitro": p.gar.meu().nitro = 3; p.atualizar_carro(); await _ir(p.mundo.estrada_proxima(Vector3(-1740, 80, 330), 60).p); p.carro.garrafa = .6; await _foto("nitro"); p.gar.meu().nitro = 0; p.atualizar_carro(); continue
		if i == "sem": await _ir(p.mundo.estrada_proxima(Vector3(-1740, 80, 330), 60).p); p.carro.comb = 0; await _foto("sem"); p.carro.comb = 30; continue
		for m in tr.servicos + tr.missoes.garagens:
			if m.id != i: continue
			p.gar.garagens = ["vm", "fagilde", "giao"]; await _ir(m.paragens[0].p, m.r); p.carro.dano = .1; p.carro.comb = 22; p._cam(0, true); p.cam.orb = Vector2(.7, .12); p.cam.orb_t = 99; await _foto(i + "_fora")
			if m.t != "posto": tr.aceitar(); await t.passos(2); if i == "of_vm": _botao("Laranja fogo").pressed.emit()
			if m.t != "posto": await _foto(i + "_menu"); p.menus.voltar()
## com ecra e AQUECE=1: ver pela primeira vez a garagem e as bombas nao pode obrigar a placa a preparar materiais
func preparados() -> void:
	p.hora = 11.0; p.set_process(false); var maus := 0
	for no in [p.locais.get_child(0), p.locais.get_child(4), p.locais.get_child(5)]:
		p.locais.visible = false; RenderingServer.render_loop_enabled = false; await _ir(no.global_position + no.global_transform.basis.z * 9, no.rotation.y); p.cam.global_position = no.global_position + no.global_transform.basis * Vector3(3, 2.4, 8); p.cam.look_at(no.global_position + Vector3.UP); RenderingServer.render_loop_enabled = true
		for i in 5: await t.get_tree().process_frame
		var a: Array = t._prep(); p.locais.visible = true
		for i in 4: await t.get_tree().process_frame
		var b: Array = t._prep(); print("   preparou ", range(5).map(func(i): return b[i] - a[i])); maus += b[3] - a[3]
	t.ok("garagens e bombas sem nada por preparar", maus == 0, maus)
## Casa 37 da Rua do Marzido: entra pelo portao, desce a rampa, da a volta no patio e volta a subir, com o carro mais baixo, com um carro normal e com a mota. Sem bater, sem raspar por baixo e sem solavancos
const M37_O := Vector2(-1792.4, -701.04); const M37_A := Vector2(.5628, -.8266); const M37_F := Vector2(-.8266, -.5628)
func _m37(f: float, a: float) -> Vector3: var q := M37_O + M37_F * f + M37_A * a; return Vector3(q.x, p.mundo.altura(q.x, q.y), q.y)
func _folga_baixo() -> float:      # distancia do fundo da carrocaria ao chao, em pontos entre as rodas e nas pontas
	var c: Carro = p.carro; var r := 9.0; var y := 9.0; var l := 0.0
	for q in c.d.caixas: y = minf(y, float(q[1]) - float(q[4]) / 2); l = maxf(l, absf(float(q[2])) + float(q[5]) / 2)
	for x in ([-.12, 0.0, .12] if c.mota else [-.7, 0.0, .7]): for k in 9: var w: Vector3 = c.global_transform * Vector3(x, y, lerpf(-l, l, k / 8.0)); r = minf(r, w.y - p.mundo.altura(w.x, w.z))
	return r
func _segue37(pts: Array, v: float, fim: float) -> bool:
	var c: Carro = p.carro; var r := PackedVector3Array(); for q in pts: r.append(_m37(q[0], q[1]))
	var prc := CarroIA.medir(r, 1.0, PackedFloat32Array([v]), 2.0); var s := 0.0; var n := 0
	while s < prc.acum[-1] - fim and n < 3600: s = t._piloto(c, prc, s, 1.0); await _passo37(); n += 1
	c.alvo_acel = 0; c.alvo_trav = 1
	for i in 120: await _passo37()
	return n < 3600
var m37 := {}
func _passo37() -> void:
	await t.passos(1); m37.folga = minf(m37.folga, _folga_baixo()); m37.salto = maxf(m37.salto, absf(p.carro.acel_g.y)); m37.toca += int(p.carro.get_colliding_bodies().size() > 0)
func marzido() -> void:
	var baixo := ""; var menor := 9.0
	for i in Garagem.CARROS.size():       # o mais baixo de todos, com a suspensao no maximo
		var id: String = Garagem.CARROS[i].id; p.gar.meus[id] = p.gar.meus.get(id, p.gar.meus[p.gar.atual].duplicate(true)); p.gar.meus[id].suspensao = 3; p.gar.atual = id; p._trocar_carro(); await _ir(_m37(24, 9), atan2(-M37_A.x, -M37_A.y)); var g := _folga_baixo()
		if g < menor: menor = g; baixo = id
	print("   mais baixo: ", baixo, " %.3f m" % menor)
	for id in [baixo, "serie1", "ktm"]:
		p.gar.atual = id; p._trocar_carro(); var c: Carro = p.carro; c.auto = true; await _pronto(_m37(2, 1.5)); await _ir(_m37(-1.5, 1.45), atan2(-M37_F.x, -M37_F.y)); c.dano = 0; m37 = {folga = 9.0, salto = 0.0, toca = 0}
		t.olha = 2.5; var desce := await _segue37([[-1.5, 1.45], [6, 1.45], [12, 1.4], [18, 1.4], [21.5, 1.7], [23.4, 3.6], [24.2, 7], [24.3, 11], [24.3, 14]], 3.0, .6); t.ok("marzido, " + id + ": desce a rampa ate ao patio", desce, _onde37())
		# inversao de marcha: em frente a virar para a casa e para tras a virar para o outro lado, ate apontar para a rampa
		var man := 0; var alvo := Vector3(-M37_A.x, 0, -M37_A.y); c.auto = false
		while man < 8 and -c.global_basis.z.dot(alvo) < .93:
			var fr := man % 2 == 0; c.mudar(1 if fr else -1); c.alvo_trav = 0; var n := 0; var preso := 0
			while n < 1200 and preso < 40 and -c.global_basis.z.dot(alvo) < .93:
				var o := _onde37(); var nariz := c.global_position + c.global_basis * Vector3(0, 0, -2.5 if fr else 2.5); var q := Vector2(nariz.x, nariz.z) - M37_O
				if q.dot(M37_F) < 18.9 or q.dot(M37_F) > 26.0 or q.dot(M37_A) > 20.2 or o.y < 1: break
				c.guiar(1 if fr else -1, 1 / 120.0, false); c.alvo_acel = clampf((1.3 - absf(c.vel)) * .6, 0, .5); await _passo37(); n += 1; preso = preso + 1 if n > 120 and absf(c.vel) < .05 else 0
			c.alvo_acel = 0; c.alvo_trav = 1; man += 1
			for i in 100: await _passo37()
		t.ok("marzido, " + id + ": da a volta no patio", -c.global_basis.z.dot(alvo) >= .93, "%d manobras, em %s" % [man, _onde37()]); c.mudar(1); c.auto = true; c.alvo_trav = 0; await t.passos(60)
		var o := _onde37(); var sobe := await _segue37([[o.x, o.y], [lerpf(o.x, 23.5, .5), lerpf(o.y, 5.5, .5)], [23.4, 5.0], [21.6, 2.4], [18.5, 1.45], [10, 1.4], [2, 1.45], [-3.5, 1.45]], 3.5, 1.5); t.ok("marzido, " + id + ": volta a subir ate a rua", sobe, _onde37())
		t.ok("marzido, " + id + ": sem bater nem raspar", c.dano == 0 and m37.folga > .02 and m37.salto < 1.2 and m37.toca == 0, "dano %.3f, folga por baixo %.3f m, vertical max %.2f g, %d passos encostado" % [c.dano, m37.folga, m37.salto, m37.toca]); t.olha = 5.0
func _onde37() -> Vector2: var q := Vector2(p.carro.global_position.x, p.carro.global_position.z) - M37_O; return Vector2(snappedf(q.dot(M37_F), .1), snappedf(q.dot(M37_A), .1))
