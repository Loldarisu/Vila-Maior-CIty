extends RefCounted
## Mota: godot --headless --path jogo --fixed-fps 120 -- --teste=mota [modelo pista mundo jogo]; com ecra: filme, filme_egua, filme_piloto, postura, custo, garagem   (usa a KTM; com xf17 no fim, a Famel). achado: encontrar a XF-17 no cais
var VM := 99.0      # a mais que isto a mota do teste nao anda
var t; var p; var c: Carro; var f: MotaFisica; var m: Mundo
const DT := 1.0 / 120.0
func correr(tt, op: PackedStringArray) -> void:
	t = tt; p = t.principal; var fam := "xf17" in op; op = PackedStringArray(Array(op).filter(func(q): return q != "xf17")); p.gar.atual = "xf17" if fam else "ktm"; if fam: VM = 23.0; p.gar.meus.xf17 = p.gar._novo()
	if OS.has_environment("MAXIMO"): p.gar.meus[p.gar.atual].merge({motor = 3, travoes = 3, suspensao = 3, pneus = 3, centralina = 3, nitro = 3}, true)      # com tudo o que a oficina vende
	p.atualizar_carro(); c = p.carro; f = c.mota.fis; m = p.mundo; await t.passos(50); p.jogar()
	for k in (op if op.size() else PackedStringArray(["modelo", "pista", "mundo", "jogo"])): await call(k)
func _espera(n: int) -> void: await t.passos(n)
func graus(x: float) -> float: return rad_to_deg(x)

## ---- o modelo: cada roda gira em volta do seu eixo, as maos estao nos punhos
func modelo() -> void:
	print("Modelo")
	for n in ["roda_f", "roda_t"]:
		var mi: MeshInstance3D = c.mota.get(n); var pior := 0.0; var larg := Vector2(9, -9); var k := -1
		for i in mi.mesh.get_surface_count(): if mi.mesh.surface_get_material(i).resource_name in ["ktm_Tyres", "xf_pneu"]: k = i
		var vs: PackedVector3Array = mi.mesh.surface_get_arrays(k)[Mesh.ARRAY_VERTEX]; var ext := PackedFloat32Array(); ext.resize(36); var meio := PackedFloat32Array(); meio.resize(36); meio.fill(-9); var baixo := meio.duplicate(); baixo.fill(9)
		for v in vs: var a := int((atan2(v.y, v.z) + PI) / TAU * 35.99); ext[a] = maxf(ext[a], Vector2(v.y, v.z).length()); meio[a] = maxf(meio[a], v.x); baixo[a] = minf(baixo[a], v.x)
		var es := Array(ext); var ms := range(36).map(func(i): return (meio[i] + baixo[i]) * .5); pior = es.max() - es.min()
		t.ok("%s redonda e centrada" % n, pior < .012, "%.1f mm entre o maior e o menor raio" % (pior * 1000)); t.ok("%s nao abana de lado" % n, ms.max() - ms.min() < .006, "%.1f mm" % ((ms.max() - ms.min()) * 1000))

## o corpo de quem conduz: para onde vai em cada situacao, e se se mexe sem saltos
func _piloto() -> void:
	var M := c.mota; var F := []; var A := []; var L := []; var H := []; var ver := func() -> void: F.append(M.cf.x); A.append(M.cv.x); L.append(M.cl.x); H.append(M.desvio)
	var limpa := func() -> void: for q in [F, A, L, H]: q.clear()
	await _lanca(0.0); await _espera(120); limpa.call(); for i in 240: await _espera(1); ver.call()
	t.ok("piloto parado: sentado e quase quieto", absf(F[-1]) < .05 and absf(A[-1]) < .05 and H.all(func(q): return q.distance_to(H[0]) < .06), "%.3f, %.3f" % [F[-1], A[-1]])
	limpa.call(); for i in 240: c.alvo_acel = 1.0; c.guiar(0, DT, false); await _espera(1); ver.call()
	var arr: float = F.slice(60).max(); t.ok("a arrancar leva o peso para a frente", arr > (.25 if VM > 90 else .1), "%.2f" % arr)
	c.alvo_acel = 0; await _lanca(minf(20.0, VM)); limpa.call(); for i in 70: c.alvo_trav = .8; c.guiar(0, DT, false); await _espera(1); ver.call()
	t.ok("a travar segura-se com o peso atras", F[-1] < -.25, "%.2f" % F[-1]); c.alvo_trav = 0
	for s in [1.0, -1.0]:
		await _lanca(14.0); limpa.call(); for i in 200: _segura(14.0); c.guiar(s, DT, false); await _espera(1); ver.call()
		t.ok("em curva vai para dentro", L[-1] * s > .7 and H[-1].x * s > .1, "%.2f, cabeca %.2f m" % [L[-1], H[-1].x])
	c.repor(Vector3(0, 504.0, 0), 0); c.linear_velocity = Vector3(0, 0, -14); limpa.call(); for i in 240: c.guiar(0, DT, false); await _espera(1); ver.call()
	t.ok("num salto poe-se de pe e amortece ao cair", A.slice(20, 110).max() > .4 and A.slice(100).min() < .15, "ate %.2f, ao cair %.2f" % [A.max(), A.slice(100).min()])
	await _lanca(16.0); limpa.call(); for i in 480: _segura(16.0); c.guiar(1.0 if fmod(i * DT, 1.6) < .8 else -1.0, DT, false); await _espera(1); ver.call()
	var salto := 0.0; for i in range(1, H.size()): salto = maxf(salto, (H[i] - H[i - 1]).length())
	t.ok("ziguezague sem solavancos", salto < .025 and L.max() > .5 and L.min() < -.5, "cabeca anda no maximo %.1f mm por passo" % (salto * 1000))

## acima dos 100 km/h (na Famel, perto do maximo dela) deita-se sobre o deposito; antes disso nao, e ao travar levanta-se
func _deitado() -> void:
	var M := c.mota; var q: Array = c.d.get("deita", [100, 112]); var pior := 0.0; var ant := 0.0; var baixo: float = (q[0] - 6) / 3.6; var alto: float = (q[1] + 3) / 3.6
	await _lanca(baixo); for i in 200: _segura(baixo); c.guiar(0, DT, false); await _espera(1)
	t.ok("a %.0f km/h vai sentado" % (baixo * 3.6), M.cd.x < .05, "%.2f" % M.cd.x); await _lanca(alto); M.cd = Vector2.ZERO
	for i in 200: c.linear_velocity = -c.global_basis.z * alto; c.guiar(0, DT, false); await _espera(1); pior = maxf(pior, absf(M.cd.x - ant)); ant = M.cd.x
	t.ok("a %.0f km/h deita-se sobre o deposito, sem saltos" % (alto * 3.6), M.cd.x > .9 and pior < .03 and M.desvio.y < -.2, "%.2f, cabeca %.2f m, maior passo %.3f" % [M.cd.x, M.desvio.y, pior])
	for i in 110: c.alvo_acel = 0; c.alvo_trav = .8; c.guiar(0, DT, false); await _espera(1)
	c.alvo_trav = 0; t.ok("ao travar levanta-se", M.cd.x < .15, "%.2f" % M.cd.x); t.ok("capacete igual ao dos carros", M.capacete.find_children("*", "MeshInstance3D", true, false).size() == 1 and Mota._casco != null)

