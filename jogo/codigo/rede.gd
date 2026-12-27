class_name Rede extends AStar3D
## Rede de ruas para o GPS e para as corridas: nos = cruzamentos reais, custo = tempo de viagem.
var est: Array; var arcos := {}; var nos := {}; var grelha := {}      # arcos[Vector2i(a,b)] = [estrada, ponto inicial, ponto final, segundos]

## com uma zona, fica so com as ruas dessa zona mas junta-lhes os caminhos de terra (rali)
func preparar(estradas: Array, indice: Dictionary, zona := Rect2()) -> void:
	est = estradas; grelha = indice; var pos := {}
	for e in est: pos[int(e.a)] = _v(e.p[0]); pos[int(e.b)] = _v(e.p[-1])
	for i in est.size():
		var e: Dictionary = est[i]
		if zona.has_area():
			if e.c == "pedestrian" or not zona.has_point(Vector2(e.p[0][0], e.p[0][2])) or not zona.has_point(Vector2(e.p[-1][0], e.p[-1][2])): continue
		elif int(e.s) == 3 or e.c in ["track", "pedestrian"]: continue
		var l := []
		for k in e.k:
			var n := int(k)
			if not pos.has(n): continue
			var ix: int = 0 if n == int(e.a) else e.p.size() - 1
			if n != int(e.a) and n != int(e.b):
				var m := 8.0; ix = -1
				for j in e.p.size():
					var d := _v(e.p[j]).distance_to(pos[n])
					if d < m: m = d; ix = j
				if ix < 0: continue
			l.append([ix, n])
			if not has_point(n): add_point(n, pos[n])
		l.sort_custom(func(x, y): return x[0] < y[0]); nos[i] = l; var vel := maxf(float(e.v), 30) / 3.6 * .85
		for j in l.size() - 1:
			var a: Array = l[j]; var b: Array = l[j + 1]
			if a[1] == b[1]: continue
			var t := 0.0
			for q in range(a[0], b[0]): t += _v(e.p[q]).distance_to(_v(e.p[q + 1])) / vel
			_arco(a[1], b[1], [i, a[0], b[0], t])
			if not e.o: _arco(b[1], a[1], [i, b[0], a[0], t])
func _arco(a: int, b: int, v: Array) -> void:
	var k := Vector2i(a, b)
	if not arcos.has(k) or arcos[k][3] > v[3]: arcos[k] = v; connect_points(a, b, false)
func _v(p: Array) -> Vector3: return Vector3(p[0], p[1], p[2])
func _compute_cost(a: int, b: int) -> float: return arcos[Vector2i(a, b)][3]
func _estimate_cost(a: int, b: int) -> float: return get_point_position(a).distance_to(get_point_position(b)) / 36.0

## ponto da rede mais perto de uma posicao: {i = estrada, k = segmento, p = ponto, dir}
func perto(pos: Vector3, raio := 3) -> Dictionary:
	var c := Vector2i(floori(pos.x / 64.0), floori(pos.z / 64.0)); var m := {d = 1e9}
	for dx in range(-raio, raio + 1):
		for dz in range(-raio, raio + 1):
			for e in grelha.get(c + Vector2i(dx, dz), []):
				if not nos.has(e[0]) or nos[e[0]].size() < 2: continue
				var a := _v(est[e[0]].p[e[1]]); var b := _v(est[e[0]].p[e[1] + 1]); var q := Geometry3D.get_closest_point_to_segment(pos, a, b); var d := Vector2(q.x - pos.x, q.z - pos.z).length() + absf(q.y - pos.y) * .3
				if d < m.d: m = {d = d, i = e[0], k = e[1], p = q, dir = (b - a).normalized()}
	return m if m.has("i") else {}
func _saidas(m: Dictionary, chegada: bool) -> Array:
	var r := []; var e: Dictionary = est[m.i]
	for q in nos[m.i]:      # no imediatamente antes e imediatamente depois
		var antes: bool = q[0] <= m.k
		if antes and r.size() and r[0][2]: r[0] = [q[0], q[1], true]
		elif antes: r.append([q[0], q[1], true])
		elif r.is_empty() or r[-1][2]: r.append([q[0], q[1], false])
	return r.filter(func(q): return not e.o or q[2] == chegada)
func _troco(i: int, a: int, b: int) -> PackedVector3Array:
	var r := PackedVector3Array(); var s := 1 if b >= a else -1
	for q in range(a, b + s, s): r.append(_v(est[i].p[q]))
	return r
## percurso pelas ruas, respeitando os sentidos unicos
func tracar(de: Vector3, ate: Vector3) -> PackedVector3Array:
	var A := perto(de); var B := perto(ate); var r := PackedVector3Array()
	if A.is_empty() or B.is_empty(): return r
	if A.i == B.i and (not est[A.i].o or A.k <= B.k):
		r.append(A.p)
		if A.k < B.k: r.append_array(_troco(A.i, A.k + 1, B.k))
		elif A.k > B.k: r.append_array(_troco(A.i, A.k, B.k + 1))
		r.append(B.p); return r
	var melhor := 1e18; var cam := PackedInt64Array(); var sa := []; var sb := []
	for x in _saidas(A, false):
		for y in _saidas(B, true):
			var c := get_id_path(x[1], y[1])
			if c.is_empty(): continue
			var t: float = (A.p.distance_to(get_point_position(x[1])) + B.p.distance_to(get_point_position(y[1]))) / 11.0
			for j in c.size() - 1: t += arcos[Vector2i(c[j], c[j + 1])][3]
			if t < melhor: melhor = t; cam = c; sa = x; sb = y
	if cam.is_empty(): return r
	r.append(A.p); r.append_array(_troco(A.i, A.k, sa[0]) if sa[2] else _troco(A.i, A.k + 1, sa[0]))
	for j in cam.size() - 1: var v: Array = arcos[Vector2i(cam[j], cam[j + 1])]; r.append_array(_troco(v[0], v[1], v[2]))
	r.append_array(_troco(B.i, sb[0], B.k) if sb[2] else _troco(B.i, sb[0], B.k + 1)); r.append(B.p); return limpar(r)
static func limpar(p: PackedVector3Array) -> PackedVector3Array:
	var r := PackedVector3Array()
	for q in p: if r.is_empty() or r[-1].distance_to(q) > .3: r.append(q)
	return r
static func comprimento(p: PackedVector3Array) -> float:
	var t := 0.0
	for i in p.size() - 1: t += p[i].distance_to(p[i + 1])
	return t
