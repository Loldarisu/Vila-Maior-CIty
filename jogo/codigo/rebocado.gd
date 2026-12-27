class_name Rebocado extends AnimatableBody3D
## Carro avariado puxado por uma corda: a traseira segue o gancho a distancia certa, a andar para a frente ou para tras, e pesa no carro que o puxa.
const CORDA := 6.4; const GANCHO := 2.2; const MASSA := 1150.0; const DOBRA := 1.0      # entre centros; do centro do carro ao gancho; kg; angulo maximo
var mundo: Mundo; var carro: Carro; var linear_velocity := Vector3.ZERO; var v_ant := 0.0; var ac := 0.0; var corda: MeshInstance3D

func _init() -> void:
	sync_to_physics = false; collision_layer = 2; var cs := CollisionShape3D.new(); var b := BoxShape3D.new(); b.size = Vector3(1.76, 1.3, 4.2); cs.shape = b; cs.position.y = .8; add_child(cs)
func colocar(q: Vector3, d: Vector3) -> void: _assentar(q, d); reset_physics_interpolation()
func engatar(c: Carro) -> void:
	carro = c; add_collision_exception_with(c); corda = MeshInstance3D.new(); corda.mesh = Perseguicao.malha_caixa(); corda.material_override = Perseguicao.material("escuro"); add_child(corda)
## altura do chao ou do tabuleiro de uma ponte, procurada a partir da altura do carro que puxa
func _chao(x: float, z: float, y: float) -> float:
	var h := mundo.altura(x, z); var q := PhysicsRayQueryParameters3D.create(Vector3(x, y + 1.4, z), Vector3(x, h - .1, z), 2, [get_rid()]); var r := get_world_3d().direct_space_state.intersect_ray(q) if y > h + 1.0 else {}; return maxf(h, r.position.y) if r and r.normal.y > .7 else h
func _assentar(q: Vector3, d: Vector3) -> void:
	d.y = 0; d = d.normalized(); var a := _chao(q.x + d.x * 1.3, q.z + d.z * 1.3, q.y); var b := _chao(q.x - d.x * 1.3, q.z - d.z * 1.3, q.y); global_transform = Transform3D(Basis.looking_at(Vector3(d.x * 2.6, a - b, d.z * 2.6).normalized(), Vector3.UP), Vector3(q.x, (a + b) * .5 + .02, q.z))
func passo(dt: float) -> void:
	var g := carro.global_position + carro.global_transform.basis.z * GANCHO; var o := global_position; var d := g - o; d.y = 0; var L := CORDA - GANCHO
	if d.length() < .5 or d.length() > 25: d = -carro.global_transform.basis.z; o = g - d * L      # o carro foi reposto noutro sitio
	d = d.normalized(); var fr := -carro.global_transform.basis.z; fr.y = 0; fr = fr.normalized(); var an := fr.signed_angle_to(d, Vector3.UP); if absf(an) > DOBRA: d = fr.rotated(Vector3.UP, signf(an) * DOBRA)      # os dois carros nao se atravessam a fazer marcha atras
	var q := g - d * L; q.y = carro.global_position.y; _assentar(q, d); linear_velocity = (global_position - o) / dt; if linear_velocity.length() > 60: linear_velocity = Vector3.ZERO; reset_physics_interpolation()
	var v := linear_velocity.dot(d); ac = lerpf(ac, clampf((v - v_ant) / dt, -6, 6), 1 - exp(-dt / .35)); v_ant = v; var sobe := -global_transform.basis.z.y
	if absf(carro.vel) > .3: carro.apply_central_force(-d * MASSA * clampf(.16 * signf(v) + 9.81 * sobe + ac * .6, -3, 5))
	var ta := global_transform.affine_inverse() * (g + Vector3(0, .42, 0)); var tb := Vector3(0, .42, -2.05); var c := ta - tb
	if c.length() > .05: corda.transform = Transform3D(Basis.looking_at(c.normalized(), Vector3.UP if absf(c.normalized().y) < .95 else Vector3.RIGHT) * Basis.from_scale(Vector3(.035, .035, c.length())), (ta + tb) * .5)