## travao a fundo e depressa: a roda de tras levanta, o piloto segura-a e pousa sem cair. Tambem em cima de um piso com corpo de colisao, como o das pontes
func _egua() -> void:
	var r: Dictionary; var chapa := StaticBody3D.new(); var cs := CollisionShape3D.new(); cs.shape = BoxShape3D.new(); cs.shape.size = Vector3(400, 1, 400); chapa.add_child(cs); chapa.collision_layer = 2; chapa.position = Vector3(0, 499.51, 1500)
	for k in 2:
		if k: p.add_child(chapa)
		c.reparar()
		for v in [14.0, minf(27.8, VM)]:
			await _lanca(v); var o := c.global_position; r = await _telemetria(600, func(_k): c.alvo_trav = 1.0; c.guiar(0, DT, false)); var alto := 0; for a in r.arfa: alto += int(a < -.15)
			t.ok("egua a %d km/h%s" % [v * 3.6, " numa ponte" if k else ""], r.arfa.min() < -.17 and r.arfa.min() > -.62 and absf(r.arfa[-1]) < .05 and tremor(r.arfa) < .012 and c.vel < .2 and c.dano == 0 and f.tras.toca and maxf(r.inc.max(), -r.inc.min()) < .1, "ate %.0f graus, %.1f s no ar, para em %.1f m, tremor %.4f, dano %.2f" % [-graus(r.arfa.min()), alto * DT, o.distance_to(c.global_position), tremor(r.arfa), c.dano])
	chapa.queue_free(); await _lanca(10.0); r = await _telemetria(300, func(_k): c.alvo_trav = 1.0; c.guiar(0, DT, false)); t.ok("devagar nao levanta", r.arfa.min() > -.2 and not f.egua, "%.1f graus" % -graus(r.arfa.min()))
	await _lanca(minf(27.8, VM)); r = await _telemetria(60, func(_k): c.alvo_trav = 1.0; c.guiar(0, DT, false)); var antes := f.arfa; r = await _telemetria(80, func(_k): c.alvo_trav = 0.0; c.guiar(0, DT, false)); t.ok("aliviar o travao pousa a roda", antes < -.2 and f.tras.toca and absf(f.arfa) < .1, "de %.0f para %.0f graus" % [-graus(antes), -graus(f.arfa)])
	await _lanca(minf(27.8, VM)); r = await _telemetria(240, func(_k): c.alvo_trav = 1.0; c.guiar(1.0, DT, false)); t.ok("travar a fundo e virar nao a deita ao chao", c.global_basis.y.y > .5 and tremor(r.inc) < .003, "inclina ate %.0f graus" % graus(r.inc.max()))
	m.sup.fill(3); await _lanca(minf(22.0, VM)); r = await _telemetria(240, func(_k): c.alvo_trav = 1.0; c.guiar(0, DT, false)); t.ok("em terra a frente escorrega e nao levanta", r.arfa.min() > -.2, "%.1f graus" % -graus(r.arfa.min())); m.sup.fill(1); c.alvo_trav = 0

func _telemetria(n: int, faz: Callable) -> Dictionary:
	var r := {inc = [], gui = [], y = [], vira = [], arfa = [], v = [], ar = 0, comp = [], pos = []}
	for k in n:
		faz.call(k * DT); await t.get_tree().physics_frame
		r.inc.append(f.inclina); r.gui.append(f.guina); r.y.append(c.global_position.y); r.vira.append(f.vira); r.arfa.append(f.arfa); r.v.append(c.vel); r.comp.append([f.frente.comp, f.tras.comp]); r.ar += int(not f.frente.toca or not f.tras.toca); r.pos.append(c.global_position)
	return r
static func amplitude(a: Array) -> float: return a.max() - a.min()
## tremor: maior mudanca de sentido entre passos seguidos (segunda diferenca)
static func tremor(a: Array) -> float:
	var x := 0.0
	for i in range(2, a.size()): x = maxf(x, absf(a[i] - 2 * a[i - 1] + a[i - 2]))
	return x
func _lanca(v: float) -> void:
	c.repor(Vector3(0, 500.02, 1500), 0); c.alvo_acel = 0; c.alvo_trav = 0; c.mao = 0; c.mota.pede_empinar = false; await _espera(60); c.linear_velocity = Vector3(0, 0, -v); c.mudanca = 1
	while c.mudanca < c.d.caixa.size() and v / float(c.d.raio) * 60 / TAU * c.d.final * c.d.caixa[c.mudanca - 1] > 8000: c.mudanca += 1
	await _espera(30)
func _segura(v: float) -> void: c.alvo_acel = clampf((v - c.vel) * .4 + .12, 0, 1)

