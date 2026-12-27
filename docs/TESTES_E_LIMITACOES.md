# Testes e limitações, versão 0.25 (27/12/2026)
## Executado, em Linux, sem placa gráfica
| Carro | 0-100 km/h | Velocidade aos 45 s | 100-0 com ABS | Lateral |
|---|---|---|---|---|
| A 180 W176 | 10,1 s | 186 km/h | 40,6 m | 1,00 g |
| Renault Clio 1.2 16V | 13,2 s | 160 km/h | 41,2 m | 0,95 g |
| Seat Leon FR 2.0 TDI | 7,7 s | 221 km/h | 39,1 m | 1,03 g |
| Vale Turbo 4 | 5,6 s | 269 km/h | 37,8 m | 1,05 g |
| Vale Deriva | 6,0 s | 248 km/h | 38,6 m | 1,01 g |
| A 45 AMG W176 | 4,9 s | 285 km/h | 36,6 m | 1,09 g |
| BMW M2 | 4,8 s | 274 km/h | 35,0 m | 1,07 g |
| Nissan Skyline GT-R R34 | 5,8 s | 252 km/h | 36,9 m | 1,06 g |
| Estrela GT | 4,8 s | 295 km/h | 35,0 m | 1,14 g |
| Lancia Delta Rali | 5,0 s | 211 km/h | 39,3 m | 0,95 g |
| Estrela Corsa | 4,3 s | 321 km/h | 31,9 m | 1,23 g |

## Novo na 0.25: Honda Civic Canidio
- Carro novo, feito de raiz: Honda Civic de três portas, 90 cv, com motor próprio e uma pintura única que não se muda. É o carro com que começa um jogo novo; o A 180 passa a vender-se no stand de Canedo por 8000 €. Quem já tinha um jogo fica com tudo e recebe o Civic com mais um lugar. Índice CARRO=16. Teste novo: `canidio`.
- 59 testes com tudo junto, sem as missões, mais pausa e som em tempo real. Falha só `tabuleiros`, num caminho de terra, como desde a 0.12. Não experimentada em Windows nem numa placa gráfica a sério.

## Novo na 0.24: garagem, mapa, menus e definições novos
- Garagem, oficinas e stands em cartões, com ficha do carro a mostrar o antes e o depois de cada melhoria. Mapa com filtros (trabalhos, corridas, missões, oficinas e stands, bombas, radares). Menu inicial, pausa, créditos, controlos e definições no mesmo estilo, com volumes separados para o carro e para a rua. Teste novo: `ficha`.
- Danos: a frente partida tirava até 35 % da força do motor, logo desde o primeiro toque. Passa a tirar no máximo 15 % e só a partir de 40 % de danos à frente.
- Teste novo `batidas x,z ...`: diz o que há à volta de um sítio onde o carro bateu. Nas seis batidas fortes dos registos de 27/12 não havia nada do mapa em cima da faixa.
- 42 testes com tudo junto, sem as missões, mais pausa e som em tempo real. Falha só `tabuleiros`, num caminho de terra, como desde a 0.12. A 0.22 foi jogada 39 minutos no PC, sem bloqueios, com 104 FPS de média. A 0.24 não foi experimentada em Windows nem numa placa gráfica a sério.

## Novo na 0.23: pausa suave e novo ecrã de condução
- Ecrã de condução novo: velocímetro com rotações, mudança, danos e gasolina; minimapa redondo com ruas e percurso; indicação da próxima manobra (metros, rua ou saída da rotunda). Letra Barlow (OFL).
- Esc e mapa: antes o carro perdia a velocidade toda e o trânsito continuava a andar. Agora o tempo abranda até parar em cerca de meio segundo, nada anda com o menu ou o mapa abertos, e ao voltar o carro segue à velocidade que levava. Teste novo: `pausa` (em tempo real, sem `--fixed-fps`).
- Nitro mais forte, sobretudo nos carros fracos: além de uma parte igual para todos (24, 35 e 46 %), cada garrafa soma 14, 22 ou 32 cv. De 60 a 120 km/h com a maior: Clio 6,2 s (eram 8,5), A 180 5,3 s (6,4), M2 2,7 s (2,8). No M2, no Deriva e nos Estrela quem manda é a aderência das rodas de trás. Teste novo nos 16 carros: `nitro`.
- O registo do jogo continua a apontar os FPS de 2 em 2 segundos com o jogo em pausa.
- O mapa é o da 0.22 (`ruas19`). 34 testes com tudo junto, mais 13 só do mapa com a pausa suave já incluída; falha só `tabuleiros`, num caminho de terra, como desde a 0.12. Não experimentado em Windows nem numa placa gráfica a sério: a fluidez da pausa e do ecrã novo está por ver. A 0.21 foi jogada quase uma hora no PC, sem bloqueios.

## Novo na 0.22: Avenida Eleito Local, Rampinha, Santa Rita e o resto de Gião
- Mapa (`ruas19`): rua nova em frente ao restaurante, entre a Rua Chão do Vale e a N222; Avenida do Eleito Local e Rua Chão do Vale com 12 edifícios feitos à mão, separador, bancos, estacionamento e posto; Rua de Santa Rita e vizinhas com passeios, muros, sebes e palmeiras; mais 84 casas e 69 muros, quase todos em Gião. Na avenida há 5 a 13 % mais triângulos.
- Mapa aberto: no registo do PC os FPS desciam para 16 a 50 com ele aberto. As ruas estão agora numa camada que só se desloca ao arrastar. Medido aqui por software, sem o 3D: com o mapa afastado, arrastar custava mais 148 ms por imagem do que tê-lo parado, e agora não se nota diferença. O ganho na placa do PC está por medir. Teste novo: `arrasto`.
- 47 testes no mapa novo. Falham como antes: `tabuleiros` num caminho de terra e `choques` com o M2 a 220 km/h (2 em 80). O mapa novo não foi experimentado em Windows. A 0.21 foi jogada cerca de 55 minutos no PC, sem bloqueios, com 90 a 124 FPS de média.

