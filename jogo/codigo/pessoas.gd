class_name Pessoas extends Node3D
## As pessoas da vila e as suas rotinas. Cada uma tem casa e uma agenda do dia (cafe de manha, trabalho, almoco, compras, regresso); a hora diz onde esta, mesmo que o jogador so chegue a meio.
## Ninguem e guardado nem simulado longe: a vila esta dividida em quadrados de CEL metros e as pessoas de cada um nascem sempre iguais, da mesma semente. So as MAXIMO mais perto se mexem e se desenham.
## Lojas e cafes vem dos letreiros do mapa (Horarios.tipo), as casas das moradas; portas, passeios e esplanadas procuram-se com as colisoes quando o jogador se aproxima. Nao ha nada escrito no mapa.
## Andam pela berma ou pelo passeio, olham antes de atravessar e fogem do carro. Nao tem corpo fisico. 'a_atravessar' diz ao transito quem esta na faixa de rodagem.
const CEL := 128.0; const ALCANCE := 125.0; const PERTO := 14.0; const MEIO := 38.0; const SOMBRA := 60.0; const MAXIMO := [10, 18, 28, 36]; const H := 120.0      # H: segundos a serio numa hora do jogo (principal.ritmo = 30)
const PASSO := 3.0; const POR_M := [5.5, 5.5, 6.5, 6.5]      # metros entre pontos de um percurso; fase do passo por metro, por corpo (os mais velhos dao passos mais curtos)
const DENTRO := -1; const PARAGEM := -2; const LONGE := -3      # o que se faz num sitio, alem das poses de Gente
enum {PARADO, ANDA, SENTA, LEVANTA}

class Sitio:      # porta: no chao, a frente da porta; n: para fora da parede; berma: por onde se chega da rua
	var nome := ""; var tipo := ""; var porta := Vector3.ZERO; var n := Vector3.BACK; var berma := Vector3.ZERO; var rua := {}; var pronto := false; var mau := false; var parede := true; var cad: Array = []; var volta: Array = []; var morada := Vector2.ZERO; var folha := Transform3D(); var tem_porta := false; var abre := 0.0; var pede := 0.0; var empregado: Senhora; var irma: Sitio; var caminho := PackedVector3Array(); var medida := Vector2(1.0, 2.1); var outras: Array = []
class Rota:
	var c := PackedVector3Array(); var larg := PackedFloat32Array(); var lado := PackedFloat32Array(); var q := PackedVector3Array(); var ok := PackedByteArray(); var na_rua := PackedByteArray(); var folga := PackedByteArray(); var L := 0.0; var mau := false      # ok: 0 por ver, 1 visto
class Pessoa:
	var corpo := 0; var cor := Color(); var pecas := 0; var var_ := 0; var esc := 1.0; var v := 1.3; var k := 0.0; var agenda: Array = []; var seg := -1; var sitio: Sitio; var faz := DENTRO
	var vivo := false; var est := PARADO; var pos := Vector3.ZERO; var ang := 0.0; var anda := 0.0; var fase := 0.0; var pose := 0; var pose2 := 0; var mist := 0.0; var t := 0.0; var extra := 0
	var rota: Rota; var tras := false; var ip := 0; var fim: Sitio; var fila := PackedVector3Array(); var fi := 0; var desv := Vector3.ZERO; var susto := 0.0; var espera := 0.0; var cad := -1; var ola := 0.0; var d2 := 0.0; var passa: Sitio

var p; var rede: Rede; var ligado := true; var maximo := 28; var cels := {}; var vivas: Array[Pessoa] = []; var a_atravessar: Array[Vector3] = []; var us := 0; var np := 0
var _sit := {}; var _mor := {}; var _par := {}; var _rotas := {}; var _casas := {}; var _mm: Array = []; var _mesas: MultiMesh; var _vaos: MultiMesh; var _folhas: MultiMesh; var _portas: Array[Sitio] = []; var _emp: Array[Sitio] = []; var _l_mesas: Array = []; var _t := 0.0; var _h := -1.0; var _q := 0; var _forma: CapsuleShape3D; var _fala_t := 0.0; var _chegadas: Array = []
var _dia := 0

func preparar(principal) -> void:
	p = principal; rede = p.trab.rede; physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF; _forma = CapsuleShape3D.new(); _forma.radius = .22; _forma.height = 1.2; var m := Gente.malhas()
	for g in 4:
		var par := []
		for l in 4:      # de perto, a meia distancia, de longe e so a sombra, feita com a malha de longe
			var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_colors = true; mm.use_custom_data = true; mm.mesh = m[g][mini(l, 2)]; mm.instance_count = 40; mm.visible_instance_count = 0; var mi := MultiMeshInstance3D.new(); mi.multimesh = mm; mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF if l < 3 else GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY; mi.visible = false; add_child(mi); par.append([mm, mi, 0, AABB()])
		_mm.append(par)
	_mesas = MultiMesh.new(); _mesas.transform_format = MultiMesh.TRANSFORM_3D; _mesas.mesh = _malha_mesa(); var mi := MultiMeshInstance3D.new(); mi.multimesh = _mesas; mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; add_child(mi); _vaos = _varias(_malha_vao()); _folhas = _varias(_malha_folha()); for v in [_vaos, _folhas]: v.visible_instance_count = 0
	_indice()
## uma amostra de cada material, para a placa grafica os preparar no ecra de carregamento
func amostras() -> Array:
	var l := []
	for m in [_mm[0][0][0].mesh, _mm[0][1][0].mesh, _vaos.mesh, _folhas.mesh, _mesas.mesh]:
		var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_colors = m != _mesas.mesh; mm.use_custom_data = l.size() < 2; mm.mesh = m; mm.instance_count = 1; mm.set_instance_transform(0, Transform3D()); var mi := MultiMeshInstance3D.new(); mi.multimesh = mm; mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; l.append(mi)
	return l
func _cel(x: float, z: float) -> Vector2i: return Vector2i(floori(x / CEL), floori(z / CEL))
## letreiros, casas e paragens do mapa por quadrado. Dois letreiros da mesma loja contam uma vez; os paineis dos campos de futebol (2,55 m, costas com costas) nao sao lojas
func _indice() -> void:
	var vistos := []
	_ler_portas(); if FileAccess.file_exists("res://pessoas/entradas.json"): _entradas = JSON.parse_string(FileAccess.get_file_as_string("res://pessoas/entradas.json"))
	for a in p.mundo.info["adereços"]:
		if a.t == "paragem": _par.get_or_add(_cel(a.x, a.z), []).append(a)
		if a.t != "loja" or is_equal_approx(a.w, 2.55): continue
		var nome: String = a.get("tx", a.k); var tipo := Horarios.tipo(nome); if tipo == "" or tipo == "gnr": continue
		var q := Vector2(a.x, a.z); if vistos.any(func(v): return v[0] == tipo and v[1].distance_to(q) < 9.0 or v[1].distance_to(q) < 2.5): continue
		vistos.append([tipo, q]); _sit.get_or_add(_cel(a.x, a.z), []).append([a, nome, tipo])
	for i in rede.nos: if rede.est[i].c not in ["motorway", "motorway_link"]: for q in rede.nos[i]: _nas.get_or_add(q[1], []).append(i)
	for m in p.mundo.info.moradas: _mor.get_or_add(_cel(m[0], m[1]), []).append(Vector2(m[0], m[1]))

# ------------------------------------------------------------------ o que se procura no mapa, com as colisoes
func _mapa_pronto(q: Vector3) -> bool: var b: Dictionary = p.mundo.blocos.get(p.mundo.bloco_em(q.x, q.z), {}); return b.size() > 0 and b.perto and b.passo >= 1
func _raio(a: Vector3, b: Vector3) -> Dictionary: return get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(a, b, 2))
func _solo(q: Vector3) -> float:
	var y: float = p.mundo.altura(q.x, q.z); var r := _raio(Vector3(q.x, maxf(y, q.y) + 1.1, q.z), Vector3(q.x, y - .3, q.z)); return maxf(y, r.position.y) if r else y
func _livre(q: Vector3) -> bool:
	var x := PhysicsShapeQueryParameters3D.new(); x.shape = _forma; x.collision_mask = 2; x.transform.origin = q + Vector3.UP * (.40 + _forma.height / 2); return get_world_3d().direct_space_state.intersect_shape(x, 1).is_empty()
func _passa(a: Vector3, b: Vector3) -> bool:      # sem postes nem muros pelo meio
	var x := PhysicsShapeQueryParameters3D.new(); x.shape = _forma; x.collision_mask = 2; x.transform.origin = a + Vector3.UP * (.45 + _forma.height / 2); x.motion = b - a; return get_world_3d().direct_space_state.cast_motion(x)[0] >= .99