func pista() -> void:
	print("Pista plana"); var alt := m.alt.duplicate(); m.alt.fill(500.0); var sup := m.sup.duplicate(); m.sup.fill(1); m.process_mode = Node.PROCESS_MODE_DISABLED
	for b in m.blocos.values(): if b.perto: m._perto(b, false)
	c.repor(Vector3(0, 500.35, 1500), 0); c.alvo_trav = .35; await _espera(240)
	var r: Dictionary = await _telemetria(240, func(_k): c.guiar(0, DT, false)); t.ok("parada nao treme", amplitude(r.inc) < .002 and amplitude(r.y) < .001 and amplitude(r.vira) < .002, "inclina %.3f graus, altura %.2f mm" % [graus(amplitude(r.inc)), amplitude(r.y) * 1000]); t.ok("rodas assentes a altura do modelo", absf(f.frente.comp - .1) < .012 and absf(f.tras.comp - .1) < .012, "%.3f e %.3f m" % [f.frente.comp, f.tras.comp])
	for v in [2.0, 8.0, minf(38.0, VM)]:
		await _lanca(v); await _telemetria(240, func(_k): _segura(v); c.guiar(0, DT, false)); var x0 := c.global_position.x; r = await _telemetria(360, func(_k): _segura(v); c.guiar(0, DT, false))
		t.ok("a direito a %d km/h nao abana" % (v * 3.6), amplitude(r.inc) < .004 and amplitude(r.vira) < .004 and tremor(r.y) < .0004, "inclina %.3f graus, guiador %.3f graus, desvio %.3f m" % [graus(amplitude(r.inc)), graus(amplitude(r.vira)), c.global_position.x - x0])
	for v in [4.0, 8.0, 14.0, 22.0, 33.0].filter(func(q): return q <= VM):
		await _lanca(v); var pos0 := c.global_position; r = await _telemetria(420, func(_k): _segura(v); c.guiar(1.0, DT, false)); var fim: Array = r.inc.slice(300); var inc := graus(fim.max()); var g: float = r.gui[-1]; var raio := c.vel / maxf(g, .001)
		var teoria := graus(atan(c.vel * g / 9.81)); var passa: float = graus(r.inc.max()) - inc; var ate := 0; while ate < r.inc.size() and r.inc[ate] < r.inc[-1] * .9: ate += 1
		t.ok("curva a %d km/h" % (v * 3.6), absf(graus(r.inc[-1]) - teoria) < 2.5 and passa < 2.0 and tremor(r.inc) < .002 and amplitude(fim) < .03 and r.ar == 0, "inclina %.0f graus (equilibrio %.0f), raio %.1f m, 90%% em %.2f s, passa %.1f graus, no ar %d" % [graus(r.inc[-1]), teoria, raio, ate * DT, passa, r.ar])
		r = await _telemetria(200, func(_k): _segura(v); c.guiar(0.0, DT, false)); var s := 0; while s < 199 and absf(r.inc[s]) > .05: s += 1
		t.ok("  e endireita-se", s * DT < 1.4 and absf(r.inc[-1]) < .02 and r.inc.min() > -.05, "em %.2f s" % (s * DT))
	await _lanca(16.0); r = await _telemetria(720, func(k): _segura(16.0); c.guiar(1.0 if fmod(k, 2.0) < 1.0 else -1.0, DT, false)); t.ok("ziguezague a 58 km/h", r.inc.max() > .35 and r.inc.min() < -.35 and tremor(r.inc) < .003 and c.global_basis.y.y > .5 and r.ar < 5, "de %.0f a %.0f graus, no ar %d" % [graus(r.inc.min()), graus(r.inc.max()), r.ar])
	await _lanca(minf(27.8, VM)); var o := c.global_position; r = await _telemetria(600, func(_k): c.alvo_trav = .85; c.guiar(0, DT, false)); t.ok("travagem 100-0 sem chegar ao fundo", c.vel < .2 and o.distance_to(c.global_position) < 52 and r.arfa.min() > -.30, "%.1f m, frente baixa %.1f graus" % [o.distance_to(c.global_position), -graus(r.arfa.min())]); c.alvo_trav = 0
	await _egua()
	await _piloto(); await _deitado()
	await _lanca(16.0); await _telemetria(200, func(_k): _segura(16.0); c.guiar(1, DT, false)); var v0 := c.vel; r = await _telemetria(60, func(_k): c.alvo_acel = 0; c.alvo_trav = 1.0; c.guiar(1, DT, false)); t.ok("travar em curva trava a serio e endireita um pouco", v0 - c.vel > 2.2 and absf(f.inclina) < .72 and absf(f.inclina) > .3, "perde %.0f km/h em meio segundo, fica a %.0f graus" % [(v0 - c.vel) * 3.6, graus(f.inclina)]); r = await _telemetria(360, func(_k): c.alvo_acel = 0; c.alvo_trav = 1.0; c.guiar(1, DT, false)); t.ok("travar a fundo a meio da curva", c.global_basis.y.y > .9 and tremor(r.inc) < .003, "acaba a %.0f graus" % graus(f.inclina)); c.alvo_trav = 0
	await _lanca(5.0); r = await _telemetria(500, func(_k): c.alvo_acel = 1.0; c.mota.pede_empinar = true; c.guiar(0, DT, false)); t.ok("empina e segura", graus(r.arfa.max()) > 25 and graus(r.arfa.max()) < 62, "ate %.0f graus" % graus(r.arfa.max())); r = await _telemetria(240, func(_k): c.alvo_acel = .2; c.mota.pede_empinar = false; c.guiar(0, DT, false)); t.ok("  e volta a pousar", f.frente.toca and absf(f.arfa) < .08, "%.1f graus" % graus(f.arfa))
	await _lanca(0.0); r = await _telemetria(400, func(_k): c.alvo_acel = 1.0; c.guiar(0, DT, false)); t.ok("arranque a fundo sem levantar demais", graus(r.arfa.max()) < 14, "%.1f graus, %.0f km/h aos 3,3 s" % [graus(r.arfa.max()), c.vel * 3.6])
	await _lanca(14.0); r = await _telemetria(150, func(_k): c.alvo_acel = 0; c.mao = 1.0; c.guiar(.8, DT, false)); var b: float = graus(absf(c.beta)); c.mao = 0; r = await _telemetria(240, func(_k): _segura(8.0); c.guiar(0, DT, false)); t.ok("travao de tras solta a traseira e recompoe-se", b > 4 and absf(c.beta) < .06 and c.global_basis.y.y > .97, "deriva %.0f graus" % b)
	c.repor(Vector3(0, 500.02, 0), 0); await _espera(60); r = await _telemetria(240, func(_k): c.mudanca = -1; c.alvo_acel = .8; c.guiar(1, DT, false)); t.ok("anda para tras devagar", c.vel < -.8 and c.vel > -2.2, "%.1f m/s" % c.vel); c.mudanca = 1; c.alvo_acel = 0
	for q in [[Vector3(6, 0, 0), Vector3(0, 0, 4)], [Vector3(-9, 3, 4), Vector3(3, 5, -6)], [Vector3(0, 6, 9), Vector3(-7, 0, 0)]]:      # pancadas: a mota fica de pe
		await _lanca(14.0); c.linear_velocity += q[0]; c.angular_velocity = q[1]; r = await _telemetria(360, func(_k): c.guiar(0, DT, false)); t.ok("levanta-se depois de uma pancada", c.global_basis.y.y > .97 and f.frente.toca and f.tras.toca and absf(c.global_position.y - 500) < .1, "altura %.2f, inclinou ate %.0f graus" % [c.global_position.y - 500, graus(maxf(r.inc.max(), -r.inc.min()))])
	c.repor(Vector3(0, 512.0, 0), 0); c.linear_velocity = Vector3(0, 0, -15); r = await _telemetria(480, func(_k): c.guiar(0, DT, false)); t.ok("queda de 12 m nao atravessa o chao", r.y.min() > 499.7 and c.global_basis.y.y > .97, "minimo %.2f m" % (r.y.min() - 500))
	for i in range(0, m.nz): for j in range(0, m.n): m.alt[i * m.n + j] = 500 + .10 * maxf(0, 1 - absf(fmod(i, 12) - 6) / 1.0)      # lombas de 10 cm a cada 24 m
	for v in [6.0, 14.0]: await _lanca(v); r = await _telemetria(500, func(_k): _segura(v); c.guiar(0, DT, false)); t.ok("lombas a %d km/h" % (v * 3.6), c.global_basis.y.y > .95 and r.y.max() < 500.9 and amplitude(r.gui.slice(200)) < .02, "sobe %.2f m, arfa %.0f graus, roda para o lado %.2f graus/s, passos no ar %d" % [r.y.max() - 500, graus(amplitude(r.arfa)), graus(amplitude(r.gui.slice(200))), r.ar])
	m.sup.fill(3); m.alt.fill(500.0); await _lanca(12.0); r = await _telemetria(420, func(_k): _segura(12.0); c.guiar(1, DT, false)); t.ok("curva em terra", graus(r.inc[-1]) > 20 and graus(r.inc[-1]) < 46 and amplitude(r.inc.slice(300)) < .08, "%.0f graus, raio %.0f m" % [graus(r.inc[-1]), c.vel / maxf(r.gui[-1], .01)])
	for i in range(0, m.nz): for j in range(0, m.n): m.alt[i * m.n + j] = 500 + (m.nz - i) * 2 * .30      # 30% a subir para -z
	m.sup.fill(1); c.repor(Vector3(0, m.altura(0, 1500) + .1, 1500), 0); c.alvo_trav = .35; c.alvo_acel = 0; await _espera(240); var y0 := c.global_position; await _espera(240); t.ok("parada numa subida de 30%", y0.distance_to(c.global_position) < .05, "desceu %.3f m" % y0.distance_to(c.global_position)); c.alvo_trav = 0; r = await _telemetria(480, func(_k): c.alvo_acel = 1; c.guiar(0, DT, false)); t.ok("arranca numa subida de 30%", c.vel > (8.0 if VM > 90 else 1.5) and absf(f.arfa - atan(.3)) < .25, "%.0f km/h aos 4 s" % (c.vel * 3.6))
	m.alt = alt; m.sup = sup; m.process_mode = Node.PROCESS_MODE_INHERIT; c.alvo_acel = 0

