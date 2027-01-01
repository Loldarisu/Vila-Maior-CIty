extends RefCounted
## toques: passeios, lancis, muros e esquinas numa pista plana, e as irregularidades do piso. Um passeio sente-se sem estragar o carro; num muro raspado o carro desliza em vez de ficar colado;
## uma esquina tocada devagar nao o prende. Mede tambem quanto a carrocaria abana e quanto as rodas trabalham em cada piso.
const DT := 1 / 120.0
var t; var c: Carro; var corpos := []
func _caixa(pos: Vector3, tam: Vector3, rot := 0.0) -> void:
	var b := StaticBody3D.new(); b.collision_layer = 2; b.collision_mask = 0; var cs := CollisionShape3D.new(); cs.shape = BoxShape3D.new(); cs.shape.size = tam; b.add_child(cs); t.add_child(b); b.global_transform = Transform3D(Basis(Vector3.UP, rot), pos); corpos.append(b)
func _limpa() -> void: for b in corpos: b.queue_free()
func _nova() -> void: _limpa(); corpos.clear()
func _lanca(v: float, x := 0.0) -> void:
	c.reparar(); await t._lancar(c, v, 2 if v < 14 else 3); c.repor(Vector3(x, 500.02, 500), 0); c.linear_velocity = Vector3(0, 0, -v); for r in c.rodas: r.w = v / c.d.raio; r.comp = .06; r.comp_ant = .06
	c.we = v / c.d.raio * c.relacao()
func correr(teste, _op) -> void:
	t = teste; var p = t.principal; c = p.carro; var m: Mundo = p.mundo; p.jogar(); await t._pista(); p.set_process(false); p.set_physics_process(false); m.alt.fill(500.0); c.auto = true
	for caso in [["de frente", 0.0], ["a 30 graus", 60.0]]:
		for kmh in [6.0, 15.0, 30.0, 50.0, 80.0]:
			var v: float = kmh / 3.6; _nova(); _caixa(Vector3(0, 500.0, 470), Vector3(60, .28, 20), deg_to_rad(caso[1])) if caso[1] == 0.0 else _caixa(Vector3(0, 500.0, 480) + Vector3(-5, 0, -8.66), Vector3(60, .28, 20), deg_to_rad(30)); await _lanca(v); var g := 0.0; var inc := 0.0; var z0 := c.global_position; var ang := 0.0; var vy := 0.0; var va := c.linear_velocity; var sobe := 0.0
			for i in int(clampf(26.0 / v, 1.2, 14) / DT): c.guiar(0, DT, false); c.alvo_acel = clampf((v - c.vel) * .6 + .08, 0, 1); await t.passos(1); g = maxf(g, absf(c.linear_velocity.y - va.y) / DT / 9.81); va = c.linear_velocity; inc = maxf(inc, absf(rad_to_deg(asin(c.global_basis.z.y)))); ang = absf(rad_to_deg(c.rotation.y)); sobe = maxf(sobe, c.global_position.y - 500)
			t.ok("passeio de 14 cm %s a %d km/h" % [caso[0], kmh], c.dano < .02 and z0.distance_to(c.global_position) > 15, "%.1f g, inclina %.1f graus, sobe %.0f cm, sai a %.0f km/h, rodou %.0f graus, dano %.3f" % [g, inc, sobe * 100, c.vel * 3.6, ang, c.dano])
	for an in [8.0, 15.0, 30.0]:
		for kmh in [20.0, 50.0, 90.0]:
			var v: float = kmh / 3.6; _nova(); var a := deg_to_rad(an); _caixa(Vector3(0, 501, 480) + Vector3(cos(a), 0, sin(a) * -1) * (-.15) + Vector3(-sin(a), 0, -cos(a)) * 45, Vector3(.3, 2, 120), a); var d0 := Vector3(-sin(a), 0, -cos(a)); await _lanca(v); var tempo := 0.0
			for i in 240: c.guiar(0, DT, false); c.alvo_acel = .25; await t.passos(1); tempo += DT * float(c.get_contact_count() > 0)
			var fica := c.linear_velocity.length() / v; t.ok("raspar um muro a %d graus e %d km/h" % [an, kmh], c.global_basis.y.y > .97 and fica > .2, "fica com %.0f %% da velocidade, vai a %.0f graus do muro, encostado %.1f s, dano %.2f" % [fica * 100, rad_to_deg(c.linear_velocity.signed_angle_to(d0, Vector3.UP)), tempo, c.dano])
	for lado in [.55, .75, .85]:      # a esquina de um muro apanha so o canto da frente, devagar, como numa curva apertada
		_nova(); _caixa(Vector3(lado + 5, 501, 490), Vector3(10, 2, 3)); await _lanca(3.0); var z := c.global_position.z
		for i in 480: c.guiar(0, DT, false); c.alvo_acel = clampf((3 - c.vel) * .6 + .1, 0, .6); await t.passos(1)
		print("  esquina que entra %.0f cm no carro: andou %.1f m, desviou-se %.2f m, a %.0f km/h, dano %.2f" % [(float(c.d.caixas[0][3]) * .5 - lado) * 100, z - c.global_position.z, -c.global_position.x, c.vel * 3.6, c.dano])
	_nova()
	for s in [1, 2, 3, 0]:
		for kmh in [30.0, 60.0, 90.0]:
			var v: float = kmh / 3.6; m.sup.fill(s); await _lanca(v); var q := 0.0; var n := 0; var curso := 0.0; var fm := 1e9; var va := c.linear_velocity; var med := 0.0
			for i in 420:
				c.guiar(0, DT, false); c.alvo_acel = clampf((v - c.vel) * .5 + .1, 0, 1); await t.passos(1); var ac := (c.linear_velocity.y - va.y) / DT; va = c.linear_velocity
				if i > 120: q += ac * ac; n += 1; med += c.rodas[0].comp; curso += absf(c.rodas[0].comp - c.rodas[0].comp_ant); fm = minf(fm, c.rodas[0].fz)
			print("  piso %d a %d km/h: a carrocaria abana %.3f g (media), curso medio %.1f cm, carga minima numa roda %.0f N" % [s, kmh, sqrt(q / n) / 9.81, med / n * 100, fm])
	m.sup.fill(1)
