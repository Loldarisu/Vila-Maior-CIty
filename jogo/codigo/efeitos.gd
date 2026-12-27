class_name Efeitos extends Node3D
## Marcas de pneus (um so MultiMesh reciclado), fumo e po (4 emissores) e amolgadelas na carrocaria.
const MAX := 1600
var p; var mm := MultiMesh.new(); var ix := 0; var ant: Array = [null, null, null, null]; var fumo: Array[GPUParticles3D] = []; var malha: MeshInstance3D; var orig: ArrayMesh; var dados: Array = []; var chapa: ArrayMesh; var extra: MeshInstance3D; var extra_orig: ArrayMesh; var extra_dados: Array = []; var tarefa := -1; var fila: Array = []; var pronto := false; var t_mossa := 0.0

func preparar(principal) -> void:
	p = principal; var q := PlaneMesh.new(); q.size = Vector2(1, 1); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_colors = true; mm.mesh = q; mm.instance_count = MAX; var mi := MultiMeshInstance3D.new(); mi.multimesh = mm; var m := ShaderMaterial.new(); m.shader = load("res://shaders/marca.gdshader"); mi.material_override = m; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; mi.custom_aabb = AABB(Vector3(-6000, -200, -6000), Vector3(12000, 1200, 12000)); add_child(mi); limpar()
	var tx := GradientTexture2D.new(); tx.fill = GradientTexture2D.FILL_RADIAL; tx.fill_from = Vector2(.5, .5); tx.fill_to = Vector2(.5, 0); tx.width = 64; tx.height = 64; var g := Gradient.new(); g.colors = PackedColorArray([Color(1, 1, 1, .85), Color(1, 1, 1, .38), Color(1, 1, 1, 0)]); g.offsets = PackedFloat32Array([0, .5, 1]); tx.gradient = g
	var sm := StandardMaterial3D.new(); sm.albedo_texture = tx; sm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; sm.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES; sm.vertex_color_use_as_albedo = true; sm.proximity_fade_enabled = true; sm.proximity_fade_distance = .6; sm.shading_mode = BaseMaterial3D.SHADING_MODE_PER_VERTEX; sm.backlight_enabled = true; sm.backlight = Color(.5, .5, .5); sm.disable_receive_shadows = true; var qm := QuadMesh.new(); qm.size = Vector2(1.1, 1.1); qm.material = sm
	for i in 4:
		var e := GPUParticles3D.new(); var pm := ParticleProcessMaterial.new(); pm.direction = Vector3(0, .8, 1); pm.spread = 35; pm.initial_velocity_min = .4; pm.initial_velocity_max = 1.6; pm.gravity = Vector3(0, .5, 0); pm.damping_min = .6; pm.damping_max = 1.4; pm.angle_max = 360; pm.scale_min = .5; pm.scale_max = 1.0; var cv := Curve.new(); cv.max_value = 3; cv.add_point(Vector2(0, .5)); cv.add_point(Vector2(1, 3)); var ct := CurveTexture.new(); ct.curve = cv; pm.scale_curve = ct; var gr := Gradient.new(); gr.colors = PackedColorArray([Color(1, 1, 1, .85), Color(1, 1, 1, .5), Color(1, 1, 1, 0)]); gr.offsets = PackedFloat32Array([0, .4, 1]); var gt := GradientTexture1D.new(); gt.gradient = gr; pm.color_ramp = gt
		e.process_material = pm; e.draw_pass_1 = qm; e.amount = 44; e.lifetime = 1.5; e.local_coords = false; e.emitting = false; e.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; e.visibility_aabb = AABB(Vector3(-14, -4, -14), Vector3(28, 12, 28)); add_child(e); fumo.append(e)
func limpar() -> void:
	for i in MAX: mm.set_instance_transform(i, Transform3D(Basis.from_scale(Vector3.ZERO), Vector3.ZERO))
	ant = [null, null, null, null]
## chamado ao trocar de carro
func ligar(c: Carro) -> void:
	_esperar(); fila.clear(); dados = []; chapa = null; malha = c.find_child("exterior", true, false); orig = malha.mesh; c.embateu.connect(_embate); _ler_malha(); _ler_pecas()

func passo(dt: float) -> void:
	var c: Carro = p.carro; var q: int = p.d.qualidade
	for i in 4:
		var r := c.rodas[i]; var mole: bool = r.sup in [0, 3, 4, 5]; var rasto := (clampf((r.desliza - .12) * .9, 0, .75) if not mole else clampf(absf(c.vel) / 12, 0, .32)) if r.toca else 0.0
		if rasto > .04:
			var a = ant[i]; var h := r.contacto + r.nrm * .022
			if a == null or a.distance_to(h) > 3: ant[i] = h
			elif a.distance_to(h) > .38:
				var z: Vector3 = h - a; var x := z.cross(r.nrm).normalized(); mm.set_instance_transform(ix, Transform3D(Basis(x * .2, r.nrm, z * 1.04), (a + h) * .5)); mm.set_instance_color(ix, Color(.012, .012, .014, rasto) if not mole else Color(.09, .065, .04, rasto)); ix = (ix + 1) % MAX; ant[i] = h
		else: ant[i] = null
		var f := fumo[i]; var k := (clampf((r.desliza - .35) * 1.1, 0, 1) if not mole else clampf(absf(c.vel) / 16 - .1 + r.desliza, 0, 1) * .8) if r.toca and q > 0 else 0.0; f.emitting = k > .03
		if f.emitting: f.amount_ratio = k; f.global_position = r.contacto + Vector3(0, .12, 0); f.process_material.scale_max = 1.9 if c.queima or c.t_arr > 0 else 1.0; f.process_material.color = Color(.86, .87, .89, .7) if not mole else Color(.46, .37, .26, .9)
	t_mossa -= dt
	if pronto and tarefa >= 0: _aplicar()
	if fila.size() and tarefa < 0 and t_mossa <= 0: _comecar()