## ---- a XF-17 parada no cais: aparece ao perto, leva-se com a tecla de aceitar, fica gravada e nao volta a aparecer
func achado() -> void:
	print("Achar a XF-17"); p.gar.meus = {golf3 = p.gar._novo()}; p.gar.fora = ["canidio", "ktm"]; p.gar.atual = "golf3"; p.gar.base = 3; p.gar.garagens = []; p.atualizar_carro(); c = p.carro; p.transito.ligar(false); var a: Achados = p.achados
	var o := Locais.lugar(m.info, Achados.LISTA[0]); var pl: int = p.gar.lugares(); a.ver(); t.ok("longe nao ocupa memoria", a.nos.is_empty() or c.global_position.distance_to(Vector3(o[0], c.global_position.y, o[1])) < Achados.LONGE)
	t.ok("nao se compra", p.gar.comprar_carro("xf17", 999999) == -1 and not p.gar.meus.has("xf17"), p.gar.razao); var d := Vector3(6, 0, 0); var l := Vector3(o[0], m.altura(o[0], o[1]), o[1]); await t._carregado(l); var rua := l + Vector3(-7.2, 0, -4.7); rua.y = m.altura(rua.x, rua.z) + .3; c.repor(rua, 0); await _espera(60)
	for i in 600: await t.get_tree().process_frame; if a.nos.has("xf17"): break
	for i in 1800:      # o tabuado do cais so conta depois de o bloco carregar
		if not a.nos.has("xf17") or a.nos.xf17.position.y > 12.9: break
		await t.get_tree().process_frame
	t.ok("em cima do tabuado do cais", a.nos.has("xf17") and absf(a.nos.xf17.position.y - 13.03) < .06)
	t.ok("esta la, no descanso e sem ninguem em cima", a.nos.has("xf17") and a.nos.xf17.find_child("descanso", true, false).visible and Achados.DE_PASSEIO.all(func(q): return not a.nos.xf17.find_child(q, true, false).visible)); var no: Node3D = a.nos.xf17; t.ok("assente no chao", absf(no.global_position.y - a.chao(o[0], o[1], no.get_rid())) < .01, no.global_position)
	c.comb = 7.0; c.dano = .2; c.linear_velocity = Vector3.ZERO; var q: Dictionary = p.trab.perto(); t.ok("ao pe dela aparece o convite", q.get("t") == "achado" and q.preco == 0, q); p.trab.aceitar(); await _espera(4); c = p.carro; t.ok("passa a ser dele e sai a conduzi-la", p.gar.atual == "xf17" and p.gar.meus.has("xf17") and c.mota != null and c.dano == 0 and p.gar.emprestado.is_empty())
	t.ok("traz o lugar dela", p.gar.lugares() == pl + 1 and p.gar.meus.size() == 2, p.gar.lugares()); t.ok("o carro foi para a garagem como estava", absf(p.gar.meus.golf3.uso[0] * Garagem.dados("golf3").deposito - 7.0) < .05 and absf(p.gar.meus.golf3.uso[1] - .2) < .001, p.gar.meus.golf3.uso); a.ver(); await _espera(90); t.ok("ja nao esta outra parada", a.nos.is_empty()); t.ok("fica de pe", c.global_basis.y.y > .97 and c.mota.fis.frente.toca and c.mota.fis.tras.toca and not c.mota.no.find_child("descanso", true, false).visible if c.mota.get("no") else c.global_basis.y.y > .97)
	var g := Garagem.new(); g.ler(JSON.parse_string(JSON.stringify(p.gar.guardar()))); t.ok("fica gravada", g.meus.has("xf17") and g.atual == "xf17" and g.meus.size() == 2, g.meus.keys()); p.transito.ligar(true)

## ---- nas ruas do mapa: percursos do GPS a conduzir, e pancadas em muros, casas e transito
func mundo() -> void:
	print("Nas ruas"); t.olha = 3.0; p.transito.ligar(false); var V := func(x: float, z: float) -> Vector3: return Vector3(x, m.altura(x, z), z)
	for q in [["Avenida do Padrao ate a Rua do Marzido", V.call(-1746, 80), V.call(-1790, -700)], ["Vila Maior ate Lobao", V.call(-1746, 80), V.call(-1900, 2600)], ["Canedo", V.call(170, -100), V.call(-300, 420)]]:
		var rt: PackedVector3Array = p.trab.rede.tracar(q[1], q[2]); var prc := CarroIA.medir(rt, 5.0, PackedFloat32Array([25.0]), 3.0); var d: Vector3 = (prc.pts[1] - prc.pts[0]).normalized(); await t._carregado(prc.pts[0]); c.repor(prc.pts[0] + Vector3(0, .3, 0), atan2(-d.x, -d.z)); await _espera(120)
		var s := 2.0; var n := 0; var ant := [0.0, 0.0]; var tr := []; var g := []; var ar := 0; var fundo := 9.0; var mx := 0.0; var par := 0; var vm := 0.0; var pe := 1.0; var onde := ""; c.reparar()
		while s < prc.acum[-1] - 15 and n < 36000 and par < 600:
			s = t._piloto(c, prc, s, .9); await t.get_tree().physics_frame; n += 1; var x := f.inclina; tr.append(absf(x - 2 * ant[0] + ant[1])); ant = [x, ant[0]]; g.append(absf(c.acel_g.y)); ar += int(not f.frente.toca and not f.tras.toca); vm = maxf(vm, c.vel); par = par + 1 if c.vel < .5 else 0
			fundo = minf(fundo, c.global_position.y - m.altura(c.global_position.x, c.global_position.z)); mx = maxf(mx, absf(x)); pe = minf(pe, c.global_basis.y.y); if c.dano > 0 and onde == "": onde = " em %s a %.0f km/h, a %.1f m do eixo, contra %s" % [c.global_position.round(), c.vel * 3.6, m.estrada_proxima(c.global_position, 90).get("d", 99.0), c.get_colliding_bodies().map(func(z): return str(z.get_parent().name) + "/" + str(z.name))]
		tr.sort(); g.sort(); t.ok(q[0], s >= prc.acum[-1] - 15 and c.dano < .01 and fundo > -.25 and pe > .5 and tr[int(tr.size() * .99)] < .002 and g[int(g.size() * .99)] < 1.5, "%.1f km, media %.0f e maxima %.0f km/h, inclina ate %.0f graus, tremor %.4f, solavancos %.2f g, no ar %.1f%%, dano %.2f%s" % [s / 1000, s / n * 120 * 3.6, vm * 3.6, graus(mx), tr[int(tr.size() * .99)], g[int(g.size() * .99)], 100.0 * ar / n, c.dano, onde])
	await muros()
