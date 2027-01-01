extends RefCounted
## apertos X,Z X,Z...: nos sitios onde o carro toca ou fica preso, mede a folga ate ao primeiro obstaculo de cada lado do eixo da rua, metro a metro, e diz o que la esta.
func correr(t, op) -> void:
	var p = t.principal; var m: Mundo = p.mundo; var c: Carro = p.carro; var esp := c.get_world_3d().direct_space_state; p.jogar(); p.transito.ligar(false); p.set_process(false); p.set_physics_process(false); c.freeze = true
	for o in op:
		var w: PackedStringArray = o.split(","); var a := Vector2(float(w[0]), float(w[1])); c.repor(Vector3(a.x, m.altura(a.x, a.y) + .4, a.y), 0); await t._carregado(c.global_position); await t.passos(3); print("SITIO ", o)
		for i in m.estradas.size():
			var e: Dictionary = m.estradas[i]; var linha := []; var L := 0.0
			if not e.p.any(func(b): return Vector2(b[0], b[2]).distance_to(a) < 40): continue
			for k in e.p.size() - 1:
				var p0 := Vector3(e.p[k][0], e.p[k][1], e.p[k][2]); var p1 := Vector3(e.p[k + 1][0], e.p[k + 1][1], e.p[k + 1][2]); var d := p1 - p0; d.y = 0; if d.length() < .05: continue
				d = d.normalized(); var ld := d.cross(Vector3.UP); var n := maxi(1, int(p0.distance_to(p1)))
				for j in n:
					var q := p0.lerp(p1, float(j) / n); if Vector2(q.x, q.z).distance_to(a) > 7: continue
					var f := [9.0, 9.0]; var alto := [0.0, 0.0]
					for s in 2:
						for h in [.32, .55, .9]:
							var de := q; de.y = maxf(m.altura(q.x, q.z), q.y if absf(q.y - m.altura(q.x, q.z)) < 1 else -99.0) + h; var ate := de + ld * (4.5 if s else -4.5); ate.y = maxf(m.altura(ate.x, ate.z) + h, de.y - 1) if absf(m.altura(ate.x, ate.z) - de.y) < 2 else de.y
							var r := esp.intersect_ray(PhysicsRayQueryParameters3D.create(de, ate, 2)); if r and r.normal.y < .7: var x := Vector2(r.position.x - q.x, r.position.z - q.z).length(); if x < f[s] - .05: f[s] = x; alto[s] = h
					linha.append("(%.1f,%.1f e%.1f/%.2f d%.1f/%.2f r%.0f)" % [q.x, q.z, f[0], alto[0], f[1], alto[1], rad_to_deg(atan2(d.x, -d.z))])
			if linha.size(): print("  %s [%s] w%.1f ids %d: %s" % [e.n, e.c, e.w, i, " ".join(linha)])
## oque X,Z RAIO: materiais com colisao a volta de um ponto, com a altura a que estao acima do chao
func oque(t, op) -> void:
	var m: Mundo = t.principal.mundo; var raio := float(op[-1])
	for o in op.slice(0, op.size() - 1):
		var w: PackedStringArray = o.split(","); var a := Vector2(float(w[0]), float(w[1])); var c := m.bloco_em(a.x, a.y); var d := m._ler_bin("%s/blocos/%d_%d.bin" % [m.pasta, c.x, c.y]); var org := Vector2(c.x * 256 - m.tam * .5 + 128, c.y * 256 - m.tam * .5 + 128); var q: int = d.o; print("SITIO ", o)
		for s in d.h.s:
			var ar := m._sup_arrays(d.b, q, s[1], s[2]); q += int(s[1]) * 56 + int(s[2]) * 4; if not (s[0] in Mundo.SOLIDOS or s[0] in Mundo.COLISAO): continue
			var v: PackedVector3Array = ar[Mesh.ARRAY_VERTEX]; var ix: PackedInt32Array = ar[Mesh.ARRAY_INDEX]; var n := 0; var lo := 99.0; var hi := -99.0; var cx := Rect2()
			for k in range(0, ix.size(), 3):
				var tr := [v[ix[k]], v[ix[k + 1]], v[ix[k + 2]]]; var g := PackedVector2Array(); for x in tr: g.append(Vector2(x.x, x.z) + org)
				var perto: bool = Geometry2D.point_is_inside_triangle(a, g[0], g[1], g[2]); for j in 3: perto = perto or Geometry2D.get_closest_point_to_segment(a, g[j], g[(j + 1) % 3]).distance_to(a) < raio
				if not perto: continue
				for j in 3: var h: float = tr[j].y - m.altura(g[j].x, g[j].y); lo = minf(lo, h); hi = maxf(hi, h); cx = Rect2(g[j], Vector2.ZERO) if n == 0 and j == 0 else cx.expand(g[j])
				n += 1
			if n: print("  %s: %d triangulos, de %.2f a %.2f m do chao, x %.1f a %.1f, z %.1f a %.1f" % [s[0], n, lo, hi, cx.position.x, cx.end.x, cx.position.y, cx.end.y])
		for g in m.aderecos_bloco.get(c, []) if "aderecos_bloco" in m else m.adereços_bloco.get(c, []): if Vector2(g.x, g.z).distance_to(a) < raio + 3: print("  adereco ", g)
