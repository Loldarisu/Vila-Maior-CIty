class_name Guia
## Indicacoes do GPS: le o percurso ja tracado e diz qual e a proxima manobra, a quantos metros fica e para que rua.
const VIRA := 32.0; const LONGE := 14.0      # graus a partir dos quais conta como viragem; metros usados para medir a direcao de cada lado
var rede: Rede; var rotundas := {}; var no := {}; var saidas := {}; var m := {}; var t := 0.0; var falta := 0.0; var visto := []; var achada := {}

func preparar(r: Rede, ilhas: Array) -> void:
	rede = r
	for i in ilhas:      # por quadrados de 64 m, para nao as percorrer todas em cada ponto
		if i[2] != "rotunda": continue
		var a: float = i[3] + 7
		for x in range(floori((i[0] - a) / 64), floori((i[0] + a) / 64) + 1): for y in range(floori((i[1] - a) / 64), floori((i[1] + a) / 64) + 1): var k := Vector2i(x, y); if not rotundas.has(k): rotundas[k] = []; rotundas[k].append(i)
	for n in rede.get_point_ids(): var q := rede.get_point_position(n); no[Vector2i(roundi(q.x), roundi(q.z))] = n
	for k in rede.arcos:
		for x in [[k.x, k.y], [k.y, k.x]]:
			if not saidas.has(x[0]): saidas[x[0]] = {}
			saidas[x[0]][x[1]] = saidas[x[0]].get(x[1], false) or rede.arcos.has(Vector2i(x[0], x[1]))
func _no(q: Vector3) -> int:
	var c := Vector2i(roundi(q.x), roundi(q.z))
	for a in [Vector2i.ZERO, Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1), Vector2i(1, 1), Vector2i(-1, -1), Vector2i(1, -1), Vector2i(-1, 1)]: if no.has(c + a): return no[c + a]
	return -1
static func _p2(q: Vector3) -> Vector2: return Vector2(q.x, q.z)
## direcao do percurso desde o ponto i, 'd' metros para tras (-1) ou para a frente (1)
static func _dir(r: PackedVector3Array, i: int, s: int, d := LONGE) -> Vector2:
	var L := 0.0; var k := i; var a := _p2(r[i])
	while k + s >= 0 and k + s < r.size():
		var b := _p2(r[k + s]); var x := a.distance_to(b)
		if L + x >= d: a = a.lerp(b, (d - L) / x); break
		L += x; a = b; k += s
	return (a - _p2(r[i])).normalized() * s
func _rotunda(q: Vector3) -> Array:
	for i in rotundas.get(Vector2i(floori(q.x / 64), floori(q.z / 64)), []): if Vector2(i[0], i[1]).distance_to(_p2(q)) < float(i[3]) + 7: return i
	return []
## primeira manobra depois da distancia 's0': {tipo, lado, ang, s, i, saida}
func procurar(r: PackedVector3Array, s0: float) -> Dictionary:
	var ac := PackedFloat32Array(); ac.resize(r.size()); for i in range(1, r.size()): ac[i] = ac[i - 1] + r[i].distance_to(r[i - 1])
	var i := 1
	while i < r.size() - 1:
		var ro := _rotunda(r[i])
		if ro.size():      # conta as saidas ate aquela por onde se sai
			var j := i; var n := 0; var c := Vector2(ro[0], ro[1])
			while j < r.size() - 1 and _rotunda(r[j]) == ro:
				var q := _no(r[j]) if j > i else -1; if q >= 0: for v in saidas.get(q, {}): if saidas[q][v] and _p2(rede.get_point_position(v)).distance_to(c) > ro[3] + 7: n += 1; break
				j += 1
			if j < r.size() - 1 and j - i > 2 and ac[j] - 8 > s0: var g := _dir(r, i, -1, 20).angle_to(_dir(r, j, 1, 20)); return {tipo = "rotunda", lado = signf(g), ang = g, s = ac[i], i = j, saida = maxi(n, 1)}
			i = maxi(j, i + 1); continue
		var k := _no(r[i])
		if k >= 0 and ac[i] > s0 + 1 and saidas.get(k, {}).size() > 2:
			var g := _dir(r, i, -1).angle_to(_dir(r, i, 1))
			if absf(rad_to_deg(g)) > VIRA: return {tipo = "vira", lado = signf(g), ang = g, s = ac[i], i = i, saida = 0}
		i += 1
	return {tipo = "fim", lado = 0, ang = 0.0, s = ac[-1], i = r.size() - 1, saida = 0}
## metros ja andados do percurso, pelo troco mais perto do carro
static func andou(r: PackedVector3Array, q: Vector3) -> float:
	var s := 0.0; var melhor := 1e9; var a := 0.0
	for i in r.size() - 1:
		var L := r[i].distance_to(r[i + 1]); var c := Geometry3D.get_closest_point_to_segment(q, r[i], r[i + 1]); var d := c.distance_squared_to(q)
		if d < melhor: melhor = d; a = s + r[i].distance_to(c)
		s += L
		if s > 400: break      # o percurso comeca sempre perto do carro
	return a
## chamada em cada imagem; so faz contas cinco vezes por segundo
func passo(dt: float, r: PackedVector3Array, c: Node3D) -> void:
	t -= dt
	if t > 0: return
	t = .2; m = {}
	if r.size() < 2: return
	var a := andou(r, c.global_position); var f := -c.global_transform.basis.z; var d := _dir(r, 0, 1, 20)
	if Vector2(f.x, f.z).normalized().dot(d) < -.6 and Rede.comprimento(r) > 40: m = {tipo = "volta", lado = -1, ang = PI, s = 0.0, i = 0, saida = 0, nome = ""}; falta = 0; return
	var v := [r.size(), r[0], r[-1]]
	if v != visto or achada.is_empty() or a > achada.s - 1: visto = v; achada = procurar(r, a)      # enquanto o percurso for o mesmo, a manobra tambem e
	m = achada.duplicate(); falta = maxf(m.s - a, 0); m.nome = ""
	if m.tipo != "fim":
		var i: int = m.i; var q := rede.perto(r[i] + Vector3(_dir(r, i, 1).x, 0, _dir(r, i, 1).y) * 10, 1); if q.has("i"): m.nome = String(rede.est[q.i].n)
func texto() -> String:
	match m.get("tipo", ""):
		"volta": return "Inverte a marcha"
		"rotunda": return "Na rotunda, %d.ª saída" % m.saida
		"vira": return ("Segue pela %s" if absf(m.ang) < .95 else "Vira à %s") % ("direita" if m.lado > 0 else "esquerda")
		"fim": return "Chegada"
	return ""
static func metros(x: float) -> String: return "%d m" % (int(x / 10) * 10) if x < 995 else ("%.1f km" % (x / 1000)).replace(".", ",")
