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
| Carro colado a uma esquina ou a um muro por um toque de raspão | carroçaria de baixo com os cantos redondos (`Carro.boleada`) e menos atrito (.16). Não subas o nariz mais de 4 cm: com 10 cm o carro trepava muros baixos e ficava pendurado | `toques` |
| Terra e paralelo abanavam demais | `_piso()`: o relevo miúdo sente-se menos com a velocidade | `toques`, `balanco` |
| Direção lenta a responder | ritmos em `dirc` mais rápidos e amortecimento ao largar a direção | `resposta`, `viragem` |
| A câmara desfazia todas as voltas dadas com o rato ao regressar | `passo()` em `camara.gd` guarda só a direção, entre -180° e 180° | `camara` |

- **Moto** (`mota_fisica.gd`): não usa nada da física do carro. São duas rodas com mola própria; quem conduz pede uma curva, a moto deita-se até ao ângulo que a equilibra e é a inclinação que a faz virar. O equilíbrio (`_equilibrio`) é uma mola que nunca passa do alvo: não mexas nos ganhos sem correr `mota pista`. Testes: `mota modelo pista mundo jogo`; com `xf17` no fim usam a Famel em vez da KTM.
- **Égua da moto** (`_egua`): travão acima de 90 %, a direito, a mais de `EGUA_V`, em alcatrão ou cubos. O ângulo máximo é a chave `egua` de `dados.json` (em radianos); acima disso a caixa de colisão da frente toca no chão das pontes. É o piloto que segura o ângulo, por isso nunca capota. `_vai_bater` pousa a roda quando já não há distância para parar. Imagens: `mota filme_egua`.
- **Travar em curva na moto**: o travão tira aderência à curva (`ay` em `passo()`), a moto endireita-se um pouco e abre a trajetória. O guiador vai primeiro para o lado contrário ao deitar (contra-guiar); é só desenho, não muda a curva.
- Com `custom_integrator = true` o Jolt não aplica `apply_central_force`, `apply_torque` nem a gravidade: em `_integrate_forces` somam-se as velocidades à mão.
- `repor()` apaga os toques pendentes; sem isso um toque do sítio antigo contava como dano no novo.
- Pisos em `superficie.u8`: 3 é terra; 0, 4 e 5 também são soltos.
- Espera por `_carregado()` antes de medir seja o que for: sem o mapa carregado o carro cai e as paredes não têm colisão.

## Imagem parada (causa por provar)
A imagem para dentro do desenho; as tarefas e o som continuam. Nunca foi repetida fora do PC onde aconteceu. O relatório do Windows na 0.25 mostra o fio principal preso no `nvoglv64.dll`, da NVIDIA, em Vulkan (relato igual: godotengine/godot 110718). Desde a 0.26 abre em DirectX 12 (`project.godot`). Regras que resultaram daí:
- As tarefas do `WorkerThreadPool` só fazem contas. Malhas, materiais e colisões só no fio principal (`Mundo._malhas`).
- Não criar `Shader.new()` por objeto. Materiais novos entram em `aquecer.gd`.
- Aos 12 s parado o jogo guarda e reabre (`--retoma`), em DirectX 12. A opção nas Definições escreve o modo escolhido em `override.cfg`, ao lado do `.exe`. O processo parado faz `OS.crash` para deixar um `.dmp` em CrashDumps. Os dois já funcionaram em Windows, na 0.25.
- `caixa_negra.gd` escreve no registo onde o jogo estava: procura BLOQUEIO e Sondagem.

## Outras armadilhas
- GDScript: um `if` de uma linha que acaba noutro `if` prende o `elif`/`else` da linha seguinte ao de dentro. Já causou dois erros. Num `func(): ...` de uma linha, tudo o que vem depois de `;` fica dentro da função.
- O Godot 4.8 pode fechar-se (signal 11 no áudio) ao mudar volumes. Muda-os só com `Som.volume()` e dentro de `AudioServer.lock()`/`unlock()`, e não retires essa tranca de `som.gd` e `ambiente.gd`. A tranca só abre no fim da mistura e prende a imagem até lá: por isso os sons contínuos calados ficam parados (`Som.lacos`) e os volumes só mudam 60 vezes por segundo no carro e 30 na rua. `AudioServer.get_time_since_last_mix()` espera pela mesma tranca.
- Soluços: `CaixaNegra.fase` soma o tempo de cada parte do jogo. O registo do jogador diz, de 2 em 2 s, a imagem mais demorada e de onde veio ("pior imagem"). `--teste=engasgos SEGUNDOS`, com `TRANS=2` para haver trânsito, mostra as 25 piores. Colisões entram repartidas (`Mundo._repartir`): o motor só as prepara ao entrarem no mundo.
- Ecrãs em 2D: não redesenhes muitas linhas em cada imagem. O mapa aberto descia de 110 para 40 FPS por isso.
- Trânsito nos cruzamentos (`_no_cruzamento`): cada carro leva a lista dos cruzamentos do seu percurso (`cruz`). Abranda ao chegar a uma rua mais importante, para nos STOP do mapa e não entra se do outro lado não couber. Essa espera tem um limite de tempo (`cheio`), para dois carros nunca ficarem à espera um do outro para sempre. Teste `cruzamentos`, com `SEMENTE=n`; `TRACO=1` diz quem ficou no meio e porquê.
- Trânsito pela hora: tabela `HORAS` em `transito.gd`, multiplicada pelo máximo escolhido nas Definições.
- Trânsito e pessoas: trava para os pontos de `p.pessoas.a_atravessar`, se existir.
- Carro acidentado (`avaria`): os outros contornam-no como ao jogador parado; sai do mapa quando fica a mais de 45 m e fora da imagem.
- Trânsito: quem cede para antes da zona de cruzamento; quem contorna o jogador só volta à faixa depois de o passar.
- "Illegal instruction" ao fazer imagens sem placa gráfica: apaga `~/.cache/mesa_shader_cache`, que é de outro processador.
- Não apagues `threaded_cull_minimum_instances=65536` de `project.godot`: sem ela, em primeiras aberturas em DirectX 12, os fios do motor prendiam a imagem 50 a 200 ms, com "preparar" alto e "placa" baixo. Mede sempre em primeiras aberturas (`tools/medir`): ao reabrir o problema não aparece.

## Travão de estacionamento
`carro.parque`, também na moto: prende as rodas e desembraia. Tecla Z (`_parque` em `principal.gd`); no comando não sobrava nenhum botão, por isso é o A do travão de mão, seguro 0,6 s com o veículo parado, e um toque solta. Solta-se sozinho ao acelerar com uma mudança engatada; em `repor()` também. Fica gravado. Com a caixa automática o jogo já segurava o carro parado; com a manual não. Teste `parque`.
