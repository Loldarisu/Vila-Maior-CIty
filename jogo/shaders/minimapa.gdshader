shader_type canvas_item;
// ruas e percurso do minimapa: estao em metros e so se ve o que cabe no circulo
uniform vec2 meio; uniform float raio = 100.0;
varying vec2 q;
void vertex() { q = VERTEX; }
void fragment() { COLOR.a *= 1.0 - smoothstep(raio - 1.5, raio, distance(q, meio)); }
