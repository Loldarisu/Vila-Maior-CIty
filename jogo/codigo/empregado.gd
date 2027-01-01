class_name Empregado extends Senhora
## Quem serve nos outros cafes: a Graca no Ritual e o Fernando Chivinha no Docinho. Serve como a senhora do Jardim Bar (senhora.gd): sai pela porta com a bandeja, pousa o que se pediu, leva os vazios e volta para dentro.
## O Fernando atravessa a faixa da Rua da Igreja ate ao separador; o transito do jogo nao passa ai (menos de 4,8 m de largura).
## Nomes e descricao do dono do projeto, caras inventadas; modelos em tools/build_empregados.py. Aqui o caminho nao esta escrito: procura-se em cada pedido, a volta das mesas, das paredes e do que estiver estacionado.
## porta: (u, o) da folha, largura, altura e soleira a contar do chao do cafe (NAN: 3,42 m abaixo da placa). As medidas sao as de tools/lobao.py (montra) e tools/locais.py (predio)
const GENTE := {
	"Ritual": {n = "A Graça", modelo = "graca", cint = 1.02, omb = Vector3(.158, .372, .008), br1 = .27, br2 = .29, pesc = .485, anca = Vector2(.075, .90), vel = .88, curva = 1.0, passada = 5.2, prato = Color(.03, .03, .035),
		porta = Vector2(1.25, -1.59), larg = 1.12, alto = 2.44, base = .08, cor = Color(.03, .03, .035), falas = {
		cafe = ["Um café. Negro, como deve ser.", "Sem açúcar. A vida já é doce demais.", "Está quente. Como o outro lado, dizem.", "Aqui tem. É a coisa mais clara da casa."],
		fino = ["Um fino. A espuma é o mais claro que aqui servimos.", "Fresco como uma cripta. Saúde.", "Beba devagar. A noite é comprida.", "Aqui tem. Não chore para dentro, que perde o gás."]}},
	"Docinho": {n = "O Fernando", modelo = "fernando", cint = 1.0, omb = Vector3(.205, .455, .008), br1 = .285, br2 = .285, pesc = .55, anca = Vector2(.092, .92), vel = 1.12, curva = 1.08, passada = 4.4, prato = Color(.60, .61, .63),
		porta = Vector2(.075, .05), larg = 1.15, alto = 2.40, base = NAN, cor = Color(.88, .87, .84), falas = {
		cafe = ["Ora viva! Cafezinho do Docinho.", "Aqui está, acabadinho de tirar!", "Cuidado que queima, chefe!", "Um café à Chivinha! Diga lá se não é o melhor."],
		fino = ["Ora cá está ele, fresquinho!", "Um fino à Chivinha, com dois dedos de espuma!", "Saúde, chefe! Se faltar alguma coisa, assobie.", "Atravessei a estrada por si. Não entornei uma gota!"]}}}
const COXA := .42; const GRELHA := .25; const CABE := .26      # passo da procura do caminho e folga a mesas e cadeiras
var g: Dictionary; var onde_serve := ""; var folha: Node3D; var _abre := 0.0; var _y := NAN; var _base := 0.0

func veste(cafe: String) -> Empregado:
	onde_serve = cafe; g = GENTE[cafe]; modelo = g.modelo; cint = g.cint; omb = g.omb; br1 = g.br1; br2 = g.br2; pesc_y = g.pesc; anca = g.anca; vel = g.vel; curva = g.curva; passada = g.passada; prato = g.prato; falas = g.falas; casa = g.porta - Vector2(0, .75); return self
