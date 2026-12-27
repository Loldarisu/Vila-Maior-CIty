class_name Tema
## Aspeto comum dos menus.
const SUAVE := Color(.68, .74, .79); const REALCE := Color(1, .42, .14)
static func fonte(negrito := false) -> Font: return letra(2 if negrito else 0)
## letra de todos os ecras (Barlow Semi Condensed): 0 normal, 1 meia, 2 negrito
static var _l: Array = []
static func letra(peso := 1) -> Font:
	if _l.is_empty(): _l = ["Medium", "SemiBold", "Bold"].map(func(n): return load("res://tipos/BarlowSemiCondensed-%s.ttf" % n))
	return _l[peso]
## a Barlow e mais estreita e baixa do que a letra antiga: os mesmos numeros dao letras um pouco maiores
static func tam(s: int) -> int: return roundi(s * 1.12)
static func rot(t: String, s: int, negrito := false, c := Color(.95, .97, .98)) -> Label: var l := Label.new(); l.text = t; l.add_theme_font_override("font", fonte(negrito)); l.add_theme_font_size_override("font_size", tam(s)); l.add_theme_color_override("font_color", c); l.add_theme_color_override("font_shadow_color", Color(0, 0, 0, .55)); return l
static func caixa(c: Color, raio := 6, margem := 14) -> StyleBoxFlat: var b := StyleBoxFlat.new(); b.bg_color = c; b.set_corner_radius_all(raio); b.set_content_margin_all(margem); return b
static func criar() -> Theme:
	var t := Theme.new(); t.default_font = letra(1); t.default_font_size = 20
	for k in ["Button", "OptionButton"]:
		for e in [["normal", Color(1, 1, 1, .055)], ["hover", Color(1, 1, 1, .15)], ["pressed", REALCE], ["disabled", Color(1, 1, 1, .025)]]: t.set_stylebox(e[0], k, caixa(e[1], 8, 11))
		var f := caixa(Color(1, .42, .14, .16), 8, 11); f.border_color = REALCE; f.set_border_width_all(2); t.set_stylebox("focus", k, f); t.set_color("font_disabled_color", k, Color(1, 1, 1, .3))
	return t