func muros() -> void:
	print("Contra muros e casas"); p.transito.ligar(false); seed(int(OS.get_environment("SEMENTE")) if OS.has_environment("SEMENTE") else 4); var lances := 0; var bateu := 0; var deitada := 0; var enterrada := 0; var presa := 0; var pior := ""; var repostas := 0
	for o in [Vector2(-1746, 80), Vector2(170, -100), Vector2(-1900, 2600)]:
		await t._carregado(Vector3(o.x, m.altura(o.x, o.y), o.y))
		for k in 14:
			var a: Vector2 = o + Vector2(randf_range(-150, 150), randf_range(-150, 150)); var e := m.estrada_proxima(Vector3(a.x, m.altura(a.x, a.y), a.y), 90); if e.is_empty(): continue
			c.reparar(); var d: Vector3 = e.dir.rotated(Vector3.UP, randf_range(.5, 1.6) * (1 if randf() < .5 else -1)); var v: float = [8.0, 17.0, 28.0][k % 3]; c.repor(e.p + Vector3(0, .1, 0), atan2(-d.x, -d.z)); await _espera(20); c.linear_velocity = d * v; lances += 1; var fundo := 9.0
			for i in 300: c.alvo_acel = .6 if i < 60 else 0.0; c.alvo_trav = 0.0 if i < 60 else 1.0; c.guiar(0, DT, false); await _espera(1); var y := c.global_position.y - m.altura(c.global_position.x, c.global_position.z); fundo = minf(fundo, y)
			for i in 360:      # num talude a 100 km/h ainda pode ir no ar, ou estar a escorregar de cima de um muro: so conta depois de parar
				if absf(c.vel) < .5 and c.linear_velocity.length() < .5 and (c.global_basis.y.y > .85 or absf(f.inclina) < .12): break
				c.alvo_trav = 1.0; c.guiar(0, DT, false); await _espera(1)
			bateu += int(c.dano > 0); var de := c.global_basis.y.y > .85 or absf(f.inclina) < .12
			if not de: deitada += 1; pior += "\n     deitada em %s: inclina %.0f, arfa %.0f graus, chao %.0f graus, toca %s %s, encosta %s" % [c.global_position.snapped(Vector3.ONE * .1), graus(f.inclina), graus(f.arfa), graus(acos(m.normal(c.global_position.x, c.global_position.z).y)), f.frente.toca, f.tras.toca, c.get_contact_count()]
			if fundo < -.3: enterrada += 1; pior += " %.2f m abaixo em %s" % [fundo, c.global_position.round()]
			var p0 := c.global_position; var saiu := false      # sair dali como quem joga: um pouco para tras e outra vez em frente, a virar
			for z in 4:
				for i in 240: c.mudanca = -1; c.alvo_trav = 0; c.alvo_acel = 1; c.guiar(1 if z % 2 else -1, DT, false); await _espera(1)
				if p0.distance_to(c.global_position) > 2.5: saiu = true; break      # ja se soltou: a seguir em frente voltava ao mesmo sitio e contava como presa
				c.mudanca = 1
				for i in 150: c.alvo_acel = .5; c.guiar(-1 if z % 2 else 1, DT, false); await _espera(1)
				if p0.distance_to(c.global_position) > 2.5: saiu = true; break
			c.alvo_acel = 0; if not saiu: presa += 1; pior += "\n     presa em %s: andou %.1f m, inclina %.0f, arfa %.0f, chao %.0f graus, sup %d, encosta %d, bateu a %.0f km/h" % [c.global_position.snapped(Vector3.ONE * .1), p0.distance_to(c.global_position), graus(f.inclina), graus(f.arfa), graus(acos(m.normal(c.global_position.x, c.global_position.z).y)), f.tras.sup, c.get_contact_count(), v * 3.6]
			p._repor_estrada(); await _espera(90); var est := m.estrada_proxima(c.global_position, 90); repostas += int(c.global_basis.y.y > .97 and f.frente.toca and f.tras.toca and est.d < 5 and absf(c.vel) < 1.0)
	t.ok("fica de pe depois de bater", deitada == 0 and bateu > 10, "%d lancamentos, %d pancadas%s" % [lances, bateu, pior]); t.ok("nunca atravessa o chao", enterrada == 0); t.ok("consegue sempre sair de onde bateu", presa <= 1, "%d presas" % presa); t.ok("a tecla de repor deixa-a de pe na estrada", repostas == lances, "%d de %d" % [repostas, lances])
	p.transito.ligar(true)

