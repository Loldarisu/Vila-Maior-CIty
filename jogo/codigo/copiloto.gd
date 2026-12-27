class_name Copiloto
## Notas do copiloto nos ralis: le o percurso uma vez, a partida, e diz a curva que vem a seguir.
## O numero vai de 1 (muito apertada) a 6 (quase a direito); 0 e um gancho.
const RAIOS := [13.0, 20.0, 30.0, 45.0, 65.0, 95.0]
## notas: [{s = metros onde comeca, fim, lado = -1 esquerda ou 1 direita, n, longa, terra}]
static func ler(pts: PackedVector3Array, acum: PackedFloat32Array, terra: Callable) -> Array:
	var r := []; var a := {}
	for i in range(2, pts.size() - 2):
		var u := Vector2(pts[i].x - pts[i - 2].x, pts[i].z - pts[i - 2].z); var w := Vector2(pts[i + 2].x - pts[i].x, pts[i + 2].z - pts[i].z)
		if u.length() < .1 or w.length() < .1: continue
		var an := u.angle_to(w); var raio := (u.length() + w.length()) * .5 / maxf(absf(an), .001); var lado := 1 if an > 0 else -1
		if a.size() and (raio > RAIOS[-1] or lado != a.lado): _fechar(r, a, acum[i]); a = {}
		if raio <= RAIOS[-1]:
			if a.is_empty(): a = {s = acum[i], lado = lado, raio = raio, roda = 0.0}
			a.raio = minf(a.raio, raio); a.roda += absf(an) * .5      # cada ponto ve a curva em dois trocos seguidos
	if a.size(): _fechar(r, a, acum[-1])
	var antes: bool = terra.call(pts[2])      # mudancas de piso
	for i in range(2, pts.size(), 3):
		var agora: bool = terra.call(pts[i])
		if agora != antes and i + 6 < pts.size() and terra.call(pts[i + 6]) == agora: r.append({s = acum[i], fim = acum[i] + 5, lado = 0, n = -1, longa = false, terra = agora}); antes = agora
	r.sort_custom(func(x, y): return x.s < y.s); return r
static func _fechar(r: Array, a: Dictionary, fim: float) -> void:
	if a.roda < .20: return      # menos de 12 graus: nem se da por ela
	var n := 0; while n < RAIOS.size() - 1 and a.raio > RAIOS[n]: n += 1
	if n == 0 and a.roda < 1.9: n = 1      # so e gancho se der quase meia volta
	if r.size() and r[-1].lado == a.lado and a.s - r[-1].fim < 10: r[-1].n = mini(r[-1].n, n); r[-1].fim = fim; r[-1].longa = r[-1].fim - r[-1].s > 55; return
	r.append({s = a.s, fim = fim, lado = a.lado, n = n, longa = fim - a.s > 55, terra = false})
static func texto(q: Dictionary) -> String:
	if q.lado == 0: return "Entra em terra" if q.terra else "Volta ao alcatrão"
	return ("Gancho à " if q.n == 0 else "") + ("esquerda" if q.lado < 0 else "direita") + ("" if q.n == 0 else " %d" % q.n) + (", longa" if q.longa else "")
## a proxima nota e a que vem logo depois, ou nada se faltar muito
static func proximas(notas: Array, s: float) -> Array:
	for i in notas.size(): if notas[i].s > s - 4: return notas.slice(i, i + 2)
	return []
