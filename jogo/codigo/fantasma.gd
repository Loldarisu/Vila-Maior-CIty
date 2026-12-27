class_name Fantasma extends Node3D
## Carro transparente que repete a melhor volta do jogador nos contrarrelogios e nos ralis. Nao tem colisao nem conta para nada: serve para comparar.
## Cada recorde fica num ficheiro por espaco de jogo e por prova: {carro, tempo, passagens, passos}, com sete numeros por cada decimo de segundo.
const PASSO := .1; const PASTA := "user://fantasmas"
static var _mat: ShaderMaterial
var passos := PackedFloat32Array(); var passagens := PackedFloat32Array(); var tempo := 0.0

static func material() -> ShaderMaterial:
	if _mat == null: _mat = ShaderMaterial.new(); _mat.shader = load("res://shaders/fantasma.gdshader")
	return _mat
static func ficheiro(espaco: int, id: String) -> String: return "%s/%d_%s.dat" % [PASTA, espaco, id]
static func gravar(espaco: int, id: String, j: Dictionary) -> void:
	DirAccess.make_dir_recursive_absolute(PASTA); var f := FileAccess.open(ficheiro(espaco, id), FileAccess.WRITE)
	if f == null: printerr("Fantasma por gravar: ", id, " ", error_string(FileAccess.get_open_error())); return
	f.store_var(j)
## devolve {} se nao houver ficheiro, se estiver estragado ou se for de outro jogo guardado neste espaco (o tempo nao bate certo com o recorde)
static func ler(espaco: int, id: String, recorde: float) -> Dictionary:
	var n := ficheiro(espaco, id)
	if recorde <= 0 or not FileAccess.file_exists(n): return {}
	var f := FileAccess.open(n, FileAccess.READ); var j = f.get_var() if f and f.get_length() > 8 else null
	if not j is Dictionary or absf(float(j.get("tempo", -1)) - recorde) > .02 or not j.get("passos") is PackedFloat32Array or j.passos.size() < 14: return {}
	return j
static func amostra(c: Node3D) -> PackedFloat32Array: var o := c.global_position; var q := c.global_basis.get_rotation_quaternion(); return PackedFloat32Array([o.x, o.y, o.z, q.x, q.y, q.z, q.w])

func preparar(j: Dictionary) -> void:
	passos = j.passos; passagens = j.passagens; tempo = j.tempo; physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	var d := Garagem.dados(j.carro); var casca := Node3D.new(); add_child(casca); Rival.vestir(self, casca, load(d.modelo), Color.WHITE, d)
	for mi in find_children("*", "MeshInstance3D", true, false):
		mi.material_override = material()
		for k in mi.get_surface_override_material_count(): mi.set_surface_override_material(k, null)      # as copias da pintura e das luzes nao fazem falta
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	por(0, Vector3.INF)
## poe o fantasma onde o jogador ia ao fim de 't' segundos; esconde-se quando esta em cima do carro
func por(t: float, jogador: Vector3) -> void:
	var n := passos.size() / 7; var x := clampf(t / PASSO, 0, n - 1.001); var i := int(x); var a := i * 7; var b := a + 7; var k := x - i
	var o := Vector3(passos[a], passos[a + 1], passos[a + 2]).lerp(Vector3(passos[b], passos[b + 1], passos[b + 2]), k); var q := Quaternion(passos[a + 3], passos[a + 4], passos[a + 5], passos[a + 6]).normalized().slerp(Quaternion(passos[b + 3], passos[b + 4], passos[b + 5], passos[b + 6]).normalized(), k)
	global_transform = Transform3D(Basis(q), o); visible = t < tempo + 1 and (jogador == Vector3.INF or o.distance_to(jogador) > 3.2)