## ---- jogar com ela: teclas e comando a serio, gasolina, gravar, trocar de carro
func _tecla(k: Key, v: bool) -> void: var e := InputEventKey.new(); e.physical_keycode = k; e.keycode = k; e.pressed = v; Input.parse_input_event(e)
func _eixo(a: JoyAxis, v: float) -> void: var e := InputEventJoypadMotion.new(); e.axis = a; e.axis_value = v; Input.parse_input_event(e)
func _botao(b: JoyButton, v: bool) -> void: var e := InputEventJoypadButton.new(); e.button_index = b; e.pressed = v; Input.parse_input_event(e)
func _reta() -> void: var q: Array = m.info.partida; c.repor(Vector3(q[0], q[1] + .1, q[2]), q[3]); c.auto = true; await _espera(60)
func jogo() -> void:
	print("A jogar"); await t._carregado(Vector3(m.info.partida[0], m.info.partida[1], m.info.partida[2])); p.transito.ligar(false); p.jogar(); t.manda = false; await _reta()
	_tecla(KEY_W, true); await _espera(130 if VM > 90 else 260); var v := c.vel; t.ok("teclado: acelera", v > 6, "%.0f km/h" % (v * 3.6)); _tecla(KEY_D, true); await _espera(40); var i1 := f.inclina; _tecla(KEY_D, false); _tecla(KEY_A, true); await _espera(70); t.ok("teclado: D deita para a direita e A para a esquerda", i1 > .1 and f.inclina < -.05, "%.0f e %.0f graus" % [graus(i1), graus(f.inclina)]); _tecla(KEY_A, false); _tecla(KEY_W, false); _tecla(KEY_S, true); await _espera(200); _tecla(KEY_S, false); t.ok("teclado: S trava", absf(c.vel) < 2.5, "%.1f km/h" % (c.vel * 3.6))
	await _reta(); _tecla(KEY_W, true); _tecla(KEY_X, true); var top := 0.0
	for i in 260: await _espera(1); top = maxf(top, f.arfa)
	t.ok("teclado: X empina", graus(top) > 20, "%.0f graus" % graus(top)); _tecla(KEY_X, false); _tecla(KEY_W, false); await _espera(200)
	await _reta(); _eixo(JOY_AXIS_TRIGGER_RIGHT, .7); await _espera(130 if VM > 90 else 400); v = c.vel; _eixo(JOY_AXIS_LEFT_X, .5); await _espera(50); i1 = f.inclina; _eixo(JOY_AXIS_LEFT_X, 1.0); var i2 := 0.0
	for i in 50: await _espera(1); i2 = maxf(i2, f.inclina)      # o maior angulo: a Famel chega ao muro da partida antes de o tempo acabar
	t.ok("comando: gatilho acelera e o manipulo doseia a curva", v > 5 and i1 > .04 and i2 > i1 + .08, "%.0f km/h, meio manipulo %.0f graus, todo %.0f" % [v * 3.6, graus(i1), graus(i2)]); _eixo(JOY_AXIS_LEFT_X, 0.0); _eixo(JOY_AXIS_TRIGGER_RIGHT, 0.0); _eixo(JOY_AXIS_TRIGGER_LEFT, 1.0); await _espera(150); _eixo(JOY_AXIS_TRIGGER_LEFT, 0.0); t.ok("comando: gatilho esquerdo trava", absf(c.vel) < 2.5, "%.1f km/h" % (c.vel * 3.6))
	_tecla(KEY_L, true); _tecla(KEY_L, false); await _espera(20); await t.get_tree().process_frame; t.ok("luzes", c.luz == 1 and c.farois[0].light_energy > 0 and c.mats.luz_medios.emission_energy_multiplier > 1 and c.mats.luz_presenca.emission_energy_multiplier > 1, "farol %.0f" % c.farois[0].light_energy); c.luz = 0
	for k in 4: p._cam(k, true); await _espera(6); await t.get_tree().process_frame; await t.get_tree().process_frame; t.ok("camara %d" % k, f.arfa < .3 and p.cam.global_position.distance_to(c.global_position) < 9 and p.cam.global_position.y > m.altura(p.cam.global_position.x, p.cam.global_position.z) + .3 and c.mota.piloto.visible == (k < 2) and not p.vidro_esp.visible, "a %.1f m" % p.cam.global_position.distance_to(c.global_position))
	p._cam(0, true); t.manda = true
	# gasolina: gasta, acaba e volta a encher
	await _reta(); c.comb = c.d.deposito; var c0 := c.comb; _lanca_aqui(12.0); for i in 600: c.alvo_acel = .5; c.guiar(0, DT, false); await _espera(1)
	t.ok("gasta gasolina", c.comb < c0 and c.gasto > 0, "%.3f L em 5 s; deposito de %.0f L" % [c0 - c.comb, c.d.deposito]); await _reta(); c.comb = 0; for i in 240: c.alvo_acel = 1; c.guiar(0, DT, false); await _espera(1)
	t.ok("sem gasolina nao anda", c.vel < 1.0, "%.1f m/s" % c.vel); c.alvo_acel = 0; c.comb = 4.5
	# gravar e abrir outra vez, com a mota deitada numa curva
	await _reta(); _lanca_aqui(12.0); for i in 90: c.guiar(1, DT, false); await _espera(1)
	var j: Dictionary = p.estado(); var F := FileAccess.open(p.JOGO % 3, FileAccess.WRITE); F.store_string(JSON.stringify(j)); F.close(); p.gar.atual = "canidio"; p.atualizar_carro(); await _espera(30); t.ok("troca para um carro", p.carro.mota == null and p.carro.rodas.size() == 4)
	p.jogar(); await p.carregar(3); await _espera(120); c = p.carro; f = c.mota.fis if c.mota else null; t.ok("abre o jogo com a mota", c.mota != null and absf(c.global_basis.y.y) > .97 and absf(c.comb - j.comb) < .05 and Vector2(c.global_position.x - j.p[0], c.global_position.z - j.p[2]).length() < 1.5 and f.frente.toca, "comb %.2f de %.2f, a %.2f m" % [c.comb, j.comb, Vector2(c.global_position.x - j.p[0], c.global_position.z - j.p[2]).length()])
	# jogos antigos: sem mota ganham-na, sem perder nada; a garagem cheia continua cheia
	var ga := Garagem.new(); ga.ler({xp = 900, meus = {canidio = {cor = 0}, golf = {motor = 2, cor = 3}, mini = {}}, atual = "golf", base = 3}); t.ok("jogo antigo ganha a mota sem perder lugares", ga.meus.has("ktm") and ga.atual == "golf" and int(ga.meus.golf.motor) == 2 and ga.lugares() - ga.meus.size() == 0, "%d lugares, %d veiculos" % [ga.lugares(), ga.meus.size()])
	var g2 := Garagem.new(); g2.ler(JSON.parse_string(JSON.stringify(ga.guardar()))); t.ok("gravar e ler duas vezes nao acrescenta lugares", g2.lugares() == ga.lugares() and g2.meus.size() == ga.meus.size()); g2.ler({}); t.ok("jogo novo comeca com o carro e a mota", g2.atual == Garagem.INICIAL and g2.meus.size() == 2, g2.meus.keys())
	DirAccess.remove_absolute(p.JOGO % 3); p.transito.ligar(true)
func _lanca_aqui(v: float) -> void: c.linear_velocity = -c.global_basis.z * v; c.mudanca = 2
## imagens de uma volta na rua, para ver ou fazer um video: FILME="x1,z1,x2,z2,metros de avanco,segundos,camaras,hora,passos por imagem". Camaras, separadas por +: 0 a 3 sao as do jogo; frente, lado e tras acompanham a mota.
## Guarda em /tmp/filme_CAMARA/. Com SEM_3D=1 so desenha as imagens que guarda. HUD=1 mostra o painel
func filme() -> void:
	var a := OS.get_environment("FILME").split(","); var V := func(x: float, z: float) -> Vector3: return Vector3(x, m.altura(x, z), z)
	p.transito.ligar(false); p.hora = float(a[7]); t.olha = 3.0; p.carrega.visible = false; p.hud.modulate.a = float(OS.has_environment("HUD")); c.luz = 1 if p.hora > 19.5 or p.hora < 7 else 0
	var prc := CarroIA.medir(p.trab.rede.tracar(V.call(float(a[0]), float(a[1])), V.call(float(a[2]), float(a[3]))), 5.0, PackedFloat32Array([25.0]), 3.0); var s := float(a[4]); var i0: int = prc.acum.bsearch(s); var d: Vector3 = (prc.pts[i0 + 1] - prc.pts[i0]).normalized(); await t._carregado(prc.pts[i0]); c.repor(prc.pts[i0] + Vector3(0, .1, 0), atan2(-d.x, -d.z)); await _espera(60); if s > 5: c.linear_velocity = d * float(prc.vel[i0]) * .8; c.mudanca = 2
	var cams := a[6].split("+"); var cam := Camera3D.new(); p.add_child(cam); cam.fov = 42; var rumo := -c.global_basis.z; var k := 0; var i := 0; var pi := int(a[8])
	for n in cams: DirAccess.make_dir_recursive_absolute("/tmp/filme_%s" % n)
	if cams[0].is_valid_int(): p._cam(int(cams[0]), true)
	while k < int(float(a[5]) * 120) and s < prc.acum[-1] - 10:
		s = t._piloto(c, prc, s, .92); await t.get_tree().process_frame; k += 1; var fr := -c.global_basis.z; fr.y = 0; rumo = rumo.lerp(fr.normalized(), .03).normalized(); if k % pi: continue
		for n in cams if DisplayServer.get_name() != "headless" else PackedStringArray():
			(p.cam if n.is_valid_int() else cam).make_current()
			if n.is_valid_int() and cams.size() > 1: p._cam(int(n), true)
			if not n.is_valid_int(): var ld := rumo.cross(Vector3.UP); var o: Vector3 = {frente = rumo * 5.2 + ld * 1.0, lado = ld * 5.0 + rumo * 1.2, tras = -rumo * 4.2}[n] + Vector3(0, .95, 0); var pos := c.get_global_transform_interpolated().origin; cam.global_position = pos + o; cam.global_position.y = maxf(cam.global_position.y, m.altura(cam.global_position.x, cam.global_position.z) + .4); cam.look_at(pos + Vector3(0, .85, 0))
			t.get_viewport().disable_3d = false; await RenderingServer.frame_post_draw; k += 1; if cams.size() > 1: await RenderingServer.frame_post_draw; k += 1      # a primeira imagem ainda e a da camara anterior
			t.get_viewport().get_texture().get_image().save_jpg("/tmp/filme_%s/%04d.jpg" % [n, i], .92); t.get_viewport().disable_3d = true
		print("%d s %.0f %s v %.0f inc %.0f arfa %.0f" % [i, s, c.global_position.round(), c.vel * 3.6, graus(f.inclina), graus(f.arfa)]); i += 1
