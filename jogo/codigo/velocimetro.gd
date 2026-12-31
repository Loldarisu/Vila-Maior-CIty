class_name Velocimetro extends Control
## Mostrador do ecra de conducao: rotacoes em arco, velocidade e mudanca ao centro; ao lado combustivel, nitro, danos e avisos.
## O que nao muda (escala, caixas) esta em 'base' e so se desenha quando muda o carro.
const R := 134.0; const A0 := 2.4434610; const A1 := 6.9813170      # 140 a 400 graus
const ESCURO := Color(.050, .034, .085, .76); const VERM := Color(1, .22, .16); const FRACO := Color(1, 1, 1, .16)
var carro: Carro; var base := Control.new(); var ult: Carro; var rot := 0.0
func _ready() -> void: size = Vector2(520, 284); mouse_filter = MOUSE_FILTER_IGNORE; add_child(base); base.show_behind_parent = true; base.mouse_filter = MOUSE_FILTER_IGNORE; base.draw.connect(_base)
func _c() -> Vector2: return Vector2(size.x - R - 6, size.y - R - 6)
func _process(dt: float) -> void:
	if carro == null or carro.d.is_empty() or not is_visible_in_tree(): return
	if ult != carro: ult = carro; base.queue_redraw()
	rot = lerpf(rot, carro.rpm, 1 - exp(-dt * 28)); queue_redraw()
func _topo() -> float: return ceilf(carro.d.get("rpm_mostrador", 7000) / 1000.0) * 1000
func _base() -> void:
	if carro == null: return
	var c := _c(); var mx := _topo(); var f := Tema.letra(1); base.draw_circle(c, R + 4, ESCURO, true, -1, true); base.draw_arc(c, R - 9, A0, A1, 96, FRACO, 13, true); var vm: float = lerpf(A0, A1, carro.d.rpm_max / mx); if vm < A1 - .01: base.draw_arc(c, R - 9, vm, A1, 24, Color(VERM, .55), 13, true)
	for i in int(mx / 1000) + 1:
		var a := lerpf(A0, A1, i * 1000 / mx); var u := Vector2.from_angle(a); if i > 0 and i < mx / 1000: base.draw_line(c + u * (R - 16), c + u * (R - 2), Color(.035, .042, .052, .95), 3)
		base.draw_string(f, c + u * (R - 31) + Vector2(-12, 6), str(i), HORIZONTAL_ALIGNMENT_CENTER, 24, 17, Color(VERM.lightened(.35), .9) if i * 1000 >= carro.d.rpm_max else Color(1, 1, 1, .62))
	base.draw_style_box(Tema.caixa(ESCURO, 14, 0), _caixa())
func _caixa() -> Rect2: var h := 148.0 if carro.d.get("nitro", 0.0) > 0 else 116.0; return Rect2(0, size.y - h - 2, 226, h)
func _txt(q: Vector2, t: String, s: int, cor := Color.WHITE, peso := 2, al := 0) -> void:
	var f := Tema.letra(peso); q.x -= f.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, s).x * .5 * al; draw_string(f, q, t, HORIZONTAL_ALIGNMENT_LEFT, -1, s, cor)
func _barra(q: Vector2, w: float, x: float, cor: Color) -> void:
	draw_line(q, q + Vector2(w, 0), FRACO, 8); if x > .004: draw_line(q, q + Vector2(w * x, 0), cor, 8)
func _draw() -> void: CaixaNegra.fase = "mostrador"; _desenhar(); CaixaNegra.fase = "resto da imagem"
func _desenhar() -> void:
	if carro == null or carro.d.is_empty(): return
	var c := _c(); var x := clampf(rot / _topo(), 0, 1); var corte: bool = rot > carro.d.rpm_max - 350; var a := lerpf(A0, A1, x); var cor := VERM if corte else Tema.REALCE
	if x > .005: draw_arc(c, R - 9, A0, a, maxi(6, int(90 * x)), cor, 13, true); var u := Vector2.from_angle(a); draw_line(c + u * (R - 18), c + u * R, Color.WHITE, 4, true)
	_txt(c + Vector2(0, 14), str(int(round(absf(carro.vel) * 3.6))), 84, Color.WHITE, 2, 1); _txt(c + Vector2(0, 37), "km/h", 18, Color(1, 1, 1, .6), 0, 1)
	var m := "R" if carro.mudanca == -1 else "N" if carro.mudanca == 0 else str(carro.mudanca); draw_style_box(Tema.caixa(cor if corte else Color(1, 1, 1, .11), 9, 0), Rect2(c + Vector2(-24, 53), Vector2(48, 50))); _txt(c + Vector2(0, 91), m, 40, Color.WHITE, 2, 1); _txt(c + Vector2(0, 122), "AUTO" if carro.auto else "MANUAL", 14, Color(1, 1, 1, .55), 1, 1)
	var on := fmod(carro.fase, .7) < .35
	for l in [-1, 1]: if on and carro.pisca in [l, 2]: var o := c + Vector2(l * 26, -66); draw_colored_polygon(PackedVector2Array([o + Vector2(l * 17, 0), o + Vector2(0, -12), o + Vector2(0, -5), o + Vector2(-l * 11, -5), o + Vector2(-l * 11, 5), o + Vector2(0, 5), o + Vector2(0, 12)]), Color(.25, .95, .42))
	_lado()
