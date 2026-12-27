# Condução, choques e bloqueios
## O que já foi afinado com quem joga
Se mexeres em `carro.gd`, corre estes testes antes e depois. `resposta` e `viragem` só escrevem medidas no registo, não dão falha: compara os números.
| Queixa | Solução | Teste |
|---|---|---|
| Direção pouco natural | `guiar()` pede uma rotação do carro; as rodas não passam do ângulo de máxima aderência | `resposta` |
| Carros presos ao chão | `_soltar()` tira aderência atrás com potência, travão, levantar o pé e troca de lado | `solta` |
| Viram pouco em curvas rápidas | `CURVA` dá aderência lateral extra com a direção virada | `viragem` |
| Saltam como um trampolim | amortecimento em relação à estrada (`SOBE_DESCE`, `INCLINA`) | `balanco` |
| Carro batido voa ou afunda | forças somadas à mão em `carro_ia.gd` (`_a_solta`) | `choques` |
| Rali devia ser melhor na terra | chave `terra` em `dados.json` | `terra` |
| Nitro fraco nos carros pequenos | parte igual mais cavalos fixos, em `garagem.gd` | `nitro` |
| Carro batido perdia força demais | no máximo 15 %, só a partir de 40 % de danos à frente | `fisica` |

- Com `custom_integrator = true` o Jolt não aplica `apply_central_force`, `apply_torque` nem a gravidade: em `_integrate_forces` somam-se as velocidades à mão.
- `repor()` apaga os toques pendentes; sem isso um toque do sítio antigo contava como dano no novo.
- Pisos em `superficie.u8`: 3 é terra; 0, 4 e 5 também são soltos.
- Espera por `_carregado()` antes de medir seja o que for: sem o mapa carregado o carro cai e as paredes não têm colisão.

## Imagem parada (causa por provar)
A imagem para dentro do desenho; as tarefas e o som continuam. Nunca foi repetida fora do PC onde aconteceu. Suspeita: espera sem fim do Vulkan em placas NVIDIA (godotengine/godot 110718). Regras que resultaram daí:
- As tarefas do `WorkerThreadPool` só fazem contas. Malhas, materiais e colisões só no fio principal (`Mundo._malhas`).
- Não criar `Shader.new()` por objeto. Materiais novos entram em `aquecer.gd`.
- Aos 12 s parado o jogo guarda e reabre (`--retoma`), agora em DirectX 12 (`override.cfg` ao lado do `.exe`; há opção em Definições). O processo parado faz `OS.crash` para deixar um `.dmp` em CrashDumps. DirectX 12 e o `.dmp` nunca foram vistos em Windows.
- `caixa_negra.gd` escreve no registo onde o jogo estava: procura BLOQUEIO e Sondagem.

## Outras armadilhas
- GDScript: um `if` de uma linha que acaba noutro `if` prende o `elif`/`else` da linha seguinte ao de dentro. Já causou dois erros. Num `func(): ...` de uma linha, tudo o que vem depois de `;` fica dentro da função.
- O Godot 4.8 pode fechar-se (signal 11 no áudio) ao mudar volumes. Muda-os só com `Som.volume()` e dentro de `AudioServer.lock()`/`unlock()`, e não retires essa tranca de `som.gd` e `ambiente.gd`.
- Ecrãs em 2D: não redesenhes muitas linhas em cada imagem. O mapa aberto descia de 110 para 40 FPS por isso.
- Trânsito: quem cede para antes da zona de cruzamento; quem contorna o jogador só volta à faixa depois de o passar.
- "Illegal instruction" ao fazer imagens sem placa gráfica: apaga `~/.cache/mesa_shader_cache`, que é de outro processador.
