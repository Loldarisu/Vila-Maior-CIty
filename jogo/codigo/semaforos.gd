class_name Semaforos extends Node3D
## Semaforos reais do mapa (tools/ilhas.py): postes, luzes e tempos. O transito pergunta aqui se tem de parar.
const VERMELHO := 0; const AMARELO := 1; const VERDE := 2
## cruzamento: verde de cada eixo, amarelo e tudo vermelho. passadeira: verde longo e vermelho para os peoes
const T_CRUZ := [22.0, 3.0, 2.0]; const T_PASS := [30.0, 3.0, 9.0]
class Sinal:
	var linha: Vector3; var dir: Vector3; var g := 0; var fase := 0; var passadeira := false; var meia := 3.0; var estado := -1; var malha: MeshInstance3D
var sinais: Array[Sinal] = []; var t := 0.0; var fases := {}
var malha: ArrayMesh      # uma so para todos os postes, com os dois materiais: serve de amostra a preparar no arranque

func preparar(mundo: Mundo) -> void:
	malha = _malha(mundo); var forma := CylinderShape3D.new(); forma.radius = .09; forma.height = 3.6
	for a in mundo.info["adereços"]:
		if a.t != "semaforo": continue
		var s := Sinal.new(); s.linha = Vector3(a.lx, mundo.altura(a.lx, a.lz), a.lz); s.dir = Vector3(a.dx, 0, a.dz).normalized(); s.g = int(a.g); s.fase = int(a.f); s.passadeira = a.k == "passadeira"; s.meia = a.w
		var no := StaticBody3D.new(); no.collision_layer = 2; no.collision_mask = 0; no.position = Vector3(a.x, a.y, a.z); no.rotation.y = a.r; var cs := CollisionShape3D.new(); cs.shape = forma; cs.position.y = 1.8; no.add_child(cs)
		s.malha = MeshInstance3D.new(); s.malha.mesh = malha; s.malha.visibility_range_end = 450; no.add_child(s.malha); add_child(no); sinais.append(s); fases[s.g] = maxi(fases.get(s.g, 0), s.fase)
	passo(0)

func _malha(mundo: Mundo) -> ArrayMesh:
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); var aço := Color(.40, .41, .42); var preto := Color(.025, .025, .028)
	mundo._prim(st, mundo._cil(.055, .05, 3.5), Transform3D(Basis(), Vector3(0, 1.75, 0)), aço); mundo._prim(st, mundo._cil(.13, .13, .08), Transform3D(Basis(), Vector3(0, .04, 0)), aço)
	for h in [[2.98, 1.0], [1.55, .42]]:      # caixa principal e repetidor baixo, para quem esta parado na linha
		var y: float = h[0]; var e: float = h[1]; mundo._prim(st, mundo._cx(Vector3(.30, .92, .20) * e), Transform3D(Basis(), Vector3(0, y, .16)), preto)
		if e == 1.0: mundo._prim(st, mundo._cx(Vector3(.52, 1.14, .02)), Transform3D(Basis(), Vector3(0, y, .06)), preto); mundo._prim(st, mundo._cx(Vector3(.56, 1.18, .012)), Transform3D(Basis(), Vector3(0, y, .052)), Color(.85, .85, .83))
		for k in 3: mundo._prim(st, mundo._cx(Vector3(.25, .015, .16) * e), Transform3D(Basis(Vector3.RIGHT, .12), Vector3(0, y + (.29 - .29 * k + .125) * e, .16 + .17 * e)), preto)      # palas
	var m := st.commit(); var mt := StandardMaterial3D.new(); mt.vertex_color_use_as_albedo = true; mt.roughness = .55; m.surface_set_material(0, mt); st = SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for h in [[2.98, 1.0], [1.55, .42]]:
		for k in 3: mundo._prim(st, mundo._cil(.105 * h[1], .105 * h[1], .02, 18), Transform3D(Basis(Vector3.RIGHT, PI / 2), Vector3(0, h[0] + (.29 - .29 * k) * h[1], .16 + .105 * h[1])), [Color(1, .02, .01, .1), Color(1, .42, .0, .5), Color(.0, .95, .38, .9)][k])
	st.commit(m); var luz := ShaderMaterial.new(); luz.shader = load("res://shaders/semaforo.gdshader"); m.surface_set_material(1, luz); return m

func passo(dt: float) -> void:
	t += dt
	for s in sinais:
		var e := _estado(s)
		if e != s.estado: s.estado = e; s.malha.set_instance_shader_parameter("aceso", [.1, .5, .9][e])
func _estado(s: Sinal) -> int:
	if s.passadeira: var x := fmod(t + s.g * 17.0, T_PASS[0] + T_PASS[1] + T_PASS[2]); return VERDE if x < T_PASS[0] else AMARELO if x < T_PASS[0] + T_PASS[1] else VERMELHO
	var d: float = T_CRUZ[0] + T_CRUZ[1] + T_CRUZ[2]; var x := fmod(t + s.g * 17.0, d * (int(fases[s.g]) + 1)) - d * s.fase
	return VERMELHO if x < 0 or x >= d - T_CRUZ[2] else VERDE if x < T_CRUZ[0] else AMARELO

## metros que faltam ate a linha onde este carro tem de parar agora, ou 1e9 se pode seguir
func distancia(c: CarroIA) -> float:
	var r := 1e9
	for s in sinais:
		if s.estado == VERDE or s.linha.distance_squared_to(c.global_position) > 8100: continue
		var i0 := maxi(c.indice(c.s) - 1, 0); var m := 2.4; var q := -1.0
		for i in range(i0, mini(i0 + 26, c.pts.size() - 1)):      # passa pela linha, no sentido certo?
			var a := c.pts[i]; var b := c.pts[i + 1]; var u := Vector2(b.x - a.x, b.z - a.z); var L := u.length()
			if L < .01 or u.dot(Vector2(s.dir.x, s.dir.z)) < .7 * L: continue
			var f := clampf((Vector2(s.linha.x - a.x, s.linha.z - a.z)).dot(u) / (L * L), 0, 1); var d := Vector2(a.x, a.z).lerp(Vector2(b.x, b.z), f).distance_to(Vector2(s.linha.x, s.linha.z))
			if d < m: m = d; q = lerpf(c.acum[i], c.acum[i + 1], f) - c.s
		if q < 1.2 or (s.estado == AMARELO and c.v * c.v / 7.0 > q - 2.3): continue      # ja passou, ou ja nao consegue travar com calma
		r = minf(r, q)
	return r
## o jogador esta parado a espera do verde? serve para os carros de tras nao buzinarem nem o ultrapassarem
func espera(pos: Vector3, frente: Vector3) -> bool:
	for s in sinais:
		var r := s.linha - pos
		if s.estado != VERDE and frente.dot(s.dir) > .7 and r.dot(s.dir) > -1.5 and r.dot(s.dir) < 14 and absf(r.dot(s.dir.cross(Vector3.UP))) < s.meia: return true
	return false