func _reto(a: Vector3, b: Vector3) -> bool:      # anda-se a direito de a ate b, sem paredes nem degraus altos?
	var n := int(a.distance_to(b) / .4) + 1; var y := a.y
	for i in n + 1:
		var q := a.lerp(b, float(i) / n); q.y = y; q.y = _solo(q); if absf(q.y - y) > .36 or not _livre(q): return false
		y = q.y
	return true
static func _plano(v: Vector3) -> Vector3: return Vector3(v.x, 0, v.z).normalized()
static func rumo(d: Vector3) -> float: return atan2(-d.x, -d.z)

## portas que o mapa ja tem (tools/portas.py), da mais perto para a mais longe de q: [chao da porta, normal, largura, altura]
var _portas_mapa := {}
func _ler_portas() -> void:
	var f := FileAccess.get_file_as_bytes("res://pessoas/portas.bin").to_float32_array()
	for i in range(0, f.size() - 7, 8): _portas_mapa.get_or_add(Vector2i(floori(f[i] / 16), floori(f[i + 2] / 16)), []).append([Vector3(f[i], f[i + 1], f[i + 2]), Vector3(f[i + 3], 0, f[i + 4]).normalized(), f[i + 5], f[i + 6]])
func _portas_perto(q: Vector2, raio: float) -> Array:
	var l := []; var c := Vector2i(floori(q.x / 16), floori(q.y / 16))
	for dx in range(-1, 2): for dz in range(-1, 2): for a in _portas_mapa.get(c + Vector2i(dx, dz), []): if Vector2(a[0].x, a[0].z).distance_to(q) < raio: l.append(a)
	l.sort_custom(func(a, b): return Vector2(a[0].x, a[0].z).distance_squared_to(q) < Vector2(b[0].x, b[0].z).distance_squared_to(q)); return l
## entra pela porta 'a' se ela der para a parede e se se puder ir da rua ate la; os desvios sao ao longo da rua
func _usa_porta(s: Sitio, a: Array, desvios: Array) -> bool:
	var n: Vector3 = a[1]; var w: Vector3 = a[0]; var r := rede.perto(w, 1); if r.is_empty(): return false
	var f := w + n * .45; f.y = maxf(w.y, p.mundo.altura(f.x, f.z)); f.y = _solo(f); if absf(f.y - w.y) > .6 or not _livre(f): return false
	var e := float(p.mundo.estradas[r.i].w) * .5 + .7; var dr := _plano(r.dir).cross(Vector3.UP); var lado := signf((w - r.p).dot(dr))
	for k in desvios:
		var b: Vector3 = r.p + _plano(r.dir) * k + dr * lado * e; b.y = _solo(b); if b.distance_to(f) > 32: continue
		for meio in [Vector3.INF, f + n * 1.6, f + n * 3.5]:      # a direito, ou saindo primeiro em frente da porta
			var m: Vector3 = meio; if m != Vector3.INF: m.y = _solo(m)
			if _reto(b, f) if m == Vector3.INF else _reto(b, m) and _reto(m, f):
				s.rua = r; s.berma = b; s.porta = f; s.n = n; s.parede = true; s.caminho = PackedVector3Array() if m == Vector3.INF else PackedVector3Array([m]); s.medida = Vector2(a[2], a[3]); _por_porta(s, w + n * .01); return true
	return false
func _muda(s: Sitio) -> void: s.morada = s.outras.pop_back(); s.porta = Vector3(s.morada.x, p.mundo.altura(s.morada.x, s.morada.y), s.morada.y); s.pronto = false
var _entradas := {}
static func _v3(l: Array, i: int) -> Vector3: return Vector3(l[i], l[i + 1], l[i + 2])
static func _chave(s: Sitio) -> String: return "%s|%d|%d" % [s.nome, roundi(s.porta.x), roundi(s.porta.z)]
func _ver_sitio(s: Sitio) -> void:      # procura a porta e o caminho ate a berma
	_gasto += 1; s.pronto = true; var r := rede.perto(s.porta if s.morada == Vector2.ZERO else Vector3(s.morada.x, p.mundo.altura(s.morada.x, s.morada.y), s.morada.y), 1)
	if (r.is_empty() or Vector2(r.p.x - s.porta.x, r.p.z - s.porta.z).length() > 45) and s.outras.size(): _muda(s); return
	if r.is_empty() or Vector2(r.p.x - s.porta.x, r.p.z - s.porta.z).length() > 45: s.mau = true; return
	s.rua = r; var w := float(p.mundo.estradas[r.i].w) * .5; var dr := _plano(r.dir).cross(Vector3.UP)
	if s.tipo == "longe": s.berma = r.p - s.n * (w + .7); s.berma.y = _solo(s.berma); s.porta = s.berma; return
	if s.morada != Vector2.ZERO:      # casa: a fachada que se ve da rua. Com um muro alto a frente, fica-se pelo portao
		if s.tipo == "casa":
			for a in _portas_perto(s.morada, 13).slice(0, 3): if _usa_porta(s, a, [0.0, 3.0, -3.0]): return
		var c := Vector3(s.morada.x, 0, s.morada.y); var lado := signf((c - r.p).dot(dr)); var b: Vector3 = r.p + dr * lado * (w + .7); b.y = _solo(b); s.berma = b; var d := _plano(c - b); var h1 := _raio(b + Vector3.UP * 1.0, b + Vector3.UP + d * 22); var h2 := _raio(b + Vector3.UP * 2.5, b + Vector3.UP * 2.5 + d * 22)
		if s.tipo == "casa" and s.outras.is_empty() and h1 and _portas_perto(Vector2(h1.position.x, h1.position.z), 9).is_empty() and h2 and h1.position.distance_to(b) > 1.0 and absf(h1.position.distance_to(b) - h2.position.distance_to(b)) < 1.7:
			var f: Vector3 = h1.position - d * .42; f.y = b.y; f.y = _solo(f)
			if absf(h1.normal.y) < .2 and _reto(b, f): s.porta = f; s.n = _plano(h1.normal if h1.normal.dot(d) < 0 else -h1.normal); s.porta = h1.position + s.n * .42; s.porta.y = f.y; _por_porta(s, h1.position); return
		if s.outras.size() and s.tipo == "casa": _muda(s); return      # sem entrada a vista: muda-se para a casa do lado
		s.porta = b; s.parede = false; s.n = -d; return
	var feita: Variant = _entradas.get(_chave(s))      # entradas ja procuradas: --teste=pessoas entradas
	if feita is Array and _raio(_v3(feita, 0) + Vector3.UP, _v3(feita, 0) + Vector3.UP - Vector3(feita[3], 0, feita[4]) * 1.5):
		s.porta = _v3(feita, 0); s.n = Vector3(feita[3], 0, feita[4]); s.medida = Vector2(feita[5], feita[6]); for i in range(7, feita.size(), 3): s.caminho.append(_v3(feita, i))
		s.berma = s.caminho[-1]; s.caminho.remove_at(s.caminho.size() - 1); s.rua = rede.perto(s.berma, 1)
		if s.tipo in ["cafe", "bar", "restaurante", "padaria"]: _esplanada(s)
		if s.empregado == null: _por_porta(s, s.porta - s.n * .44)
		return
	var y: float = p.mundo.altura(s.porta.x, s.porta.z); var a := Vector3(s.porta.x, maxf(y, s.porta.y - 4.2), s.porta.z) + s.n * 1.6; a.y = _solo(a); var h := _raio(a + Vector3.UP * 1.1, a + Vector3.UP * 1.1 - s.n * 4.5)
	if h.is_empty(): s.mau = true; return
	if not p.esplanada.sitios.any(func(e): return e.o0.distance_to(s.porta) < 22 and Horarios.tipo(s.nome) == "cafe"):      # nesses tres a porta e a de quem serve
		for pt in _portas_perto(Vector2(h.position.x, h.position.z), 7):
			if pt[1].dot(s.n) < .7 or absf((pt[0] - h.position).dot(s.n)) > 1.5 or not _usa_porta(s, pt, [0.0, 3.0, -3.0, 7.0, -7.0, 11.0, -11.0]): continue
			if s.tipo in ["cafe", "bar", "restaurante", "padaria"]: _esplanada(s)
			return
	s.porta = h.position + s.n * .42; s.porta.y = a.y; s.porta.y = _solo(s.porta); var lado := signf((s.porta - r.p).dot(dr)); var melhor := false
	for k in [0.0, 2.0, -2.0, 4.0, -4.0, 7.0, -7.0, 10.0, -10.0]:
		var b: Vector3 = r.p + _plano(r.dir) * k + dr * lado * (w + .7); b.y = _solo(b)
		if b.distance_to(s.porta) < 32 and _reto(s.porta + s.n * .5, b): s.berma = b; melhor = true; break
	if not melhor: s.mau = true; return
	if s.tipo in ["cafe", "bar", "restaurante", "padaria"]: _esplanada(s)
	if s.empregado == null: _por_porta(s, h.position)
