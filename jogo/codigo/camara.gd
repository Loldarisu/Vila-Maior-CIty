class_name Camara extends Camera3D
## Camaras do jogo: 0 exterior, 1 afastada, 2 interior, 3 capo. As exteriores sao molas amortecidas: seguem o carro sem saltos nem tremores.
var p; var modo := 0; var orb := Vector2.ZERO; var orb_t := 0.0; var perto := 1.0      # menos de 1 aproxima: a garagem usa-o para mostrar as jantes
var _rumo := 0.0; var _w := 0.0; var _y := 0.0; var _vy := 0.0; var _recuo := 0.0; var _livre := 9.0; var _olha := 0.0; var _abre := 0.0; var _abalo := 0.0; var _in := Vector3.ZERO; var _t := 0.0; var _rola := 0.0; var _seco := true; var _terra := 0.0
const DIST := [4.9, 7.3]

func usar(m: int) -> void: modo = m; near = .06 if m == 2 else .12; orb = Vector2.ZERO; _seco = true
func abalar(x: float) -> void: _abalo = maxf(_abalo, minf(x, 1))
func rato(rel: Vector2) -> void: orb += rel * Vector2(-.004, -.003); orb.y = clampf(orb.y, -.5, .9); orb_t = 1.6
## mola criticamente amortecida: devolve [posicao, velocidade]
static func mola(x: float, v: float, alvo: float, w: float, dt: float) -> Vector2:
	var e := x - alvo; var k := exp(-w * dt); var c := v + w * e; return Vector2(alvo + (e + c * dt) * k, (v - w * c * dt) * k)

## a vista da garagem v = [rumo, balanco, altura, distancia, desvio] tem muros ou casas pelo meio?
func tapada(v: Array) -> bool:
	var t: Transform3D = p.carro.global_transform; var an := _rumo + float(v[0]); var dq := Vector3(-sin(an), 0, -cos(an)); var q: Vector3 = t.origin - dq * DIST[0] * v[3] + dq.cross(Vector3.UP) * v[4] + Vector3.UP * (1.24 + sin(.13 - v[2]) * DIST[0] * v[3])
	for a in [Vector3(0, .45, -1.9), Vector3(0, .45, 1.9), Vector3(0, 1.0, 0)]:
		if get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(t * a, q, 2)): return true
	return false

func passo(dt: float) -> void:
	dt = minf(dt, .05); _t += dt; var c: Carro = p.carro; var t := c.get_global_transform_interpolated(); var b := t.basis; var js := Vector2(Input.get_joy_axis(0, JOY_AXIS_RIGHT_X), Input.get_joy_axis(0, JOY_AXIS_RIGHT_Y)); var tras := PI if p.jogando and Input.is_action_pressed("tras") else 0.0
	if js.length() > .15 and p.jogando: orb = Vector2(-js.x * 2.6, -js.y * .5); orb_t = .3
	orb_t -= dt
	if orb_t < 0 and absf(c.vel) > 2: orb = orb.lerp(Vector2.ZERO, 1 - exp(-dt * 3))
	var ab: float = p.d.abano; var sp := absf(c.vel); var g := c.acel_g; _abalo = move_toward(_abalo, 0, dt * 2.4); _abre = lerpf(_abre, smoothstep(3.0, 50.0, sp) * 17.0, 1 - exp(-dt * 2.5))
	var solta := 0.0
	for r in c.rodas: solta += .25 * float(r.toca and Carro.SUP[r.sup][2] > .004)
	_terra = lerpf(_terra, solta, 1 - exp(-dt * 5)); var terra := _terra
	var am := ab * (_abalo * _abalo * .16 + smoothstep(30.0, 75.0, sp) * .005 + terra * minf(sp / 20, 1) * .012); var tr := Vector3(sin(_t * 37.0) + sin(_t * 23.3), sin(_t * 41.0 + 1.7) + sin(_t * 29.1), 0) * am * .5
	if modo < 2: _exterior(dt, c, t, tras, sp, g, ab, tr)
	else:
		var o := c.v3("olhos", Vector3(-.36, 1.17, .16)) if modo == 2 else c.v3("capo", Vector3(0, 1.13, -.72))
		if modo == 2: _in = _in.lerp(Vector3(-g.x * .024, -g.y * .010, -g.z * .030).limit_length(.06) * ab, 1 - exp(-dt * 6)); o += _in
		_olha = lerpf(_olha, (-c.direc * .16 + clampf(c.beta, -.5, .5) * -.45) * minf(sp / 8, 1), 1 - exp(-dt * 4)); global_transform = Transform3D(b * Basis(Vector3.UP, orb.x + tras + (_olha if tras == 0.0 else 0.0)) * Basis(Vector3.RIGHT, orb.y - .035), t * (o + tr * .35)); fov = p.d.fov + 4 + _abre * .5
	_seco = false

func _exterior(dt: float, c: Carro, t: Transform3D, tras: float, sp: float, g: Vector3, ab: float, tr: Vector3) -> void:
	var f := -t.basis.z; f.y = 0; f = f.normalized(); var v := c.linear_velocity; v.y = 0
	if sp > 4 and c.vel > 0: f = f.lerp(v.normalized(), .55 * smoothstep(4.0, 10.0, sp)).normalized()      # numa derrapagem a camara mostra para onde se vai
	var alvo := atan2(-f.x, -f.z); var chao := t.origin.y
	if _seco: _rumo = alvo; _w = 0; _y = chao; _vy = 0; _livre = 9; _recuo = 0
	alvo = _rumo + wrapf(alvo - _rumo, -PI, PI); var q := mola(_rumo, _w, alvo, lerpf(5.0, 8.5, minf(sp / 25, 1)), dt); _rumo = q.x; _w = q.y; q = mola(_y, _vy, chao, 13.0, dt); _y = q.x; _vy = q.y; _y = clampf(_y, chao - .35, chao + .35)
	_recuo = lerpf(_recuo, clampf(-g.z * .55, -.45, .55) * ab, 1 - exp(-dt * 3)); _olha = lerpf(_olha, clampf(-c.angular_velocity.y * .55, -.7, .7) * minf(sp / 10, 1), 1 - exp(-dt * 3.5)); _rola = lerpf(_rola, clampf(g.x * .012, -.014, .014) * ab, 1 - exp(-dt * 3))
	var an := _rumo + orb.x + tras; var dq := Vector3(-sin(an), 0, -cos(an)); var ld := dq.cross(Vector3.UP); var foco := Vector3(t.origin.x, _y + 1.02, t.origin.z); var ds: float = DIST[modo] * perto + sp * .010 + _recuo; var el := .13 - orb.y; var dir := (-dq * cos(el) + Vector3.UP * (sin(el) + .22 / ds)).normalized()
	var h := get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(foco, foco + dir * (ds + .3), 2)); var ate: float = maxf(foco.distance_to(h.position) - .3, .9) if h else ds; _livre = ate if ate < _livre else minf(move_toward(_livre, ate, dt * 4), ate); ds = minf(ds, _livre)
	var pos := foco + dir * ds; pos.y = maxf(pos.y, p.mundo.altura(pos.x, pos.z) + .35); global_position = pos; var mira := foco + dq * 1.6 + Vector3(0, .12, 0) + ld * (_olha if tras == 0.0 else 0.0); look_at(mira); rotate_object_local(Vector3.BACK, _rola); translate_object_local(tr); fov = p.d.fov + _abre