## Novo na 0.21: Sandim, resto de Vila Maior e Gião
- Mapa (`ruas17`): mais 405 casas e 269 muros ou portões em Sandim, Vila Maior e Gião (951 casas e 852 muros ao todo). O peso é praticamente igual ao da 0.18. O código do jogo não mudou.
- 41 testes no mapa novo, todos até ao fim. Só falha `tabuleiros`: 2 raios em 30381, num caminho de terra em (306, -1910), como desde a 0.12. Não experimentado em Windows nem numa placa gráfica real.

## Novo na 0.20: Barreiro, Tojal e Gião
- Mapa (`ruas15`): mais de 200 casas e 190 muros ou portões no Barreiro, no Tojal e em quase todo o Gião, incluindo os pavilhões da Zona Industrial. Um muro que invadia um caminho em (-1998, 166) recuou, e o teste `faixas 1` passa a dar certo.
- 41 testes no mapa novo. Só falha `tabuleiros` numa estrada, como desde a 0.12. O código do jogo é o da 0.19; mudaram só os testes: `policia` largava o carro fora da estrada na Rua de Gassamar e às vezes ele batia num muro antes do radar (era essa a multa que faltava a 105 km/h; 12 certas em 12 depois), e `provas` já não falha quando a corrida acaba logo a seguir a uma reposição. Não experimentado em Windows nem numa placa gráfica real.

## Novo na 0.19: Ruvina, Bairro, Barracão e Quintã
- Mapa (`ruas13`): mais 54 casas e 56 muros ou portões na Rua da Ruvina, Rua do Bairro, início da Rua do Barracão e Rua da Quintã.
- Corridas: se um adversário parasse em cima do percurso, a tecla R voltava a pôr o carro encostado a ele. Agora procura um sítio livre até 40 m. É a causa provável da "Descida da lua" que às vezes não acabava no teste (vista 2 vezes); com reposições forçadas acabou em todas as repetições, menos uma, interrompida por um erro do próprio teste.
- Trânsito: quem contorna o jogador parado só volta à faixa depois de o passar, e afasta-se mais nas curvas. Toques no jogador parado: 3 em 24 antes, 1 em 48 depois. O teste passou a escolher um sítio sem outros carros para pôr o jogador, porque às vezes o punha em cima de um.
- `faixas` deixa de contar o carro avariado das missões, que muda de sítio.
- 41 testes no mapa novo e 13 repetidos depois das correções. Falham como antes: `faixas 1` em (-1998, 166), `tabuleiros` numa estrada, `choques` com o M2 a 220 km/h (2 em 80). `pancada credível` falha às vezes por acaso. Não experimentado em Windows nem numa placa gráfica real.

## Novo na 0.18: mais sete ruas de Vila Maior
- 38 testes no mapa novo. Corrigido um erro da perseguição da GNR (percurso com um só ponto quando ela ficava em cima do carro); `missoes` repetido até ao fim, 57 de 57. Falharam uma vez e passaram ao repetir: `faixas 2` (Rua Principal, 2 repetições), `transito` com o 118d (2), multa a 105 km/h no teste `policia` (6). Causa dessas três por saber. `faixas 1` falha no mesmo ponto de sempre, (-1998, 166). `tabuleiros` e a bateria visual dos 16 carros não foram repetidos nesta versão. Não experimentado em Windows nem numa placa gráfica real.
- Mapa (`ruas12`): mais 95 casas e 101 muros em sete ruas (Rua da Estrada, Carvalho, Salgueiro, Cimo da Aldeia, Cedofeita, Cruz e Gassamar). Peso face à 0.17: até 3 % de triângulos e 10 desenhos a mais. No código do jogo só mudou a correção da perseguição.
- `choques`: não mudou nada. Das batidas a 220 km/h que o teste dava como más, segui uma passo a passo, no sítio (-2336, -549): o carro batido sai a cerca de 105 km/h por uma encosta a descer: não é atirado para cima, é o chão que desce, e depois capota. A outra não foi analisada. O limite do teste conta a altura ao chão.