func _lado() -> void:
	var B := _caixa(); var o := B.position; var fc: float = carro.comb / carro.d.deposito; var res := fc < .15; var cor := Color(1, .62, .2) if res else Color(.92, .95, .97); if res and fmod(Time.get_ticks_msec() / 1000.0, 1.0) > .6: cor.a = .45
	_carrinho(o + Vector2(38, 58)); var x := o.x + 78; var pior: float = carro.zonas.max(); _txt(Vector2(x, o.y + 30), "Danos", 17, Color(1, 1, 1, .62), 1); _txt(Vector2(B.end.x - 16, o.y + 30), "%d %%" % roundi(clampf(carro.dano, 0, 1) * 100), 20, Color.WHITE if pior < .25 else Color(1, .5, .38), 2, 2)
	_bomba(Vector2(x + 7, o.y + 62), cor); _txt(Vector2(x + 24, o.y + 69), "Reserva" if res else "Gasolina" if not _gasoleo() else "Gasóleo", 17, Color(1, 1, 1, .62) if not res else cor, 1); _txt(Vector2(B.end.x - 16, o.y + 69), "%.0f L" % carro.comb, 20, cor, 2, 2); _barra(Vector2(x, o.y + 88), B.size.x - 94, fc, cor)
	if carro.d.get("nitro", 0.0) > 0: _txt(Vector2(o.x + 16, o.y + 128), "Nitro (N)", 17, Color(1, 1, 1, .62), 1); _barra(Vector2(o.x + 88, o.y + 122), B.size.x - 104, carro.garrafa, Color(.45, .85, 1) if carro.empurra < .01 else Color(.85, .97, 1))
	var lx := o.x; var av := [["(P) Travado", carro.parque, Color(1, .32, .26)], ["ABS", carro.abs_act, Color(1, .74, .2)], ["TC", carro.tc_on and carro.tc_act, Color(1, .74, .2)], ["TC desl.", not carro.tc_on, Color(1, .74, .2)], ["ESC", carro.esc_act, Color(1, .74, .2)], ["Travão", carro.mao > .1 and not carro.parque, Color(1, .32, .26)], ["Médios" if carro.luz < 2 else "Máximos", carro.luz > 0, Color(.35, .92, .5) if carro.luz < 2 else Color(.45, .68, 1)], ["Motor desl.", not carro.motor_ligado, Color(1, .32, .26)]]
	for k in av:      # so aparecem os que estao ligados
		if not k[1]: continue
		var w := Tema.letra(1).get_string_size(k[0], HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x + 18; if lx + w > 262: break
		draw_style_box(Tema.caixa(ESCURO, 7, 0), Rect2(lx, o.y - 35, w, 27)); _txt(Vector2(lx + 9, o.y - 16), k[0], 16, k[2], 1); lx += w + 6
func _gasoleo() -> bool: return carro.d.get("som", "") in ["d4", "serie1", "mini", "polo", "f20"]
func _bomba(q: Vector2, cor: Color) -> void: draw_rect(Rect2(q + Vector2(-6, -8), Vector2(9, 16)), cor); draw_rect(Rect2(q + Vector2(-4, -5.5), Vector2(5, 4)), Color(.05, .06, .07)); draw_polyline(PackedVector2Array([q + Vector2(3, -1), q + Vector2(6, 1), q + Vector2(6, 6), q + Vector2(9, 6), q + Vector2(9, -4), q + Vector2(6, -7)]), cor, 1.6, true)
## carro visto de cima: cada lado passa de branco a vermelho com os danos
func _carrinho(q: Vector2) -> void:
	var z: Array = carro.zonas; var ct := func(v: float) -> Color: return Color(1, 1, 1, .72).lerp(Color(1, .20, .12), clampf(v * 2.2, 0, 1)) if v > .01 else Color(1, 1, 1, .72)
	draw_style_box(Tema.caixa(Color(1, 1, 1, .10), 9, 0), Rect2(q + Vector2(-17, -38), Vector2(34, 76))); draw_colored_polygon(PackedVector2Array([q + Vector2(-12, -14), q + Vector2(12, -14), q + Vector2(9, -5), q + Vector2(-9, -5)]), Color(1, 1, 1, .32)); draw_colored_polygon(PackedVector2Array([q + Vector2(-9, 17), q + Vector2(9, 17), q + Vector2(12, 24), q + Vector2(-12, 24)]), Color(1, 1, 1, .24))
	draw_arc(q + Vector2(0, -20), 19, -PI * .86, -PI * .14, 16, ct.call(z[0]), 4, true); draw_arc(q + Vector2(0, 20), 19, PI * .14, PI * .86, 16, ct.call(z[1]), 4, true); draw_line(q + Vector2(-19, -24), q + Vector2(-19, 24), ct.call(z[2]), 4, true); draw_line(q + Vector2(19, -24), q + Vector2(19, 24), ct.call(z[3]), 4, true)
	if carro.calor > .55: for e in [Vector2(-13, -25), Vector2(13, -25), Vector2(-13, 25), Vector2(13, 25)]: draw_circle(q + e, 4, Color(1, .38, .06, clampf((carro.calor - .55) * 2.2, 0, 1)), true, -1, true)
