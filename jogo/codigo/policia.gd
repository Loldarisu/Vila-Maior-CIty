class_name Policia extends Node3D
## Policia no dia a dia: radares fixos bem assinalados e multas por excesso de velocidade ou por passar no vermelho.
## Nao multa durante provas nem na fuga a GNR; desliga-se em Definicoes (d.multas), e ai os radares desaparecem da rua e do mapa.
signal multado(titulo: String, texto: String)
## sitio aproximado de cada radar: x, z e nome da rua. A posicao certa, o sentido e o limite vem da estrada do mapa
const SITIOS := [[-1589, 281, "Rua do Padrão"], [-146, -302, "Ligação a Canedo"], [-1418, 2520, "Rua do Comércio"], [1747, -867, "Rua Principal, Sousanil"], [1153, -2052, "Rua do Rio Douro"]]
const TOLERA := 5.0; const AVISO := 110.0      # km/h acima do limite sem multa; metros entre a placa e o radar
const ESCALOES := [[20.0, 30], [40.0, 60], [60.0, 120], [INF, 200]]; const VERMELHO := 60      # euros
const FOLGA := 6.0      # segundos sem multas depois de uma prova, para dar tempo de abrandar
class Radar:
	var p: Vector3; var dir: Vector3; var w := 6.0; var lim := 50.0; var nome := ""; var ant := INF; var espera := 0.0; var placas: Array[Vector3] = []; var poste: Vector3
var p; var radares: Array[Radar] = []; var n := 0; var total := 0; var folga := 0.0; var perto := {}; var apito := 0.0; var _luz := {}; var malha_radar: ArrayMesh; var malha_placa: ArrayMesh
var ligada: bool:
	get: return p != null and p.d.multas

func preparar(principal) -> void:
	p = principal; _malhas()
	for s in SITIOS:
		var m: Mundo = p.mundo; var e := m.estrada_proxima(Vector3(s[0], m.altura(s[0], s[1]), s[1]), 60.0)
		if e.is_empty(): continue
		var est: Dictionary = m.estradas[e.i]; var r := Radar.new(); r.p = e.p; r.dir = Vector3(e.dir.x, 0, e.dir.z).normalized(); r.w = float(est.w); r.lim = float(est.v); r.nome = String(est.n) if String(est.n) != "" else String(s[2])
		r.poste = _por(malha_radar, r.p, r.dir, r.w, 1.7); radares.append(r)
		var rua := _seguida(e.i)
		for q in [1.0, -1.0]:
			var a := []; var w := r.w
			for d in [AVISO, AVISO - 10, AVISO + 10, AVISO - 20, AVISO + 20]:      # quem anda no sentido q encontra a placa antes do radar, fora da boca de outra rua
				a = _ao_longo(rua, e.p, -q * d, r.dir); var ea := m.estrada_proxima(a[0], 5.0); w = r.w if ea.is_empty() else maxf(r.w, float(m.estradas[ea.i].w))      # a rua pode ser mais larga onde fica a placa
				if _fora(a[0] + (a[1] * q).cross(Vector3.UP).normalized() * (w * .5 + .9)): break
			r.placas.append(_por(malha_placa, a[0], a[1] * q, w, 1.9))
	aplicar()
## os dados partem as ruas em trocos curtos: junta os que seguem a direito, para haver sitio para a placa antes do radar
func _seguida(i: int) -> Array:
	var es: Array = p.mundo.estradas; var pts: Array = es[i].p.duplicate(); var usadas := [i]; var v := func(a: Array) -> Vector3: return Vector3(a[0], a[1], a[2])
	for ponta in 2:
		var falta := AVISO + 30.0
		while falta > 0:
			var fim: Vector3 = v.call(pts[-1]); var d: Vector3 = (fim - v.call(pts[-2])).normalized(); var melhor := []; var k := .7
			for x in range(-1, 2): for z in range(-1, 2): for g in p.mundo.grelha_estr.get(Vector2i(floori(fim.x / 64.0) + x, floori(fim.z / 64.0) + z), []):
				if g[0] in usadas or es[g[0]].c in ["footway", "steps", "path", "track", "service"]: continue
				for w in [es[g[0]].p, _ao_contrario(es[g[0]].p)]:
					if v.call(w[0]).distance_to(fim) > 1.0: continue
					var c: float = (v.call(w[1]) - v.call(w[0])).normalized().dot(d); if c > k: k = c; melhor = [g[0], w]
			if melhor.is_empty(): break
			usadas.append(melhor[0]); for n in range(1, melhor[1].size()): falta -= v.call(pts[-1]).distance_to(v.call(melhor[1][n])); pts.append(melhor[1][n])
		pts.reverse()
	return pts
