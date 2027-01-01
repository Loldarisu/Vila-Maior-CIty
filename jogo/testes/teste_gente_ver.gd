extends SceneTree
## Ver as pessoas sozinhas, sem o mapa (com ecra): godot --path jogo --rendering-driver opengl3 -s testes/teste_gente_ver.gd -- PASTA [poses|cara|longe|cores|passo]
func _init() -> void: _tudo.call_deferred()
func _tudo() -> void:
	var a := OS.get_cmdline_user_args(); var r := Node3D.new(); root.add_child(r); root.size = Vector2i(1600, 900); var modo: String = a[1] if a.size() > 1 else "poses"
	var w := WorldEnvironment.new(); w.environment = Environment.new(); w.environment.background_mode = Environment.BG_COLOR; w.environment.background_color = Color(.55, .62, .70); w.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; w.environment.ambient_light_color = Color(.75, .82, .95); w.environment.ambient_light_energy = .7; w.environment.tonemap_mode = Environment.TONE_MAPPER_AGX; r.add_child(w)
	var l := DirectionalLight3D.new(); l.rotation_degrees = Vector3(-42, 205, 0); l.light_energy = 1.6; l.shadow_enabled = true; r.add_child(l); var ch := MeshInstance3D.new(); ch.mesh = PlaneMesh.new(); ch.mesh.size = Vector2(40, 40); var cm := StandardMaterial3D.new(); cm.albedo_color = Color(.35, .35, .34); ch.material_override = cm; r.add_child(ch)
	var c := Camera3D.new(); c.fov = 40; r.add_child(c); var m := Gente.malhas(); var tot := 16
	for g in 4:
		var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_colors = true; mm.use_custom_data = true; mm.mesh = m[g][int(modo == "longe")]; mm.instance_count = 32; mm.visible_instance_count = 0; var mi := MultiMeshInstance3D.new(); mi.multimesh = mm; r.add_child(mi); var n := 0
		for i in tot + 4:
			if i % 4 != g: continue
			var x := (i % 10 - 4.5) * .95; var z := -2.2 if i >= 10 else 0.0; var q := i if i < 16 else 0; var an: float = 0.0 if i < 16 else [1.0, 1.0, 2.0, 1.0][i - 16]; var b := Basis(Vector3.UP, PI + (.5 if i < 16 else 1.2))
			if modo == "cara": x = (g - 1.5) * .5; z = 0; q = 0; b = Basis(Vector3.UP, PI - .35); if i >= 4: continue
			var pc := {3: 8, 5: 8, 2: 16, 7: 256, 8: 64, 11: 128, 13: 2048, 15: 0, 14: 4, 9: 4}.get(q, 0) as int; if i == 16: pc = 32
			if g == 2: pc |= 2
			mm.set_instance_transform(n, Transform3D(b, Vector3(x, 0, z))); mm.set_instance_custom_data(n, Color(q, 0, i * 1.1, an)); mm.set_instance_color(n, Color(i % 5 + 8 * ([0, 1, 2, 3][i % 4] if g < 2 else 4 + i % 2), (i * 7) % 20, i % 10, pc + 4096 * (i % 8))); n += 1
		mm.visible_instance_count = n; mi.custom_aabb = AABB(Vector3(-50, -5, -50), Vector3(100, 20, 100))
	if modo == "cara": c.position = Vector3(0, 1.55, 1.7); c.look_at(Vector3(0, 1.45, 0))
	else: c.position = Vector3(0, 2.3, 9.6); c.look_at(Vector3(0, .8, -.8))
	if modo in ["cores", "passo"]:      # todas as cores de pele e de roupa, ao sol e a sombra; ou o passo, de lado
		for x in r.get_children(): if x is MultiMeshInstance3D: x.multimesh.visible_instance_count = 0
		for i in (30 if modo == "cores" else 8):
			var g := i % 4; var mm: MultiMesh = null; var k := 0
			for x in r.get_children():
				if x is MultiMeshInstance3D:
					if k == g: mm = x.multimesh
					k += 1
			var n := mm.visible_instance_count; var pos := Vector3((i % 10 - 4.5) * .95, 0, [0, -2.2, -4.4][i / 10]) if modo == "cores" else Vector3((i - 3.5) * 1.2, 0, 0)
			mm.set_instance_transform(n, Transform3D(Basis(Vector3.UP, PI + .4 if modo == "cores" else -PI / 2), pos)); mm.set_instance_custom_data(n, Color(0, 0, (i / 4) * PI / 4 * 4 + i * .4, int(modo == "passo"))); mm.set_instance_color(n, Color(i % 6 + 8 * ([0, 1, 2, 3][i % 4] if g < 2 else 4 + i % 2), i % 20, (i * 3) % 10, 4096 * (i % 8))); mm.visible_instance_count = n + 1
		if modo == "cores": c.position = Vector3(0, 3.0, 9.0); c.look_at(Vector3(0, .5, -1.6))
		else: c.position = Vector3(0, 1.3, 7.5); c.look_at(Vector3(0, .9, 0))
	for i in 2: 
		if i == 1 and modo == "cores": l.visible = false; w.environment.ambient_light_energy = .30      # a sombra de um predio
		for k in 12: await process_frame
		await RenderingServer.frame_post_draw; root.get_texture().get_image().save_jpg("%s/%s_%d.jpg" % [a[0], modo, i], .9)
	quit()
