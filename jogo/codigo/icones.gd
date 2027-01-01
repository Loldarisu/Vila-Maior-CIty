class_name Icones
## Simbolos do mapa, desenhados pelo proprio jogo.
const COR := {dealer = Color(.36, .80, .56), encomenda = Color(.98, .66, .16), refeicao = Color(.95, .40, .28), taxi = Color(.98, .84, .20), peca = Color(.42, .74, .95), ctt = Color(.93, .22, .20), loja = Color(.98, .56, .42), cadeado = Color(.66, .68, .74), corrida = Color(.78, .36, .98), corrida_dia = Color(1, .50, .16), contra = Color(.35, .80, .92), velocidade = Color(.96, .27, .33), drift = Color(.96, .42, .74), estaciona = Color(.36, .55, .98), rali = Color(.80, .58, .32), desafio = Color(.78, .36, .98), circuito = Color(1, .62, .30), elimina = Color(.90, .30, .80), arranque = Color(.55, .88, .30), taca = Color(1, .80, .25), mario = Color(.30, .78, .42), encontro = Color(.98, .30, .62), reboque = Color(.93, .62, .30), teste = Color(.45, .82, .80), raro = Color(.96, .80, .34), fuga = Color(.30, .52, 1), garagem = Color(.30, .78, .42), destino = Color(.30, .90, .62), radar = Color(.93, .93, .91), posto = Color(.95, .55, .30), oficina = Color(.55, .70, .82), stand = Color(.62, .60, .95)}
const NOME := {dealer = "Dealer", encomenda = "Encomendas Amazon Prime", refeicao = "Entrega de refeições", taxi = "Taxista", peca = "Missão de oficina", ctt = "Cartas dos CTT", loja = "Loja", corrida = "Corridas noturnas", corrida_dia = "Corridas de dia", contra = "Contrarrelógio", velocidade = "Prova de velocidade", drift = "Zona de drift", estaciona = "Estacionamento", rali = "Rali", desafio = "Desafio", circuito = "Circuitos", elimina = "Eliminação", arranque = "Arranques", taca = "Taças", mario = "Mário das Casas", encontro = "Encontro", reboque = "Reboque", teste = "Teste de carro", raro = "Carro raro", fuga = "Fuga à GNR", garagem = "Garagem", destino = "Destino", posto = "Bombas", oficina = "Oficina", stand = "Stand", radar = "Radar fixo (multa)"}
static func desenhar(c: CanvasItem, t: String, p: Vector2, r: float, forte := true, apagado := false) -> void:
	if absf(p.x) > 8000 or absf(p.y) > 8000: return      # muito fora do ecra, com o mapa aproximado: nao se via e a 40 000 pontos o Godot ja nao consegue desenhar formas tao pequenas ("Invalid polygon data")
	var cor: Color = COR.get(t, Color.WHITE); if apagado: cor = cor.lerp(Color(.35, .37, .4), .75)
	var e := Color(.05, .055, .07, .95); if forte: c.draw_circle(p, r * 1.55, Color(cor, .22), true, -1, true)
	c.draw_circle(p + Vector2(0, r * .12), r * 1.12, Color(0, 0, 0, .45), true, -1, true); c.draw_circle(p, r, cor, true, -1, true); var u := r * .5; var w := maxf(r * .17, 1.2)
	match t:
		"encomenda": c.draw_rect(Rect2(p - Vector2(u, u * .85), Vector2(u * 2, u * 1.8)), e, false, w); c.draw_line(p + Vector2(-u, -u * .2), p + Vector2(u, -u * .2), e, w); c.draw_line(p + Vector2(0, -u * .85), p + Vector2(0, -u * .2), e, w)
		"refeicao": 
			for x in [-.75, -.45, -.15]: c.draw_line(p + Vector2(u * x, -u), p + Vector2(u * x, -u * .2), e, w * .7)
			c.draw_line(p + Vector2(-u * .45, -u * .2), p + Vector2(-u * .45, u), e, w); c.draw_line(p + Vector2(u * .6, -u), p + Vector2(u * .6, u), e, w * 1.3)
		"taxi": c.draw_rect(Rect2(p + Vector2(-u, -u * .1), Vector2(u * 2, u * .7)), e); c.draw_colored_polygon(PackedVector2Array([p + Vector2(-u * .65, -u * .1), p + Vector2(-u * .4, -u * .7), p + Vector2(u * .4, -u * .7), p + Vector2(u * .65, -u * .1)]), e); c.draw_circle(p + Vector2(-u * .55, u * .65), u * .28, e); c.draw_circle(p + Vector2(u * .55, u * .65), u * .28, e)
		"peca", "oficina": c.draw_arc(p, u * .62, 0, TAU, 20, e, w * 1.4, true); for i in 6: var a := i * TAU / 6; c.draw_line(p + Vector2.from_angle(a) * u * .7, p + Vector2.from_angle(a) * u * 1.15, e, w * 1.3)
		"corrida", "corrida_dia", "desafio":
			c.draw_line(p + Vector2(-u * .75, -u), p + Vector2(-u * .75, u * 1.1), e, w)
			for i in 4: for j in 3: if (i + j) % 2 == 0: c.draw_rect(Rect2(p + Vector2(-u * .7 + i * u * .45, -u + j * u * .4), Vector2(u * .45, u * .4)), e)
			c.draw_rect(Rect2(p + Vector2(-u * .7, -u), Vector2(u * 1.8, u * 1.2)), e, false, w * .5)
		"circuito": c.draw_arc(p, u * .85, -PI * .35, PI * 1.45, 24, e, w * 1.5, true); c.draw_colored_polygon(PackedVector2Array([p + Vector2(-u * .15, -u * 1.25), p + Vector2(u * .55, -u * .8), p + Vector2(-u * .15, -u * .35)]), e)
		"elimina": c.draw_line(p - Vector2(u, u) * .75, p + Vector2(u, u) * .75, e, w * 1.7); c.draw_line(p + Vector2(-u, u) * .75, p + Vector2(u, -u) * .75, e, w * 1.7)
		"arranque": c.draw_rect(Rect2(p + Vector2(-u * .5, -u * 1.1), Vector2(u, u * 2.2)), e); for i in 3: c.draw_circle(p + Vector2(0, u * (i - 1) * .68), u * .25, cor, true, -1, true)
		"taca": c.draw_colored_polygon(PackedVector2Array([p + Vector2(-u * .65, -u * .9), p + Vector2(u * .65, -u * .9), p + Vector2(u * .4, u * .1), p + Vector2(-u * .4, u * .1)]), e); c.draw_arc(p + Vector2(0, -u * .5), u * .85, -PI * .12, PI * 1.12, 18, e, w * .8, true); c.draw_line(p, p + Vector2(0, u * .75), e, w * 1.2); c.draw_line(p + Vector2(-u * .5, u * .85), p + Vector2(u * .5, u * .85), e, w * 1.5)
		"contra": c.draw_arc(p + Vector2(0, u * .12), u * .85, 0, TAU, 24, e, w, true); c.draw_line(p + Vector2(0, u * .12), p + Vector2(u * .45, -u * .3), e, w); c.draw_line(p + Vector2(-u * .35, -u * 1.1), p + Vector2(u * .35, -u * 1.1), e, w * 1.2)
		"velocidade": c.draw_arc(p + Vector2(0, u * .35), u * .95, PI, TAU, 20, e, w * 1.2, true); c.draw_line(p + Vector2(0, u * .35), p + Vector2(u * .6, -u * .35), e, w * 1.1); c.draw_circle(p + Vector2(0, u * .35), w, e)
		"drift":
			for k in [-.35, .35]: c.draw_arc(p + Vector2(-u * .9, u * (.9 + k * .2)), u * (1.35 + k), -PI * .5, 0, 16, e, w * 1.1, true)
		"estaciona": c.draw_line(p + Vector2(-u * .4, -u), p + Vector2(-u * .4, u), e, w * 1.4); c.draw_arc(p + Vector2(-u * .3, -u * .45), u * .55, -PI * .5, PI * .5, 14, e, w * 1.4, true); c.draw_line(p + Vector2(-u * .4, -u), p + Vector2(-u * .3, -u), e, w * 1.4); c.draw_line(p + Vector2(-u * .4, u * .1), p + Vector2(-u * .3, u * .1), e, w * 1.4)
		"mario", "garagem": c.draw_colored_polygon(PackedVector2Array([p + Vector2(-u * 1.1, -u * .1), p + Vector2(0, -u * 1.1), p + Vector2(u * 1.1, -u * .1)]), e); c.draw_rect(Rect2(p + Vector2(-u * .8, -u * .1), Vector2(u * 1.6, u)), e); c.draw_rect(Rect2(p + Vector2(-u * (.5 if t == "garagem" else .2), u * .2), Vector2(u * (1.0 if t == "garagem" else .4), u * .7)), cor)
		"encontro": for x in [-.62, .62]: c.draw_rect(Rect2(p + Vector2(u * x - u * .5, -u * .1), Vector2(u, u * .55)), e); c.draw_rect(Rect2(p + Vector2(u * x - u * .32, -u * .55), Vector2(u * .64, u * .5)), e)
		"reboque": c.draw_line(p + Vector2(0, -u), p + Vector2(0, u * .1), e, w * 1.3); c.draw_arc(p + Vector2(-u * .35, u * .3), u * .55, -.4, PI * .95, 16, e, w * 1.4, true)
		"teste": c.draw_arc(p, u * .9, 0, TAU, 24, e, w * 1.2, true); c.draw_circle(p, u * .28, e, true, -1, true); for a in [PI * .5, PI * 1.12, -PI * .12]: c.draw_line(p, p + Vector2.from_angle(a) * u * .9, e, w)
		"raro": c.draw_colored_polygon(PackedVector2Array([p + Vector2(-u * .6, -u * .75), p + Vector2(u * .6, -u * .75), p + Vector2(u * 1.05, -u * .15), p + Vector2(0, u), p + Vector2(-u * 1.05, -u * .15)]), e)
		"fuga": c.draw_rect(Rect2(p + Vector2(-u * .8, u * .35), Vector2(u * 1.6, u * .4)), e); c.draw_arc(p + Vector2(0, u * .35), u * .45, PI, TAU, 14, e, w * 1.8, true); for a in [-PI * .5, -PI * .22, -PI * .78]: c.draw_line(p + Vector2(0, u * .3) + Vector2.from_angle(a) * u * .85, p + Vector2(0, u * .3) + Vector2.from_angle(a) * u * 1.35, e, w)
		"rali": c.draw_polyline(PackedVector2Array([p + Vector2(-u * .9, u * .8), p + Vector2(-u * .1, u * .25), p + Vector2(-u * .5, -u * .3), p + Vector2(u * .8, -u * .9)]), e, w * 1.7, true)
		"radar": c.draw_arc(p, r * .88, 0, TAU, 28, Color(.80, .08, .11), r * .3, true); c.draw_rect(Rect2(p + Vector2(-u * .85, -u * .45), Vector2(u * 1.7, u * 1.05)), e); c.draw_rect(Rect2(p + Vector2(-u * .55, -u * .75), Vector2(u * .6, u * .4)), e); c.draw_circle(p + Vector2(0, u * .08), u * .34, cor, true, -1, true)
		"ctt": c.draw_rect(Rect2(p - Vector2(u * 1.05, u * .7), Vector2(u * 2.1, u * 1.4)), e, false, w); c.draw_polyline(PackedVector2Array([p + Vector2(-u, -u * .65), p + Vector2(0, u * .15), p + Vector2(u, -u * .65)]), e, w)      # envelope
		"loja": c.draw_rect(Rect2(p + Vector2(-u * .85, -u * .15), Vector2(u * 1.7, u * 1.1)), e); c.draw_colored_polygon(PackedVector2Array([p + Vector2(-u * .8, -u * .95), p + Vector2(u * .8, -u * .95), p + Vector2(u * 1.1, -u * .25), p + Vector2(-u * 1.1, -u * .25)]), e); c.draw_rect(Rect2(p + Vector2(-u * .25, u * .25), Vector2(u * .5, u * .7)), cor)
		"cadeado": c.draw_arc(p + Vector2(0, -u * .2), u * .55, PI, TAU, 16, e, w * 1.3, true); c.draw_rect(Rect2(p + Vector2(-u * .85, -u * .2), Vector2(u * 1.7, u * 1.25)), e); c.draw_circle(p + Vector2(0, u * .35), u * .22, cor, true, -1, true)
		"stand": c.draw_colored_polygon(PackedVector2Array([p + Vector2(-u * .95, -u * .75), p + Vector2(u * .1, -u * .75), p + Vector2(u * 1.05, u * .1), p + Vector2(u * .1, u * .95), p + Vector2(-u * .95, u * .1)]), e); c.draw_circle(p + Vector2(-u * .5, -u * .3), u * .2, cor, true, -1, true)      # etiqueta de preco
		"posto": c.draw_rect(Rect2(p - Vector2(u * .7, u * .9), Vector2(u * 1.1, u * 1.8)), e); c.draw_polyline(PackedVector2Array([p + Vector2(u * .4, 0), p + Vector2(u * .85, u * .2), p + Vector2(u * .85, -u * .6)]), e, w)
		"dealer":      # alguem de capuz
			c.draw_circle(p + Vector2(0, -u * .2), u * .82, e, true, -1, true); c.draw_colored_polygon(PackedVector2Array([p + Vector2(-u * .82, -u * .2), p + Vector2(u * .82, -u * .2), p + Vector2(u * 1.1, u), p + Vector2(-u * 1.1, u)]), e); c.draw_circle(p + Vector2(0, -u * .1), u * .46, cor, true, -1, true)
		_: c.draw_circle(p, r * .38, e, true, -1, true)