static func _ao_contrario(a: Array) -> Array: var b := a.duplicate(); b.reverse(); return b
func aplicar() -> void:
	visible = ligada; perto = {}; _esquecer()
	for c in get_children(): c.collision_layer = 2 if ligada else 0
func _esquecer() -> void:
	_luz.clear()
	for r in radares: r.ant = INF

func _fora(q: Vector3) -> bool:
	var m: Mundo = p.mundo; var c := Vector2i(floori(q.x / 64.0), floori(q.z / 64.0)); var v := Vector2(q.x, q.z)
	for x in range(-1, 2): for z in range(-1, 2): for e in m.grelha_estr.get(c + Vector2i(x, z), []):
		var s: Dictionary = m.estradas[e[0]]; var a: Array = s.p[e[1]]; var b: Array = s.p[e[1] + 1]
		if absf(a[1] - q.y) < 5 and Geometry2D.get_closest_point_to_segment(v, Vector2(a[0], a[2]), Vector2(b[0], b[2])).distance_to(v) < float(s.w) * .5 + .6: return false
	return true
## ponto da estrada a 'dist' metros de 'q' (negativo = para tras) e o sentido da rua nesse ponto
static func _ao_longo(pts: Array, q: Vector3, dist: float, dir: Vector3) -> Array:
	var ac := [0.0]; var s := 0.0; var m := 1e9; var v := func(i: int) -> Vector3: return Vector3(pts[i][0], pts[i][1], pts[i][2])
	for i in pts.size() - 1:
		var a: Vector3 = v.call(i); var b: Vector3 = v.call(i + 1); var c := Geometry3D.get_closest_point_to_segment(q, a, b); var d := c.distance_to(q); var L := a.distance_to(b)
		if d < m: m = d; s = ac[-1] + a.distance_to(c)
		ac.append(ac[-1] + L)
	s = clampf(s + dist * (1.0 if (v.call(pts.size() - 1) - v.call(0)).dot(dir) >= 0 else -1.0), 6, ac[-1] - 6); var i := clampi(ac.bsearch(s) - 1, 0, pts.size() - 2); var a: Vector3 = v.call(i); var b: Vector3 = v.call(i + 1); var u := b - a; u.y = 0; u = u.normalized()
	return [a.lerp(b, (s - ac[i]) / maxf(ac[i + 1] - ac[i], .01)), u if u.dot(dir) >= 0 else -u]
## poste na berma direita de quem anda no sentido 'dir', virado para quem la vem
func _por(malha: ArrayMesh, q: Vector3, dir: Vector3, w: float, alem: float) -> Vector3:
	var o := q + dir.cross(Vector3.UP).normalized() * (w * .5 + alem - 1.0); o.y = p.mundo.altura(o.x, o.z); var no := StaticBody3D.new(); no.collision_mask = 0; no.position = o; no.rotation.y = atan2(-dir.x, -dir.z)
	var cs := CollisionShape3D.new(); var f := CylinderShape3D.new(); f.radius = .16 if malha == malha_radar else .05; f.height = 3.0; cs.shape = f; cs.position.y = 1.5; no.add_child(cs); var mi := MeshInstance3D.new(); mi.mesh = malha; mi.visibility_range_end = 350; no.add_child(mi); add_child(no); return o
## duas malhas partilhadas (radar e placa), com dois materiais; servem de amostra a preparar no arranque
func _malhas() -> void:
	var w: Mundo = p.mundo; var cor := StandardMaterial3D.new(); cor.vertex_color_use_as_albedo = true; cor.roughness = .5; var pl := ShaderMaterial.new(); pl.shader = load("res://shaders/placas.gdshader"); pl.set_shader_parameter("atlas", load("res://texturas/radar.png"))
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); var cinza := Color(.62, .64, .66); var escuro := Color(.03, .03, .035)
	w._prim(st, w._cil(.13, .11, 2.3, 14), Transform3D(Basis(), Vector3(0, 1.15, 0)), cinza); w._prim(st, w._cx(Vector3(.52, .74, .44)), Transform3D(Basis(), Vector3(0, 2.62, 0)), cinza); w._prim(st, w._cx(Vector3(.58, .05, .50)), Transform3D(Basis(), Vector3(0, 3.01, 0)), Color(.42, .44, .46))
	for z in [1.0, -1.0]:      # mede os dois sentidos: vidros a frente e atras, com a faixa amarela que o torna bem visivel
		w._prim(st, w._cx(Vector3(.40, .24, .02)), Transform3D(Basis(), Vector3(0, 2.78, .22 * z)), escuro); w._prim(st, w._cx(Vector3(.40, .16, .02)), Transform3D(Basis(), Vector3(0, 2.52, .22 * z)), escuro); w._prim(st, w._cx(Vector3(.52, .07, .02)), Transform3D(Basis(), Vector3(0, 2.32, .22 * z)), Color(.95, .72, .05))
	malha_radar = st.commit(); malha_radar.surface_set_material(0, cor)
	st = SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); w._prim(st, w._cil(.03, .03, 3.35, 8), Transform3D(Basis(), Vector3(0, 1.67, 0)), cinza); malha_placa = st.commit(); malha_placa.surface_set_material(0, cor)
	st = SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); _quadro(st, 2.98, .72, 0.0); _quadro(st, 2.27, .62, .5); st.commit(malha_placa); malha_placa.surface_set_material(1, pl)