func _pecas() -> Array: return super() if modelo == "graca" else ["saia", "tronco", "cabeca", "braco", "braco", "antebraco", "antebraco", "coxa", "coxa", "canela", "canela"]
## folha de vidro por cima da que o mapa desenha, com o interior escuro por tras. Chamado com o referencial deste cafe (Esplanada._fazer)
func _porta() -> void:
	_base = g.base if not is_nan(g.base) else e.alto_placa - 3.42 - e.chao; var w: Mundo = e.p.mundo; var l: float = g.larg; var h: float = g.alto; var c: Color = g.cor
	porta = Node3D.new(); e.p.add_child(porta); porta.global_transform = Transform3D(Basis(e.eu, Vector3.UP, e.en), e.g(g.porta.x, g.porta.y, _base)); var cx := func(st, tam: Vector3, o: Vector3, k: Color): w._prim(st, w._cx(tam), Transform3D(Basis(), o), k)
	var mi: MeshInstance3D = e._malha(func(st):
		cx.call(st, Vector3(l, h, .02), Vector3(0, h / 2, .025), Color(.10, .075, .09)); cx.call(st, Vector3(l + .08, .06, .09), Vector3(0, h + .01, .045), c)
		for s in [-1.0, 1.0]: cx.call(st, Vector3(.05, h, .09), Vector3(s * (l / 2 + .01), h / 2, .045), c), e._cor, porta)
	folha = Node3D.new(); porta.add_child(folha); folha.position = Vector3(-l / 2 + .03, 0, .075); var f := l - .06
	var mf: MeshInstance3D = e._malha(func(st):
		for s in [.05, f - .05]: cx.call(st, Vector3(.10, h - .04, .04), Vector3(s, h / 2, 0), c)
		for y in [.10, h - .09]: cx.call(st, Vector3(f, .16, .04), Vector3(f / 2, y, 0), c)
		cx.call(st, Vector3(f - .18, h - .36, .012), Vector3(f / 2, h / 2, 0), Color(.05, .065, .075)); cx.call(st, Vector3(f - .18, .05, .03), Vector3(f / 2, .98, 0), c)
		for z in [-.045, .045]: cx.call(st, Vector3(.03, .22, .03), Vector3(f - .07, 1.08, z), Color(.72, .72, .74)), e._louca, folha)
	for m in [mi, mf]: m.visibility_range_end = 120
var _segura := 0.0
func segura() -> void: _segura = .5
func _fitas(dt: float) -> void:      # em vez das fitas, a folha abre para fora quando ele ou ela passa
	var perto := estado != "" and absf(aqui.y - g.porta.y) < (1.5 if estado == "vem" else 1.9) and absf(aqui.x - g.porta.x) < 1.2 or _segura > 0; _segura = maxf(0, _segura - dt); _abre = move_toward(_abre, float(perto), dt * 1.7); folha.rotation.y = -1.75 * smoothstep(0, 1, _abre)
func _pode_andar(_dt: float, _d: Vector2) -> bool: return estado != "vem" or aqui.y > g.porta.y - .5 or _abre > .7      # primeiro abre a porta

