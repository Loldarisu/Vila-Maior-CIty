class_name Cartao extends Button
## Cartao dos menus: nome, linha pequena, etiqueta a direita (preco ou estado), amostra de cor e escolhido com fio laranja.
## O 'text' leva tudo escrito, para os testes e para quem le o ecra com programas de acessibilidade; quem desenha as letras e o _draw.
var nome := ""; var sub := ""; var etq := ""; var etq_cor := Color.WHITE; var bola := []; var icone := ""; var graus := Vector2i(-1, 0); var forte := false; var escolhido := false; var tam := 21; var tam_sub := 18; var medalha := Color.TRANSPARENT
func _init(n := "", s := "", e := "", altura := 0.0) -> void:
	alignment = HORIZONTAL_ALIGNMENT_LEFT; clip_text = true; custom_minimum_size.y = altura if altura > 0 else 66.0 if s != "" else 48.0; por(n, s, e)
	for k in ["font_color", "font_hover_color", "font_pressed_color", "font_focus_color", "font_disabled_color", "font_hover_pressed_color"]: add_theme_color_override(k, Color(1, 1, 1, 0))
func por(n: String, s := "", e := "") -> void: nome = n; sub = s; etq = e; text = n + ("  " + e if e != "" else "") + ("\n" + s if s != "" else ""); queue_redraw()
## o cartao laranja: a escolha principal do ecra
func destaque() -> Cartao:
	forte = true; tam = maxi(tam, 27)
	for e in [["normal", Tema.REALCE], ["hover", Tema.REALCE.lightened(.14)], ["pressed", Tema.REALCE.darkened(.12)], ["disabled", Color(1, 1, 1, .05)]]: add_theme_stylebox_override(e[0], Tema.caixa(e[1], 8, 11))
	var f := Tema.caixa(Color.TRANSPARENT, 8, 11); f.border_color = Color.WHITE; f.set_border_width_all(2); add_theme_stylebox_override("focus", f); return self
func _draw() -> void:
	var a := .38 if disabled else 1.0; var x := 18.0; var cy := size.y * .5; var claro := Color(1, 1, 1, a); var suave := Color(Tema.SUAVE, a)
	if forte and not disabled: claro = Color(.07, .04, .02); suave = Color(.07, .04, .02, .82)
	if escolhido: draw_style_box(Tema.caixa(Tema.REALCE, 3, 0), Rect2(0, 6, 5, size.y - 12)); claro = Color(Tema.REALCE, a)
	if icone != "":
		Icones.desenhar(self, icone, Vector2(x + 13, cy), 14, false, disabled)
		if medalha.a > 0: draw_circle(Vector2(x + 25, cy + 12), 7, medalha, true, -1, true)
		x += 42
	if bola.size():
		var o := Vector2(x + 11, cy); draw_circle(o, 13, bola[0], true, -1, true)
		if bola.size() > 1: draw_circle(o, 7, bola[1], true, -1, true)
		draw_arc(o, 13, 0, TAU, 28, Color(1, 1, 1, .35), 1.5, true); x += 36
	var dir := size.x - 16; var fe := Tema.letra(2); var se := tam - 1
	if etq != "": var w := fe.get_string_size(etq, HORIZONTAL_ALIGNMENT_LEFT, -1, se).x; dir -= w; draw_string(fe, Vector2(dir, cy + se * .35), etq, HORIZONTAL_ALIGNMENT_LEFT, -1, se, Color(.07, .04, .02) if forte and not disabled else Color(etq_cor, a)); dir -= 14
	if graus.x >= 0:      # niveis de uma melhoria: tracos cheios e vazios
		for i in graus.y: draw_rect(Rect2(dir - (graus.y - i) * 26, cy - 3, 21, 6), Color(Tema.REALCE, a) if i < graus.x else Color(1, 1, 1, .20 * a))
		dir -= graus.y * 26 + 12
	var f := Tema.letra(2 if forte else 1)
	if sub == "": draw_string(f, Vector2(x, cy + tam * .35), nome, HORIZONTAL_ALIGNMENT_LEFT, dir - x, tam, claro); return
	var ls := sub.split("\n"); cy -= (ls.size() - 1) * 11.0
	draw_string(f, Vector2(x, cy - 4), nome, HORIZONTAL_ALIGNMENT_LEFT, dir - x, tam, claro); for i in ls.size(): draw_string(Tema.letra(1 if forte else 0), Vector2(x, cy + 20 + i * 22), ls[i], HORIZONTAL_ALIGNMENT_LEFT, dir - x, tam_sub, suave)
