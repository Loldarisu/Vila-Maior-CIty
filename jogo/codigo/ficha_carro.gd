class_name FichaCarro extends Control
## Ficha a direita da garagem: nome do carro e barras de potencia, velocidade, aceleracao, curva e travagem.
## Laranja = o que se ve agora; verde = o que se ganha; vermelho = o que se perde; traco branco = o ponto de partida.
const LARG := 500.0
const BARRAS := [["cv", "Potência", 560.0, "%d cv"], ["vel", "Velocidade", 340.0, "%d km/h"], ["acel", "Aceleração", 1.0, ""], ["curva", "Curva", 1.0, ""], ["trav", "Travagem", 1.0, ""]]
const VERDE := Color(.45, .90, .56); const VERMELHO := Color(1, .45, .38)
var nome := ""; var linha := ""; var txt := ""; var nota := ""; var antes := {}; var depois := {}; var linhas := PackedStringArray()
func _init() -> void: mouse_filter = MOUSE_FILTER_IGNORE
## a e d sao resumos (Garagem.resumo); d vazio = so ha um valor para mostrar
func por(n: String, l: String, t: String, a: Dictionary, d := {}, no := "") -> void:
	nome = n; linha = l; txt = t; antes = a; depois = d; nota = no; linhas = _partir(t, LARG - 56, 18); queue_redraw()
static func _partir(t: String, larg: float, s: int) -> PackedStringArray:
	var v := PackedStringArray(); var l := ""; var f := Tema.letra(0)
	for q in t.split(" ", false):
		var x := q if l == "" else l + " " + q
		if f.get_string_size(x, HORIZONTAL_ALIGNMENT_LEFT, -1, s).x > larg: v.append(l); l = q
		else: l = x
	if l != "": v.append(l)
	return v
func altura() -> float: return 98.0 + linhas.size() * 23 + BARRAS.size() * 44 + (30 if nota != "" else 0)
static func _valor(b: Array, x: float) -> String: return b[3] % roundi(x) if b[3] != "" else ("%.1f" % (x * 10)).replace(".", ",") + " / 10"
func _draw() -> void:
	if antes.is_empty(): return
	var h := altura(); var o := Vector2(size.x - LARG - 40, size.y - h - 40); draw_style_box(Tema.caixa(Painel.CAIXA, 14, 0), Rect2(o, Vector2(LARG, h))); o += Vector2(28, 0); var W := LARG - 56; var f := Tema.letra(1); var fb := Tema.letra(2)
	draw_string(fb, o + Vector2(0, 46), nome, HORIZONTAL_ALIGNMENT_LEFT, W, 34); draw_string(f, o + Vector2(0, 74), linha, HORIZONTAL_ALIGNMENT_LEFT, W, 18, Tema.REALCE); var y := 101.0
	for l in linhas: draw_string(Tema.letra(0), o + Vector2(0, y), l, HORIZONTAL_ALIGNMENT_LEFT, W, 18, Tema.SUAVE); y += 23
	y += 4
	for b in BARRAS:
		var a: float = antes[b[0]]; var d: float = depois.get(b[0], a); var va := _valor(b, a); var vd := _valor(b, d); var muda := va != vd; var x := W
		draw_string(f, o + Vector2(0, y + 12), b[1], HORIZONTAL_ALIGNMENT_LEFT, -1, 19)
		if muda:      # a diferenca, com sinal
			var df := _valor(b, absf(d - a)).get_slice(" ", 0) if b[3] == "" else str(absi(roundi(d) - roundi(a))); var s := ("+" if d > a else "−") + df; x -= fb.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, 20).x; draw_string(fb, o + Vector2(x, y + 12), s, HORIZONTAL_ALIGNMENT_LEFT, -1, 20, VERDE if d > a else VERMELHO); x -= 14
		x -= fb.get_string_size(vd, HORIZONTAL_ALIGNMENT_LEFT, -1, 20).x; draw_string(fb, o + Vector2(x, y + 12), vd, HORIZONTAL_ALIGNMENT_LEFT, -1, 20)
		var fa := clampf(a / b[2], 0, 1) * W; var fd := clampf(d / b[2], 0, 1) * W; var R := Rect2(o + Vector2(0, y + 21), Vector2(W, 7)); draw_rect(R, Color(1, 1, 1, .13)); draw_rect(Rect2(R.position, Vector2(minf(fa, fd), 7)), Tema.REALCE)
		if muda: draw_rect(Rect2(R.position + Vector2(minf(fa, fd), 0), Vector2(absf(fd - fa), 7)), VERDE if d > a else VERMELHO); draw_rect(Rect2(R.position + Vector2(fa - 1.5, -3), Vector2(3, 13)), Color.WHITE)
		y += 44
	if nota != "": draw_string(Tema.letra(0), o + Vector2(0, y + 10), nota, HORIZONTAL_ALIGNMENT_LEFT, W, 16, Tema.SUAVE)