## com ecra: uma travagem a fundo na Avenida do Padrao, em /tmp/egua_CAMARA/. EGUA="velocidade em m/s,camara,passos por imagem"; camara: lado, frente, tras, 0 ou 2
func filme_egua() -> void:
	var a := (OS.get_environment("EGUA") if OS.has_environment("EGUA") else "22,lado,8").split(","); p.transito.ligar(false); p.hora = 16.0; t.olha = 3.0; p.carrega.visible = false; p.hud.modulate.a = 0; t.get_viewport().disable_3d = true; RenderingServer.render_loop_enabled = false      # so desenha as imagens que guarda (precisa de --fixed-fps)
	var de := Vector3(-1746, m.altura(-1746, 80), 80); var prc := CarroIA.medir(p.trab.rede.tracar(de, Vector3(-1790, m.altura(-1790, -700), -700)), 5.0, PackedFloat32Array([25.0]), 3.0); var s := float(OS.get_environment("METROS")) if OS.has_environment("METROS") else 60.0; var i0: int = prc.acum.bsearch(s); var d: Vector3 = (prc.pts[i0 + 1] - prc.pts[i0]).normalized()
	await t._carregado(prc.pts[i0]); c.repor(prc.pts[i0] + Vector3(0, .1, 0), atan2(-d.x, -d.z)); await _espera(60); c.linear_velocity = d * float(a[0]); c.mudanca = 4; var cam := Camera3D.new(); cam.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF; p.add_child(cam); cam.fov = 42; DirAccess.make_dir_recursive_absolute("/tmp/egua_%s" % a[1]); if a[1].is_valid_int(): p._cam(int(a[1]), true)
	var rumo := d; var n := 0
	for k in 480:
		s = t._piloto(c, prc, s, 1.0); c.alvo_acel = .3 if k < 40 else 0.0; c.alvo_trav = 1.0 if k >= 40 else 0.0; await t.get_tree().process_frame; var fr := c.global_basis.z * -1; fr.y = 0; rumo = rumo.lerp(fr.normalized(), .05).normalized();
		if a[1].is_valid_int(): p.cam.make_current()
		else: cam.make_current(); var ld := rumo.cross(Vector3.UP); var pos := c.get_global_transform_interpolated().origin; var o: Vector3 = {lado = ld * 4.6 + rumo * .4, frente = rumo * 5.0 + ld * 1.8, tras = -rumo * 4.6 + ld * 1.6}[a[1]]; cam.global_position = pos + o + Vector3(0, 1.0, 0); cam.look_at(pos + Vector3(0, .85, 0))
		if k % int(a[2]) or DisplayServer.get_name() == "headless": continue
		t.get_viewport().disable_3d = false; RenderingServer.force_draw(false); t.get_viewport().get_texture().get_image().save_jpg("/tmp/egua_%s/%04d.jpg" % [a[1], n], .92); t.get_viewport().disable_3d = true
		print("IMG %d v %.0f arfa %.0f inc %.0f dano %.2f" % [n, c.vel * 3.6, graus(f.arfa), graus(f.inclina), c.dano]); n += 1
## com ecra: o corpo do piloto a mexer-se na Avenida do Padrao: arranca, ziguezagueia e trava a fundo. PILOTO="passos por imagem,primeira imagem,ultima". Guarda em /tmp/piloto/, para se poder repartir por varios processos
func filme_piloto() -> void:
	var a := (OS.get_environment("PILOTO") if OS.has_environment("PILOTO") else "8,0,999").split(","); p.transito.ligar(false); p.hora = 16.0; p.carrega.visible = false; p.hud.modulate.a = 0; t.get_viewport().disable_3d = true; RenderingServer.render_loop_enabled = false
	var prc := CarroIA.medir(p.trab.rede.tracar(Vector3(-1746, m.altura(-1746, 80), 80), Vector3(-1790, m.altura(-1790, -700), -700)), 5.0, PackedFloat32Array([25.0]), 3.0); var s := 30.0; var i0: int = prc.acum.bsearch(s); var d: Vector3 = (prc.pts[i0 + 1] - prc.pts[i0]).normalized()
	await t._carregado(prc.pts[i0]); c.repor(prc.pts[i0] + Vector3(0, .1, 0), atan2(-d.x, -d.z)); c.mudanca = 1; await _espera(120); var cam := Camera3D.new(); cam.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF; p.add_child(cam); cam.fov = 40; cam.make_current(); DirAccess.make_dir_recursive_absolute("/tmp/piloto"); var rumo := d; var n := 0
	for k in 1080:
		var x := k * DT; s = t._piloto(c, prc, s, 1.0); var q := f.q; if x > 3.0 and x < 5.45: f.q = lerpf(q, .5 * (1.0 if fmod(x - 3.0 + .35, 1.4) < .7 else -1.0), .8)
		c.alvo_acel = 0.0 if x < .6 or x > 6.0 else 1.0 if x < 3.0 else .25; c.alvo_trav = 1.0 if x > 6.2 else 0.0; await t.get_tree().process_frame
		var fr := -c.global_basis.z; fr.y = 0; rumo = rumo.lerp(fr.normalized(), .03).normalized(); var ld := rumo.cross(Vector3.UP); var pos := c.get_global_transform_interpolated().origin; var volta := smoothstep(2.4, 3.2, x) - smoothstep(5.7, 6.3, x); cam.global_position = pos + (-ld * 4.0 - rumo * .4).lerp(-rumo * 4.3 - ld * .5, volta) + Vector3(0, 1.15, 0); cam.look_at(pos + Vector3(0, .95, 0))
		if k % int(a[0]): continue
		n += 1; if n <= int(a[1]) or n > int(a[2]) or DisplayServer.get_name() == "headless": continue
		t.get_viewport().disable_3d = false; RenderingServer.force_draw(false); t.get_viewport().get_texture().get_image().save_jpg("/tmp/piloto/%04d.jpg" % n, .92); t.get_viewport().disable_3d = true
		print("IMG %d t %.1f v %.0f inc %.0f arfa %.0f frente %.2f alto %.2f lado %.2f dano %.2f" % [n, x, c.vel * 3.6, graus(f.inclina), graus(f.arfa), c.mota.cf.x, c.mota.cv.x, c.mota.cl.x, c.dano])