# ------------------------------------------------------------------ amolgadelas: calculadas noutra thread, so quando ha embate
func _embate(ponto: Vector3, normal: Vector3, forca: float) -> void:
	if forca < 0: _consertar(); return
	if p.cam: p.cam.abalar(forca / 9)
	if forca > 2.2 and fila.size() < 4: fila.append([ponto, normal, minf((forca - 1.6) * .016, .13), minf(.32 + forca * .045, .8)])
func _consertar() -> void:
	_esperar(); fila.clear(); dados = []; chapa = null; malha.mesh = orig; _ler_malha(); if extra: extra.mesh = extra_orig
	_ler_pecas()
## ler a malha obriga a esperar pela placa grafica: faz-se ao trocar de carro ou reparar, nunca a meio de um embate
func _ler_malha() -> void: for i in orig.get_surface_count(): dados.append(orig.surface_get_arrays(i))
## as pecas da garagem amolgam-se com a chapa: sao lidas a parte, porque se trocam sem mudar de carro
func _ler_pecas() -> void:
	extra = malha.get_node_or_null("pecas"); extra_dados = []; extra_orig = extra.mesh if extra else null
	if extra: for i in extra_orig.get_surface_count(): extra_dados.append(extra_orig.surface_get_arrays(i))
## as pecas mudaram: as amolgadelas da chapa mantem-se, mesmo que a asa de origem tenha saido (os vertices sao os mesmos, so mudam os triangulos)
func religar() -> void:
	_esperar(); fila.clear()
	if malha.mesh != orig and malha.mesh != chapa:
		var velhos := dados; orig = malha.mesh; dados = []; _ler_malha()
		if chapa:
			for i in dados.size(): dados[i][Mesh.ARRAY_VERTEX] = velhos[i][Mesh.ARRAY_VERTEX]; dados[i][Mesh.ARRAY_NORMAL] = velhos[i][Mesh.ARRAY_NORMAL]
			chapa = _refazer(malha, orig, dados)
	_ler_pecas()
func _comecar() -> void:
	if dados.is_empty(): _ler_malha()
	var f := fila.duplicate(); fila.clear(); pronto = false; t_mossa = .5; var inv: Transform3D = (p.carro.global_transform.affine_inverse() * malha.global_transform).affine_inverse(); tarefa = WorkerThreadPool.add_task(_deformar.bind(f, inv), true)
func _deformar(f: Array, inv: Transform3D) -> void:
	for a in dados + extra_dados:
		var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]; var n: PackedVector3Array = a[Mesh.ARRAY_NORMAL]
		for q in f:
			var c: Vector3 = inv * q[0]; var d: Vector3 = (inv.basis * q[1]).normalized(); if d.dot(Vector3(0, c.y, clampf(c.z, -.9, .9)) - c) < 0: d = -d      # a chapa entra sempre para dentro
			var r: float = q[3]; var r2 := r * r; var fundo: float = q[2]
			for i in v.size():
				var x := v[i]; var l := x.distance_squared_to(c)
				if l > r2: continue
				var k := 1 - sqrt(l) / r; k = k * k * (3 - 2 * k); var am := .72 + .28 * sin(x.x * 31 + x.y * 47) * sin(x.z * 37 - x.y * 23); v[i] = x + d * fundo * k * am; n[i] = (n[i] + Vector3(sin(x.y * 41 + x.z * 29), sin(x.z * 33 + x.x * 27), sin(x.x * 39 + x.y * 31)) * k * .30 * minf(fundo * 14, 1)).normalized()
		a[Mesh.ARRAY_VERTEX] = v; a[Mesh.ARRAY_NORMAL] = n
	pronto = true
func _aplicar() -> void:
	WorkerThreadPool.wait_for_task_completion(tarefa); tarefa = -1; pronto = false; chapa = _refazer(malha, orig, dados)
	if extra: _refazer(extra, extra_orig, extra_dados)
func _refazer(mi: MeshInstance3D, base: ArrayMesh, ds: Array) -> ArrayMesh:
	var m := ArrayMesh.new()
	for i in ds.size(): m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, ds[i]); m.surface_set_material(i, base.surface_get_material(i))
	var ms := []; for i in ds.size(): ms.append(mi.get_surface_override_material(i))
	mi.mesh = m; for i in ms.size(): mi.set_surface_override_material(i, ms[i])
	return m
## copia da carrocaria feita como nas amolgadelas, para o ecra de carregamento
func chapa_solta() -> ArrayMesh:
	_esperar(); var m := ArrayMesh.new(); if dados.is_empty(): _ler_malha()
	for i in dados.size(): m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, dados[i]); var o := malha.get_surface_override_material(i); m.surface_set_material(i, o if o else orig.surface_get_material(i))
	return m
func _esperar() -> void: if tarefa >= 0: WorkerThreadPool.wait_for_task_completion(tarefa); tarefa = -1; pronto = false
func _exit_tree() -> void: _esperar()