## arvores: troncos com colisao dentro da largura de uma rua, e aderecos com corpo (postes, sinais) no mesmo caso
func arvores(t, _op) -> void:
	var m: Mundo = t.principal.mundo; var n := 0; var tot := 0; var f := DirAccess.get_files_at(m.pasta + "/blocos")
	for nome in f:
		if not nome.ends_with(".bin"): continue
		var c := Vector2i(int(nome.get_slice("_", 0)), int(nome.get_slice("_", 1))); var d := m._ler_bin(m.pasta + "/blocos/" + nome); var org := Vector2(c.x * 256 - m.tam * .5 + 128, c.y * 256 - m.tam * .5 + 128); var q: int = d.o; for s in d.h.s: q += int(s[1]) * 56 + int(s[2]) * 4
		var a: PackedFloat32Array = d.b.slice(q, q + int(d.h.arv) * 24).to_float32_array(); a = Locais.sem_arvores(m.livres, a, org)
		for i in a.size() / 6:
			if int(a[i * 6 + 5]) % 10 >= 3: continue
			tot += 1; var g := Vector3(a[i * 6] + org.x, a[i * 6 + 1], a[i * 6 + 2] + org.y); var e := m.estrada_proxima(g, 6.0)
			if e.is_empty(): continue
			var k := Vector2(e.p.x - g.x, e.p.z - g.z).length(); var r: Dictionary = m.estradas[e.i]
			if k < float(r.w) * .5 + .45: n += 1; print("  ARV %.1f,%.1f a %.1f m do eixo, largura %.1f, %s %s" % [g.x, g.z, k, r.w, r.c, r.n])
	print("  %d de %d troncos dentro de ruas" % [n, tot])
## troncos X,Z...: quais destes pontos sao troncos de arvore
func troncos(t, op) -> void:
	var m: Mundo = t.principal.mundo; var v := {}; var lidos := {}
	for o in op:
		var w: PackedStringArray = o.split(","); var a := Vector2(float(w[0]), float(w[1])); var c := m.bloco_em(a.x, a.y); var org := Vector2(c.x * 256 - m.tam * .5 + 128, c.y * 256 - m.tam * .5 + 128)
		if not lidos.has(c):
			var d := m._ler_bin("%s/blocos/%d_%d.bin" % [m.pasta, c.x, c.y]); var q: int = d.o; for s in d.h.s: q += int(s[1]) * 56 + int(s[2]) * 4
			lidos[c] = d.b.slice(q, q + int(d.h.arv) * 24).to_float32_array()
		var r: PackedFloat32Array = lidos[c]
		for i in r.size() / 6:
			if int(r[i * 6 + 5]) % 10 < 3 and Vector2(r[i * 6], r[i * 6 + 2]).distance_to(a - org) < .45: v["%.1f,%.1f" % [r[i * 6] + org.x, r[i * 6 + 2] + org.y]] = true
	for k in v: print("  TRONCO ", k)
## motapresa X,Z: poe a mota nesse sitio, tenta sair nos oito rumos e conta os contactos
func motapresa(t, op) -> void:
	var p = t.principal; var m: Mundo = p.mundo; var c: Carro = p.carro; p.jogar(); p.transito.ligar(false); p.set_process(false); p.set_physics_process(false); var w: PackedStringArray = op[0].split(","); var q := Vector3(float(w[0]), 0, float(w[1])); q.y = m.altura(q.x, q.z); c.repor(q + Vector3(0, .1, 0), 0); await t._carregado(q)
	for r in 8:
		c.repor(q + Vector3(0, .1, 0), r * PI / 4); for i in 60: c.guiar(0, 1 / 120.0, false); await t.passos(1)
		var de := c.global_position; var toca := {}
		for i in 240: c.mudanca = -1; c.alvo_trav = 0; c.alvo_acel = 1; c.guiar(0, 1 / 120.0, false); await t.passos(1); var st := PhysicsServer3D.body_get_direct_state(c.get_rid()); for k in st.get_contact_count(): var x := st.get_contact_collider_position(k); var l := c.global_transform.affine_inverse() * x; toca["tras (%.1f,%.1f,%.1f) n %.1v" % [l.x, l.y, l.z, st.get_contact_local_normal(k)]] = true
		var a := de.distance_to(c.global_position); var v1 := c.vel; de = c.global_position; c.mudanca = 1
		for i in 150: c.alvo_acel = .5; c.guiar(0, 1 / 120.0, false); await t.passos(1); var st := PhysicsServer3D.body_get_direct_state(c.get_rid()); for k in st.get_contact_count(): var x := st.get_contact_collider_position(k); var l := c.global_transform.affine_inverse() * x; toca["frente (%.1f,%.1f,%.1f) n %.1v" % [l.x, l.y, l.z, st.get_contact_local_normal(k)]] = true
		print("  rumo %d: para tras %.1f m (%.1f m/s), em frente %.1f m, chao %.0f graus, %s" % [r * 45, a, v1, de.distance_to(c.global_position), rad_to_deg(acos(m.normal(q.x, q.z).y)), toca.keys().slice(0, 4)])