## sinais das linhas dos menus, so a traco, com r de raio
static func sinal(c: CanvasItem, t: String, p: Vector2, r: float, cor: Color) -> void:
	var w := maxf(r * .17, 1.6); var li := func(v: Array, fecha := false): c.draw_polyline(PackedVector2Array((v + v.slice(0, 2) if fecha else v).map(func(x): return p + x * r)), cor, w, true)
	match t:
		"continuar": c.draw_colored_polygon(PackedVector2Array([p + Vector2(-.55, -.8) * r, p + Vector2(.85, 0) * r, p + Vector2(-.55, .8) * r]), cor)
		"novo": li.call([Vector2(0, -.8), Vector2(0, .8)]); li.call([Vector2(-.8, 0), Vector2(.8, 0)])
		"carregar": li.call([Vector2(-.9, .7), Vector2(-.9, -.65), Vector2(-.25, -.65), Vector2(0, -.35), Vector2(.9, -.35), Vector2(.9, .7)], true)
		"guardar": li.call([Vector2(-.8, -.8), Vector2(.5, -.8), Vector2(.8, -.5), Vector2(.8, .8), Vector2(-.8, .8)], true); li.call([Vector2(-.4, -.8), Vector2(-.4, -.3), Vector2(.3, -.3), Vector2(.3, -.8)]); li.call([Vector2(-.45, .8), Vector2(-.45, .15), Vector2(.45, .15), Vector2(.45, .8)])
		"mapa": li.call([Vector2(-.95, -.55), Vector2(-.32, -.8), Vector2(.32, -.55), Vector2(.95, -.8), Vector2(.95, .55), Vector2(.32, .8), Vector2(-.32, .55), Vector2(-.95, .8)], true); li.call([Vector2(-.32, -.8), Vector2(-.32, .55)]); li.call([Vector2(.32, -.55), Vector2(.32, .8)])
		"def":
			for k in 3: var y := (k - 1) * .62; var x: float = [.35, -.4, .1][k]; li.call([Vector2(-.9, y), Vector2(.9, y)]); c.draw_circle(p + Vector2(x, y) * r, r * .22, cor, true, -1, true)
		"controlos": c.draw_arc(p, r * .85, 0, TAU, 36, cor, w, true); c.draw_circle(p, r * .22, cor, true, -1, true); for a in [PI * .5, PI * 1.1, -PI * .1]: li.call([Vector2.from_angle(a) * .22, Vector2.from_angle(a) * .85])
		"creditos": li.call(range(10).map(func(k): return Vector2.from_angle(-PI * .5 + k * PI / 5) * (.95 if k % 2 == 0 else .42)), true)
		"inicio": li.call([Vector2(-.95, 0), Vector2(0, -.85), Vector2(.95, 0)]); li.call([Vector2(-.65, -.2), Vector2(-.65, .8), Vector2(.65, .8), Vector2(.65, -.2)])
		"sair": li.call([Vector2(.1, -.8), Vector2(-.75, -.8), Vector2(-.75, .8), Vector2(.1, .8)]); li.call([Vector2(-.2, 0), Vector2(.9, 0)]); li.call([Vector2(.5, -.4), Vector2(.9, 0), Vector2(.5, .4)])