## Novo na 0.17: mais Vila Maior, caminhos do mato, Corsa A e BMW 118d
- Com tudo junto: 88 corridas de testes. Falham três: `choques` com o A 180 e o M2 (2 de 80 carros batidos sobem 3 a 6 m, só a 220 km/h e em dois sítios) e `faixas 1` (o muro conhecido do pátio da quinta, por 5 cm). Missões, GNR, eventos, provas, percursos, trânsito, os 36 sítios, oficinas, gravações antigas, `fisica` e `visual` nos 16 carros passam. `tabuleiros` não foi repetido e `embates` não chegou a correr (chamado sem argumentos).
- Mapa (`ruas11`): 160 casas e 201 muros em oito ruas de Vila Maior, vistos no Street View só como referência, e cinco caminhos de terra ligados às ruas e ao GPS. Peso em 6 sítios face à 0.16: triângulos de -2 % a +6 %, até 16 desenhos e 2 MB a mais.
- Um toque do sítio de onde o carro saiu podia contar como dano no sítio novo (teletransporte, repor na estrada, missões). O carro passa a esquecer os toques pendentes quando muda de sítio.
- 16 carros. O BMW entra a seguir ao Punto: CARRO=4; do Golf em diante os índices sobem 1. O armazém de Gião passa a ter 10 lugares (17 ao todo).
- BMW 118d, sem falhas em Linux, com o mapa da 0.16: fisica (0-100 em 9,4 s, 196 km/h aos 45 s), visual, arranque, balanco, garagem, pecas, jantes, som, tracao, solta, fluxo, locais, missoes e terra. Falta Windows e FPS.
- Entregas `corsaa` e `motor-corsaa`: 15 carros. Os índices CARRO= a partir do Punto sobem 1. Autocolante branco na mala do Clio.
- A oficina simples de Lobão mudou 2,7 m para um sítio quase plano: ali os carros pequenos ficavam inclinados cerca de 15 graus.
- Corsa A, sem falhas: locais, fisica, visual, fluxo, arranque, pecas, terra, missoes lista, transito, tracao, eventos arranques e som. `choques`: nenhum carro batido saltou demais em 80, mas 9 batidas não chegaram a acontecer, por isso o teste dá falha.

## Novo na 0.16: corridas e eventos, paragens e mapa
- Com tudo junto: 48 corridas de testes (eventos, missões, GNR, provas, percursos, trânsito, menus, oficinas, gravações antigas), uma falha: na Descida da lua o carro automático ficou preso uma vez e não acabou. Repetida 14 vezes, acabou sempre; a causa dessa vez não foi encontrada. A condução dos 14 carros não mudou e não foi repetida.
- **Paragem na 0.15** (27/12, por volta das 04:04, RTX 3050): a imagem parou segundos depois de um teletransporte, dentro do desenho, com o som e as tarefas em paralelo a andar. A caixa negra guardou e reabriu o jogo sozinha. Há relatos iguais noutros programas Godot com Vulkan em placas NVIDIA (godotengine/godot 110718, Laeresh/CSVM 380). A causa aqui continua por provar.
- Agora, depois de uma paragem com Vulkan, o jogo reabre em DirectX 12 e fica assim (`override.cfg` ao lado do .exe; opção em Definições). O processo parado termina com `OS.crash`, para o Windows guardar em CrashDumps onde estava cada fio. **DirectX 12 e este relatório nunca foram experimentados em Windows.** A leitura do `override.cfg` foi confirmada em Linux.
- Mapa: com o mapa aberto o registo da 0.15 descia de cerca de 110 para 40 FPS, porque todas as ruas eram desenhadas em cada imagem. Passa a redesenhar só quando algo muda. Ganho por medir na placa do dono do projeto.
- Entrega `eventos`: três ralis, três circuitos, três eliminações, dois arranques, três taças, prova do dia, fantasma do recorde, notas de copiloto, noites temáticas no Hollywood e a final Rei do Hollywood.
- Teste novo `eventos`: percursos, larguras, caminhos livres de paredes, copiloto, taças, prémios, gravação, gasolina, luzes, fantasma e Hollywood.
- O condutor automático acabou todos os eventos novos. Nos ralis em terra só vai limpo a 70 ou 80 % do ritmo. No Rali da Retorta não chegou a tempo de medalha: os tempos para uma pessoa estão por confirmar.
- O Rali dos Moinhos, que já vinha de antes, é difícil: o A180 automático parou numa subida e o Lancia acabou com três voltas à estrada.
- Os novos arranques foram medidos nos 14 carros com a primeira afinação; a final só no A180, no Turbo, no A45 e no Lancia.

## Novo na 0.15: garagens, oficinas, stands, gasolina e nitro
- Junta a entrega `oficinas`: o menu Garagem saiu da pausa. Trocar de carro na garagem, comprar nos stands (Canedo e Gião), melhorias na oficina certa, gasolina só nas seis bombas. Reboque com dívida, nitro, centralina, detetor de radares, cores guardadas por carro.
- Teste novo `locais`: lugares livres e planos, compras, pinturas, gasolina, reboque, gravação e nitro.
- O condutor automático parou a poucos metros em alguns lugares apertados (bombas de Vila Maior e do supermercado, algumas oficinas simples). O caminho está livre, mas não foi conduzido à mão.
- Mapa corrigido (`ruas10`): havia muros, pilares e casas na faixa da direita em 19 pontos, entre eles a Rua de Cedofeita 411 e a igreja de Lobão. Sobra um, por 5 cm, no caminho do pátio da quinta. Teste novo `faixas`.
- Bateria dos 14 carros (código novo, mapa da 0.14): 93 corridas, uma falha de trânsito com o Clio. No mapa corrigido essa voltou a falhar uma vez (mais "pancada credível") e passou em duas repetições.
- No mapa corrigido, sem falhas: locais, saltar, visitar, jogo, fluxo, ecras, policia, garagem, provas contra, ralis, sitios 0 e 21, rota (6 carros), missões, fuga à GNR, gravacao_antiga e acessos. O som passa em tempo real. `faixas` acusou uma vez a Travessa das Cavadinhas e não voltou a acusar. `tabuleiros` falha numa estrada, como antes.
- Não experimentado em Windows nem com placa gráfica. Um depósito inteiro a conduzir também não.

