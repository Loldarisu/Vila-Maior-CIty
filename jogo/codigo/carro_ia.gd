class_name CarroIA extends RigidBody3D
## Base dos carros conduzidos pelo computador (transito e adversarios). Seguem um percurso como corpos fisicos com massa;
## quando levam uma pancada ficam soltos, deslizam e rodam como qualquer carro, e depois voltam ao percurso.
var mundo: Mundo; var pts: PackedVector3Array; var vel: PackedFloat32Array; var acum: PackedFloat32Array
var s := 0.0; var v := 0.0; var alvo_v := 0.0; var ac := 2.0; var tr := 5.0        # posicao no percurso, velocidade, objetivo, aceleracao e travagem maximas
var lado := 0.0; var lat := 0.0; var vlat := 2.0; var solto := 0.0; var raio := .32; var viragem := 0.0; var acel_v := 0.0
var rodas: Array[Node3D] = []; var casca: Node3D; var dir := Vector3.FORWARD; var pancada := 0.0; var livre_min := 2.5; var suave := false; var ac_a := 0.0; var forte := 0.0
const INERCIA := Vector3(1.55, 1.75, .42)      # por quilo
signal bateu(forca: float, com: Object)

func corpo(m: float, tam: Vector3) -> void:
	mass = m; collision_layer = 1; collision_mask = 5; custom_integrator = true; can_sleep = false; contact_monitor = true; max_contacts_reported = 4; center_of_mass_mode = CENTER_OF_MASS_MODE_CUSTOM; center_of_mass = Vector3(0, .52, 0); inertia = INERCIA * m
	var cs := CollisionShape3D.new(); cs.shape = Carro.boleada(Vector3(tam.x, tam.y - .3, tam.z)); cs.position.y = tam.y * .5 + .12; add_child(cs); var pm := PhysicsMaterial.new(); pm.friction = .3; pm.bounce = .1; physics_material_override = pm; casca = Node3D.new(); add_child(casca)

## percurso de 4 em 4 metros, alisado, com a velocidade que cada curva permite. 'ay' e a aceleracao lateral aceite.
static func medir(p: PackedVector3Array, ay: float, vmax: PackedFloat32Array, trav: float) -> Dictionary:
	var q := PackedVector3Array(); var lim := PackedFloat32Array(); var resto := 0.0
	for i in p.size() - 1:
		var L := p[i].distance_to(p[i + 1]); var t := resto
		while t < L: q.append(p[i].lerp(p[i + 1], t / L)); lim.append(vmax[mini(i, vmax.size() - 1)]); t += 4.0
		resto = t - L
	if q.is_empty(): q.append(p[-1] - Vector3(0, 0, .1)); lim.append(vmax[-1])      # pontos todos iguais: nunca menos de dois
	q.append(p[-1]); lim.append(vmax[-1]); var a := q.duplicate(); var n := q.size()
	for _k in 2:
		for i in range(1, n - 1): a[i] = (q[i - 1] + q[i] * 2 + q[i + 1]) / 4
		q = a.duplicate()
	var ac_ := PackedFloat32Array(); ac_.resize(n); ac_[0] = 0
	for i in n:
		if i: ac_[i] = ac_[i - 1] + q[i].distance_to(q[i - 1])
		var A := q[maxi(i - 2, 0)]; var C := q[mini(i + 2, n - 1)]; var u := Vector2(q[i].x - A.x, q[i].z - A.z); var w := Vector2(C.x - q[i].x, C.z - q[i].z); var ang := absf(u.angle_to(w)) if u.length() > .1 and w.length() > .1 else 0.0; lim[i] = minf(lim[i], sqrt(ay * maxf((u.length() + w.length()) * .5 / maxf(ang, .001), 5)))
	for i in range(n - 2, -1, -1): lim[i] = minf(lim[i], sqrt(lim[i + 1] * lim[i + 1] + 2 * trav * (ac_[i + 1] - ac_[i])))
	return {pts = q, vel = lim, acum = ac_}