## lugares sentados: os das tres esplanadas onde o jogador se senta ou, se nao houver, uma ou duas mesas postas a porta onde houver espaco fora da estrada
func _esplanada(s: Sitio) -> void:
	if p.esplanada.existe:
		for i in p.esplanada.sitios.size():
			var e: Dictionary = p.esplanada.sitios[i]; if e.o0.distance_to(s.porta) > 22 or Vector3(s.porta - e.o0).dot(e.en) > 14: continue
			if not Horarios.tipo(s.nome) == "cafe": continue
			for j in e.cad.size(): var c: Dictionary = e.cad[j]; var d: Vector3 = e.eu * c.d.x + e.en * c.d.y; s.cad.append({p = e.o0 + e.eu * c.u + e.en * c.o + Vector3.UP * (c.y + .02), f = -d, m = Vector2(c.m), quem = null, dele = Vector2i(i, j), z = signf((e.eu * (e.meio.x - c.u) + e.en * (e.meio.y - c.o)).dot((-d).cross(Vector3.UP)))})
			s.empregado = p.esplanada.gente[i] if i < p.esplanada.gente.size() else null
			if s.empregado: _emp.append(s)
			if e.n == "Jardim Bar": for g in [[24.2, 5.0], [23.4, 3.65], [20.1, 3.2]]: var q: Vector3 = e.o0 + e.eu * g[0] + e.en * g[1]; q.y = maxf(_solo(q), e.chao + .02) if g[0] < 24 else _solo(q); s.volta.append(q)
			return
	var l := s.n.cross(Vector3.UP); var n := 0
	for k in [1.9, -1.9, 3.7, -3.7, 5.4, -5.4]:
		var c: Vector3 = s.porta + l * k + s.n * .75; c.y = _solo(c); var bom := true
		for q in [Vector2(0, 0), Vector2(.85, 0), Vector2(-.85, 0), Vector2(.85, .5), Vector2(-.85, .5)]:
			var w: Vector3 = c + l * q.x + s.n * q.y; w.y = _solo(w); var r: Dictionary = p.mundo.estrada_proxima(w, 30)
			if absf(w.y - c.y) > .07 or not _livre(w) or r.size() and Vector2(r.p.x - w.x, r.p.z - w.z).length() < float(p.mundo.estradas[r.i].w) * .5 + .5: bom = false; break
		var ant := s.porta; for q in s.caminho + PackedVector3Array([s.berma]): bom = bom and Geometry3D.get_closest_point_to_segment(c, ant, q).distance_to(c) > 1.25; ant = q
		if not bom or p.locais.casas.any(func(x): return x.global_position.distance_to(c) < 7) or p.trab.lojas.any(func(x): return x.paragens[0].p.distance_to(c) < 3.2): continue
		for g in [-1.0, 1.0]: s.cad.append({p = c + l * g * .62, f = -l * g, m = Vector2(c.x, c.z), quem = null, dele = Vector2i(-1, -1), z = signf(s.n.dot((-l * g).cross(Vector3.UP)))})
		_l_mesas.append(Transform3D(Basis(l, Vector3.UP, l.cross(Vector3.UP)), c)); n += 1; if n >= 2: break
	if n: _mesas.instance_count = _l_mesas.size(); for i in _l_mesas.size(): _mesas.set_instance_transform(i, _l_mesas[i])
func _varias(m: Mesh) -> MultiMesh:
	var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_colors = true; mm.mesh = m; mm.instance_count = 160; var mi := MultiMeshInstance3D.new(); mi.multimesh = mm; mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; mi.custom_aabb = AABB(Vector3(-9000, -200, -9000), Vector3(18000, 900, 18000)); add_child(mi); return mm
func _vertices(st: SurfaceTool, rug := .55) -> Mesh: var m := st.commit(); var mt := StandardMaterial3D.new(); mt.vertex_color_use_as_albedo = true; mt.roughness = rug; m.surface_set_material(0, mt); return m
## a porta de cada loja e de cada casa por onde alguem passa: vao escuro com caixilho e uma folha que se abre para fora
func _malha_vao() -> Mesh:
	var w: Mundo = p.mundo; var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); w._prim(st, w._cx(Vector3(.94, 2.06, .02)), Transform3D(Basis(), Vector3(0, 1.03, 0)), Color(.03, .03, .03)); w._prim(st, w._cx(Vector3(1.06, .07, .09)), Transform3D(Basis(), Vector3(0, 2.09, .03)), Color.WHITE)
	for k in [-1.0, 1.0]: w._prim(st, w._cx(Vector3(.06, 2.06, .09)), Transform3D(Basis(), Vector3(k * .5, 1.03, .03)), Color.WHITE)
	return _vertices(st)
func _malha_folha() -> Mesh:
	var w: Mundo = p.mundo; var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); var v := Color(.16, .19, .21)
	for k in [.045, .895]: w._prim(st, w._cx(Vector3(.09, 2.04, .04)), Transform3D(Basis(), Vector3(k, 1.02, 0)), Color.WHITE)
	for k in [[.16, .32], [1.02, .10], [1.99, .10]]: w._prim(st, w._cx(Vector3(.78, k[1], .04)), Transform3D(Basis(), Vector3(.47, k[0], 0)), Color.WHITE)
	for k in [[.645, .65], [1.505, .87]]: w._prim(st, w._cx(Vector3(.78, k[1], .015)), Transform3D(Basis(), Vector3(.47, k[0], 0)), v)
	w._prim(st, w._cx(Vector3(.03, .14, .09)), Transform3D(Basis(), Vector3(.86, 1.02, 0)), Color(.6, .6, .6)); return _vertices(st, .35)
const MADEIRAS := [Color(.34, .20, .12), Color(.80, .80, .78), Color(.20, .28, .22), Color(.45, .28, .16), Color(.30, .31, .33)]
func _pt(s: Sitio) -> Sitio: return s.irma if s.irma else s
func _por_porta(s: Sitio, parede: Vector3) -> void:
	for o in _portas: if o.folha.origin.distance_to(parede) < 1.3: s.irma = o; s.porta = o.porta; s.n = o.n; return
	if _portas.size() >= 160: return
	var x := Vector3.UP.cross(s.n).normalized(); s.folha = Transform3D(Basis(x * s.medida.x / 1.04, Vector3.UP * s.medida.y / 2.1, s.n), Vector3(parede.x, s.porta.y, parede.z) + s.n * .015); s.tem_porta = true; _portas.append(s); _todas_portas()
func _todas_portas() -> void:
	_vaos.visible_instance_count = _portas.size(); _folhas.visible_instance_count = _portas.size()
	for i in _portas.size(): var s := _portas[i]; var c: Color = MADEIRAS[hash(s.morada) % 5] if s.tipo == "casa" else Color(.72, .73, .74); _vaos.set_instance_transform(i, s.folha); _vaos.set_instance_color(i, c); _folhas.set_instance_color(i, c); _folha(i)
func _folha(i: int) -> void: var s := _portas[i]; _folhas.set_instance_transform(i, s.folha * Transform3D(Basis(Vector3.UP, -1.5 * smoothstep(0, 1, s.abre)), Vector3(-.47, 0, .05)))
func _passo_portas(dt: float) -> void:
	for s in _emp: if s.pede > -2: s.pede -= dt; if not p.esplanada.ativa(): s.empregado._fitas(dt)
	for i in _portas.size():
		var s := _portas[i]; if s.pede <= 0 and s.abre <= 0: continue
		s.abre = move_toward(s.abre, float(s.pede > 0), dt * 1.8); s.pede -= dt; _folha(i)
func _malha_mesa() -> Mesh:
	var w: Mundo = p.mundo; var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); var br := Color(.74, .74, .72); var mt := StandardMaterial3D.new(); mt.vertex_color_use_as_albedo = true; mt.roughness = .5
	w._prim(st, w._cil(.33, .33, .03, 14), Transform3D(Basis(), Vector3(0, .72, 0)), br); w._prim(st, w._cil(.03, .03, .70, 6), Transform3D(Basis(), Vector3(0, .36, 0)), Color(.3, .3, .31)); w._prim(st, w._cil(.20, .17, .03, 10), Transform3D(Basis(), Vector3(0, .015, 0)), Color(.3, .3, .31))
	for g in [-1.0, 1.0]:
		w._prim(st, w._cx(Vector3(.42, .035, .42)), Transform3D(Basis(), Vector3(g * .62, .44, 0)), br); w._prim(st, w._cx(Vector3(.03, .40, .42)), Transform3D(Basis(Vector3.BACK, -g * .12), Vector3(g * .85, .68, 0)), br)
		for x in [-.18, .18]: for z in [-.18, .18]: w._prim(st, w._cx(Vector3(.03, .44, .03)), Transform3D(Basis(), Vector3(g * .62 + x, .22, z)), br)
	var m := st.commit(); m.surface_set_material(0, mt); return m

