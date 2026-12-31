class_name Minimapa extends Control
## Minimapa redondo, virado para onde o carro vai, com o percurso e a proxima manobra do GPS por cima.
## As ruas ficam desenhadas em metros num no a parte: em cada imagem so muda a posicao dele, e so se voltam a desenhar de 60 em 60 metros.
var alvo: Node3D; var tex: Texture2D; var tam := 4096.0; var org := Vector2(-2048, -2048); var med := Vector2(4096, 4096); var locais: Array = []; var trab: Trabalhos; var guia := Guia.new()
var fundo := Node2D.new(); var ruas := Node2D.new(); var linha := Node2D.new(); var topo := Control.new(); var mat := ShaderMaterial.new(); var formas := {}; var volta: Volta; var onde := Vector2.INF; var visto := []; var k := 1.6
const ALCANCE := 260.0; const COR := {motorway = Color(.36, .60, .92), primary = Color(.95, .74, .36), secondary = Color(.90, .82, .56), tertiary = Color(.86, .87, .86), track = Color(.50, .45, .36), pedestrian = Color(.46, .48, .50)}
const ORDEM := ["pedestrian", "track", "", "tertiary", "secondary", "primary", "motorway"]
func _ready() -> void:
	mat.shader = load("res://shaders/minimapa.gdshader"); for n in [fundo, ruas, linha]: n.material = mat; add_child(n)
	add_child(topo); topo.set_anchors_and_offsets_preset(PRESET_FULL_RECT); topo.mouse_filter = MOUSE_FILTER_IGNORE; fundo.draw.connect(_fundo); ruas.draw.connect(_ruas); linha.draw.connect(_linha); topo.draw.connect(_topo)
func _process(dt: float) -> void:
	if not is_visible_in_tree() or alvo == null: return
	CaixaNegra.fase = "minimapa"; var g := alvo.get_global_transform_interpolated(); var p := Vector2(g.origin.x, g.origin.z); var fr := -g.basis.z; var ang := atan2(fr.x, -fr.z); var r := size.x * .5
	k = lerpf(k, lerpf(1.75, 1.05, smoothstep(6.0, 32.0, absf(alvo.vel))), 1 - exp(-dt * 1.2)); var c := size * .5; var o := c + Vector2(0, r * .30)      # o carro fica abaixo do meio, para se ver mais estrada a frente
	var t := Transform2D(-ang, Vector2(k, k), 0, o) * Transform2D(0, -p); for n in [fundo, ruas, linha]: n.transform = t
	mat.set_shader_parameter("meio", t.affine_inverse() * c); mat.set_shader_parameter("raio", (r - 2) / k)
	if onde.distance_to(p) > 60: onde = p; ruas.queue_redraw(); fundo.queue_redraw()
	if trab:
		var v := [trab.rota.size(), trab.rota[0] if trab.rota.size() else 0, trab.fase, trab.destino]; if v != visto: visto = v; linha.queue_redraw()
		guia.passo(dt, trab.rota if trab.fase == "" else PackedVector3Array(), alvo)
	topo.queue_redraw(); CaixaNegra.fase = "resto da imagem"
func _fundo() -> void:
	var a := Vector2.ONE * ALCANCE; var q := Rect2(onde - a, a * 2); fundo.draw_rect(q, Color(volta.cor if volta else Color(.07, .085, .10), .95)); if volta and volta.tex: var e := volta.tex.get_size() / volta.area.size; fundo.draw_texture_rect_region(volta.tex, q, Rect2((q.position - volta.area.position) * e, q.size * e))
	if tex: fundo.draw_texture_rect_region(tex, q, Rect2((q.position - org) / med * tex.get_size(), q.size / med * tex.get_size()), Color.WHITE if volta and volta.tex else Color(1, 1, 1, .95))
