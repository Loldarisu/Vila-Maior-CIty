class_name Ambiente extends Node3D
## Som das ruas: passaros, grilos, vento, rumor distante, sinos nas igrejas reais e os motores e pneus dos outros carros.
## So le o mundo, o transito e as provas; e criado por som.gd e nao precisa de ligacoes noutros ficheiros.
const CANAIS := 6
var p; var leito := {}; var g := {}; var mata := 0.0; var casas := 0.0; var campo := 0.0; var t := 0.0; var t_viz := 0.0; var moradas := {}; var viz: Array = []; var igrejas: Array = []; var sino: AudioStreamPlayer3D; var ult_h := -1.0; var faltam := 0; var t_sino := 0.0; var badaladas := 0
class Voz:
	var m: AudioStreamPlayer3D; var r: AudioStreamPlayer3D; var de = null; var vol := 0.0; var tom := 1.0; var tipo := ""; var varia := 1.0
var sons := {}

func preparar(principal) -> void:
	p = principal; Som.canais()
	for n in ["amb_passaros", "amb_grilos", "amb_vento", "amb_longe"]:
		var a := AudioStreamPlayer.new(); a.stream = Som.laco(n); a.bus = "Rua"; a.volume_db = -80; add_child(a); a.play(randf() * 20); leito[n] = a; g[n] = 0.0
	sons = {gasolina = [Som.laco("civil_gasolina"), 2000.0], gasoleo = [Som.laco("civil_gasoleo"), 1700.0], rival = [Som.laco("motor_i4s_4500_ac"), 4500.0], rolar = Som.laco("rolar_asfalto")}
	for i in CANAIS: var z := Voz.new(); z.m = _fonte(5.0, 130.0); z.r = _fonte(3.2, 90.0); z.r.stream = sons.rolar; viz.append(z)
	sino = _fonte(55.0, 1300.0); sino.stream = load("res://sons/sino.wav"); sino.max_polyphony = 4; sino.attenuation_filter_cutoff_hz = 3500
	for q in p.mundo.info.pontos: if q.t == "igreja": igrejas.append(Vector3(q.x, p.mundo.altura(q.x, q.z) + 14, q.z))
	for q in p.mundo.info.moradas: var k := Vector2i(floori(q[0] / 64), floori(q[1] / 64)); moradas[k] = moradas.get(k, 0) + 1
func _fonte(tam: float, longe: float) -> AudioStreamPlayer3D:
	var a := AudioStreamPlayer3D.new(); a.unit_size = tam; a.max_distance = longe; a.max_db = 0; a.bus = "Rua"; a.attenuation_filter_cutoff_hz = 6000; a.attenuation_filter_db = -18; a.panning_strength = .9; a.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF; add_child(a); return a

func _process(dt: float) -> void: CaixaNegra.fase = "som da rua"; AudioServer.lock(); _tudo(dt); AudioServer.unlock(); CaixaNegra.fase = "resto da imagem"      # ver Som.actualizar
func _tudo(dt: float) -> void:
	if p == null or p.carro == null: return
	var o: Vector3 = p.carro.global_position; t -= dt; t_viz -= dt
	if t <= 0: t = .3; _zona(o)
	var nt: float = p.mundo.noite; var h: float = p.hora; var alva := clampf(1 - absf(h - 7.0) / 2.5, 0, 1); var alto := clampf((o.y - 110) / 120, 0, 1)
	var alvo := {amb_passaros = (1 - nt) * (.35 + .65 * mata + .25 * campo) * (.75 + .6 * alva) * .8, amb_grilos = nt * (.40 + .6 * maxf(mata, campo)) * .55, amb_vento = .16 + .30 * alto + .22 * maxf(mata, campo), amb_longe = casas * lerpf(.55, .22, nt) + .10}
	for n in leito: g[n] = lerpf(g[n], alvo[n], 1 - exp(-dt / 1.6)); Som.volume(leito[n], linear_to_db(clampf(g[n], .0001, 1.2)))
	_sinos(dt, h, o)
	if t_viz <= 0: t_viz = .25; _escolher(o)
	_vozes(dt, o)