# ------------------------------------------------------------------ quem mora e trabalha em cada quadrado
const CLIENTES := {cafe = 38, bar = 20, restaurante = 24, padaria = 28, mercado = 32, talho = 16, farmacia = 16, cabeleireiro = 10, moda = 14, florista = 8, servicos = 10, oficina = 5, pecas = 5, stand = 5, posto = 3, ctt = 14, saude = 18, escola = 16, desporto = 14, social = 14}
func _nova(r: RandomNumberGenerator, idade := -1) -> Pessoa:
	var x := Pessoa.new(); var velho := r.randf() < .36 if idade < 0 else idade == 1; x.corpo = (2 if velho else 0) + int(r.randf() < .5); x.k = r.randf(); x.v = r.randf_range(.85, 1.08) if velho else r.randf_range(1.05, 1.4); x.esc = r.randf_range(.95, 1.05)
	x.var_ = r.randi() % 8; x.cor = Color([0, 0, 1, 1, 2, 3, 3, 4, 5][r.randi() % 9] + 8 * ((r.randi() % 4) if not velho else 4 + r.randi() % 2), r.randi() % 20, r.randi() % 10)
	if x.corpo == 2 and r.randf() < .55 or x.corpo == 0 and r.randf() < .12: x.pecas |= Gente.P_BONE
	return x
var _volta_de := Vector3.INF; var _volta_l: Array = []
func _casa(c: Vector2i, r: RandomNumberGenerator, perto_de: Vector3) -> Sitio:
	if _volta_de != perto_de:
		_volta_de = perto_de; _volta_l = []
		for dx in range(-1, 2): for dz in range(-1, 2): for m in _mor.get(c + Vector2i(dx, dz), []): var d: float = m.distance_to(Vector2(perto_de.x, perto_de.z)); if d > 24 and d < 105: _volta_l.append(m)
	var l := _volta_l
	for dx in range(-1, 2): for dz in range(-1, 2): for m in _mor.get(c + Vector2i(dx, dz), []): var d: float = m.distance_to(Vector2(perto_de.x, perto_de.z)); if d > 24 and d < 105: l.append(m)
	if l.is_empty():      # sem casas por perto: vem do fundo da rua
		for i in 6:
			var q := perto_de + Vector3.RIGHT.rotated(Vector3.UP, r.randf() * TAU) * r.randf_range(85, 130); var e := rede.perto(q, 1)
			if e.size() and e.p.distance_to(perto_de) > 60: var f := Sitio.new(); f.tipo = "longe"; f.parede = false; f.porta = e.p; f.n = _plano(e.dir).cross(Vector3.UP) * (1.0 if r.randf() < .5 else -1.0); return f
		return null
	return _morada(l[r.randi() % l.size()], range(8).map(func(_i): return l[r.randi() % l.size()]))
## a casa de uma morada; quem la mora partilha a mesma porta. 'outras': casas a usar em vez desta se nao tiver entrada que se alcance da rua
func _morada(m: Vector2, outras: Array) -> Sitio:
	if _casas.has(m): return _casas[m]
	var s := Sitio.new(); s.tipo = "casa"; s.morada = m; s.outras = outras; s.porta = Vector3(m.x, p.mundo.altura(m.x, m.y), m.y); _casas[m] = s; return s
func _criar(c: Vector2i) -> void:
	var r := RandomNumberGenerator.new(); r.seed = hash([c, "gente"]); var gente: Array[Pessoa] = []; var sitios: Array[Sitio] = []; cels[c] = {gente = gente, sitios = sitios}
	for a in _sit.get(c, []): var s := Sitio.new(); s.nome = a[1]; s.tipo = a[2]; s.n = Vector3(sin(a[0].r), 0, cos(a[0].r)); s.porta = Vector3(a[0].x, a[0].y, a[0].z); sitios.append(s)
	var cafes: Array = sitios.filter(func(s): return s.tipo in ["cafe", "padaria"])
	for s in sitios:
		var h := Horarios.de(s.nome if s.nome != s.tipo else s.tipo); var a := h.x; var f := h.y if h.y > h.x else h.y + 24; var sempre := f - a >= 24; var cafe: Sitio = cafes[r.randi() % cafes.size()] if cafes.size() else null
		for i in (2 if s.tipo in ["mercado", "cafe", "restaurante"] else 1):      # quem la trabalha: cafe, abrir e varrer a porta, pausas, almoco e casa
			var x := _nova(r, 0); var casa := _casa(c, r, s.porta); if casa == null: break
			if s.tipo in ["cafe", "padaria", "talho", "mercado", "restaurante", "florista"]: x.pecas |= Gente.P_AVENTAL
			var e: float = a + i * 4.0 if not sempre else 8.0 + i * 6; var sai: float = minf(f, e + 10.5); var ag := []
			if cafe and cafe != s and i == 0 and r.randf() < .7 and Horarios.aberto(cafe.nome, e - .8): ag.append([e - .9, cafe, Gente.SENTADO_BEBE])
			ag.append([e - .15, s, Gente.VARRE if i == 0 and s.tipo != "escola" else DENTRO]); ag.append([e + .25, s, DENTRO]); var q: float = e + 2.2 + r.randf()
			while q < sai - .8: ag.append([q, s, [Gente.FUMA, Gente.TELEMOVEL, Gente.BRACOS, Gente.VARRE][r.randi() % 4]]); ag.append([q + r.randf_range(.12, .22), s, DENTRO]); q += r.randf_range(1.6, 2.8)
			ag.append([sai, casa, DENTRO]); _agenda(x, ag); gente.append(x)
		var par: Pessoa = null
		for i in CLIENTES.get(s.tipo, 1):
			var x := _nova(r, 1 if s.tipo in ["cafe", "social", "saude"] and r.randf() < .45 else -1); var casa := _casa(c, r, s.porta); if casa == null: break
			var ag := []; var vezes := 2 if x.corpo > 1 or s.tipo in ["cafe", "bar"] else 1; var saco := s.tipo in ["mercado", "padaria", "talho", "moda", "farmacia"]
			if s.tipo == "escola":      # criancas: entram as 9, saem ao fim da tarde
				x.corpo = r.randi() % 2; x.esc = r.randf_range(.66, .76); x.pecas = Gente.P_CRIANCA; x.v = 1.15; ag = [[a + .55 + r.randf() * .4, s, DENTRO], [16.6 + r.randf() * .9, casa, DENTRO]]; _agenda(x, ag); gente.append(x); continue
			for j in vezes:
				var q: float = a + (f - a) * clampf((j + r.randf()) / vezes, .02, .90) if s.tipo != "restaurante" else [12.2, 19.6][r.randi() % 2] + r.randf() * .9; if s.tipo in ["cafe", "padaria"] and r.randf() < .45: q = a + .2 + r.randf() * 2.6
				var dura := r.randf_range(1.3, 2.9) if s.tipo in ["cafe", "bar", "restaurante"] else r.randf_range(.15, .4); var o_que := Gente.SENTADO_BEBE if s.tipo in ["cafe", "bar", "padaria"] and r.randf() < .8 else DENTRO
				if par and r.randf() < .4 and j == 0 and par.agenda.size() > 1: q = par.agenda[0][0] + .04; o_que = Gente.CONVERSA; var o: Array = par.agenda[0]; o[2] = Gente.CONVERSA
				ag.append([q, s, o_que]); ag.append([q + dura, casa, DENTRO, Gente.P_SACO if saco else 0])
			_agenda(x, ag); gente.append(x); par = x if par == null else null
	# passeios, hortas e paragens: gente das casas do proprio quadrado
	var mor: Array = _mor.get(c, []); var n := mini(ceili(mor.size() / 2.0), 20) if mor.size() > 2 else 0
	for i in n:
		var x := _nova(r); var cm: Vector2 = mor[r.randi() % mor.size()]; var ali := Vector3(cm.x, p.mundo.altura(cm.x, cm.y), cm.y); var casa := _morada(cm, range(8).map(func(_i): return mor[r.randi() % mor.size()])); var ag := []; var q := r.randf_range(7.0, 11.0)
		if x.corpo == 2 and r.randf() < .35: x.pecas |= Gente.P_BENGALA
		var par: Array = _par.get(c, [])
		if par.size() and r.randf() < .5 and x.corpo < 2:      # vai apanhar a camioneta e volta nela ao fim do dia
			var a: Dictionary = par[r.randi() % par.size()]; var s := Sitio.new(); s.tipo = "paragem"; s.porta = Vector3(a.x, a.y, a.z); s.n = Vector3(sin(a.r), 0, cos(a.r)); ag = [[7.0 + r.randf() * 1.6, s, PARAGEM], [8.9, s, LONGE], [17.4 + r.randf() * 1.6, casa, DENTRO]]
		else:
			var dois := r.randf() < .4; var y := _nova(r, int(x.corpo > 1)); y.v = x.v; var ag2 := []
			while q < 20.5:
				var d := _casa(c, r, ali); if d == null: break
				var f := Sitio.new(); f.tipo = "passeio"; f.parede = false; f.morada = d.morada; f.porta = d.porta; var fica := r.randf_range(.95, 1.2); var faz: int = Gente.CONVERSA if dois else [Gente.TELEMOVEL, Gente.FUMA, Gente.BEBE][r.randi() % 3]
				ag.append([q, f, faz]); ag.append([q + fica, casa, DENTRO]); ag2.append([q + .012, f, faz]); ag2.append([q + fica + .012, casa, DENTRO]); q += r.randf_range(2.4, 4.6)
				if r.randf() < .35: ag.append([q - 1.0, casa, [Gente.VARRE, Gente.BEBE, Gente.FUMA][r.randi() % 3]]); ag.append([q - .6, casa, DENTRO])
			if dois and ag2.size(): _agenda(y, ag2); gente.append(y)
		if ag.size(): _agenda(x, ag); gente.append(x)
	sitios.append_array([])