func _ruas() -> void:
	if trab == null: return
	var w: Mundo = trab.p.mundo; var c := Vector2i(floori(onde.x / 64), floori(onde.y / 64)); var l := {}
	for i in range(-4, 5): for j in range(-4, 5): for e in w.grelha_estr.get(c + Vector2i(i, j), []): l[e[0]] = 1
	var por := l.keys().map(func(i): var e: Dictionary = w.estradas[i]; return [maxi(ORDEM.find(e.c), 0) if e.c in ORDEM else 2, i]); por.sort()
	var perto := Rect2(onde, Vector2.ZERO).grow(ALCANCE)
	for passo in 2:
		if volta:
			for r in volta.ruas:
				if perto.intersects(r.r): ruas.draw_polyline_colors(r.v, r.escuro_perto if passo == 0 else r.cores_perto, maxf(r.w, 5.5) + (2.4 if passo == 0 else 0.0), true)
		for x in por:
			var e: Dictionary = w.estradas[x[1]]; if not formas.has(x[1]): var v := PackedVector2Array(); for q in e.p: v.append(Vector2(q[0], q[2])); formas[x[1]] = v
			var lg := maxf(float(e.w), 2.5 if x[0] < 2 else 5.5); ruas.draw_polyline(formas[x[1]], Color(.03, .04, .05, .9) if passo == 0 else COR.get(e.c, Color(.62, .66, .70)), lg + 2.4 if passo == 0 else lg, true)
func _linha() -> void:
	if trab == null or trab.rota.size() < 2: return
	var v := PackedVector2Array(); for q in trab.rota: v.append(Vector2(q.x, q.z))
	linha.draw_polyline(v, Color(.02, .03, .04, .8), 9.5, true); linha.draw_polyline(v, _cor(), 6.2, true)
func _cor() -> Color: return Icones.COR[trab.ativo.t] if trab.fase != "" and trab.ativo.size() else Tema.REALCE
func _topo() -> void:
	if alvo == null: return
	var c := size * .5; var r := size.x * .5; var t := ruas.transform; topo.draw_arc(c, r - 1, 0, TAU, 96, Color(.02, .03, .04, .85), 7, true); topo.draw_arc(c, r - 1, 0, TAU, 96, Color(1, 1, 1, .30), 2, true)
	if trab:
		if trab.ativo.is_empty():
			for m in trab.servicos + trab.lojas: _marca(t, c, r, m.t, m.paragens[0].p)
			for g in trab.missoes.garagens: if g.id in trab.p.gar.garagens: _marca(t, c, r, "garagem", g.paragens[0].p)
		for m in trab.marcas(): _marca(t, c, r, m.t, m.paragens[0].p)
		for q in trab.missoes.perseguicao.carros: _ponto(t, c, r, q, Color(.25, .5, 1) if q.fase < .25 else Color(.8, .88, 1), 6)
		for q in trab.prova.rivais: _ponto(t, c, r, q, Color(.95, .25, .2), 5)
		if trab.p.d.multas: for q in trab.p.policia.radares: _marca(t, c, r, "radar", q.p)
		if trab.destino != Vector3.INF: _marca(t, c, r, "destino", trab.destino, true)
	var n := (t.basis_xform(Vector2(0, -1))).normalized() * (r - 2); topo.draw_circle(c + n, 11, Color(.05, .06, .075), true, -1, true); var f := Tema.letra(2); topo.draw_string(f, c + n + Vector2(-10, 5.5), "N", HORIZONTAL_ALIGNMENT_CENTER, 20, 15, Color(1, .8, .35))
	var q := c + Vector2(0, r * .30); topo.draw_colored_polygon(_s(q, 16), Color(.02, .03, .04, .85)); topo.draw_colored_polygon(_s(q + Vector2(0, -.5), 12), Color.WHITE)
func _s(q: Vector2, s: float) -> PackedVector2Array: return PackedVector2Array([q + Vector2(0, -s), q + Vector2(s * .74, s * .82), q + Vector2(0, s * .42), q + Vector2(-s * .74, s * .82)])
func _ponto(t: Transform2D, c: Vector2, r: float, q: Node3D, cor: Color, s: float) -> void: var v := t * Vector2(q.global_position.x, q.global_position.z); if v.distance_to(c) < r - 8: topo.draw_circle(v, s + 2, Color(.02, .03, .04, .8), true, -1, true); topo.draw_circle(v, s, cor, true, -1, true)
## so aparece o que esta dentro do circulo; o destino fica sempre a vista, encostado a borda
func _marca(t: Transform2D, c: Vector2, r: float, tipo: String, q: Vector3, borda := false) -> void:
	var v := t * Vector2(q.x, q.z) - c
	if v.length() > r - 14: if not borda: return; v = v.limit_length(r - 2)
	Icones.desenhar(topo, tipo, c + v, 11, false)