# ------------------------------------------------------------------ caminho
## procura numa grelha de 25 cm o caminho da porta ate um sitio livre ao lado da mesa em (u, o), ao alcance do pires em 'onde'. Vazio se nao houver
func _caminho_ate(u: float, o: float, onde: Vector2) -> Array[Vector2]:
	_y = NAN; var m := Vector2(u, o); var sai: Vector2 = g.porta + Vector2(0, .70); var sitios := []; var eu_s: Vector2 = Vector2(e.cadeiras[e.lugar].u, e.cadeiras[e.lugar].o) if e.lugar >= 0 else Vector2.INF
	for k in 24:
		for r in [.64, .70, .76]: var q: Vector2 = m + Vector2.from_angle(k * TAU / 24) * r; var d := q.distance_to(onde); var longe := q.distance_to(eu_s); if d < .74 and longe > .62 and _cabe(q, .22): sitios.append([d + 1.5 * maxf(0, d - .64) + .15 * r + .5 * maxf(0, 1.05 - longe), q])      # ao alcance do pires, sem ficar em cima de quem esta sentado
	if sitios.is_empty(): return []
	sitios.sort_custom(func(a, b): return a[0] < b[0]); var z := Rect2(sai, Vector2.ZERO).expand(m).grow(3.0); z.position.y = maxf(z.position.y, sai.y - .3); var a := AStarGrid2D.new(); a.region = Rect2i(0, 0, int(z.size.x / GRELHA) + 1, int(z.size.y / GRELHA) + 1); a.cell_size = Vector2.ONE * GRELHA; a.offset = z.position; a.diagonal_mode = AStarGrid2D.DIAGONAL_MODE_ONLY_IF_NO_OBSTACLES; a.update(); var n: Vector2i = a.region.size
	for j in n.y: for i in n.x: for r in e.tapos: var q: Vector2 = a.offset + Vector2(i, j) * GRELHA; if q.distance_to(q.clamp(r.position, r.end)) < CABE: a.set_point_solid(Vector2i(i, j)); break
	var altura := {}      # so se medem o chao e os obstaculos das casas por onde o caminho quer passar
	var livre_em := func(q: Vector2) -> Vector2i:      # a casa livre mais perto, a menos de meio metro
		var c := Vector2i(((q - a.offset) / GRELHA).round()); var melhor := .55; var r := Vector2i(-1, -1)
		for dx in range(-2, 3): for dy in range(-2, 3): var k := c + Vector2i(dx, dy); if a.is_in_boundsv(k) and _ve(a, k, altura): var d: float = a.get_point_position(k).distance_to(q); if d < melhor: melhor = d; r = k
		return r
	var ini: Vector2i = livre_em.call(sai); if ini.x < 0: return []
	for s in sitios:
		var f: Vector2i = livre_em.call(s[1]); if f.x < 0: continue
		var ids: Array[Vector2i] = []; var bem := false
		for volta in 60:
			ids = a.get_id_path(ini, f); bem = ids.size() > 0; if not bem: break
			for k in ids.size():
				if not _ve(a, ids[k], altura): bem = false
				elif k > 0 and altura.has(ids[k - 1]) and absf(altura[ids[k]] - altura[ids[k - 1]]) > .42: a.set_point_solid(ids[k]); bem = false
			if bem: break
		if not bem: continue
		var c := ids.map(func(k): return a.get_point_position(k))
		var r: Array[Vector2] = [sai]; var i := 0      # corta caminho sempre que em linha reta tambem se passa
		while i < c.size() - 1:
			var j := c.size() - 1
			while j > i + 1 and not _reto(a, c[i], c[j], altura): j -= 1
			r.append(c[j]); i = j
		r.append(s[1]); ang_s = atan2(onde.x - s[1].x, onde.y - s[1].y); return r
	return []
func _ve(a: AStarGrid2D, k: Vector2i, altura: Dictionary) -> bool:
	if a.is_point_solid(k): return false
	if altura.has(k): return true
	var q := a.get_point_position(k); var h: float = e.solo(e.g(q.x, q.y, .1)); if not _cabe(q, CABE, h): a.set_point_solid(k); return false
	altura[k] = h; return true
func _reto(a: AStarGrid2D, p0: Vector2, p1: Vector2, altura: Dictionary) -> bool:
	var n := int(p0.distance_to(p1) / .08) + 1
	for k in n + 1: if not _ve(a, Vector2i(((p0.lerp(p1, float(k) / n) - a.offset) / GRELHA).round()), altura): return false
	return true
func _cabe(q: Vector2, folga: float, y := NAN) -> bool:
	for r in e.tapos: if q.distance_to(q.clamp(r.position, r.end)) < folga: return false
	var w: Vector3 = e.g(q.x, q.y, .1); w.y = e.solo(w) if is_nan(y) else y; return e.livre(w)
func _altura(dt: float) -> float:
	var y := _base + .02 if aqui.y < g.porta.y + .25 else e.solo(e.g(aqui.x, aqui.y, .1)) - e.chao; _y = y if is_nan(_y) else lerpf(_y, y, 1 - exp(-dt * 11)); return _y
func _pernas(s: float, baixa: float) -> void:
	if modelo == "graca": super(s, baixa); return
	for i in 2:
		var sg: float = [1.0, -1.0][i]; var a := s * sg * .46 * _anda; var dobra := maxf(0, -cos(_fase) * sg) * .75 * _anda + .04; var o := Vector3(anca.x * sg, anca.y, .05 * baixa); var b := Basis(Vector3.RIGHT, a); _n[["coxa", "coxa2"][i]].transform = Transform3D(b, o); _n[["canela", "canela2"][i]].transform = Transform3D(Basis(Vector3.RIGHT, a - dobra), o + b * Vector3(0, -COXA, 0))