## Novo na 0.14: mapa com os sítios pedidos, choques, tração, terra, dois carros e um motor por carro
- Junta a entrega ruas9: os sítios das capturas, passeios nivelados, Inha com a estrada nova, reta de Gião em alcatrão. Peso contado nos sítios refeitos: mais 5 % de triângulos, 3 % de desenhos e 35 a 40 MB de memória da placa.
- `visitar`: os 36 sítios da lista do mapa, com o teletransporte; o carro pousa direito e consegue sair de todos. Na Rua de Cedofeita 411 e na Rua de São Tiago, em Lobão, há um muro e uma casa que entram na faixa.
- Choques: o carro batido (trânsito, rivais e GNR) ficava sem peso e sem chão, porque o motor de física não aplica as forças pedidas a um corpo com `custom_integrator`. Teste `choques`, 80 batidas por carro, de 50 a 220 km/h: 49 más com o A 180 antes; agora 1 com o A 180 e 1 com o M2, que sobem 3,6 m e 2,9 m. Nenhum carro passou o chão. A partir de 100 km/h muitos ficam de lado.
- Tração: `tracao` confirma que só puxam as rodas certas nos 14 carros. Os de tração à frente deixaram de soltar a traseira ao acelerar em curva.
- Terra: teste novo `terra` (arranque, travagem, curva, subidas de 15 a 35 % e caminhos do mapa). Os pneus desportivos deixaram de ajudar fora do asfalto; o Lancia tem pneus de terra e diferenciais presos. Corrigido o arranque em subida (a embraiagem prendia às 1150 rpm) e a roda no ar que ficava com a força toda.
| Em terra | 80-0 km/h | Curva | Subida de 30 %, 8 s |
|---|---|---|---|
| Lancia | 29 m | 0,96 g | 97 m |
| Turbo 4, A 45, R34 | 40 m | 0,75 a 0,77 g | 61 a 62 m |
| Tração à frente | 40 a 42 m | 0,72 a 0,74 g | 6 a 11 m |
| Tração atrás | 37 a 41 m | 0,72 a 0,80 g | 6 a 23 m |
- Todos sobem 25 % em terra. No caminho mais íngreme (índice 1257, até 31 %) o Lancia faz 56 s, os integrais 68 s, os de tração à frente 86 a 91 s; dos de tração atrás só o Estrela Corsa chegou ao fim com o piloto automático.
- O Caminho Bartolomeu (2466) está tapado aos 319 m por um obstáculo do mapa.
- Teletransporte no mapa (pedido para testes; desliga-se em Definições): teste `saltar`, 14 pontos ao acaso, o carro fica sempre direito, parado e na estrada. Não funciona a meio de trabalhos, provas ou da fuga à GNR. A lista de sítios vem de `mapas/vila_maior/sitios.json`, se existir.
- Junta as entregas golf-s2000 (14 carros, armazém de Gião com 8 lugares) e motor-por-carro.
- No mapa novo: bateria dos 14 carros, 93 corridas, uma falha (`choques` com o M2: 2 de 80 saltaram demais, até 5,9 m). Trânsito: 1 toque em 16 corridas. Missões, fuga à GNR, percursos, ralis, sitios 0 a 8 e 20 a 25 sem falhas. `tabuleiros` falha numa estrada, como antes. Pacote exportado: fluxo, ecras, semaforos, saltar, visitar, missoes lista e rota sem falhas.
- Não experimentado em Windows nem com placa gráfica.

## Novo na 0.13: trânsito, ruas e jardins, peças na garagem, multas e radares
- Trânsito: quem cede para antes da zona onde os dois caminhos se cruzam, e quem tem prioridade conta com a carroçaria inteira de quem está parado. Mesmas 32 corridas de 60 s: 19 toques na 0.12, 3 depois. Noutros quatro sítios (Paçô, Gassamar, Av. do Padrão, Marzido), 24 corridas: 16 e 1. Com tudo junto: 6 toques em 56 corridas.
- Erro antigo corrigido: depois de contornarem alguém parado, os carros nunca voltavam à faixa deles. Era um `elif` preso a um `if` de uma linha. A corda do reboque tinha o mesmo engano e não recuperava ao abrandar.
- Junta as entregas ruas8 (pátios, relvados, hortas, sebes, anexos, Rua Doutor Ferreira Pinto), pecas (ailerons, frentes, saias, traseiras, vidros) e policia (cinco radares e multas).
- Com trânsito, ruas e peças: bateria dos 12 carros, 77 corridas, uma falha (um carro demorou a contornar quem estava parado); missões e percursos sem falhas; `tabuleiros` falha no caminho 1510, como na 0.12.
- Depois de juntar as multas passam: policia, semaforos, jogo, ecras, fluxo, gravacao_antiga, garagem, pecas, som, obstaculos, embates, montagem, bloqueio, ilhas, prova de velocidade, rota (2 carros) e missões lista, mario, reboque, raro, fuga_a, encontro e teste. A bateria dos 12 carros não foi repetida depois das multas.
- Por corrigir: um raspão de vez em quando; uma pancada por trás a mais de 80 km/h pode deitar o outro carro de lado; os carros esperam mais tempo atrás de quem está parado quando há trânsito de frente (em 6 de 56 corridas não o contornaram em 26 s, ou bateram noutro carro pelo caminho).
- Não experimentado em Windows nem com placa gráfica. FPS com as ruas novas por medir.