## com ecra: a postura de quem conduz (SO="parado,andar,curva,deitado", ou so algumas), vista de frente, de lado, de tras e na primeira pessoa. Guarda em /tmp/postura_*.jpg
func postura() -> void:
	p.transito.ligar(false); p.hora = 16.0; p.carrega.visible = false; p.hud.modulate.a = 0; t.get_viewport().disable_3d = true; RenderingServer.render_loop_enabled = false
	var prc := CarroIA.medir(p.trab.rede.tracar(Vector3(-1746, m.altura(-1746, 80), 80), Vector3(-1790, m.altura(-1790, -700), -700)), 5.0, PackedFloat32Array([25.0]), 3.0); var i0: int = prc.acum.bsearch(30.0); var d: Vector3 = (prc.pts[i0 + 1] - prc.pts[i0]).normalized(); await t._carregado(prc.pts[i0])
	var cam := Camera3D.new(); cam.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF; p.add_child(cam); cam.fov = 38; var q: Array = c.d.get("deita", [100, 112]); var nome := "xf17" if VM < 90 else "ktm"
	for a in [["parado", 0.0, 0.0, 200], ["andar", 13.0, 0.0, 200], ["curva", 13.0, 1.0, 130], ["deitado", (q[1] + 1) / 3.6, 0.0, 230]]:
		if OS.has_environment("SO") and not a[0] in OS.get_environment("SO").split(","): continue
		c.repor(prc.pts[i0] + Vector3(0, .1, 0), atan2(-d.x, -d.z)); c.mudanca = 1; p._cam(0, true); cam.make_current(); await _espera(100); var s := 30.0; if a[1] > 0: _lanca_aqui(a[1])
		for k in a[3]:
			s = t._piloto(c, prc, s, 1.0); c.alvo_trav = 0.0 if a[1] > 0 else 1.0; c.alvo_acel = 0.0
			if a[1] > 0: _segura(a[1])
			if a[0] == "deitado": c.alvo_acel = 1.0
			if a[2] != 0 and k > 60: f.q = lerpf(f.q, .5 * a[2], .8)
			await t.get_tree().process_frame
			if OS.has_environment("DIZ") and k % 20 == 0: print("DIZ %s v %.0f g %.2f solto %.2f egua %.2f arfa %.2f ladeira %.2f cd %.2f" % [a[0], c.vel * 3.6, c.mota._g.z, c.mota._solto, f.eg_p, f.arfa, f.ladeira, c.mota.cd.x])
		print("IMG %s v %.0f inc %.0f deitado %.2f" % [a[0], c.vel * 3.6, graus(f.inclina), c.mota.cd.x]); if DisplayServer.get_name() == "headless": continue
		for v in [["frente", Vector3(.5, 1.25, -4.2)], ["lado", Vector3(4.2, 1.2, .1)], ["tras", Vector3(-1.6, 1.7, 3.9)], ["dentro", null]]:
			if v[1] == null: p._cam(2, true); p.cam.make_current(); t.get_viewport().disable_3d = false; RenderingServer.render_loop_enabled = true; for i in 4: await RenderingServer.frame_post_draw
			else: var g := c.get_global_transform_interpolated(); var r := Basis(Vector3.UP, atan2(g.basis.z.x, g.basis.z.z)); cam.global_position = g.origin + r * v[1]; cam.look_at(g.origin + Vector3(0, .85, 0)); cam.make_current(); cam.force_update_transform()
			t.get_viewport().disable_3d = false; if v[1] != null: for i in 2: RenderingServer.force_draw(false)
			RenderingServer.render_loop_enabled = false; t.get_viewport().get_texture().get_image().save_jpg("/tmp/postura_%s_%s_%s.jpg" % [nome, a[0], v[0]], .92); t.get_viewport().disable_3d = true
## com ecra: a mota na garagem, em /tmp/mota_garagem_*.jpg
func garagem() -> void:
	p.d.qualidade = 1; p.trab.dinheiro = 5000; p.gar.meus = {canidio = p.gar._novo(), golf = p.gar._novo(), ktm = p.gar._novo()}; t.get_viewport().disable_3d = false; var g: Dictionary = p.trab.missoes.garagens[0]; var l: Vector3 = g.paragens[0].p; await t._carregado(l); c.repor(l + Vector3(0, .1, 0), g.r); await _espera(8); p.abrir_local(g)
	for a in ["carros", "jantes"]:
		p.menus.aba = a; p.menus.mostrar("garagem"); if a == "jantes": p.menus._ver_jante(1, 0)
		for k in 14: await RenderingServer.frame_post_draw
		t.get_viewport().get_texture().get_image().save_jpg("/tmp/mota_garagem_%s.jpg" % a, .92)
## com ecra: quanto custa desenhar a mota, ao lado de dois carros, no mesmo sitio e com a mesma camara
func custo() -> void:
	p.transito.ligar(false); await _reta(); await t._carregado(c.global_position)
	for id in ["canidio", "leon", "ktm", "canidio", "ktm"]:
		p.gar.atual = id; p.atualizar_carro(); t.get_viewport().disable_3d = true; await t.passos(60); t.get_viewport().disable_3d = false; for k in 4: await RenderingServer.frame_post_draw
		var q := []; for k in 7: var u := Time.get_ticks_usec(); await RenderingServer.frame_post_draw; q.append((Time.get_ticks_usec() - u) / 1000.0)
		q.sort(); print("CUSTO %s: %.0f ms por imagem, %.2f Mtri, %d chamadas, %d MB de video" % [id, q[3], Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME) / 1e6, Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME), Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576])
## com ecra: a XF-17 parada no sitio dela e o que se ve em cima dela, em /tmp/xf17_*.jpg
func parada() -> void:
	t.get_viewport().disable_3d = true; p.gar.meus = {golf3 = p.gar._novo()}; p.gar.atual = "golf3"; p.atualizar_carro(); c = p.carro; p.transito.ligar(false); p.hora = 17.0; p.carrega.visible = false; var a: Achados = p.achados; var o := Locais.lugar(m.info, Achados.LISTA[0]); var l := Vector3(o[0], m.altura(o[0], o[1]), o[1])
	await t._carregado(l); var e := m.estrada_proxima(l, 90); c.repor((e.p if e.size() else l + Vector3(9, 0, 0)) + Vector3(0, .3, 0), o[2]); await _espera(60)
	for i in 900: await t.get_tree().process_frame; if a.nos.has("xf17"): break
	var no: Node3D = a.nos.xf17; var cam := Camera3D.new(); p.add_child(cam); cam.fov = 48; cam.make_current(); var alvo := no.global_position + Vector3(0, .55, 0); print("altura da mota ", no.global_position)
	for q in [["direita", Vector3(2.3, .75, -1.0)], ["esquerda", Vector3(-2.3, .6, -.9)], ["longe", Vector3(6, 3.0, 4)]]: cam.global_position = alvo + no.global_basis * q[1]; cam.look_at(alvo); await _tira("parada_" + q[0])
	cam.queue_free(); p.achados.levar("xf17"); c = p.carro; f = c.mota.fis; await _espera(30); p.hud.visible = true; await _tira("levar"); await _reta(); await t._carregado(c.global_position); _lanca_aqui(14.0); p._cam(2, true); for i in 40: _segura(14.0); c.guiar(0, DT, false); await _espera(1)
	await _tira("em_cima")
func _tira(n: String) -> void:
	t.get_viewport().disable_3d = false; for i in 5: await RenderingServer.frame_post_draw
	t.get_viewport().get_texture().get_image().save_jpg("/tmp/xf17_%s.jpg" % n, .93); t.get_viewport().disable_3d = true