func _agenda(x: Pessoa, ag: Array) -> void:
	for e in ag: e[0] = fposmod(e[0], 24)
	ag.sort_custom(func(a, b): return a[0] < b[0]); x.agenda = ag
func _seg(x: Pessoa) -> int:
	var i := x.agenda.size() - 1; var h: float = p.hora; while i >= 0 and x.agenda[i][0] > h: i -= 1
	return i if i >= 0 else x.agenda.size() - 1

# ------------------------------------------------------------------ percursos
## a pe nao ha sentidos proibidos: procura o caminho mais curto pelas ruas a volta, ate 420 m. Muito mais leve do que o GPS dos carros, que percorre a rede toda
var _nas := {}; var _viz := {}
func _vizinhos(n: int) -> Array:      # [no seguinte, rua, de, ate, metros]
	if _viz.has(n): return _viz[n]
	var v := []; _viz[n] = v
	for i in _nas.get(n, []):
		var l: Array = rede.nos[i]
		for j in l.size(): if l[j][1] == n: for o in [j - 1, j + 1]: if o >= 0 and o < l.size() and l[o][1] != n: v.append([l[o][1], i, l[j][0], l[o][0], _metros(i, l[j][0], l[o][0])])
	return v
func _metros(i: int, a: int, b: int) -> float:
	var t := 0.0; for k in range(mini(a, b), maxi(a, b)): t += rede._v(rede.est[i].p[k]).distance_to(rede._v(rede.est[i].p[k + 1]))
	return t
func _pontas(m: Dictionary) -> Array:      # [no, indice na rua, metros] antes e depois do ponto m
	var l: Array = rede.nos[m.i]; var antes := []; var depois := []
	for q in l: if q[0] <= m.k: antes = q
	for q in l: if q[0] > m.k and depois.is_empty(): depois = q
	var v := []; if antes.size(): v.append([antes[1], antes[0], _metros(m.i, antes[0], m.k) + m.p.distance_to(rede._v(rede.est[m.i].p[m.k]))])
	if depois.size(): v.append([depois[1], depois[0], _metros(m.i, m.k + 1, depois[0]) + m.p.distance_to(rede._v(rede.est[m.i].p[m.k + 1]))])
	return v
func _tracar(de: Vector3, ate: Vector3) -> PackedVector3Array:
	var A := rede.perto(de, 1); var B := rede.perto(ate, 1); var r := PackedVector3Array(); if A.is_empty() or B.is_empty(): return r
	r.append(A.p)
	if A.i == B.i:
		if A.k < B.k: r.append_array(rede._troco(A.i, A.k + 1, B.k))
		elif A.k > B.k: r.append_array(rede._troco(A.i, A.k, B.k + 1))
		r.append(B.p); return Rede.limpar(r)
	var longe := {}; var veio := {}; var aberto := {}; var fim := {}; var pa := _pontas(A)
	for q in pa: longe[q[0]] = q[2]; aberto[q[0]] = true; veio[q[0]] = [-1, A.i, A.k if q[1] <= A.k else A.k + 1, q[1]]
	for q in _pontas(B): fim[q[0]] = q
	var melhor := 420.0; var ult := -1
	while aberto.size():
		var n := -1; for k in aberto: if n < 0 or longe[k] < longe[n]: n = k
		aberto.erase(n); var d: float = longe[n]; if d >= melhor: break
		if fim.has(n) and d + fim[n][2] < melhor: melhor = d + fim[n][2]; ult = n
		for v in _vizinhos(n): if d + v[4] < longe.get(v[0], melhor): longe[v[0]] = d + v[4]; aberto[v[0]] = true; veio[v[0]] = [n, v[1], v[2], v[3]]
	if ult < 0: return PackedVector3Array()
	var partes := []; var n := ult
	while n >= 0: partes.append(veio[n]); n = veio[n][0]
	partes.reverse(); for v in partes: r.append_array(rede._troco(v[1], v[2], v[3]))
	r.append_array(rede._troco(B.i, fim[ult][1], B.k if fim[ult][1] <= B.k else B.k + 1)); r.append(B.p); return Rede.limpar(r)
func _rota(a: Sitio, b: Sitio) -> Rota:
	var k := [a.get_instance_id(), b.get_instance_id()]; if _rotas.has(k): return _rotas[k]
	var r := Rota.new(); _rotas[k] = r; var l := _tracar(a.berma, b.berma); if l.size() < 2 or Rede.comprimento(l) > 420: r.mau = true; return r
	var ant := l[0]; r.c.append(ant); var falta := PASSO
	for i in range(1, l.size()):
		var d := ant.distance_to(l[i])
		while d >= falta: ant = ant.move_toward(l[i], falta); r.c.append(ant); d -= falta; falta = PASSO
		falta -= d; ant = l[i]
	if r.c[-1].distance_to(l[-1]) > .8: r.c.append(l[-1])
	var n := r.c.size(); if n < 2: r.mau = true; return r
	r.q = r.c.duplicate(); r.ok.resize(n); r.na_rua.resize(n); r.folga.resize(n); r.larg.resize(n); r.lado.resize(n); r.L = (n - 1) * PASSO; var la := signf((a.berma - r.c[0]).dot(_perp(r, 0))); var lb := signf((b.berma - r.c[-1]).dot(_perp(r, n - 1))); var troca := clampi(int(n * .35), 0, n - 1)
	for i in n: r.lado[i] = la if i < troca else lb
	if la != lb: r.lado[troca] = 0
	return r
func _perp(r: Rota, i: int) -> Vector3: return _plano(r.c[mini(i + 1, r.c.size() - 1)] - r.c[maxi(i - 1, 0)]).cross(Vector3.UP)
## ponto i de um percurso: no passeio ou na berma, o mais afastado da estrada que la caiba. So se procura uma vez, quando alguem la vai passar
func _ponto(r: Rota, i: int) -> Vector3:
	if r.ok[i]: return r.q[i]
	var c := r.c[i]; var e := rede.perto(c, 1); var w := float(p.mundo.estradas[e.i].w) * .5 if e.size() else 2.5; var pr := _perp(r, i) * r.lado[i]; r.larg[i] = w; var achou := r.lado[i] == 0; var q := c; var y_ant := r.q[i - 1].y if i > 0 and r.ok[i - 1] else c.y
	if not achou:
		for k in [.80, 1.25, .45, .1, -.35, -.9]: q = c + pr * (w + k); q.y = maxf(y_ant, c.y) if absf(y_ant - c.y) < 1.5 else c.y; q.y = _solo(q); if absf(q.y - c.y) < 1.1 and _livre(q) and (not (i > 0 and r.ok[i - 1]) or _passa(r.q[i - 1], q)): achou = true; break
	if not achou: q = c + pr * maxf(w - .9, .5)
	q.y = _solo(q); r.q[i] = q; var la := _perp(r, i) * .34; r.folga[i] = int(_livre(q + la) and _livre(q - la)); r.ok[i] = 1 if _mapa_pronto(q) else 0; var o := rede.perto(q, 1); r.na_rua[i] = int(r.lado[i] == 0 or o.size() and o.d < float(p.mundo.estradas[o.i].w) * .5 - .25); return q

