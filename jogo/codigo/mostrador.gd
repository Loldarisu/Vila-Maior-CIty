class_name Mostrador extends Control
## Velocimetro + conta-rotacoes. Usado no HUD e no quadrante dentro do carro.
var carro: Carro; var quadrante := false
func _process(_d: float) -> void: queue_redraw()
func _arco(c: Vector2, r: float, val: float, mx: float, passo: float, txt: Callable, verm: float) -> void:
	var a0 := deg_to_rad(140); var a1 := deg_to_rad(400); draw_circle(c, r, Color(.02, .025, .03, .62 if not quadrante else 1.0)); draw_arc(c, r, a0, a1, 64, Color(1, 1, 1, .22), 2, true)
	if verm < mx: draw_arc(c, r * .94, lerpf(a0, a1, verm / mx), a1, 24, Color(.9, .15, .1, .85), r * .05, true)
	var x := 0.0; var f := get_theme_default_font()
	while x <= mx + .01: var a := lerpf(a0, a1, x / mx); var u := Vector2(cos(a), sin(a)); draw_line(c + u * r * .97, c + u * r * .84, Color(1, 1, 1, .85), maxf(1.5, r * .018), true); var s: String = txt.call(x); var fs := int(r * .15); draw_string(f, c + u * r * .67 + Vector2(-r * .25, fs * .36), s, HORIZONTAL_ALIGNMENT_CENTER, r * .5, fs, Color(1, 1, 1, .85)); x += passo
	var a := lerpf(a0, a1, clampf(val / mx, 0, 1)); var u := Vector2(cos(a), sin(a)); draw_line(c + u * r * .36, c + u * r * .92, Color(1, .32, .12), r * .035, true)
func _draw() -> void:
	CaixaNegra.fase = "mostrador"; _desenhar(); CaixaNegra.fase = "resto da imagem"
func _desenhar() -> void:
	if carro == null or carro.d.is_empty(): return
	var f := get_theme_default_font(); var h := size.y; var r := h * .47; var kmh := absf(carro.vel) * 3.6; var A := Vector2(size.x - r * 1.05, h * .5); var B := Vector2(r * 1.05, h * .5)
	var vm: float = carro.d.get("vel_mostrador", 240); _arco(A, r, kmh, vm, 40 if vm < 250 else 50, func(x): return str(int(x)), 999); _arco(B, r, carro.rpm, carro.d.get("rpm_mostrador", 7000), 1000, func(x): return str(int(x / 1000)), carro.d.rpm_max)
	var m := "R" if carro.mudanca == -1 else "N" if carro.mudanca == 0 else str(carro.mudanca); draw_string(f, A + Vector2(-r, r * .15), str(int(round(kmh))), HORIZONTAL_ALIGNMENT_CENTER, r * 2, int(r * .42), Color.WHITE); draw_string(f, A + Vector2(-r, r * .40), "km/h", HORIZONTAL_ALIGNMENT_CENTER, r * 2, int(r * .14), Color(1, 1, 1, .6)); draw_string(f, B + Vector2(-r, r * .17), m, HORIZONTAL_ALIGNMENT_CENTER, r * 2, int(r * .5), Color.WHITE); draw_string(f, B + Vector2(-r, r * .40), "AUTO" if carro.auto else "MANUAL", HORIZONTAL_ALIGNMENT_CENTER, r * 2, int(r * .13), Color(1, 1, 1, .6))
	var c := size * .5; var w := size.x - r * 4.2; var fc: float = carro.comb / carro.d.deposito; var x0 := c.x - w * .42; var y := h * .80; draw_rect(Rect2(x0, y, w * .84, h * .04), Color(1, 1, 1, .18)); draw_rect(Rect2(x0, y, w * .84 * fc, h * .04), Color(.95, .5, .1) if fc < .15 else Color(.85, .9, .95)); draw_string(f, Vector2(x0, y - h * .03), "%.0f L" % carro.comb, HORIZONTAL_ALIGNMENT_CENTER, w * .84, int(h * .085), Color(1, 1, 1, .75))
	var on := fmod(carro.fase, .7) < .35; var vd := Color(.2, .95, .35)
	if on and carro.pisca in [-1, 2]: draw_colored_polygon(PackedVector2Array([Vector2(c.x - w * .40, h * .16), Vector2(c.x - w * .22, h * .08), Vector2(c.x - w * .22, h * .24)]), vd)
	if on and carro.pisca in [1, 2]: draw_colored_polygon(PackedVector2Array([Vector2(c.x + w * .40, h * .16), Vector2(c.x + w * .22, h * .08), Vector2(c.x + w * .22, h * .24)]), vd)
	if not quadrante:      # silhueta do carro: cada zona passa de branco a vermelho com os danos
		var o := Vector2(c.x + w * .40, h * .47); var e := h * .13
		var z: Array = carro.zonas; var q := [[Vector2(-.5, -1), Vector2(.5, -1), z[0]], [Vector2(-.5, 1), Vector2(.5, 1), z[1]], [Vector2(-.62, -.8), Vector2(-.62, .8), z[2]], [Vector2(.62, -.8), Vector2(.62, .8), z[3]]]
		for k in q: draw_line(o + k[0] * e, o + k[1] * e, Color(1, 1, 1, .30).lerp(Color(1, .18, .1), clampf(k[2] * 2.2, 0, 1)) if k[2] > .01 else Color(1, 1, 1, .30), h * .032, true)
		if carro.calor > .55: draw_circle(o, h * .05, Color(1, .35, .05, (carro.calor - .55) * 2.2), true, -1, true)
	var i := 0
	for k in [["ABS", carro.abs_act, Color(1, .7, .1)], ["TC" if carro.tc_on else "TC OFF", carro.tc_act or not carro.tc_on, Color(1, .7, .1)], ["ESC", carro.esc_act, Color(1, .7, .1)], ["(P)", carro.mao > .1, Color(1, .2, .15)], ["LUZ" if carro.luz < 2 else "MÁX", carro.luz > 0, Color(.2, .95, .35) if carro.luz < 2 else Color(.35, .6, 1)]]: draw_string(f, Vector2(c.x - w * .5 + (i % 2) * w * .5, h * (.36 + .13 * (i / 2))), k[0], HORIZONTAL_ALIGNMENT_CENTER, w * .5, int(h * .085), k[2] if k[1] else Color(1, 1, 1, .13)); i += 1