func _quadro(st: SurfaceTool, y: float, t: float, u: float) -> void:
	for f in [1.0, -1.0]:      # frente e costas (cinzentas, alfa 0)
		for k in [[-1, 1], [1, 1], [1, -1], [-1, 1], [1, -1], [-1, -1]]: st.set_color(Color(1, 1, 1, 1) if f > 0 else Color(.5, .5, .5, 0)); st.set_normal(Vector3(0, 0, f)); st.set_uv(Vector2(u + (.25 + .245 * k[0]), .5 - .49 * k[1])); st.add_vertex(Vector3(k[0] * f * t * .5, y + k[1] * t * .5, .036 + .002 * f))

## em provas, na contagem, na fuga e com a GNR atras nao ha multas
func isento() -> bool: var t: Trabalhos = p.trab; return t.fase != "" or t.missoes.perseguicao.ativa() or (t.ativo.size() and (t.ativo.t in Provas.TIPOS or t.ativo.t == "fuga"))
static func valor(excesso: float) -> int:
	for e in ESCALOES: if excesso <= e[0]: return e[1]
	return ESCALOES[-1][1]
func passo(dt: float) -> void:
	if not ligada: return
	folga = FOLGA if isento() else maxf(0, folga - dt); var c: Carro = p.carro; var o := c.global_position; perto = {}
	if folga > 0: _esquecer(); return
	var v := Vector2(c.linear_velocity.x, c.linear_velocity.z).length() * 3.6; var fr := -c.global_transform.basis.z; var alc := 600.0 if int(c.d.get("detetor", 0)) > 0 else 260.0; apito = maxf(0, apito - dt)
	for r in radares:
		r.espera = maxf(0, r.espera - dt); var q := o - r.p; var a := q.dot(r.dir); var lado := absf(q.dot(r.dir.cross(Vector3.UP))); var ant := r.ant; r.ant = a
		if absf(q.y) > 6 or absf(a) > alc: continue
		var falta := -a * signf(c.linear_velocity.dot(r.dir)); if falta > 0 and v > 5 and lado < 45 and absf(fr.dot(r.dir)) > .5: perto = {d = falta, lim = r.lim}; if alc > 260 and apito == 0: apito = 1.0 if falta < 260 and v > r.lim + TOLERA else 6.0; p.som.toque("passagem", 1.9)
		if signf(a) == signf(ant) or absf(a - ant) > 5 or lado > r.w * .5 + 2 or r.espera > 0: continue      # saltos de lugar nao contam
		if v > r.lim + TOLERA: r.espera = 8; multar(valor(v - r.lim), "Excesso de velocidade", "%.0f km/h, o limite é %.0f" % [v, r.lim])
	for s in p.semaforos.sinais:      # so conta entrar com a frente ja no vermelho e seguir; parar em cima da linha perdoa-se
		var q: Vector3 = o - s.linha
		if q.length_squared() > 900: _luz.erase(s); continue
		var a: float = q.dot(s.dir); var ant: Array = _luz.get(s, [a, false]); var m: bool = ant[1]; var frente := 2.1
		if s.estado != Semaforos.VERMELHO or a < -frente - .3: m = false
		elif ant[0] <= -frente and a > -frente and a - ant[0] < 5 and fr.dot(s.dir) > .6 and absf(q.dot(s.dir.cross(Vector3.UP))) < s.meia + 2.5: m = true
		if m and a > 0: m = false; multar(VERMELHO, "Passaste no vermelho", "Espera pelo verde na linha branca")
		_luz[s] = [a, m]
func multar(euros: int, titulo: String, texto: String) -> void:
	var t: Trabalhos = p.trab; var pago := mini(euros, t.dinheiro); t.dinheiro -= pago; n += 1; total += pago; p.som.toque("passagem", .6)
	multado.emit("%s: multa de %s" % [titulo, Trabalhos.eur(euros)], texto if pago == euros else texto + ". Só tinhas %s" % Trabalhos.eur(pago) if pago > 0 else texto + ". Não tinhas dinheiro, desta vez passa")
func guardar() -> Dictionary: return {n = n, total = total}
func ler(j: Dictionary) -> void: n = int(j.get("n", 0)); total = int(j.get("total", 0)); folga = 1.0; perto = {}; _esquecer()