## Novo na 0.12: sete missões, Lobão e guardas de ponte
- Junta as missões (secção seguinte) e dois sítios da Rua do Comércio, em Lobão: café Ritual Imaginário e Hollywood, onde são os encontros à noite.
- Guardas de ponte que atravessavam a faixa de outra estrada à mesma altura deixaram de ser construídas (372 m), por exemplo na autoestrada junto a Gião. Estavam também na 0.11 e prendiam a missão do carro raro.
- A bateria dos 12 carros e parte das missões correram no mapa anterior a essa correção das guardas. Nela falharam só 2 corridas de trânsito, por toques (4 e 6).
- No mapa final passam: missão do carro raro (A 180 e Deriva), reboque (Clio), acessos 0 a 5, pontes, ilhas, obstaculos, rota 60 (2 carros), fluxo, jogo, garagem, veloz, reabrir e as provas por tipo (ralis também no Lancia). A lista completa de provas não acabou dentro do tempo dado (560 s e 900 s).
- `tabuleiros` falha numa estrada: um caminho de terra (1510) tem 2 pontos sem piso num viaduto.
- Trânsito: em 16 corridas de 60 s, 12 sem toques, uma com 1 e três acima do limite (3, 5 e 7). São raspões quando um carro que vira passa por outro que cede. Por corrigir.
- Não experimentado em Windows nem com placa gráfica.

## Missões novas (sobre a 0.10.2 com os semáforos e o mapa novo)
- `missoes.gd` (reboque, teste de carro, carro raro, encontro, fuga, Mário das Casas e garagens), `rebocado.gd` (carro a reboque), `perseguicao.gd` (GNR); o rali é um tipo novo em `provas.gd`. Tudo inventado para o jogo: diálogos, preços, donos dos carros e percursos. A sirene é sintetizada e o carro da GNR é o carro genérico do trânsito pintado: não é uma cópia de uma viatura real.
- Testado em Linux, quase tudo com o A 180, com um condutor automático que não sabe inverter a marcha nem sair de um muro sozinho: nesses casos o teste vira ou repõe o carro. Falta a opinião de uma pessoa sobre a dificuldade.
- `missoes lista mario encontro reboque teste raro gravar`: cada missão do princípio ao fim, dinheiro certo, jogo gravado a meio e jogo antigo com 7 carros. Desafios: 3 ganhos e o do Nelo perdido.
- `missoes parado`: em 9 sítios, virado para os dois lados, a GNR chega em menos de 20 s a quem está parado. `missoes fuga_a fuga_b fuga_c`: o condutor a 70 % e a 80 % é apanhado; a 88 %, 95 % e 100 % escapa. `missoes corrida corrida_fim`: a GNR entra a meio da corrida e continua depois da meta.
- `missoes peso`: a GNR gasta 0,07 ms por passo de física, com picos até 5 ms quando procura caminho, e 5 a 7 ms ao entrar. Os quatro carros do encontro só existem à noite e perto do Hollywood.
- `missoes preparados` (com desenho em software, qualidade 2, sem cache): 0 materiais por preparar quando aparecem o encontro, a GNR e o carro rebocado. A GNR causa 29 afinações em segundo plano e o reboque 1.
- Com tudo junto passam ainda: semaforos, transito 60, rota 60 3, as provas todas, garagem, fluxo, ecras, jogo, gravacao_antiga, visual, obstaculos e som. O reboque também com o Clio e o rali também com o Lancia. Garagem, jogo e quase todas as provas correram antes de entrar a 0.10.2.
- Lugares na garagem: 3 de base, mais 2 (Vila Maior, oferecida pelo Mário), 2 (Fagilde, 9000 €) e 6 (Gião, 28000 €). Um jogo antigo fica com todos os carros que tem e com pelo menos um lugar livre.
- Por fazer: Windows, placa NVIDIA e FPS com o encontro ou a GNR no ecrã; os outros carros em todas as missões.

## Novo na 0.11: semáforos, ilhas, casa 651, Café Paris e ruas de Vila Maior
- Junta a entrega descrita nas secções abaixo à correção da 0.10.2, com o mapa novo.
- Bateria completa nos 12 carros neste mapa (77 corridas): uma falha, 4 toques entre carros do trânsito (limite 3). Em 8 repetições não passou de 3. Há toques leves em cruzamentos apertados.
- Também passam: acessos 0, 2 e 4, rota 60 (3 carros), pontes, semaforos, ilhas, gravacao_antiga e veloz (180 a 280 km/h, 4 carros). `montagem`: pior bocado de mapa por fotograma 6,9 ms neste processador.
- Não experimentado em Windows nem com placa gráfica.