func seguir(m: Dictionary) -> void: pts = m.pts; vel = m.vel; acum = m.acum
func indice(x: float) -> int: return clampi(acum.bsearch(x) - 1, 0, pts.size() - 2)
## ponto do percurso, a 'd' metros a frente, ja com o desvio lateral
func caminho(d: float) -> Vector3:
	var x := clampf(s + d, 0, acum[-1]); var i := indice(x); var a := pts[i]; var b := pts[i + 1]; var u := (b - a).normalized(); return a.lerp(b, clampf((x - acum[i]) / maxf(acum[i + 1] - acum[i], .01), 0, 1)) + u.cross(Vector3.UP) * lat
func _dir(x: float) -> Vector3: var i := indice(x); var u := pts[mini(i + 2, pts.size() - 1)] - pts[maxi(i - 1, 0)]; return u.normalized() if u.length() > .5 else Vector3.FORWARD
func colocar() -> void:
	dir = _dir(s); lat = lado; global_transform = Transform3D(Basis.looking_at(dir, Vector3.UP), caminho(0)); linear_velocity = dir * v; angular_velocity = Vector3.ZERO; reset_physics_interpolation()

func _integrate_forces(st: PhysicsDirectBodyState3D) -> void:
	if pts.is_empty(): return
	var dt := st.step; var imp := 0.0; var quem: Object = null
	for i in st.get_contact_count(): var f := st.get_contact_impulse(i).length(); imp += f; if f > 0: quem = st.get_contact_collider_object(i)
	pancada = imp / mass
	if pancada > (1.1 if quem is CarroIA and solto <= 0 else .35):      # um roce entre carros do transito nao os tira do caminho
		if solto <= 0: collision_mask = 7
		forte = maxf(forte, pancada); solto = maxf(solto, livre_min + minf(pancada * .3, 2)); bateu.emit(pancada, quem)
	if solto > 0: _a_solta(st, dt); return
	var v0 := v
	if suave:      # o pe de quem conduz entra aos poucos: arranca e para sem esticoes, mas trava depressa quando e preciso
		var qa := clampf((alvo_v - v) * 3.5, -tr, ac); ac_a = move_toward(ac_a, qa, dt * (3.5 if qa > ac_a and ac_a >= 0 else 22.0)); v = maxf(v + ac_a * dt, 0)
		if alvo_v < .05 and v < .3: v = move_toward(v, 0, dt * 1.5)
	else: v = move_toward(v, alvo_v, dt * (ac if alvo_v > v else tr))
	acel_v = lerpf(acel_v, (v - v0) / dt, .1); s = minf(s + v * dt, acum[-1]); lat = move_toward(lat, lado, dt * vlat * minf(v / 3, 1)); var d0 := dir; dir = dir.slerp(_dir(s + 1.2), 1 - exp(-dt * 10)).normalized() if dir.dot(_dir(s + 1.2)) > -.9 else _dir(s + 1.2)
	var alvo := caminho(0); alvo.y += (Lombas.em(alvo.x + dir.x * 1.3, alvo.z + dir.z * 1.3) + Lombas.em(alvo.x - dir.x * 1.3, alvo.z - dir.z * 1.3)) * .5
	var erro := alvo - st.transform.origin; var corr := (erro / dt).limit_length(.25 + v * .4) if erro.length() > .3 else erro / dt; corr = corr.limit_length(6); st.linear_velocity = corr if erro.length() <= .3 else dir * v + corr
	var frente := dir; if erro.length() > .3 and v > .5: frente = (dir * v + corr).normalized()
	elif v > 2: frente = (dir + dir.cross(Vector3.UP) * clampf((lado - lat) * .12, -.10, .10)).normalized()
	var qd := (Basis.looking_at(frente, Vector3.UP) * st.transform.basis.orthonormalized().inverse()).get_rotation_quaternion(); if qd.w < 0: qd = -qd
	var an := qd.get_angle(); st.angular_velocity = qd.get_axis() * minf(an * 9, 2.5) if an > .0005 else Vector3.ZERO
	viragem = lerpf(viragem, clampf(d0.signed_angle_to(dir, Vector3.UP) / dt * 2.6 / maxf(v, 2), -.5, .5), .08)

