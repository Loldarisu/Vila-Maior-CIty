shader_type spatial;
render_mode cull_back;
// lente de semaforo: cor do vertice, alfa = qual das tres luzes (0.1 vermelho, 0.5 amarelo, 0.9 verde)
instance uniform float aceso = 0.1;
global uniform float noite;
void fragment() { float on = step(abs(COLOR.a - aceso), 0.2); ALBEDO = COLOR.rgb * mix(0.10, 0.35, on); ROUGHNESS = 0.25; EMISSION = COLOR.rgb * on * mix(5.0, 2.6, noite); }