## Novo na 0.10.2: o jogo voltou a parar com a 0.10.1
- 26/12, 14:07, PC do dono do projeto (RTX 3050): o A 180 ia a 106 km/h em (-1990, -164), 115 FPS, memória de vídeo estável. A caixa negra mostra que parou no fim de um fotograma (desenho, som da rua ou mostrador), não na condução nem no trânsito. A causa da 0.10.1 estava errada ou incompleta.
- A causa **continua por provar**, mas o dono do projeto confirmou que o som continuou, o que afasta o som e aponta para o desenho. A paragem **não foi repetida aqui**: 36 mil malhas criadas em paralelo com o desenho não pararam, mas este ambiente não tem placa NVIDIA.
- Suspeita principal: as malhas das ruas eram passadas à placa gráfica por tarefas em paralelo com o desenho. Agora as tarefas só fazem contas; malhas, materiais e colisões são criados no fio principal, aos bocados (`Mundo._malhas`). Teste `montagem`: pior bocado 4,9 ms neste processador, que é mais lento do que o do dono do projeto.
- Se o jogo parar 12 s a conduzir, guarda e abre outra vez no mesmo sítio, no máximo duas vezes seguidas. Teste `reabrir`: feito em Linux; em Windows por experimentar.
- A caixa negra separa agora som, mostrador, minimapa, desenho e física, e regista se as tarefas em paralelo e o som ainda respondem.
- `Abrir com DirectX 12.bat` usa outro caminho para a placa gráfica. **Nunca foi experimentado.**
- Corrido de novo, sem falhas: jogo, fluxo, obstaculos, zonas, pontes, ecras, bloqueio, gravacao_antiga, visual, trocas, transito, montagem. Os 12 carros não foram repetidos, porque a condução não mudou.
## Semáforos, rotundas e ilhas (sobre a 0.10)
- `tools/ilhas.py`: 81 sítios escolhidos um a um nas Ortofotos 2021 da DGT: 12 rotundas, 56 ilhas e 13 zonas só pintadas. Real: posição, contorno das ruas à volta, o que tem relva ou calçada e as árvores. Aproximado: altura do lancil (o carro sobe-o), riscas e sinais de contornar.
- `jogo/codigo/semaforos.gd`: 8 postes. Real: os três sítios, que vêm do OpenStreetMap através do Overture: um cruzamento em Lobão e duas passadeiras na Rua Principal. Inventado: a duração das fases. Em Vila Maior os dados não têm nenhum semáforo.
- Trânsito: para no vermelho, faz fila, não buzina nem ultrapassa quem está parado no vermelho. Passar no vermelho dá multa (ver Multas e radares).
- Testes novos: `semaforos` (os 8 postes, fila, arranque, fases nunca verdes ao mesmo tempo em ruas que se cruzam) e `ilhas` (nenhum lancil dentro das faixas do trânsito; subir uma rotunda a 36, 65 e 101 km/h).
- Na geração do mapa, a regra dos troncos em cima do alcatrão passou a usar um índice espacial: no mapa inteiro demorava mais de 7 minutos e punha algumas árvores no sítio errado.
- No mapa conjunto (com as ruas de Vila Maior, a casa 651, o Café Paris e a correção da 0.10.1): passam `semaforos`, `ilhas`, `jogo`, `obstaculos`, `acessos` 0 a 5, `caminhos`, `pontes`, `fluxo`, `gravacao_antiga`, `visual`, as 6 `provas`, `rota 60` com as sementes 1 a 8 e `materiais` em 6 sítios. `tabuleiros` falha nas mesmas 7 estradas da 0.10.
- `transito 90`: em 26 corridas, 6 passaram o limite de 3 choques entre carros (4 ou 5), quase sempre num cruzamento apertado da Rua de Paçô, longe de ilhas e semáforos e com as ruas iguais às da 0.10. No mapa da 0.10 isso não aconteceu em 30 corridas, por isso fica por vigiar.

## Multas e radares
- Código em `policia.gd`. Cinco radares fixos (Rua de Gassamar, Ligação a Canedo, Rua do Comércio, Rua do Praino, Rua do Rio Douro), que medem os dois sentidos, com placa cerca de 100 m antes. Os sítios e os valores das multas são inventados.
- Teste `policia` (lista, radar, vermelho, isento, gravar): posição livre, visibilidade das placas, valores, os 8 semáforos, provas, opção desligada e gravações antigas.
- O limite só é controlado nos radares. O trânsito não é multado.

## Casa 651, Café Paris e árvores na estrada (sobre a 0.10)
- `tools/gassamar.py`: casa 651 da Rua de Gassamar e placa "MÁRIO DAS CASAS". Real: morada do INE, posição, planta e telhado vistos nas Ortofotos 2021 da DGT. Aproximado: alturas, janelas, cores, muros e sebe.
- `tools/serrao.py`: Café Paris (R. do Serrão 152, no corte para a Rua do Bairro), placa da paragem e as duas casas a sul. Real: posição, planta e morada. Aproximado: fachadas, alturas, pátio e abrigo. O ponto da fonte (Overture) estava 45 m ao lado e punha o nome no edifício errado.
- Árvores: nenhum tronco fica a menos de 0,6 m do alcatrão. Os da berma são desviados para fora da borda; sem lugar, são retirados. No ensaio de 2 x 2 km: 10 desviados, 4 retirados, 0 em cima do alcatrão.
- Verificado num ensaio de 2 x 2 km à volta de Vila Maior (imagens e teste `obstaculos`).

## Ruas de Vila Maior, relevo e pontos de referência (sobre a ruas6)
- `tools/vilamaior.py`. Real, visto nas Ortofotos 2021 da DGT: passeios de um lado e marcas da Rua de Cedofeita, passeios da Rua do Larvão, lugares pintados na Rua do Padrão, recreio e campo da escola, adro, caminhos e capelinha do Parque das Capelas (Rua do Marzido), dois edifícios em falta junto à Rua do Larvão. Aproximado: alturas, cores e a capelinha.
- `tools/referencias.py`. Real: posição e planta da rotunda do barco, Continente e bombas, Intermarché e bombas, capela da Piedade, bombas de Gião e nomes de 14 lojas (Overture). **O barco é um desenho aproximado**: na fotografia aérea só se percebe a sombra. Fachadas e alturas também são aproximadas; sem logótipos.
- Relevo: a base continua a ser o Copernicus de 30 m. O terreno de cada casa fica quase plano (22 % do declive, até 8,5 m à volta), sem mexer nas estradas. É uma estimativa, não uma medida. Testou-se retirar as copas e as casas por regressão com a fotografia: melhoria de 2 % no perfil das estradas, por isso não entrou. Só o LiDAR da DGT traz medidas melhores.
- Capelas pequenas (menos de 260 m2) já não levam uma torre de igreja.