## fisica simples de um carro sem condutor: apoia-se no terreno pelos cantos, escorrega e trava.
## As velocidades sao calculadas aqui, passo a passo: com custom_integrator o motor de fisica nao aplica as forcas pedidas, e o carro ficava sem peso nem chao.
const SOBE_MAX := 3.0; const RODA_MAX := 5.0; const TOMBA_MAX := 2.2      # m/s e rad/s: uma pancada levanta e faz rodar o carro, mas nao o atira pelo ar; so capota nas mais fortes
func _a_solta(st: PhysicsDirectBodyState3D, dt: float) -> void:
	var t := st.transform; var cg := t * center_of_mass; var vl := st.linear_velocity; var va := st.angular_velocity; var f := Vector3.DOWN * 9.81; var b := Vector3.ZERO; var fr := -t.basis.z; var de_pe := t.basis.y.y > .5; var enterra := 0.0
	vl = vl.limit_length(75); vl.y = minf(vl.y, SOBE_MAX); var tb := lerpf(.8, TOMBA_MAX, smoothstep(9, 20, forte)); var vq := t.basis.inverse() * va; va = t.basis * Vector3(clampf(vq.x, -tb, tb), clampf(vq.y, -RODA_MAX, RODA_MAX), clampf(vq.z, -tb, tb))
	for i in 8:
		if de_pe and i >= 4: break
		var c := t * Vector3(-.75 if i & 1 else .75, 0.0 if i < 4 else 1.4, -1.4 if i & 2 else 1.4); var fundo := mundo.altura(c.x, c.z) + .07 - c.y
		if fundo <= 0: continue
		enterra = maxf(enterra, fundo)
		var n := mundo.normal(c.x, c.z); var vc := vl + va.cross(c - cg); var fn := clampf(minf(fundo, .4) * 34.0 - vc.dot(n) * 2.4, 0, 9.0); var vt := vc - n * vc.dot(n); var x := vt.dot(fr); var y := vt - fr * x; var g := n * fn - (y * 4).limit_length(1) * fn * .75 - fr * clampf(x * 6, -1, 1) * fn * (.45 if de_pe else .5); f += g; b += (c - cg).cross(g)
	# o atrito e quase inteiro logo aos 20 cm/s: com menos, um carro acidentado numa subida ia escorregando devagarinho
	if f.y < -9.8 and enterra == 0 and forte > 3: f.y -= 7.0      # projetado de uma encosta: cai mais depressa, para nao planar por cima do vale
	vl += f * dt; va += t.basis * ((t.basis.inverse() * b) / INERCIA) * dt; va *= 1 - dt * .4
	if enterra > .45: var sobe := enterra - .45; t.origin.y += sobe; st.transform = t; vl.y = maxf(vl.y, 0)      # nunca passa para baixo do chao
	st.linear_velocity = vl; st.angular_velocity = va; v = maxf(vl.dot(fr), 0); acel_v = 0
	solto -= dt
	if solto <= 0: solto = .3 if vl.length() > 1.2 or not retomar(t) else 0.0
	if solto <= 0: forte = 0; collision_mask = 5; v = maxf(vl.dot(fr), 0)
## decide se, depois da pancada, o carro consegue voltar ao percurso (as subclasses acrescentam regras)
func retomar(t: Transform3D) -> bool:
	projetar(t.origin); var d := _dir(s); return t.basis.y.y > .8 and -t.basis.z.dot(d) > .3 and caminho(0).distance_to(t.origin) < 9
func projetar(q: Vector3) -> void:
	var m := 1e9; var i0 := maxi(indice(s) - 12, 0)
	for i in range(i0, mini(i0 + 36, pts.size())): var d := pts[i].distance_squared_to(q); if d < m: m = d; s = acum[i]
## limite de velocidade do percurso no sitio atual, um pouco a frente
func limite() -> float: var i := indice(s + v * .12); return vel[i]
func eixo(o: Vector3) -> Vector2: var r := o - global_position; return Vector2(r.dot(dir.cross(Vector3.UP)), r.dot(dir))      # x para a direita, y para a frente

func animar(dt: float) -> void:
	for i in rodas.size(): rodas[i].rotation = Vector3(rodas[i].rotation.x - v * dt / raio, viragem if i < 2 else 0.0, 0)
	casca.rotation.x = lerpf(casca.rotation.x, clampf(acel_v * .009, -.04, .035), 1 - exp(-dt * 6)); casca.rotation.z = lerpf(casca.rotation.z, clampf(viragem * v * v * .0011, -.045, .045), 1 - exp(-dt * 6))