## o que rodeia o carro num raio de cerca de 60 m: arvoredo, campo e casas
func _zona(o: Vector3) -> void:
	var a := 0; var b := 0
	for i in 16: var q := i * 2.39996; var d := 12.0 + i * 3.2; var s: int = p.mundo.superficie(o.x + cos(q) * d, o.z + sin(q) * d); a += int(s == 4); b += int(s == 5)
	mata = a / 16.0; campo = b / 16.0; var k := Vector2i(floori(o.x / 64), floori(o.z / 64)); var n := 0
	for i in range(-1, 2): for j in range(-1, 2): n += moradas.get(k + Vector2i(i, j), 0)
	casas = clampf(n / 30.0, 0, 1)
## as igrejas dao as horas, das 8 as 22; um salto no relogio (carregar jogo, dormir) nao conta
func _sinos(dt: float, h: float, o: Vector3) -> void:
	if ult_h >= 0 and h > ult_h and h - ult_h < .1 and int(h) != int(ult_h) and int(h) >= 8 and int(h) <= 22 and p.jogando and igrejas.size():
		var m: Vector3 = igrejas[0]
		for q in igrejas: if q.distance_squared_to(o) < m.distance_squared_to(o): m = q
		if m.distance_to(o) < 1200: sino.global_position = m; faltam = (int(h) - 1) % 12 + 1; t_sino = 0
	ult_h = h
	if faltam > 0:
		t_sino -= dt
		if t_sino <= 0: faltam -= 1; t_sino = 2.1; badaladas += 1; sino.volume_db = -5; sino.play()

# ------------------------------------------------------------------ outros carros
func _escolher(o: Vector3) -> void:
	var l: Array = []
	for c in p.transito.carros: if c.visible: l.append(c)
	var pr = p.trab.get("prova"); if pr: for c in pr.rivais: if is_instance_valid(c): l.append(c)
	l = l.filter(func(c): return c.global_position.distance_squared_to(o) < 12000); l.sort_custom(func(a, b): return a.global_position.distance_squared_to(o) < b.global_position.distance_squared_to(o)); l = l.slice(0, CANAIS)
	for z in viz:
		if z.de != null and (not is_instance_valid(z.de) or z.de not in l): z.de = null
		elif z.de != null: l.erase(z.de)
	for c in l:
		for z in viz:
			if z.de == null and z.vol < .02:
				z.de = c; z.vol = 0; z.tipo = "rival" if c is Rival else "gasoleo" if c.get_instance_id() % 5 < 3 else "gasolina"; z.varia = .92 + .16 * fmod(c.get_instance_id() * .618, 1.0); z.m.stream = sons[z.tipo][0]; z.m.play(randf() * 2); z.r.play(randf() * 4); break
## regime do motor de um carro cuja caixa nao e simulada: cada mudanca cobre uma gama de velocidades
static func regime(v: float, rival: bool) -> float:
	var topo := [13.0, 22.0, 32.0, 43.0, 56.0, 75.0] if rival else [6.0, 11.0, 17.0, 24.0, 33.0, 50.0]; var cima := 6400.0 if rival else 2700.0
	for q in topo: if v < q * .97: return maxf(v / q * cima, 1100 if rival else 850)
	return cima
func _vozes(dt: float, o: Vector3) -> void:
	var vj: Vector3 = p.carro.linear_velocity
	for z in viz:
		var c = z.de if is_instance_valid(z.de) else null; z.vol = move_toward(z.vol, float(c != null), dt * 3.5)
		if c == null:
			if z.vol <= 0 and z.m.playing: z.m.stop(); z.r.stop()
			if z.vol > 0: Som.volume(z.m, linear_to_db(maxf(z.vol * .5, .0001))); Som.volume(z.r, linear_to_db(maxf(z.vol * .3, .0001)))
			continue
		var q: Vector3 = c.global_position + Vector3(0, .5, 0); z.m.global_position = q; z.r.global_position = q; var v: float = c.linear_velocity.length(); var u := (q - o).normalized(); var dop := clampf(343.0 / (343.0 + (c.linear_velocity - vj).dot(u)), .8, 1.25)
		var rv: bool = z.tipo == "rival"; var rot := regime(v, rv); z.tom = lerpf(z.tom, rot / sons[z.tipo][1] * z.varia, 1 - exp(-dt / .12)); z.m.pitch_scale = clampf(z.tom * dop, .2, 3); z.r.pitch_scale = clampf((.6 + v / 38) * dop, .4, 2.2)
		Som.volume(z.m, linear_to_db(maxf(z.vol * (1.5 if rv else .75 + .35 * clampf(c.acel_v / 2, 0, 1)), .0001))); Som.volume(z.r, linear_to_db(maxf(z.vol * clampf(v / 22, 0, 1.2), .0001)))