## Novo na 0.10.1: jogo parado a conduzir
- Aconteceu duas vezes no PC do dono do projeto (Gião e Rua de Gassamar): a imagem parou e o jogo teve de ser fechado. Não ficou mensagem de erro, e a paragem definitiva **não foi repetida** aqui. O que se segue é a causa provável.
- Medido com desenho por processador e a cache da placa vazia: ao chegar a um sítio novo, o motor preparava até 72 materiais de uma vez e um quadro demorava 17 s, contra 2 a 3 s dos outros. Cada letreiro de loja criava um programa gráfico próprio.
- Agora os letreiros partilham um só, e uma amostra de cada material é preparada no ecrã de carregamento (`aquecer.gd`). Teste `materiais`: 0 ou 1 materiais por preparar em cada um de 6 sítios. O primeiro carregamento demora mais.
- O ajuste automático, a conduzir, só reduz a resolução interna; o resto muda na pausa.
- Caixa negra (`caixa_negra.gd`): grava o estado de 2 em 2 s em `%APPDATA%/Godot/app_userdata/Real World Drive — Vila Maior/logs`, e escreve BLOQUEIO com a fase em que o jogo parou. Teste `bloqueio`.
- Afastados por teste: 94 km a 180-280 km/h, 606 embates, 48 252 caminhos do trânsito.

## Novo na 0.10: mapa de 7 x 7 km
- Bateria completa nos 12 carros com este mapa (77 corridas): só falhou uma vez um ponto do trânsito, que passou ao repetir.
- Testes novos `pontes` e `tabuleiros`: o carro foi pousado em 303 pontos de pontes e nunca caiu. Em 6 entradas da autoestrada a ponta de uma guarda de ponte, com cerca de 90 cm, entra um pouco na faixa do lado.
- 13 percursos de 60 s só com teclas em Vila Maior, Sandim, Gião e Inha.
- Teste `acessos`: o piloto automático vai de Vila Maior às portagens de Sandim e de Gião, às faixas da A41 e da A32, à paragem da Inha e à Ponte do Inha. Volta também das portagens, da Inha e da ponte. Todas as viagens acabam. Ressalto máximo 2,7 g, num ramal de Sandim.
- Teste `gravacao_antiga`: um jogo gravado com o centro antigo abre a menos de 3 m do sítio certo.
- Sem falhas: `jogo`, `provas` (corrida, corrida_dia, contra, drift, estaciona, velocidade), `transito 90`, `obstaculos`, `fluxo`, `zonas`, `visual`, `jantes`, `montagem`, `engasgos 45` (pior caso 10,5 ms, só processador) e `rota` com as sementes 1 a 8. Nas rotas 2, 3, 4 e 7 o piloto encravou uma vez e saiu sozinho.
- `fluidez 5`: vertical máximo 0,9 / 0,7 / 0,4 / 0,7 / 1,7 g.
- Medido sem placa gráfica, contra a 0.9: memória 545 MB em vez de 415, arranque 3,9 s em vez de 3,4 s, pacote .pck 513 MB em vez de 311. A memória de vídeo nas imagens foi de 980 a 1030 MB. **FPS em RTX por medir.**
- Limitações: 9 degraus de 20 a 33 cm em 448 km de estradas; margens do Inha muito a pique onde há um caminho junto à água; posição das campas e das margens estimada; fora de Vila Maior as casas têm menos pormenor.

## Novo na 0.9
- Fim do baloiçar depois de lombas e saltos: a carroçaria tem um amortecimento próprio em relação à estrada (`SOBE_DESCE` e `INCLINA` em carro.gd). Teste `balanco` (duas quedas, três lombas e um buraco) nos 12 carros: assentam sem voltar a subir. Na 0.8 faziam 2 a 4 oscilações.
- Jantes na garagem: 9 modelos e 9 cores, além das de origem. Teste `jantes` sem falhas nos 12 carros.
- Fiat Punto 2 HGT 1.8: 0-100 em 8,4 s, 197 km/h.
- O pneu do Lancia deixou de ter uma marca real.

## Novo na 0.8
- Os carros viram mais: com a direção virada, os pneus agarram mais 34% de lado do que na realidade (`CURVA` em carro.gd). Valores da tabela (aceleração, travagem, lateral) medidos sem essa ajuda.
- Teste `viragem`: A 180 a 100 km/h roda 90 graus em cerca de 62 m com meio acelerador (84 m na 0.7.1).
- Em curvas rápidas o acelerador já não solta a traseira; a travar, levantar o pé e trocar de lado continua a soltar-se, menos do que na 0.7.

## Novo na 0.7.1
- Avenida da Igreja e casa da Rua do Marzido refeitas. Provas, trânsito, trabalhos, garagem e menus sem falhas no mapa novo.