# ------------------------------------------------------------------ cada pessoa
func _surge(x: Pessoa, calmo: bool) -> void:      # poe-na onde a hora manda. 'calmo': o jogador pode estar a ver, por isso ninguem aparece do nada perto dele
	var i := _seg(x); var s: Sitio = x.agenda[i][1]; var antes: Array = x.agenda[i - 1]; var t := fposmod(p.hora - x.agenda[i][0], 24) * H
	if x.agenda[i][2] < 0 and x.agenda[i][2] != PARAGEM and (antes[1] == s or t * x.v > 430): return      # ja la esta dentro: nada para ver
	if not s.pronto:
		if not _mapa_pronto(s.porta): return
		_ver_sitio(s); return
	if s.mau: return
	x.seg = i; x.fim = s; x.extra = x.agenda[i][3] if x.agenda[i].size() > 3 else 0; var a: Sitio = antes[1]; x.est = PARADO; x.desv = Vector3.ZERO; x.susto = 0; x.espera = 0; x.anda = 0; x.mist = 0; x.fila = PackedVector3Array()
	if a != s:
		if not a.pronto:
			if not _mapa_pronto(a.porta): return
			_ver_sitio(a); return
		if not a.mau:
			if not _rotas.has([a.get_instance_id(), s.get_instance_id()]): _gasto += 1; _rota(a, s); return
			var r := _rota(a, s); var m := t * x.v
			if not r.mau and antes[2] != LONGE and m < r.L + 6:
				if m < 2 and calmo and not a.parede and _a_vista(a.porta): return
				x.rota = r; x.ip = clampi(int(m / PASSO), 0, r.c.size() - 1); var q := r.c[x.ip]
				if m < 4: x.pos = a.porta - (a.n * .95 if a.parede else Vector3.ZERO); x.ang = rumo(a.n); _sair(x, a); _vive(x); return
				if Vector2(q.x - p.carro.global_position.x, q.z - p.carro.global_position.z).length() > ALCANCE or not _mapa_pronto(q) or calmo and _a_vista(q): return
				x.pos = _ponto(r, x.ip); x.est = ANDA; x.fi = 0; x.ang = rumo(r.c[mini(x.ip + 1, r.c.size() - 1)] - r.c[maxi(x.ip - 1, 0)]); _vive(x); return
	x.sitio = s; x.faz = x.agenda[i][2]
	if x.faz == DENTRO or x.faz == LONGE or calmo and _a_vista(s.porta): return
	x.pos = s.porta; _chega(x); if x.faz == DENTRO: x.passa = null; x.est = PARADO; return
	if x.est == SENTA and x.fila.size(): x.pos = x.fila[-1]; x.fi = x.fila.size(); _acomoda(x)
	elif x.fila.size(): x.pos = x.fila[-1]; x.fila = PackedVector3Array(); x.est = PARADO; _para(x)
	_vive(x)
func _vive(x: Pessoa) -> void: x.vivo = true; x.t = 0; vivas.append(x)
func _morre(x: Pessoa) -> void: x.vivo = false; _larga(x); vivas.erase(x); x.seg = -1
func _larga(x: Pessoa) -> void:
	if x.cad >= 0 and x.sitio and x.cad < x.sitio.cad.size(): x.sitio.cad[x.cad].quem = null
	x.cad = -1
func _a_vista(q: Vector3) -> bool: var d := q.distance_to(p.cam.global_position); return d < 14 or d < 95 and p.cam.is_position_in_frustum(q + Vector3.UP)
## caminho de saida: de onde esta ate a berma
func _sair(x: Pessoa, s: Sitio) -> void:
	x.fila = PackedVector3Array(); if s.parede: x.fila.append(s.porta)
	if x.cad >= 0 and s.volta.size(): x.fila = PackedVector3Array(); for i in range(s.volta.size() - 1, -1, -1): x.fila.append(s.volta[i])
	if x.cad < 0 or s.volta.is_empty(): x.fila.append_array(s.caminho)
	x.fila.append(s.berma); x.fi = 0; x.est = ANDA; x.passa = _pt(s) if s.parede and x.cad < 0 and x.pos.distance_to(s.porta) > .6 and (x.pos - s.porta).dot(s.n) < 0 else null
func _parte(x: Pessoa, i: int) -> void:      # comeca a parte seguinte da agenda
	var s: Sitio = x.agenda[i][1]; var era := x.sitio; x.seg = i; x.extra = x.agenda[i][3] if x.agenda[i].size() > 3 else 0
	if s == era:
		x.faz = x.agenda[i][2]; _larga(x); _chega(x); _pose(x, Gente.DE_PE)
	else:
		if not s.pronto: if _mapa_pronto(s.porta): _ver_sitio(s)
		if x.agenda[i][2] == LONGE: x.faz = LONGE; return
		if s.pronto and s.mau or era == null or era.mau: x.faz = LONGE; return
		if not s.pronto: s.berma = s.porta      # ainda longe demais para ver a porta: vai-se andando para la
		var r := _rota(era, s); if r.mau: x.faz = LONGE; return
		x.fim = s; x.rota = r; x.ip = 0; _sair(x, era); _larga(x); _pose(x, Gente.DE_PE); x.sitio = null
func _entrada(x: Pessoa, s: Sitio, dentro: bool) -> PackedVector3Array:
	var l := PackedVector3Array(); if x.pos.distance_to(s.porta) > 3: l = s.caminho.duplicate(); l.reverse()
	l.append(s.porta); if dentro: l.append(s.porta - s.n * .95)
	return l
func _chega(x: Pessoa) -> void:      # esta a porta de x.sitio: o que vai fazer ali
	var s := x.sitio; var l := s.n.cross(Vector3.UP); x.est = ANDA; x.fi = 0; x.passa = null
	if x.faz == Gente.CONVERSA and s.tipo != "passeio" and vivas.filter(func(y): return y != x and y.sitio == s and y.faz == Gente.CONVERSA).size() > 1: x.faz = DENTRO      # ja ha quem converse a porta
	if x.faz == DENTRO or x.faz == LONGE: x.fila = _entrada(x, s, true) if s.parede else PackedVector3Array([s.porta]); x.passa = _pt(s) if s.parede else null; return
	if x.faz in [Gente.SENTADO_BEBE, Gente.LE, Gente.SENTADO]:
		if x.pos.distance_to(s.porta) > 3 and s.volta.is_empty(): x.fila = _entrada(x, s, false)
		x.cad = _lugar(s, x.k)
		if x.cad >= 0:
			var c: Dictionary = s.cad[x.cad]; c.quem = x; var z: Vector3 = c.f.cross(Vector3.UP) * (c.z if c.z != 0 else 1.0)
			for v in s.volta: x.fila.append(v)
			x.fila.append(c.p + z * .55 - c.f * .1); x.est = SENTA; return
		x.faz = DENTRO; x.passa = _pt(s); x.fila = _entrada(x, s, true); return
	var q := s.porta + s.n * .45
	if x.faz == Gente.CONVERSA: var par := _par_de(x); q += l * (1.7 if par == null else 1.7 + 1.1)
	elif x.faz == PARAGEM: q = s.porta - s.n * (.9 + .5 * x.k) + l * (x.k * 2.4 - 1.2)
	elif s.tipo != "passeio": q += l * (1.2 if x.k < .5 else -1.2) * (1 + x.k * .4)
	q.y = _solo(Vector3(q.x, s.porta.y, q.z)); if not _livre(q) or absf(q.y - s.porta.y) > .5 or not _passa(s.porta, q): q = s.porta if s.tipo != "paragem" else s.porta + (s.berma - s.porta).normalized() * .7
	x.fila = PackedVector3Array([q])
## escolhe cadeira: ao lado de quem ja la esta ou numa mesa vazia. Nas esplanadas onde o jogador se senta fica sempre pelo menos uma mesa livre
func _lugar(s: Sitio, k: float) -> int:
	var mesas := {}; for c in s.cad: var g: Array = mesas.get_or_add(c.m, [0, c.dele.x >= 0]); g[0] += int(c.quem != null or _do_jogador(c)) * (1 if c.quem != null else 9)
	var vazias := mesas.values().filter(func(g): return g[0] == 0).size(); var junto := []; var novas := []
	for i in s.cad.size():
		var c: Dictionary = s.cad[i]; var g: Array = mesas[c.m]; if c.quem != null or g[0] >= 9: continue
		if g[0] > 0: junto.append(i)
		elif not g[1] or vazias > 1: novas.append(i)
	var l := junto if junto.size() and (k < .5 or novas.is_empty()) else novas; return l[int(k * 997) % l.size()] if l.size() else -1
func _do_jogador(c: Dictionary) -> bool: return c.dele.x >= 0 and p.esplanada.ativa() and p.esplanada.qual == c.dele.x and p.esplanada.estado == "sentado" and Vector2(p.esplanada.cadeiras[p.esplanada.lugar].m) == c.m
## ha alguem na mesa da cadeira j da esplanada i? O jogador nao se senta ao colo de ninguem
func ocupada(i: int, j: int) -> bool: var m: Vector2 = p.esplanada.sitios[i].cad[j].m; return vivas.any(func(x): return x.cad >= 0 and x.sitio and x.sitio.cad[x.cad].dele.x == i and x.sitio.cad[x.cad].m == m)
func _par_de(x: Pessoa) -> Pessoa:
	for y in vivas: if y != x and y.sitio == x.sitio and y.faz == Gente.CONVERSA: return y
	return null
func _acomoda(x: Pessoa) -> void:      # senta-se
	var c: Dictionary = x.sitio.cad[x.cad]; var outro: bool = x.sitio.cad.any(func(o): return o.quem != null and o.quem != x and o.m == c.m); x.est = SENTA; x.ang = rumo(c.f); x.pos = c.p
	_pose(x, Gente.SENTADO_CONVERSA if outro and x.k < .5 else Gente.LE if not outro and x.k < .35 and p.mundo.noite < .3 else Gente.SENTADO_BEBE)
const OBJETO := {Gente.BEBE: Gente.P_CHAVENA, Gente.SENTADO_BEBE: Gente.P_CHAVENA, Gente.TELEMOVEL: Gente.P_TELEMOVEL, Gente.VARRE: Gente.P_VASSOURA, Gente.CAVA: Gente.P_ENXADA, Gente.LE: Gente.P_JORNAL}
func _pose(x: Pessoa, q: int) -> void:
	if x.mist > .5: x.pose = x.pose2
	x.pose2 = q; x.mist = .001 if x.pose != q else 0.0
func _para(x: Pessoa) -> void:      # chegou ao sitio onde fica de pe
	var s := x.sitio
	match x.faz:
		PARAGEM: _pose(x, [Gente.TELEMOVEL, Gente.BOLSOS, Gente.DE_PE, Gente.BRACOS][int(x.k * 40) % 4]); x.ang = rumo(s.n)
		LONGE: _pose(x, Gente.TELEMOVEL)
		Gente.CONVERSA:
			var y := _par_de(x); _pose(x, Gente.CONVERSA if y else Gente.TELEMOVEL); if y: x.ang = rumo(y.pos - x.pos); if y.est == PARADO: y.ang = rumo(x.pos - y.pos); _pose(y, Gente.CONVERSA)
		_: _pose(x, x.faz if x.faz >= 0 else Gente.DE_PE); x.ang = rumo(s.n) + (x.k - .5)
func _passo(x: Pessoa, dt: float) -> void:
	x.t += dt; var vel := 0.0; var alvo := x.pos; var base := x.pos; var anda := false
	if x.est == ANDA or x.est == SENTA and x.fi < x.fila.size():
		var tem := x.fi < x.fila.size(); var nx := x.fim if x.sitio == null else x.sitio
		if tem and (x.sitio != null or x.ip == 0): alvo = x.fila[x.fi]; anda = true
		elif x.rota and x.sitio == null and x.ip < x.rota.c.size():
			alvo = _ponto(x.rota, x.ip); anda = true; var fr := _plano(x.rota.c[mini(x.ip + 1, x.rota.c.size() - 1)] - x.rota.c[maxi(x.ip - 1, 0)]); alvo += fr.cross(Vector3.UP) * (.10 + .22 * x.k) * float(x.rota.folga[x.ip])      # cada um pela sua direita
			if (alvo - x.pos).dot(fr) < -.3 and x.ip < x.rota.c.size() - 1: x.ip += 1; return
			if x.rota.na_rua[x.ip] and not (x.ip > 0 and x.rota.na_rua[x.ip - 1]) and _vem_carro(alvo): anda = false; x.espera += dt; if x.espera > 14: anda = true
		elif x.sitio == null:      # acabou a rua: falta a porta
			if not nx.pronto: if _mapa_pronto(nx.porta): _ver_sitio(nx)
			if not nx.pronto and nx.outras.size(): return
			if not nx.pronto or nx.mau: x.faz = LONGE; x.est = PARADO
			else: x.sitio = nx; x.seg = _seg(x) if x.agenda[_seg(x)][1] == nx else x.seg; x.faz = x.agenda[x.seg][2]; _chega(x); return
		if x.sitio and x.fi >= x.fila.size() and x.est == ANDA:
			if x.faz == DENTRO:
				if x.sitio.parede or not _a_vista(x.pos): _morre(x); return
				x.faz = LONGE
			x.est = PARADO; _para(x)
		if x.passa:      # primeiro abre a porta, depois passa
			var f := (x.pos - x.passa.porta).dot(x.passa.n); var pt := x.passa; if x.pos.distance_to(pt.porta) < 1.5: pt.pede = .5; if pt.empregado: pt.empregado.segura()
			if x.sitio == null and f > .2: x.passa = null
			elif pt.tem_porta and pt.abre < .75 and (x.fi >= x.fila.size() - 1 or x.sitio == null) and absf(f) < 1.3: anda = false
		if anda:
			x.espera = 0.0 if not x.rota or x.sitio or not x.rota.na_rua[mini(x.ip, x.rota.c.size() - 1)] else x.espera; var d := alvo - x.pos; var dh := Vector2(d.x, d.z).length(); vel = x.v * (2.2 if x.susto > 0 else 1.0)
			if dh < .30 or dh < vel * dt * 1.5:
				if tem and (x.sitio != null or x.ip == 0):
					x.fi += 1; if x.est == SENTA and x.fi >= x.fila.size(): _acomoda(x); return
				else: x.ip += 1
			else:
				x.ang = rotate_toward(x.ang, rumo(d), dt * 5.0); var vira := absf(angle_difference(x.ang, rumo(d))); vel *= clampf(1.3 - vira, .15, 1); var q := x.pos + Vector3(d.x, 0, d.z).limit_length(vel * dt); q.y = lerpf(x.pos.y, alvo.y, clampf(vel * dt / maxf(dh, .05), 0, 1)); x.pos = q
	elif x.est == PARADO or x.est == SENTA:
		if x.faz == LONGE and (not _a_vista(x.pos) or x.d2 > 6400): _morre(x); return
		if x.sitio or x.faz == LONGE: var i := _seg(x); if i != x.seg and x.agenda[i][1] != null and x.faz != LONGE: _parte(x, i)
	x.anda = move_toward(x.anda, (2.0 if x.susto > 0 and x.desv.length() > .1 else 1.0) if vel > .05 or x.susto > 0 else 0.0, dt * 4); x.fase = fposmod(x.fase + dt * maxf(vel, 2.6 if x.susto > 0 else 0.0) * (POR_M[x.corpo] if x.anda <= 1.2 else 4.0) / x.esc, TAU)
	if x.mist > 0: x.mist += dt * 1.7; if x.mist >= 1: x.pose = x.pose2; x.mist = 0
	if x.ola > 0: x.ola -= dt; if x.ola <= 0 and x.pose2 == Gente.ACENA: _pose(x, Gente.DE_PE if x.est == ANDA else x.faz if x.faz >= 0 else Gente.DE_PE)
func _vem_carro(q: Vector3) -> bool:
	for c in p.transito.carros + [p.carro]:
		if not c.visible: continue
		var d: Vector3 = q - c.global_position; var v: Vector3 = c.linear_velocity; var l := d.length(); if l < 45 and v.length() > 1.5 and v.normalized().dot(d / maxf(l, .1)) > .8 and l / v.length() < 4.0: return true
	return false
## foge do carro do jogador e, se ele estiver parado no caminho, contorna-o
func _desvia(x: Pessoa, dt: float) -> void:
	var c: Carro = p.carro; var t: Transform3D = c.global_transform; var q := t.affine_inverse() * (x.pos + x.desv); var v: Vector3 = c.linear_velocity; var vl := v.length(); var quer := Vector3.ZERO; x.susto = maxf(0, x.susto - dt)
	if absf(q.y) < 3 and absf(q.x) < 7 and absf(q.z) < 34:
		var lado := signf(q.x) if absf(q.x) > .05 else (1.0 if x.k > .5 else -1.0); var fora := t.basis.x * lado; fora.y = 0
		if vl > 2.5:
			var d := x.pos + x.desv - c.global_position; d.y = 0; var ao := d.dot(v / vl); var longe := (d - v / vl * ao).length()
			if ao > -1 and ao / vl < 1.5 and longe < 2.0: quer = x.desv + fora * 2.4; _assusta(x); x.susto = 1.4
		if absf(q.x) < 1.35 and absf(q.z) < 2.75: quer = x.desv + fora * (1.4 - absf(q.x)); if absf(q.x) < 1.0: x.desv += fora * (1.02 - absf(q.x))      # nunca fica dentro do carro
	elif x.cad < 0 and x.passa == null:      # da passagem a quem vem de frente ou anda colado
		for y in vivas:
			if y == x or y.cad >= 0: continue
			var s := x.pos + x.desv - y.pos - y.desv; s.y = 0; if s.length_squared() < .42: quer = x.desv + (s.normalized() if s.length() > .05 else Vector3.RIGHT.rotated(Vector3.UP, x.k * TAU)) * .25
	if quer != Vector3.ZERO: x.desv = x.desv.move_toward(quer.limit_length(4), dt * (4.5 if x.susto > 0 else 1.6))
	elif x.susto <= 0 and x.desv != Vector3.ZERO: x.desv = x.desv.move_toward(Vector3.ZERO, dt * 1.1); var g := t.affine_inverse() * (x.pos + x.desv); if absf(g.x) < 1.35 and absf(g.z) < 2.75 and absf(g.y) < 3: x.desv += t.basis.x * signf(g.x) * .02
	if c.buzina and x.ola <= 0 and x.cad < 0 and x.d2 < 400 and vl < 14 and x.pose2 != Gente.VARRE and x.pose2 != Gente.BENGALA: x.ola = 1.8; _pose(x, Gente.ACENA); if x.est == PARADO: x.ang = rumo(c.global_position - x.pos)