## Novo na 0.7
- A traseira solta-se sem travão de mão: com potência, ao travar ou levantar o pé em apoio e ao trocar de lado depressa. Teste `solta` nos 11 carros: 18 a 42 graus ao levantar o pé, 18 a 26 a travar, e todos voltam a direito quando se larga a tecla. Na 0.6.2 eram 3 a 12 graus, menos nos dois Estrela, que já derrapavam com potência.
- A 180 e Clio a acelerar em curva lenta continuam a alargar a trajetória (3 graus): são de tração dianteira.
- Mapa medido nas ortofotos da DGT. Provas, trânsito, trabalhos e menus sem falhas no mapa novo; 4 percursos por ruas reais só com teclas.
- Teste `ecras`: nenhum menu passa do ecrã e o botão de comprar está visível nos 10 carros à venda.

- Direção no teclado, A 180, tecla sempre carregada a 100 km/h. Na 0.5.1 o carro rodava 3,4 vezes mais no início do que a meio da curva, e um toque de 0,1 s desviava-o 1,9 m em 1,5 s. Na 0.6: 1,2 vezes e 0,4 m. Ao largar, endireita em 0,19 s (antes 0,38 s).
- Na 0.6.1 os carros assentam 5 a 6 cm mais baixo, com as rodas no sítio do modelo. A altura do peso ao chão ficou igual, e a física deu os mesmos resultados.
- Drift do Vale Deriva com o mesmo piloto: 5,6 s de 6 a derrapar, sem pião.
- Fechos do jogo: a 0.5.1 fechava-se de vez em quando com o processador cheio, por uma falha do motor Godot ao mudar volumes de som (5 fechos em 65 corridas noutra tarefa, com a 0.5.1 e o mapa novo). A 0.6 muda os volumes com a mistura parada: 0 fechos em 40 corridas com o processador cheio e, num teste que pausa a linha do áudio de propósito, 0 em 4 (antes, 2 em 2).
- Fluidez, 0.3 contra 0.4, no A 180, em 5 percursos com o mesmo piloto automático: tempo a acelerar com a força cortada, de 11 a 20% para 0 a 8%; quebras bruscas de força por percurso, de 29 a 111 para 2 a 5; trocas de mudança, de 28 a 102 para 16 a 39. Os toques que restam nos dois últimos percursos são o piloto automático a falhar uma curva apertada.
- Pior ressalto encontrado (Avenida da Igreja, a 177 km/h): 3,8 g antes de corrigir as ladeiras, 0,35 g depois.
- Na 0.5, com os edifícios, as ruas e os sons novos, repetiram-se todos os testes: a condução deu os mesmos resultados da 0.4.
- Corrigido na 0.5.1: na 0.4 e na 0.5 as rodas não se viam e as luzes do carro não acendiam. Há agora um teste para isso (`visual`), que passou nos onze carros.
- Sons: 23 verificações com o A 180 e 17 com o Estrela GT e o Corsa, por medição. Os motores de 4 cilindros são sintetizados e o V8 dos Estrela é uma gravação real; ninguém ouviu ainda o resultado.
- Paragens ao carregar ruas (só o processador): pior caso de 126 ms na 0.3 e 7 ms na 0.5.
- Queimar pneu, arranque e controlo de tração desligado: onze carros, numa pista plana.
- Todos: direção a fundo a várias velocidades, ziguezague a 108 km/h, travão de mão, drift, capotamento e recuperação.
- Provas: um piloto automático completou as 5 corridas noturnas, as 3 de dia, os 4 contrarrelógios e os 4 radares. No estacionamento o carro foi colocado no lugar, não conduzido. As zonas de drift foram percorridas sem derrapar; a pontuação foi medida à parte, numa pista plana.
- Trânsito: 20 carros durante 90 s, três vezes: sem bloqueios e com 0 a 3 choques entre carros. Em rondas repetidas aparecem por vezes 4 ou 5, acima do limite do teste.
- Vinte e dois percursos automáticos de 120 s: sem quedas nem capotamentos. Num deles o piloto automático ficou preso duas vezes em viragens apertadas junto a muros e saiu de marcha atrás.
- Garagem, melhorias, gravação, conversão dos jogos da 0.2, trabalhos, postos e oficinas.
- Menus, novo jogo, carregar e mapa: com o pacote exportado, no Godot de Linux.
- Aspeto (carros, painel, mapa, fumo, marcas, mossas, trânsito): visto em imagens feitas sem placa gráfica.

Registos em `testes/`.

## Não testado
- **A 0.25 nunca foi aberta em Windows**, nem medida numa RTX 3050 ou 4060.
- Teclado, comando, rato e som, que só foram verificados no código.
- **A sensação de condução e da câmara por uma pessoa**: os números estão certos, o gosto não se mede.
- Dificuldade das provas para uma pessoa e ritmo da progressão ao longo de horas.

## Limitações conhecidas
- Relevo a 30 m: taludes, bermas e pequenas lombas não são fiéis. Na 0.4 as estradas ficaram mais lisas: em média, a cota afasta-se 1,3 m dos dados do relevo (0,55 m na 0.3).
- Semáforos só onde os dados abertos os têm: um cruzamento em Lobão e duas passadeiras na Rua Principal; em Vila Maior não há nenhum registado, e a duração das fases é inventada. Os adversários tocam bastante no jogador em ruas estreitas, e com as ruas mais estreitas e os muros da 0.6 o piloto automático acabou várias corridas com o carro muito danificado.
- Sem peões, polícia, chuva ou volante com force feedback.
- Personalização: as peças e as jantes só mudam o aspeto, não a condução. Os rivais e o trânsito continuam com as de origem. Os vidros são opacos: as películas mudam a cor e o reflexo vistos de fora, não a vista de dentro.
- Nem todas as fachadas, muros, árvores e larguras correspondem à realidade; ver `DECISOES_TECNICAS.md`.