const SUSTOS := ["Cuidado, homem de Deus!", "Olhe por onde anda!", "Ó amigo, isto é um passeio!", "Ia-me levando os sapatos!", "Mais devagar, que há gente!", "Ai, Jesus!"]
func _assusta(x: Pessoa) -> void:
	if x.susto > 0: return
	if x.cad >= 0: _larga(x); x.faz = DENTRO; _chega(x)
	_pose(x, Gente.DE_PE); if _fala_t <= 0 and x.d2 < 500: _fala_t = 25; p.dizer("“%s”" % SUSTOS.pick_random())

# ------------------------------------------------------------------ ciclo
func ligar(v: bool) -> void:
	ligado = v; if not v: limpar()
func limpar() -> void:
	for x in vivas.duplicate(): _morre(x)
	a_atravessar.clear(); _desenha()
## onde as contas comecam depois de um salto de sitio ou de hora: todos aparecem logo nos seus lugares
func repovoar() -> void: limpar(); _h = -1
func passo(dt: float) -> void:
	if not ligado or dt <= 0: return
	var t0 := Time.get_ticks_usec(); np += 1; dt = minf(dt, .1); var o: Vector3 = p.carro.global_position; var salto := _h < 0 or absf(angle_difference(p.hora / 24 * TAU, _h / 24 * TAU)) > .02 or _chegou_de_longe(o); _h = p.hora; _t -= dt; _fala_t -= dt
	if salto: _solto = 1.5; _volta.clear(); for x in vivas.duplicate(): _morre(x)
	_solto = maxf(0, _solto - dt)
	if _t <= 0 or _solto > 0: _t = .25; _escolher(o, _solto > 0)
	var par := np % 2; a_atravessar.clear()
	for i in range(vivas.size() - 1, -1, -1):
		var x := vivas[i]; x.d2 = x.pos.distance_squared_to(p.cam.global_position); var longe := x.d2 > 3600
		if longe and i % 2 != par: continue
		_passo(x, dt * (2 if longe else 1)); if not x.vivo: continue
		if x.d2 < 1600 or x.desv != Vector3.ZERO: _desvia(x, dt * (2 if longe else 1))
		if x.est == ANDA and x.rota and x.sitio == null and x.ip < x.rota.c.size() and x.rota.na_rua[x.ip] and x.anda > .1: a_atravessar.append(x.pos + x.desv)
	_passo_portas(dt); _desenha(); us += Time.get_ticks_usec() - t0
var _ult := Vector3.INF
func _chegou_de_longe(o: Vector3) -> bool: var r := _ult != Vector3.INF and _ult.distance_to(o) > 60; _ult = o; return r
var _volta: Array = []; var _solto := 0.0; var _gasto := 0      # depois de um salto, pouco mais de um segundo em que as pessoas podem aparecer a vista, umas poucas por imagem
func _escolher(o: Vector3, tudo: bool) -> void:
	for i in range(vivas.size() - 1, -1, -1): var x := vivas[i]; if Vector2(x.pos.x - o.x, x.pos.z - o.z).length() > ALCANCE + 25 or x.pos.y < o.y - 300: _morre(x)
	if _volta.is_empty():
		_volta = []; var c := _cel(o.x, o.z)
		for k in cels.keys(): if maxi(absi(k.x - c.x), absi(k.y - c.y)) > 4: _esquece(k)
		for dx in range(-2, 3): for dz in range(-2, 3):
			var k := c + Vector2i(dx, dz); var m := Vector2((k.x + .5) * CEL - o.x, (k.y + .5) * CEL - o.z).length(); if m > ALCANCE + 90 or not p.mundo.no_mapa((k.x + .5) * CEL, (k.y + .5) * CEL, 0): continue
			if not cels.has(k): _criar(k); return      # um quadrado novo de cada vez
			_volta.append_array(cels[k].gente.filter(func(x): return not x.vivo))
		_volta.sort_custom(func(a, b): return _longe(a, o) > _longe(b, o))
	var t0 := Time.get_ticks_usec(); var cheio := ceili(maximo * lerpf(.35, 1.0, Horarios.movimento(p.hora)))
	while _volta.size() and vivas.size() < cheio and Time.get_ticks_usec() - t0 < (2500 if tudo else 400): 
		var x: Pessoa = _volta.pop_back(); var g0 := _gasto
		if not x.vivo: _surge(x, not tudo)
		if _gasto > g0: _volta.append(x); if not tudo: break      # procurou uma porta ou um caminho: continua na proxima vez
	if vivas.size() >= cheio: _volta.clear()
func _longe(x: Pessoa, o: Vector3) -> float: var s: Sitio = x.agenda[_seg(x)][1]; return s.porta.distance_squared_to(o)
func _esquece(k: Vector2i) -> void:
	for x in cels[k].gente: if x.vivo: _morre(x)
	var usa := {}
	for c in cels: if c != k: for x in cels[c].gente: for e in x.agenda: usa[e[1]] = true; if e[1].irma: usa[e[1].irma] = true
	var ids := {}; for x in cels[k].gente: for e in x.agenda: if not usa.has(e[1]): ids[e[1].get_instance_id()] = true; _casas.erase(_casas.find_key(e[1]))
	for r in _rotas.keys(): if ids.has(r[0]) or ids.has(r[1]): _rotas.erase(r)
	var antes := _l_mesas.size(); for s in cels[k].sitios: for c in s.cad: if c.dele.x < 0: _l_mesas = _l_mesas.filter(func(t): return Vector2(t.origin.x, t.origin.z).distance_to(c.m) > .05)
	var np_ := _portas.size(); _portas = _portas.filter(func(t): return usa.has(t)); if _portas.size() != np_: _todas_portas()
	_emp = _emp.filter(func(t): return t not in cels[k].sitios)
	if _l_mesas.size() != antes: _mesas.instance_count = _l_mesas.size(); for i in _l_mesas.size(): _mesas.set_instance_transform(i, _l_mesas[i])
	cels.erase(k)
func _desenha() -> void:
	for g in _mm: for l in g: l[2] = 0
	for x in vivas:
		var l: Array = _mm[x.corpo][int(x.d2 > PERTO * PERTO) + int(x.d2 > MEIO * MEIO)]; var i: int = l[2]; if i >= 40: continue
		if x.d2 > 900 and not p.cam.is_position_in_frustum(x.pos + Vector3.UP): continue      # atras de quem ve, so as de perto: a sombra ainda se pode ver
		var b := Basis(Vector3.UP, x.ang); if x.susto > 0 and x.desv.length() > .3: b = Basis(Vector3.UP, rumo(x.desv))
		var pose := x.pose2 if x.mist > .5 else x.pose; var pc: int = x.pecas | x.extra | (OBJETO.get(pose, 0) if x.est != ANDA or pose == Gente.TELEMOVEL else 0); if pc & Gente.P_BENGALA and (x.cad >= 0 or pose == Gente.ACENA): pc &= ~Gente.P_BENGALA
		if x.susto > 0: pc &= ~(Gente.P_VASSOURA | Gente.P_JORNAL | Gente.P_CHAVENA)
		var q0 := x.pose; if pc & Gente.P_BENGALA and q0 == Gente.DE_PE: q0 = Gente.BENGALA
		var tf := Transform3D(b.scaled(Vector3.ONE * x.esc), x.pos + x.desv); var dados := Color(q0 + 32 * x.pose2, smoothstep(0, 1, x.mist), x.fase, x.anda); var cor := Color(x.cor.r, x.cor.g, x.cor.b, pc + 4096 * x.var_)
		for o in ([l, _mm[x.corpo][3]] if x.d2 <= SOMBRA * SOMBRA else [l]):
			var k: int = o[2]; if k >= 40: continue
			o[0].set_instance_transform(k, tf); o[0].set_instance_custom_data(k, dados); o[0].set_instance_color(k, cor); o[2] = k + 1; var cx := AABB(tf.origin - Vector3(1.2, .3, 1.2), Vector3(2.4, 2.6, 2.4)); o[3] = cx if k == 0 else o[3].merge(cx)
	for g in _mm: for l in g:
		if l[2] > 0: l[1].custom_aabb = l[3]
		if l[0].visible_instance_count != l[2]: l[0].visible_instance_count = l[2]; l[1].visible = l[2] > 0
