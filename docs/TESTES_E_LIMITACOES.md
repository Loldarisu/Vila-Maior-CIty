# Versão 0.44 (02/01/2027): pessoas, trânsito, trabalhos e noite
**O mapa muda**: o da 0.43 não serve.

**Mudou**
- Pessoas com rotinas (café, trabalho, compras, regresso a casa) e horários em todas as lojas e cafés. Com o café fechado não servem.
- Trânsito e estacionados: 15 modelos reais, com matrículas inventadas, condutor nos que andam e luzes de noite. A GNR anda num Seat Leon. Param nos STOP, dão prioridade, não entram num cruzamento sem saída livre, contornam carros parados e param para quem atravessa. A quantidade muda com a hora.
- Condução: a carroçaria tem cantos redondos e desliza num toque de raspão em vez de ficar presa; terra e paralelo abanam menos; a direção responde mais depressa.
- Trabalhos: clientes e pedidos variados, estrelas, bónus e descontos, cinco níveis em cada trabalho e objetivos de bónus nas missões das oficinas.
- Noite: 4495 candeeiros iluminam o mapa, e as janelas e as montras acendem conforme a hora.
- Ruas: carros parados, contentores, sinais, entradas e decoração. Os sítios dessas peças são estimados, não são os reais.

**Testado na nuvem, em Linux e sem placa gráfica, no mapa final**
- 137 de 137 testes, sem as missões antigas. `montagem` só passa sozinho, porque mede tempo (4,5 ms, o limite é 8).
- Volta ao mapa a conduzir (`percorre`): 431 km, todas as ruas e caminhos, sem trânsito. 21 sítios onde o carro toca, cai ou fica preso; eram 71 na 0.43. 16 são caminhos de terra estreitos ou muito inclinados. Das 5 ruas, só a Rua Retorta (-2586, -1280) volta a tocar de leve quando se repete à parte; as outras quatro passam.
- Peso: as casas e as ruas pesam o mesmo que na 0.43 (7,60 milhões de triângulos). As peças pequenas novas somam até 9 % nas zonas mais pesadas e só se desenham de perto. Os carros do trânsito pesam menos do que os antigos, e as pessoas somam cerca de 2,7 % no centro de Vila Maior.

**Só se vê no PC:** FPS e pausas, sobretudo à noite e no centro de Vila Maior de manhã; o aspeto das pessoas e das luzes; a resposta nova da direção e o comando.

**Limitações**
- Numa bateria anterior o jogo fechou-se uma vez num teste, no fio do som. Dois sítios que mudavam o volume de um som ainda a tocar passaram a ter tranca. A causa não está provada; não voltou a acontecer.
- `mota mundo xf17` falha às vezes (a mota fica presa em 2 de cerca de 40 quedas; o limite é 1). Já era assim.
- 20 dos 143 letreiros não têm caminho guardado até à porta; alguns são repetidos da mesma loja.
- Caminhos de terra íngremes de Rebordelo, Carvoeiro e Picôto: ainda se cai ou fica preso.

# Versão 0.43 (01/01/2027): revisão do jogo
**O mapa muda**: o da 0.42 não serve. Nada foi recomeçado; é a 0.42 corrigida.

**Mudou**
- Táxi, casa do taxista, Graça no Ritual e Fernando Chivinha no Docinho: ver a secção seguinte.
- Muros: topo direito, cantos certos e ligados uns aos outros e às casas. Desníveis de mais de 10 cm no topo: 30 900 na 0.42, 4 472 agora; numa amostra, 96 % eram muros entre vizinhos que descem encostas.
- Ruas e passeios: larguras sem saltos dentro da mesma rua, 482 entroncamentos acertados e tira de calçada até ao muro onde não há passeio.
- Paragens: 231 verificadas na geometria do mapa, nenhuma com muro, sebe, casa ou poste à frente.
- Casas, pavilhões e lojas: chapa com juntas e remates, portões e janelas com aro, sombra dos beirais, montras com interior. Degraus e tubos de queda chegam ao chão. As cores são as da 0.42.
- Saída do estádio de Lobão sem o degrau de 16 a 26 cm que estragava o carro. Os erros "Invalid polygon data" no registo, com o mapa grande aproximado, deixaram de aparecer.

**Testado na nuvem, em Linux e sem placa gráfica, no mapa final**
- 131 de 133 testes, sem as missões. Falham `choques` (a 220 km/h, 2 carros batidos em 80 sobem demais; o limite é 1) e `mota mundo xf17` (presa em 2 de cerca de 40 quedas; o limite é 1). A mota falha igual com o mapa da 0.42; os choques a 220 km/h já eram uma falha conhecida. `montagem` só passa sozinho (mede tempo). `estadio` passou pela primeira vez desde a 0.40.1.
- Volta ao mapa a conduzir (`percorre`): 431 km, todas as ruas e caminhos uma vez, sem trânsito. Em 71 sítios o carro tocou ou ficou preso duas vezes seguidas: 42 são caminhos de terra e quase todos os outros esquinas fechadas, subidas ou ruas estreitas. Comparados com o mapa da 0.42, só um é novo: a curva do Campo do Calçada, em Canedo (-802.7, -1333.1). Seis só falharam dentro do percurso seguido.
- Peso: 7,60 milhões de triângulos no mapa todo, contra 8,07 na 0.42; ficheiros do mapa com mais 2,5 %.

**Só se vê no PC:** FPS e pausas (na 0.42: metade do tempo a 119 FPS ou mais, 5 % piores momentos a 66 ou menos), as cores e a luz nas fachadas novas, a esplanada do Ritual e do Docinho a jogar, e o comando.

**Limitações:** as missões não foram testadas. Alguns desníveis ficam no topo de muros que descem encostas. As pausas curtas ao entrar e sair de sítios não foram tratadas.

# Ainda na 0.43: casa do taxista, táxi a qualquer hora, Graça e Fernando
**O mapa muda**: a casa do taxista mudou de sítio.

**Mudou**
- Casa do taxista na esquina da Rua do Marco com a Rua do Lobel, no sítio que o dono do projeto confirmou: dois pisos, varanda e escada por fora, muro em curva com grade e portão. O sítio antigo volta a ter a casa da fonte.
- Táxi preto de tejadilho verde estacionado no pátio, dentro do portão, com a lanterna acesa à noite. Não se conduz.
- O trabalho de taxista faz-se a qualquer hora, todos os dias. De noite há outros 12 clientes.
- No Ritual serve a Graça e no Docinho o Fernando Chivinha, com porta, bandeja, falas próprias e recolha dos vazios. Antes a bebida aparecia na mesa. Preços, teclas e o Jardim Bar ficam iguais.

**Testado em Linux, sem placa gráfica:** 32 de 32 testes que não dependem do mapa e, num mapa completo, 95 de 98. Dos três que falharam, `locais` e `jogo` foram corrigidos; `estadio` falha (74 de 77 m) desde a 0.40.1. A frente da casa recuou depois disso: no mapa completo gerado de novo repetiram-se só os 17 testes que mudam com ela, todos certos, incluindo turnos inteiros de táxi às 10 h, 23 h, 3 h e 5 h e o carro a entrar pelo portão. A saída de marcha atrás não foi conduzida pelo teste. Missões não testadas.

**Por ver no PC:** FPS junto à casa e nas duas esplanadas, e a cor da casa com a luz do jogo.

# Versão 0.42 (31/12/2026): missões das oficinas, quatro trabalhos, sítios reais, BMW F20 e Jardim Bar
**O mapa muda**: o da 0.41 não serve.

**Mudou**
- Oficinas: começam só a reparar e abrem com 21 missões escritas uma a uma (Simão 4, Socipais 4, Carlos 3, Tino 5, Zé 5). No Simão e no Socipais a 3.ª abre as pinturas e a 4.ª as peças: vale o segundo documento do dono do projeto, que substitui o "3 + 4" do primeiro.
- Trabalhos: taxista, refeições, Amazon Prime e CTT, com horário, aviso no telemóvel e gravação a meio. Substituem os simples.
- Nomes de bombas, stands e oficinas; Simão com as funções do Socipais; o Zé sem peças exteriores; Cardoso atrás da Helar; Jaimito novo; oficina da Zona Industrial noutro pavilhão.
- Radares: Rua do Padrão, em frente à escola, e Rua Principal de Sousanil (N222), no ponto que o dono do projeto marcou (1747, -867). A placa de aviso segue agora a rua pelos troços seguintes e fica fora do alcatrão mesmo onde a rua alarga.
- O Civic muda de cor e volta à pintura de origem de graça. BMW 118d F20 novo (ver em baixo).
- Jardim Bar (pedido 20): senhora do café, finos e operação stop. O fino pede-se também no Ritual e no Docinho, onde aparece logo na mesa.
- Mapa: `tools/negocios.py` (lojas de peças, restaurantes, churrasqueiras, Cepsa, BP de Guisande, casa do Jorge, CTT, campo do Vale), O Quim da Rampinha refeito, casas e muros das ruas de Gião e de Lobão à volta das escolas.

**Testado em Windows, RTX 3060 Ti, com o mapa da 0.41:** `turnos` (todas as partes), `jogo fluxo garagem ficha ecras guia volta teclas canidio saltar eventos esplanada parque gravacao_antiga gravacao_036`, `rota 60 1`, `policia lista`, `locais bombas pinturas`, e a condução e peças do A 180. No Jardim Bar: `esplanada operacao teclas fluxo`. No BMW F20: `fisica visual arranque montagem`.

**Bateria completa no mapa final, em Linux e sem placa gráfica:** 129 de 130 testes passam (`montagem` falhou com três testes ao mesmo tempo, 9,06 ms para um limite de 8, e passou sozinho). Só falha `estadio` (sai 74 de 77 m), igual desde a 0.40.1. À parte: `tools/confere_cortes.py` sem guardas no alcatrão, o meio de todas as faixas livre em 360 mil pontos, `operacao` também nas duas motas, e o BMW F20 em 14 testes de condução e peças.
**Corrigido depois dos pedidos 22 e 23:** radar de Sousanil no ponto marcado; oficina da Zona Industrial no pavilhão cinzento da imagem do dono do projeto, a seguir ao terreno vazio; loja, letreiros e carro da BP de Guisande e da Cepsa fora da estrada; degraus por baixo de passeios e entradas (`tools/assenta.py`).
**Por ver:** FPS numa placa gráfica com este mapa, comando verdadeiro, e a operação stop a jogar.

**Limitações**
- Os sítios novos foram comparados com as imagens do dono do projeto. A casa da Rua do Marco 324 é aproximada: tem as cores, a escada, a varanda e o muro, mas a planta é a da fonte.
- Letreiros só em texto: os logótipos são marcas registadas e o repositório é público.
- Zonas de Gião, Lobão e Vale: refeitas as casas e os muros que se viam nas vistas consultadas, não todas as casas das zonas.
- Nem todas as lojas do mapa foram melhoradas, só as nomeadas.

# Testes e limitações, versão 0.41 (31/12/2026)
Bateria no mapa final, com tudo junto, em Linux e sem placa gráfica: 70 de 71 testes. Só falha `estadio` (sai 74 de 77 m), igual na 0.40.1. À parte passaram também os testes de condução e de peças do A 180, `fisica` e `ficha` em mais doze carros, `som` nos dois Golf, `fumo` e `canidio`; `tools/confere_cortes.py` deu zero guardas no alcatrão.
Por ver: Windows, FPS numa placa gráfica, comando verdadeiro, os sons ao ouvido e as missões (a pedido do dono do projeto). À volta da rotunda do barco há mais 31 % de triângulos do que na 0.40.

## Por juntar: BMW 118d F20 (31/12/2026)
- Carro novo, feito de raiz: Série 1 de 2012 com cinco portas, rebaixado, com BBS LM de 18 e pneus 225/40. Vende-se no stand de Canedo por 9500 €, a partir do nível 3. Motor N47 com som próprio, peças de garagem e mais um lugar no armazém de Gião. Cor nova: Cinzento mineral.
- Medido no teste `fisica`: 0-100 em 8,9 s, 199 km/h aos 45 s (a ficha diz 212 de ponta), 100-0 em cerca de 38 m.
- Testado em Windows, com o mapa da 0.40: `fisica visual arranque balanco solta viragem resposta tracao nitro terra garagem ficha ecras locais jantes pecas condutor jogo fluxo gravacao_antiga gravacao_036 som` e `rota 60 1` passam. `choques` falha com 2 carros em 80, o erro conhecido; nesta máquina falha também no A 180, no Leon e no Mini. Visto com imagem numa RTX 3060 Ti, de dia, de noite e por dentro.
- Por ver: os FPS numa RTX 3050, o som ao ouvido e as missões.

## Novo na 0.41: fumo dos Golf, travão de estacionamento, cafés e bombas (31/12/2026)
- Golf 3 com o fumo que o Golf IV tinha na 0.40.1. O Golf IV deita mais, mais escuro, com rasto de 3 s na estrada, e o corte de rotações toca mais alto. Travar depressa já não apaga o rasto.
- "Veículo" em vez de "carro" nas mensagens que também aparecem de mota, incluindo a de cair ao rio.
- Travão de estacionamento: tecla Z; no comando, o A seguro com o veículo parado. Aviso no mostrador. Solta-se ao arrancar e fica gravado.
- Pausa para café também no Ritual e no Docinho. As bombas da Avenida do Eleito Local abastecem.
- No mapa, só ao gerar de novo: a placa do café ao lado da Lilistore diz DOCINHO e as mesas do Ritual passam a ter tampo (o tubo não tinha tampa).
- Testado em Linux, sem placa gráfica, com o mapa da 0.40: `completo`, 121 de 125. `choques`, `montagem` e `mota mundo xf17` passaram à segunda. `estadio` falha, e falha igual na 0.40.1 (sai 74 de 77 m). Testes novos: `parque` (ladeiras de 9 e 17 %, três carros e a moto, 20 s sem se mexerem) e `esplanada cafes`.
- Por ver: num PC com placa gráfica e com um comando verdadeiro; o volume do corte ao ouvido; as mesas e a placa no mapa novo. As missões não foram testadas, a pedido do dono do projeto.

## Novo na 0.41: doze motores com gravações reais
- A180, Punto, 118d, Golf 3, Leon, Corsa A, Canidio, S2000, A45, M2, Delta e Famel. Lista e licenças em `docs/LICENCAS.md`; o guião é `tools/som_gravacoes.py`.
- Em Linux, sem placa de som nem gráfica: `som` (parte do carro) passou nos doze, 21 verificações em cada. Peso igual: o mesmo número de ficheiros e o mesmo tamanho.
- Golf 3 e Famel só tinham ralenti gravado; a acelerar são sobretudo o modelo, com a cor da gravação. No A45 as gravações vão até às 2800 rpm, no 118d e no A180 até às 2700 e no Punto até às 1950: acima disso o tom é levado para cima e misturado com o modelo.
- Por ver: ninguém ouviu ainda dentro do jogo; falta Windows.

## Novo na 0.41: o Canidio passa a ser um Civic EG6 1.6 VTi
- Segunda volta, a pedido do dono do projeto: tudo do EG6, só fica a pintura. Frente, traseira e lado foram comparados com fotografias da Wikimedia, só vistas, com a mesma perspetiva. Interior refeito de raiz pela forma do EG6 (aba larga, faixa dos mostradores, relógio, saídas de ar, aquecimento de manípulos, rádio, consola, volante de três braços, bancos às riscas), sem letras nem cores da pintura lá dentro. Aproximado, a olho: as medidas do interior; os mostradores continuam a ser os do jogo.
- Depois da segunda volta repetiram-se, com o carro 14: `canidio condutor pecas visual jantes garagem camara montagem ecras fluxo ficha fisica arranque balanco solta viragem capota locais gravacao_antiga gravacao_036` e `rota 60 1`, 21 de 21 sem falhas. Os outros de baixo são da primeira volta e não se repetiram.
- Carroçaria nova, feita de raiz com as medidas do EG6, com as cores, as faixas e as letras de antes. Jantes de 15 polegadas, interior acertado, peças da garagem e motor refeitos. O id `canidio`, o nome e o índice 14 são os mesmos, por isso os jogos gravados continuam a servir.
- 160 cv, corte às 8200 rpm; o som e a força mudam às 5400 rpm (VTEC). Este valor, o corte e a curva de binário são estimativas; o resto vem das fichas públicas em `dados.json`.
- Em Linux, sem placa gráfica: 0-100 em 7,89 s, 214 km/h, 100-0 em 39,0 m, 0,99 g. Passaram, com o carro 14: `fisica visual arranque balanco canidio condutor solta viragem tracao nitro terra garagem jantes pecas montagem locais ecras fluxo ficha gravacao_antiga gravacao_036 camara som` e `rota 60 1`. Imagens por fora, por dentro, de noite e com peças montadas.
- `choques`: nenhum carro voou nem passou o chão, mas em três corridas o teste falhou duas, por 8 e 10 dos 80 ensaios não chegarem a tocar (o limite é 7). O S2000 falha da mesma maneira, com 8, e o A180 passa com 7: quase todos são no sítio (15, 2189), onde o carro não chega ao outro. É do sítio do teste, que falta mudar.
- Por ver: Windows, desempenho numa placa gráfica e missões.

## 0.40.1: 0.40 com a pausa no Jardim Bar e as teclas arrumadas
- Junta o pedido 7 (Jardim Bar) à 0.40. O mapa é o da 0.40.
- Sair do carro fecha o telemóvel: aberto, prendia as setas e o A do comando, que a pé também se usam.
- A pé, o condutor e o piloto da moto deixam de se ver sentados. Os avisos mostram o botão do comando quando é ele que está a ser usado; na esplanada, RB anda mais depressa.
- A tecla F faz sempre uma só coisa, por esta ordem: sair do carro no Jardim Bar (parado, a menos de 30 m), aceitar o que houver, deitar fumo no Golf IV.
- Teste novo `teclas`: carrega nas teclas e nos botões com eventos iguais aos verdadeiros e confirma que cada um só muda uma coisa, no carro, com o telemóvel aberto, nos resultados e a pé.
- Por ver: um comando verdadeiro, e o desempenho numa placa gráfica. As missões não foram testadas, a pedido do dono do projeto.

## Novo na 0.41: terra na saída das pontes
- **O mapa muda.** Havia montes de terra até 1,9 m por cima do piso na saída da ponte da Rua do Outeiro, sobre a A32, e outros mais pequenos (0,5 a 0,9 m) em pontes da Rua de Gougêva, da Rua Principal junto à Inha e da Rua Retorta. A terra desce agora em todo o comprimento do tabuleiro.
- O teste `tabuleiros` passa a ver as pontas das pontes: com o mapa antigo aponta essas quatro.
- Com o mapa gerado, Outeiro, Gougêva e Principal ficaram limpas no teste. Na Rua Retorta sobrava um degrau: o último ponto da ponte era medido em parte sobre o buraco ao lado. Ficou corrigido e `tabuleiros` passa em todas no mapa final.
- Na ponte da Rua São Vicente a terra fica cerca de 25 cm acima do piso, só na berma, como já estava.

## Novo na 0.41: autoestradas e pontes
- **O mapa muda.** A32 com três faixas em cada sentido (duas nos dois troços a norte), A41 com duas, e vias de entrada e saída junto aos nós. As faixas foram medidas nas Ortofotos 2021 da DGT; antes o eixo falhava até 13 m.
- Divisória de betão entre os dois sentidos em toda a extensão onde correm juntos; nos viadutos é um muro só, com lâminas azuis em cima.
- Em todas as pontes: grades azuis. Nas da autoestrada têm à frente a guarda metálica cinzenta; nas das ruas há passeio em vez dela, como na realidade.
- A berma larga passou para o lado direito. Os dois sentidos ficaram à mesma altura (havia até 2,4 m de diferença).
- Estimado: alturas dos muros e das grades, terra ao meio, juntas do piso e tudo o que a ortofoto não mostra. A ponte da N222 sobre a Inha é branca e verde na realidade; ficou azul a pedido do dono do projeto.
- Por corrigir: nas bifurcações dos ramos junto às portagens de Gião as linhas brancas de dois ramos ainda se cruzam.
- Peso, em cinco vistas: entre menos 8 % e mais 5 % de triângulos; no mapa todo, mais 0,7 %. **FPS por medir numa placa gráfica.** Num mapa de ensaio, em Linux e sem placa gráfica, passaram os 13 testes rápidos, 24 do mapa e da condução e `tools/confere_cortes.py`; as missões não foram testadas.

# Versão 0.40 (30/12/2026)
## Executado, em Linux, sem placa gráfica
| Carro | 0-100 km/h | Velocidade aos 45 s | 100-0 com ABS | Lateral |
|---|---|---|---|---|
| Mercedes A180 1.5 dCi | 10,6 s | 181 km/h | 40,3 m | 0,96 g |
| Renault Clio 1.2 16V | 13,2 s | 160 km/h | 41,2 m | 0,95 g |
| Seat Leon FR 2.0 TDI | 7,7 s | 221 km/h | 39,1 m | 1,03 g |
| Mercedes A45 AMG | 4,9 s | 285 km/h | 36,6 m | 1,09 g |
| BMW M2 | 4,8 s | 274 km/h | 35,0 m | 1,07 g |
| Nissan Skyline GT-R R34 | 5,43 s | 258 km/h | 36,7 m | 1,03 g |
| Toyota Supra Mk4 | 5,83 s | 267 km/h | 36,3 m | 1,04 g |
| Volkswagen Golf IV PD150 | 7,42 s | 222 km/h | 39,3 m | 0,97 g |
| Volkswagen Golf 3 GT TDI | 9,22 s | 191 km/h | 40,6 m | 0,95 g |
| Fiat Grande Punto 1.3 Multijet | 12,16 s | 164 km/h | 41,1 m | 0,94 g |
| Lancia Delta Rali | 5,0 s | 211 km/h | 39,3 m | 0,95 g |
| KTM 450 EXC (moto) | 4,2 s | 152 km/h | 33,2 m | deita-se até 46° |
| Famel XF-17 Super (moto) | não chega lá | 88 km/h | 38,5 m | deita-se até 43° |

## Condutor dentro dos carros (refeito para a 0.40)
- O condutor passou a ser o piloto da Famel sentado: blusão castanho, calças de ganga e luvas, com um capacete integral de corrida só dele: preto e carbono, com risca vermelha, viseira fumada espelhada, entradas de ar com rede, borrachas e forro. No S2000 de capota aberta vê-se inteiro, por fora.
- Os braços têm ombro, cotovelo, pulso e dedos: cada mão agarra o aro e vai com ele, larga quando o braço chega ao fim e volta a agarrar, uma de cada vez. A de dentro mete as mudanças. O corpo cede nas curvas e nas travagens, a cabeça vira-se para a curva.
- O volante estava inclinado ao contrário em todos os carros, com o topo para o condutor. Corrigido.
- Câmara de dentro: veem-se as mãos, os braços até acima do cotovelo e as pernas, em todos os carros. Nos carros fechados, por fora, não se vê ninguém: os vidros são escuros. No S2000 a câmara olha um pouco mais para baixo, para se verem as mãos.
- Peso: cerca de 27 000 triângulos (9700 na câmara de dentro, 12 300 no capacete) e quatro imagens: a roupa (1024x1024) e a cor (2048x1024), o relevo e o brilho (1024x512) do capacete; o modelo tem 1,4 MB. Na memória da placa as imagens do capacete ocupam 2,3 MB e a da roupa 0,7 MB (tamanho comprimido, com reduções). Na mesma imagem com e sem ele, no S2000: mais 1,1 % de triângulos e 3 chamadas de desenho por dentro, 2,7 % e 9 chamadas na câmara normal, até 5,4 % com a câmara encostada; 0,06 ms por imagem no processador, medido com a máquina ocupada. Por fora, nos carros fechados, não custa nada.
- Trânsito e rivais não têm condutor. No Canidio e no S2000 o aro tapa parte dos mostradores.
- Testado em Linux, sem placa gráfica: `condutor` em 17 carros (157 verificações), `condutor custo`, `capota`, `pecas`, `montagem` (falhou uma vez por tempo com a máquina cheia, passou três vezes sozinho), os rápidos, `visual`, `camara`, `canidio`, `fumo` e `gravacao_036`; imagens da câmara de dentro de todos os carros durante o trabalho e, na versão final, do S2000, Leon, Série 1, Mini e Canidio. Com ecrã e `AQUECE=1`, `condutor preparado`: quando o condutor aparece, a placa não tem de preparar malhas, superfícies nem desenhos; só houve uma afinação a mais, que o Godot faz em segundo plano. **FPS por medir numa placa gráfica, e por experimentar por uma pessoa.**

## Piloto das motas com movimento
- O piloto deixou de estar sempre na mesma posição: inclina-se para a frente a acelerar e a alta velocidade, segura-se atrás a travar, entra com o corpo e o joelho na curva, põe-se de pé em terra e nos saltos e amortece ao cair. Parado, respira, mexe o peso e olha em volta.
- Na primeira pessoa a vista acompanha parte desse movimento.
- Testado em Linux, sem placa gráfica: `mota pista modelo jogo` com as duas motos. **FPS por medir numa placa gráfica.** Mais 2 MB por mota.

## Novo na 0.39: travar e curvar com as motos
- Travar a fundo a mais de 41 km/h, a direito, levanta a roda de trás (égua): até 29° na KTM a 100 km/h e 24° na Famel a 82. Pousa ao aliviar o travão ou quase a parar, e nunca capota. Em terra, a virar ou devagar não levanta.
- Com égua, a KTM para dos 100 km/h em 38,7 m; a travar a 85 % não levanta e para em 34,3 m.
- Travar a meio da curva passou a travar a sério: a moto endireita-se um pouco e abre a trajetória. Deita-se mais depressa devagar e mais pesada a alta velocidade.
- Com um muro ou um carro à frente e já sem distância para parar, a roda de trás pousa antes de bater.
- Pancadas contra muros com a KTM: 0 vezes torta em 1585 lançamentos. As falhas que `mota muros` dava de vez em quando em "fica de pe depois de bater" eram do teste, que avaliava a moto ao fim de 2,5 s, às vezes ainda no ar ou a escorregar de um muro. Agora espera que ela pare. A Famel ainda pode ficar presa depois de bater, e "nunca atravessa o chao" pode falhar por poucos centímetros no talude em (60, -215).
- Testado em Linux, sem placa gráfica: `mota pista mundo jogo` com as duas motos e `mota achado`. **Por experimentar por uma pessoa, com teclado e com comando.**

## Bateria completa da 0.40 (30/12, em Linux, sem placa gráfica, com o mapa da 0.38, que não mudou)
- 143 testes, com as missões. Passaram 141 à primeira, com o condutor refeito e a correção das paragens.
- `estadio`: o A180 roça no portão ao sair, como nas anteriores.
- `missoes fuga`: um condutor automático lento, que nunca para, pode andar mais de 5 minutos sem despistar a GNR nem ser apanhado. Falha quase sempre: na 0.40 em 2 de 2 e, com o código da 0.38 na mesma máquina, também em 2 de 2. Não é novo da 0.40; o que decide o fim das perseguições não mudou desde a 0.28.

## Bateria completa da 0.39 (30/12, em Linux, sem placa gráfica, com o mapa da 0.38, que não mudou)
- 143 testes, com as missões. Passaram 140 à primeira.
- `estadio` (A180 roça no portão ao sair) e `missoes dealer_gnr` (o condutor automático não despista a GNR em 8 tentativas) já vinham de trás.
- `missoes fuga`: uma de quatro perseguições não acabou nos 5 minutos do teste. Repetido, passou.
- Depois da bateria entrou só uma mudança no teste das motas; `mota mundo` e `mota muros` foram repetidos e passaram.
- **Por medir numa placa gráfica:** FPS e paragens com o condutor nos carros e o piloto novo das motas.

## Bateria completa da 0.38 (30/12, em Linux, sem placa gráfica, no mapa final)
- 137 testes diferentes, com as missões. Passaram 134 à primeira. Os 27 que não dependem do mapa correram enquanto ele era gerado; os que mexem com motos foram repetidos depois de juntar o som novo da Famel.
- `missoes mario`: o jogo estava certo (7 lugares) e o teste contava só uma moto, quando agora há duas. Corrigido o teste e repetido: passa.
- `estadio`: só com o A180, o piloto automático roça no portão ao sair. Já vinha da 0.37.
- `missoes dealer_gnr`: o condutor automático não despistou a GNR em 8 tentativas. Já vinha da 0.36; pode ser difícil de mais também para o jogador: **por experimentar por uma pessoa.**
- `mota mundo xf17` e `mota muros` variam de corrida para corrida: a mota pode ficar presa depois de bater.
- Peso do mapa, em 22 vistas das ruas mudadas face à 0.37: quase igual, com uma diferença máxima de 2 %. Uma 23.ª, no Fontenário, deu mais 10 %, mas foi tirada logo a seguir a outra ali perto e não serve para comparar. **FPS por medir numa placa gráfica.**

## Resolvido depois da 0.39 de ensaio: encravava em primeiras aberturas
- Medido no PC do dono do projeto (RTX 4060 portátil, DirectX 12), com o jogo normal e o carro parado: na primeira abertura parava 50 a 200 ms, até cerca de uma vez em cada dois segundos, e deixava de parar ao reabrir. Paragens por primeira abertura, em 3,5 minutos: 0.37 3 (uma corrida); 0.38 19 e 42; 0.39 0, 67, 73, 76 e 83. Ao reabrir, 0 em 6 aberturas.
- Não é o rádio, o trânsito, as sombras, o FSR, os mostradores, o disco nem a placa. Nas paragens trabalham 8 a 13 fios do motor ao mesmo tempo.
- **Correção:** `threaded_cull_minimum_instances=65536` em `project.godot`. A procura do que está à vista, em cada imagem, passa a ser feita num só fio em vez de repartida por todos. Primeiras aberturas da 0.39, em 80 s: 0 paragens em 5 com a definição; 2, 4 e 26 em 3 sem ela, alternadas. A mediana ficou igual (8,3 ms).
- A conduzir 1,1 km com 11 carros de trânsito, no mesmo PC, duas vezes cada: média de 7,0 ms por imagem com e sem a definição; pior imagem 21 e 22 ms com ela, 23 e 25 ms sem ela. Os picos que restam vêm de montar árvores e adereços. Zonas mais pesadas por medir.
- Versão 0.40 final (56ac1e1), no mesmo PC: 5 primeiras aberturas, nenhuma paragem e pior imagem de 31,5 ms durante a medição. Uma delas com o S2000 aberto e a KTM. A conduzir com trânsito: média de 7,1 ms, pior 28 ms. O menu demora 31 a 38 s na primeira abertura. Trocar de carro não entrou nesta medição; numa corrida em que alguém jogou houve paragens de 70 a 90 ms nas trocas.
- Não se viu por dentro do motor porque é que os fios se prendem, nem porque só na primeira abertura; a correção apoia-se na comparação. Só foi vista neste PC.
- Fica o aviso no jogo e no registo se voltarem 8 paragens destas num minuto. A primeira abertura continua a demorar mais de 30 s até ao menu.
- Para medir outra vez: `tools/medir`.

## Novo na 0.38: ruas pequenas e pormenores
- **O mapa mudou:** é preciso gerá-lo, e correr o `--import`.
- Casas, muros, vedações e taludes nas ruas do Marco, Pinhal, Corredoura, Moutais, Doutor Carlos Alberto Almeida, Seara, Relva d'Além, Loural, Fajouco e Redonda, no Travessão do Pinhal e nas travessas de Lobel e do Tojal. Piso de terra na Doutor Carlos Alberto Almeida e na Travessa do Loural de Cima; cubos na Ponte de Carro e na Travessa das Devesas.
- Palmeiras, placa de boas-vindas a Canedo e escadas do Parque das Capelas (`tools/ruas_pequenas.py`, `dados/medidas/vistas_pequenas.json`).
- Corrige a nota da 0.37: a entrada da Quinta Dona Aurora já existia, os dois troços de muro em falta no Fontenário são essa entrada, e a casa velha da Rua da Cruz tem mesmo telhado.
- Visto no Street View e nos vídeos do dono do projeto, só como referência: nenhuma imagem foi copiada nem guardada no repositório. Cada rua foi vista em poucos pontos. Estimado: alturas e o sítio exato de cada muro, talude e palmeira (pode falhar uns metros).

## Novo na 0.38: rádio sem emissoras
- As 13 emissoras saíram do jogo, porque nenhuma deu autorização escrita. O rádio continua lá: só toca as que cada um juntar em `radios.txt`. Sem nenhuma, a tecla O explica como as juntar.
- Testado em Linux, sem placa gráfica, com o mapa da 0.37: `radio`, `jogo` e `ecras`. Não precisa de gerar o mapa.

## Novo na 0.38: chapa de matrícula portuguesa
- Todos os carros com chapa levam a portuguesa, à frente e atrás: faixa azul com as 12 estrelas e o P, fundo branco, moldura preta e pontos entre os grupos (12·AA·34). O telemóvel mostra a mesma antes de guardar. As matrículas já gravadas ficam iguais, só muda o desenho. Não precisa de gerar o mapa, mas precisa do `--import`.
- Desenhada de raiz (`tools/build_matricula.py`), com a letra Barlow, que é parecida com a verdadeira mas não é a mesma. Os carros do trânsito e da GNR não mudaram.
- Visto com imagem, em Linux e sem placa gráfica, nos 16 modelos, à frente e atrás, e no telemóvel em 1920x1080 e em 1280x720.

## Novo na 0.38: Famel XF-17 Super
- Moto nova, desenhada de raiz a partir de fotografias do dono do projeto, que não estão no repositório. Está no cais da Rua da Ribeirinha; chega-se lá, aceita-se e sai-se a conduzi-la. Não se compra nem aparece nos stands. Precisa de `--import`.
- Testado em Linux, sem placa gráfica: `mota modelo pista mundo jogo` com a Famel e `modelo pista` com a KTM, `mota achado`, `garagem`, `canidio`, `ficha`, `ecras`, `fluxo`, `locais`, `som` (com a Famel), `gravacao_antiga` e `gravacao_036`.
- `mota muros` varia de corrida para corrida e falha às vezes nas duas motos, e também com a KTM sem estas mudanças: fica uma ou duas vezes presa em 40 pancadas. A Famel ficava mais (9 em quatro corridas); com a ajuda dos pés ficou 4.
- **Som:** sintetizado e só medido, ninguém o ouviu ainda. A subir 30 % arranca, mas devagar: são 6 cavalos.

## Bateria completa da 0.37 (30/12, em Linux, sem placa gráfica, no mapa final)
- 129 testes, com as missões: 125 passaram à primeira. Um dos quatro que falharam (`faixas 1 4`) era um erro novo, no Fontenário: corrigido, o mapa foi gerado outra vez e repetiram-se nele os 12 testes que mais dependem do mapa, todos com sucesso. **Os outros não foram repetidos depois dessa correção.**
- `choques`: nenhuma pancada má em 80, mas o piloto do teste falhou 8 alvos (aceita 7).
- `estadio`: só com o A180, o piloto automático roça no portão ao sair, a baixa velocidade.
- `missoes dealer_gnr`: o condutor automático não conseguiu despistar a GNR em 8 tentativas. Contadas 12 fugas em cada versão (`missoes dealer_fugas`), não escapou nenhuma vez nem na 0.36 nem na 0.37. Pode querer dizer que a fuga é difícil de mais também para o jogador: **por experimentar por uma pessoa.**
- Gravações antigas (`gravacao_036`): um jogo gravado com o código da 0.36, com os quatro carros que saem, abre com o dinheiro, os carros, as melhorias, a matrícula, a gasolina e o sítio certos, e não paga duas vezes.
- **Só se vê num PC com placa gráfica:** FPS e soluços, DirectX 12 e Vulkan, os sons novos dos motores e o arranque em Windows.

## Novo na 0.37: verde à volta do mapa
- O preto à volta do mapa, no ecrã do mapa e no mapa pequeno, deu lugar ao relevo, às matas e ao Douro verdadeiros (`tools/volta.py`, `jogo/codigo/volta.gd`). As ruas que saem do mapa apagam-se em 1 km (140 m no mapa pequeno). É só desenho: o GPS e o mundo não o conhecem.
- **Precisa de `mapa_volta.png` e `volta.json`.** Saem de `build_map.py`; num mapa já feito, basta `python tools/volta.py mapas/vila_maior.json` (meio minuto) e `--import`. Sem eles fica o fundo escuro de antes.
- Testado em Linux, com o mapa da 0.34: `ecras`, `jogo`, `guia`, `fluxo`, `saltar` e `volta`, e imagens do ecrã do mapa. **Por ver:** com o mapa gerado de novo, numa placa gráfica a sério, e a chamada no fim do `build_map.py`. Memória de vídeo: mais 12,6 MB.

## Novo na 0.37: carros
- Novos: Golf IV PD150 (200 cv, gasóleo), Golf 3 GT TDI, Grande Punto 1.3 Multijet e Toyota Supra. Saem Vale Turbo 4, Vale Deriva, Estrela GT e Estrela Corsa. São agora 17 carros e uma moto, e os índices CARRO= mudaram: ver `docs/notas/carros.md`.
- Jogos gravados: Turbo 4 passa a Golf 3 e Estrela GT a Supra, com melhorias e cor, e devolve-se a diferença de preço; Deriva e Corsa são pagos de volta com as melhorias. Testado no `garagem`, com uma gravação simulada.
- Testes novos: `capota` (S2000, tecla P) e `fumo` (fumo preto do Golf IV).
- Bateria completa com o mapa 0.34: 105 de 110. `locais`, `canedo` e `lombas` falham igual sem estas mudanças, neste mapa. `montagem` passou do tempo com o computador ocupado; sem estas mudanças e com ele livre passa. `estadio` falha só com o A180: o piloto automático roça ao sair pelo portão, a 11 km/h; passa com o Clio e os dois Golf.
- Condução nos sete carros mexidos (`fisica visual arranque balanco solta viragem tracao nitro choques`): só falha `choques`, em cinco carros, e o código sem estas mudanças falha igual nesses lugares da lista. No Punto e nos dois Golf não houve pancadas más, mas o piloto do teste falhou 8 ou 9 dos 80 alvos (aceita 7). Com o R34 e o S2000, a 220 km/h e nos dois sítios já conhecidos, o carro batido sobe 3 a 5 m.
- Missões: `missoes` passa em 60 pontos e falha em um ("primeira garagem ganha"), porque o teste não contava com o lugar da mota. `missoes` dealer_a, dealer_b, dealer_falhar, dealer_gravar, dealer_lista, garagens, matricula e telemovel passam. `dealer_gnr` não foi repetido aqui.
- Imagens vistas dentro do jogo, desenhadas sem placa gráfica: os quatro carros, o S2000 aberto e o fumo. Não foi medido o ritmo de imagens no PC do dono, e ninguém ouviu os sons novos: foram só medidos.

## Novo na 0.37: ainda encrava ligeiramente
- Lido no registo da 0.36 do PC do dono do projeto (RTX 4060 portátil, 2560x1440, 240 Hz, VSync desligado): as imagens mais demoradas (30 a 150 ms) ficaram quase todas presas em "desenhar a imagem", também com o carro parado. A espera pelo som já não aparece entre as causas.
- Na mesma noite a 0.26 andou aos mesmos 130 FPS no mesmo sítio, quando a 0.35 fazia cerca de 165 uma hora antes: nessa altura o PC estava mais lento com qualquer versão. A causa **não está provada**; suspeita: a placa sem folga e dividida com outro programa.
- O limite de ritmo passa a valer também com o VSync desligado (120 FPS num ecrã de 240 Hz), com a opção "Ritmo certo" nas Definições. O registo passa a dizer a hora de cada paragem acima de 25 ms e quanto dela foi do processador e da placa.
- 30/12, com o VSync ligado na 0.36: sentiu menos FPS e já não sentiu o jogo a prender. O registo mostra que, nesse dia, a qualidade passou de Baixa para Ultra e depois Alta. No centro: cerca de 130 FPS em Baixa na véspera; mediana de 57 (41 a 92) em Ultra. Em Alta, no campo de Canedo, perto de 80, com o limite.
- O limite saltava entre 80 e nenhum quando os FPS desciam um pouco. Agora mantém-se e sobe um degrau se a placa tiver folga em 10 s seguidos. A conta está testada; no PC dele não.
- 30/12, em Média: na Rua do Larvão ficou nos 80 FPS certos. É o limite, não a rua: na Rua da Boavista desceu por momentos a 96, a 0.36 baixou o limite de 120 para 80 e não o voltou a subir. O registo da 0.36 não diz quanto a placa demora, por isso não se sabe se a rua aguenta sempre 120.
- Agora o limite só desce abaixo de 80 % do que está posto (96 num limite de 120), sobe ao fim de 10 s com folga e, sem ela, experimenta subir ao fim de 60 s; se tiver de descer outra vez, espera o dobro. Testado com os FPS desse registo e com zonas pesadas simuladas (`engasgos`), em Linux e sem placa gráfica. O registo passa a dizer o limite e os ms da placa.
- Em Ultra e Alta, entrar numa zona nova ainda demora 10 a 35 ms numa imagem ("montar zona" e "arvores"). Causa por apurar: o registo passa a separar árvores ao longe, postes e sombras.
- "Movimento da câmara" passou para a página da condução, porque a dos gráficos já não cabia no ecrã.

## Novo na 0.37: menus novos
- Carregamento, menu inicial, pausa, definições, garagem e lojas com cores novas. A pausa mostra hora, rua, dinheiro, nível e estado do carro. O mostrador, o telemóvel e o mapa só mudam da cor laranja para o cor-de-rosa.
- Testado em Linux, sem placa gráfica, com o mapa da 0.34: `ecras fluxo garagem ficha gravacao_antiga jogo guia pausa radio`, `mota modelo jogo`, `missoes telemovel` e `missoes telemovel_peso`. Passaram.
- Peso, medido nos menus sem o mundo 3D, antes e depois: +1 a 2 MB de memória da placa e, na pausa, 171 chamadas de desenho em vez de 90. A conduzir os menus estão escondidos. FPS no PC dele por medir.

## Depois da 0.26: operação stop
- Teste `operacao`: a abordagem do princípio ao fim e a fuga. Vista com imagem em Windows, numa RTX 3060 Ti. Falta experimentá-la a jogar, de mota e com o comando.

## Depois da 0.26: finos no Jardim Bar
- Além do expresso, pede-se um fino (2 €, oito goles) com E. O copo volta à mesa depois de cada gole. Podem estar os dois na mesa, e a senhora recolhe os vazios quando se pede outro.
- Mudou uma tecla: sentado, F só pede café; levantar é com R.
- Visto com imagem em Windows, numa RTX 3060 Ti, de dia e de noite. Teste `esplanada`.
- Beber não muda a condução.

## Depois da 0.26: a senhora do café
- No Jardim Bar, o expresso é trazido por uma senhora que sai do bar com a bandeja, o pousa na mesa e volta para dentro. O bar passa a ter porta, com cortina de fitas. Não precisa de gerar o mapa.
- O café demora de 5 a 15 segundos, conforme a mesa. Levantar antes anula o pedido e devolve o dinheiro.
- Visto com imagem em Windows, numa RTX 3060 Ti. O teste `esplanada` confirma que o caminho dela não toca em mesas nem cadeiras, nas seis mesas.
- Limitação: não tem voz, só a frase escrita.

## Depois da 0.26: pausa no Jardim Bar
- Sair do carro, andar a pé até à esplanada, sentar em qualquer das 12 cadeiras, pedir um expresso e fumar um cigarro. Não precisa de gerar o mapa.
- Visto com imagem em Windows, numa RTX 3060 Ti, em DirectX 12: 100 a 145 FPS sentado. O dono do projeto experimentou e aprovou. Teste novo: `esplanada`.
- Por ver: o comando e o desempenho numa RTX 3050. O trânsito não choca com quem anda a pé.

## Depois da 0.26, do colega: autoestradas lisas, traseira do 118d e portagens
- **Precisa de gerar o mapa.** Com os dados da 0.26 falham os testes `autoestradas` e a cobertura antiga das portagens fica por cima das novas.
- Autoestradas: a terra subia acima do piso à entrada dos viadutos e alguns acessos encostavam às faixas a alturas diferentes. A 120 km/h, nos dois sentidos da A32 e da A41, passou de 11 pancadas fortes para nenhuma. Ficam três ressaltos de poucos centímetros junto aos nós da A41.
- BMW 118d: traseira refeita (farolins, tampa, para-choques, matrícula e escape) a partir de fotografias da Wikimedia, só vistas. Medidas tiradas a olho.
- Portagens de Gião e Canedo (A32) e de Sandim (A41): Via Verde sem parar e vias de pagamento com barreira. Real, pela fotografia aérea e pelos dados abertos: sítio, cinco vias, sentidos e tamanho da cobertura. Aproximado: alturas, cores, letreiros, cabinas e preço (1 €). Substitui a decisão antiga de não ter cancelas; em provas e fugas ficam abertas.
- Testes novos: `autoestradas`, `autoestrada_a_fundo` e `portagens`. Bateria completa com tudo junto, em Linux, sem placa gráfica e sem as missões: 70 de 71 sem falhas. Falhou `choques`, por acaso como antes (2 de 80 carros batidos subiram demais), e passou nas duas repetições. FPS junto às praças por medir numa placa gráfica a sério.

## Novo na 0.37: Agras, Quintã, Fontenário, Serrão e Marzido
- **O mapa mudou:** é preciso gerá-lo.
- Visto em dois vídeos do dono do projeto, só como referência: cores e pisos de casas, muros de pedra, de blocos e de reboco, linha tracejada no Fontenário e na Quintã, taludes de terra. As imagens dos vídeos não estão no repositório.
- Estimado: alturas e o sítio exato de cada muro (pode falhar uns metros). Faltam dois troços de muro no Fontenário, a casa da entrada da Quinta Dona Aurora, as escadas do Parque das Capelas e as palmeiras.
- Peso, nas mesmas 29 vistas, no mapa completo e sem placa gráfica: igual ao de antes (diferença abaixo de 1 %). **FPS por medir numa placa gráfica.**
- `tools/rua_fontenario.py`, `dados/medidas/vistas_fontenario.json` e muros em `vistas.json`. O gerador só pinta linhas em ruas com 5,4 m ou mais; `linha_estreita` abre a exceção para o Fontenário (5,2 m). Alargar a rua punha o canto de uma casa dentro da faixa.

## Novo na 0.37: Rua da Cruz e estrada da outra ponte da A32
- **O mapa mudou:** é preciso gerá-lo.
- Visto num vídeo do dono do projeto, só como referência: guardas azuis da ponte, passeios, setas da curva, vedações, pavilhão verde, casa velha de pedra, muros de blocos e de betão, cores e pisos de casas. As imagens do vídeo não estão no repositório.
- Estimado: alturas e o sítio exato de cada coisa (pode falhar uns metros). A casa de pedra é uma ruína no vídeo e no jogo está inteira. Faltam a placa de boas-vindas a Canedo e as palmeiras. As casas do lado direito, perto da Rua do Lobel, ficaram como estavam, por não se perceber no vídeo qual é qual.
- Peso, nas mesmas 20 vistas, no mapa completo e sem placa gráfica: até 5 % mais triângulos junto à ponte e 2 % na vista mais pesada. **FPS por medir numa placa gráfica.**
- Testes, em Linux, sem placa gráfica, no mapa completo e já com o limite de FPS por degraus: 34 escolhidos entre os que dependem do mapa e os rápidos, todos passaram. A bateria completa e as missões não foram corridas.

## Novo na 0.37: Rua do Lobel e Rua de Cedofeita
- **O mapa mudou:** é preciso gerá-lo.
- Visto nos vídeos do dono do projeto, só como referência: guardas azuis da ponte sobre a A32, guardas metálicas, taludes, setas, linhas, eucaliptos à beira da estrada, abrigo de autocarro, cores de casas e muros. As imagens dos vídeos não estão no repositório.
- Estimado: alturas e o sítio exato de cada guarda, talude, árvore e mudança de muro (pode falhar uns metros). Junto à curva a seguir à mata, o mapa tem casas dos dois lados onde o vídeo mostra árvores; ficaram como estavam.
- Peso, nas mesmas vistas, no mapa completo e sem placa gráfica: até 5 % mais triângulos na mata nova do que antes desta mudança; a vista mais pesada das duas ruas ficou igual (3,28 milhões). **FPS por medir numa placa gráfica.**
- Testes, em Linux, sem placa gráfica, no mapa completo: 33 escolhidos entre os que dependem do mapa e os rápidos, todos passaram. A bateria completa e as missões não foram corridas.

## Novo na 0.37: Rua da Fonte Fria, Avenida do Padrão e Rua Doutor Ferreira Pinto
- **O mapa mudou:** é preciso gerá-lo.
- Visto nos vídeos do dono do projeto, só como referência: cores, telhas e pisos de casas, muros, redes, postes, palmeiras, ciprestes, setas da curva, passeios, passadeiras, candeeiros de aço e prédios. As imagens dos vídeos não estão no repositório.
- Estimado: alturas e o sítio exato de cada poste, árvore, passadeira e mudança de muro (pode falhar uns metros). Os prédios da Rua Doutor Ferreira Pinto têm a altura certa, mas não as varandas redondas.
- Peso, nas mesmas vistas, em mapa de ensaio e sem placa gráfica: até 1,5 % mais triângulos do que na 0.36 e até 22 chamadas de desenho a mais. **FPS por medir numa placa gráfica.**
- Testes, em Linux, sem placa gráfica, no mapa completo: 32 escolhidos entre os que dependem do mapa e os rápidos, todos passaram. A bateria completa e as missões não foram corridas.

## Novo na 0.36: Rua do Larvão a partir do vídeo
- **O mapa mudou:** é preciso gerá-lo.
- Visto no vídeo do dono do projeto, só como referência: cores e forma das casas, muros, portões, redes, mata, postes, linhas e remendos do alcatrão. As imagens do vídeo não estão no repositório.
- Estimado: alturas, sítio exato de cada poste, árvore e mudança de muro (pode falhar uns metros). O muro em ruína do início está simplificado: sem hera, sem portão verde e sem o recorte do topo.
- Em todo o mapa, nas ruas de casas com menos de 8,6 m, os candeeiros de aço passaram a postes de betão com cabos. Fora da Rua do Larvão o sítio dos postes continua a ser inventado.
- Peso, nas mesmas oito vistas da rua, em mapa de ensaio e sem placa gráfica: de 2 a 18 % mais triângulos do que na 0.35 e 4 a 8 % mais chamadas de desenho. A vista mais pesada passou de 2,63 para 2,67 milhões. **FPS por medir numa placa gráfica.**
- Campo de jogos de Guisande corrigido com o que se vê no Google Maps: o campo fica abaixo do portão e desce-se até lá pelo lado; bancada e balneários no sítio, em amarelo e preto; redes, muros, clareira e portão de trás. Saíram as riscas brancas a dobrar. As alturas são a olho.
- Canedo: o Estádio das Valadas foi refeito, com a bancada coberta azul e amarela, bar e balneários, muros, redes, abrigos e iluminação. O portão está aberto e entra-se de carro até ao relvado. O campo de treinos ao lado tem agora muro de betão, rede alta e a sua entrada.
- Lombas da Rua de São Tiago: 12 a 15 cm, maiores do que as reais, a pedido do dono do projeto. A 50 km/h sentem-se cerca de 70 % mais.
- Lombas mais marcadas (depois da 0.37): 20 a 22 cm no total e forma abaulada. No A 180, a 20 km/h a pancada passa de 0,06 para 0,36 g, a 30 de 0,11 para 0,38 e a 50 de 0,28 para 0,40. `lombas` passa em Linux, sem placa gráfica, com A 180, Corsa, 118d, M2 e a KTM, dos 20 aos 80 km/h, sem estragos. Por experimentar no Windows.
- Placa da Rua de Gassamar, 651: a imagem não está no repositório, por mostrar uma pessoa, e as versões 0.30 a 0.35 feitas a partir dele saíram com a placa só com letras. Para a versão ficar igual à oficial, põe `placa_casas.png` em `jogo/texturas/` antes de exportar.
- Testes, em Linux, sem placa gráfica e sem as missões: 105 de 108 passaram à primeira. `montagem` falhou por o computador estar a correr vários testes ao mesmo tempo e passou sozinho. `canedo` apanhou um muro a tapar a entrada do estádio, que foi corrigido e obrigou a gerar o mapa outra vez. `emendas 5 1 15` tocava no canto do campo de Guisande, e o percurso do teste foi afastado uns 60 cm. No mapa final repetiram-se 34 testes, com esses três, e passaram todos; os outros não foram repetidos. O jogo exportado para Windows abriu em Linux pelo ficheiro de dados, mas **não foi aberto em Windows**.

## Novo na 0.36: soluços ao conduzir
O dono do projeto sentiu soluços constantes no PC dele, com 174 FPS de média. Medido em Linux, sem placa gráfica, a conduzir 60 s com trânsito:
- A imagem ficava à espera da mistura do som, cerca de 5 ms de cada vez e várias vezes por segundo (até 10 ms). Todos os sons do carro eram misturados, mesmo os calados. Agora esses param.
- Os muros e casas da rua seguinte entravam de uma vez: 8 a 21 ms. Agora entram aos bocados, perto de 1,5 ms por imagem, e as árvores também.
- Pior imagem: de 23,7 para 9,5 ms. 99 % das imagens: de 6,6 para 5,0 ms.
- Ritmo do ecrã: num ecrã de 180 Hz ou mais, com sincronização ligada e sem chegar a esse ritmo, o jogo passa para metade ou um terço dele. A conta está testada; o efeito num ecrã a sério **não** foi visto.
- **Por confirmar** no PC do dono do projeto: se os soluços desapareceram. O registo passa a dizer qual foi a pior imagem e porquê.

## Novo na 0.35: desenho mais leve
- Não precisa de gerar o mapa. Mais de metade dos triângulos de cada imagem era desenhada para as sombras do sol, até quatro vezes por objeto. Mudou em `mundo.gd`:
  - as árvores fazem sombra com uma malha simples, cerca de um terço dos triângulos (`_arvore_sombra`); a árvore que se vê é a mesma;
  - o terreno faz sombra com uma malha mais grossa, 25 cm abaixo;
  - alcatrão, terra, paralelo, passeios, relva e água deixam de fazer sombra; marcas e tampas só se desenham até 450 m e lancis até 300 m.
- O sol deixou de ter tamanho (`light_angular_distance` a 0): as sombras usam um filtro mais barato e ficam sem grão. O céu, a neblina e a luz são refeitos umas dez vezes por segundo, e não em todas as imagens.
- **Peso contra a 0.34**, nos dois sentidos da rua, milhões de triângulos e chamadas de desenho (Linux, sem placa gráfica, raio de 1400 m):

| Sítio | Antes | Agora |
|---|---|---|
| Mata da N223, Porto Carvoeiro | 5,97 / 348 e 6,61 / 533 | 3,27 / 296 e 3,30 / 439 |
| Mata da Variante à EN 222 | 6,44 / 531 e 6,46 / 662 | 3,43 / 429 e 3,49 / 558 |
| Canedo | 4,08 / 829 e 3,45 / 717 | 2,50 / 713 e 2,11 / 631 |
| Vila Maior, centro | 2,88 / 1056 e 3,30 / 1189 | 1,97 / 893 e 2,25 / 1013 |
| Avenida do Padrão | 3,35 / 1362 e 2,77 / 936 | 2,51 / 1155 e 1,95 / 817 |
| Gaêta | 3,40 / 651 e 3,73 / 879 | 1,93 / 525 e 2,40 / 800 |
| Guisande | 2,78 / 756 e 1,54 / 268 | 1,82 / 654 e 1,09 / 249 |

- Memória do computador, memória gráfica, tempo a abrir e tempo de montar uma rua: iguais dentro da variação. **FPS por medir numa placa gráfica.**
- Imagens comparadas lado a lado em sete vistas, de manhã, ao meio-dia, ao fim da tarde e de noite: as sombras das copas mudam ligeiramente de recorte, o resto é igual.
- Testes em Linux: 105, todos menos as missões. 104 passaram à primeira; `mota mundo` falhou uma vez (41 de 42 na tecla de repor) e passou nas duas repetições. `engasgos` anda à volta do limite de 20 ms aqui, antes e agora (19,8 a 21,6 ms).
- Teste novo, com ecrã: `desenho`, que conta quanto pesa cada parte da imagem (sombras, casas, chão, árvores, terreno) em sete sítios.

## Novo na 0.35: Travessa do Larvão
- **O mapa mudou:** precisa dos ZIP da 0.35 ou de ser gerado.
- Real, medido na fotografia aérea de 2021: contornos dos telhados, muros, entrada dos carros e largura da travessa. Visto nas fotografias do dono do projeto: a frente da casa 74, a casa térrea, a garagem, a arrecadação, o muro com lanças, o mato e as cores dos vizinhos. O portão 48 e a rede verde em frente seguem a descrição de um vídeo dele.
- Estimado: alturas, medidas dos vãos, as traseiras, o lado norte e parte do lado sul da casa.
- O terreno estava três metros acima da rua neste sítio e foi corrigido.
- Teste novo: `larvao`, que percorre a travessa nos dois sentidos e bate no muro e no portão. Passou em Linux, sem placa gráfica.
- Com tudo junto e no mapa final, em Linux, sem placa gráfica e sem as missões: 106 de 108 testes passaram à primeira. `visitar` falhou no sítio da oficina da Rua de Caracas, que foi mudado uns metros, e `montagem` por o computador estar a correr quatro testes ao mesmo tempo; os dois passaram depois. FPS por medir no PC do dono do projeto.

## Novo na 0.35: lombas, oficinas e bombas de Gião
- Duas lombas em pedra clara na Rua de São Tiago, em Lobão, junto ao 2010 e ao 1764, com 7 a 9 cm. Posição medida na fotografia aérea, altura estimada. Teste: `lombas`.
- A oficina do Alto da Fonte passou para o fim da Rua de Caracas, com nome novo, e há uma oficina nova na Rua Principal, 1575, em Lobão. Contornos medidos na fotografia aérea, alturas estimadas.
- BP de Gião: abastece-se junto às bombas, agora com mangueiras; na antiga lavagem há pneus e jantes.
- Os carros gastam 15% menos combustível.
- Testado em Linux, sem placa gráfica, por isso sem medir FPS.

## Novo na 0.35: rádio, à experiência
- Emissoras de internet em direto no carro. O jogo não traz nem grava som: liga-se à emissora. As emissoras saíram depois da 0.37 (ver no topo).
- Entrou num só commit de junção, para se poder tirar sem mexer no resto. Teste: `radio`, com som gerado, sem internet.
- Por ver: em Windows, com as emissoras a sério.

## Novo na 0.35: matrículas no telemóvel
- Aplicação Matrícula: 1 a 8 letras ou números, com ou sem pontos quando são 6. Grátis, uma por carro, à frente e atrás, e fica gravada. Não precisa de gerar o mapa.
- Não dá na mota, no Estrela GT nem no Estrela Corsa, que não têm chapa no modelo, nem num carro emprestado. A aplicação diz porquê.
- Testado, em Linux, sem placa gráfica: teclado, comando e rato simulados, gravar e carregar, jogos antigos, todos os carros (`missoes matricula`). Visto com imagem no A 180, à frente e atrás, e no telemóvel em 1920x1080 e em 1280x720.

## Novo na 0.34: Guisande
- **O mapa mudou:** precisa dos ZIP da 0.34 ou de ser gerado. O quadrado de 7168 m e o centro ficam onde estavam; Guisande entra por uma faixa colada a sul, de 768 x 256 m.
- Ruas novas: Rua do Viso, Rua do Guisande Futebol Clube e Rua Américo Pinto Santos, esta em terra, à volta do campo. A Rua do Reguengo e a Rua do Senhor do Bomfim ligam à Rua do Viso, que acaba numa barreira no limite do mapa.
- Feito à mão em `tools/guisande.py`: Campo de Jogos "Oliveira e Santos" (campo em terra, muros, portão aberto, bancada, balneários, redes, abrigos e postes de luz) e a Capelinha do Senhor do Bonfim. As casas estão em `dados/medidas/vistas_guisande.json`.
- O GPS leva ao portão pelo alcatrão. A volta em terra faz-se de carro, mas fica fora do GPS e do trânsito, como os outros caminhos de terra.
- Aproximado, feito a olho: alturas, degraus, portas, abrigos, árvores e a altura do campo em relação às ruas. A guarda do pontão da Rua do Viso foi encurtada junto ao entroncamento, porque apertava a curva.
- Dois percursos novos em `emendas`; no de terra não se avalia o GPS.
- As casas de Gaêta e de Porto Carvoeiro que não foram vistas no local têm aspeto sorteado e podem ter mudado de cor ou de muro em relação à 0.33. As ruas e os sítios feitos à mão ficaram iguais.
- **Testes (Linux, sem placa gráfica):** a primeira volta parou a meio, com 50 testes sem falhas; apanhou a capelinha a entrar 90 cm na faixa da Rua do Reguengo, que foi corrigida. No mapa final correram os 72 que faltavam ou dependem do mapa: 71 sem falhas à primeira. `choques` falhou por acaso, como antes (1 de 80 carros batidos), e passou repetido. `emendas` passa nos dois sentidos, sem quedas; a pior pancada em Guisande é de 0,37 g.
- As missões correram: 59 verificações certas e 2 falhas, iguais no mapa e no código da 0.33 (`primeira garagem ganha` e `com as tres cabem todos`). Parece ser o teste, que não conta com o lugar que a moto traz desde a 0.30; fica por acertar.
- **Peso contra a 0.33:** memória ao abrir 512 MB (eram 508 MB); montar uma rua 0,16 ms de mediana (eram 0,13 ms). O tempo de abertura é igual dentro da variação. Falta medir os FPS numa placa gráfica.

## Novo na 0.33: Porto Carvoeiro
- **O mapa mudou:** precisa dos ZIP da 0.33 ou de ser gerado. O quadrado de 7168 m e o centro ficam onde estavam; esta zona entra por duas faixas coladas a norte.
- Do Mosteirô (Rua Professor Sousa Alves e N223, a Rua do Rio Douro) desce-se até ao largo, ao cais e à marina. Também entra a Rua de Carvoeiro, por cima da aldeia.
- Feito à mão em `tools/porto_carvoeiro.py`: largo e ruas em calçada, cais, pontão com passadiços, barcos, capela de São Lourenço, vielas e muros de pedra. As casas da aldeia estão em `dados/medidas/vistas_porto.json`.
- Quem cai ao Douro volta à última rua onde passou. O rio continua pintado no relevo distante.
- Aproximado: medidas do cais e da marina (são mais novos do que os dados abertos e foram feitos a olho), a planta da casa branca do largo, alturas, larguras e barcos. Os últimos 185 m da descida foram baixados para chegar ao nível da água, porque o modelo de relevo deixava o largo uns 6 m alto demais.
- Teste novo `porto` (desce ao cais, dá a volta, sobe e cai ao rio) e mais dois percursos em `emendas`.
- **Testes (Linux, sem placa gráfica, mapa completo da 0.33):** `testar.py completo` deu 92 de 97 à primeira. Dois pontos de visita ficavam em ruas muito inclinadas e o lugar da oficina da Rua da Fontanheira deixou de ser plano (o terreno ao lado do antigo limite passou a ser o real): foram mudados e passaram. `choques` e `montagem` passaram repetidos sozinhos, sem outros testes a correr ao mesmo tempo. As missões não foram corridas neste mapa.
- **Peso contra a 0.32:** abre em 3,2 s (eram 3,6 s); memória 701 a 716 MB (eram 675 a 696 MB); montar uma rua 1,5 ms (igual). Em Vila Maior e Gaêta desenha-se o mesmo. Junto ao antigo limite norte desenha-se cerca de 40% mais (3,2 e 4,3 milhões de triângulos), porque dantes não havia nada para lá. O pior sítio novo é a mata da N223, com 8,1 milhões; o pior medido na 0.32 é a mata da Variante à EN 222, com 7,0. Falta medir os FPS numa placa gráfica.

## Novo na 0.32: Gaêta
- **O mapa mudou:** precisa dos ZIP da 0.32 ou de ser gerado. O quadrado de 7168 m e o centro ficam onde estavam; Gaêta entra por uma faixa colada a poente (ver `tools/faixas.py`).
- Trajeto novo: Tabuaça, Rua Nossa Senhora da Livração, Rua da Castanheira, Agrela de Baixo, Rua da Gaêta. Liga também, pela ponte, à Rua do Monte-Meão e a Vila Maior.
- Feito à mão em `tools/gaeta.py`: casa em castelo da Travessa da Agrela de Baixo, muro comprido em blocos com ameias, ponte de pedra, rio Uíma junto à ponte e moinhos. Casas e muros das ruas em `dados/medidas/vistas_gaeta.json`.
- Aproximado: alturas dos edifícios, larguras das ruas na faixa (não há medidas da fotografia fora do quadrado), a forma do arco da ponte por baixo (não se vê da rua) e a largura e o nível do rio. O rio só tem água perto da ponte.
- Teste novo `emendas`: segue o caminho do GPS nos dois sentidos, a 25 e a 90 km/h.
- **Testado em Linux, sem placa gráfica**, no mapa final: bateria completa sem as missões, 88 de 88 sem falhas. `emendas`: os dois percursos chegam ao fim nos dois sentidos, sem quedas, com o GPS sempre ligado; a pior pancada é de 0,34 g.
- Peso, em relação à 0.30: abre em 3,6 s em vez de 3,2 s e gasta 680 MB em vez de 656 MB (a 0.31 já está incluída). Mais 22 a 30 MB de memória gráfica. Triângulos a olhar para a faixa: 1,34 para 1,84 milhões junto ao castelo e 4,38 para 4,79 milhões na Rua do Monte-Meão; no centro de Vila Maior é igual. FPS por medir numa placa a sério. As missões não foram corridas neste mapa.

## Novo na 0.31: ligação Cavadinhas–Mosteiro, em Sandim
- **Precisa do mapa da 0.31.** Com um mapa anterior falha o teste `ligacao`.
- Os 330 m que faltavam entre a Rua Cavadinhas e a Rua do Mosteiro ficam fora do quadrado do mapa, até 97 m para lá do limite. Entraram numa faixa colada de 256 x 512 m (`tools/faixas.py`). O quadrado não cresceu nem mudou de sítio.
- A Rua do Mosteiro para poente e a Vereda de Mourilhe acabam numa barreira logo a seguir ao cruzamento e não entram no GPS nem no trânsito. A Rua de São Brás continua fechada onde estava.
- Real: traçado, nomes, plantas da maioria das casas e, visto no Street View de agosto de 2020 (só para ver, nada foi copiado), pisos, cores, muros e portões de 12 casas à face da rua. Estimado: larguras, alturas, telhados, árvores, inclinação fina e a planta da casa do nº 333, que faltava nos dados. As casas mais afastadas têm aspeto sorteado. Falta o espigueiro junto ao cruzamento.
- Percorrida com condutor automático nos dois sentidos, a 20 e a 70 km/h: chega ao fim, 0,03 g na emenda, 0,28 g no pior ponto (o cruzamento), sem bater, sem cair e sem o aviso de limite do mapa. O GPS dá 761 m.
- O resto do mapa: as fachadas são iguais em todos os blocos antigos. Mudaram alturas em 0,4 % do terreno (mais de 1 cm), na metade poente, quase tudo nas ruas que acabam no limite poente; junto ao limite chega a 2,4 m. Num ou noutro bloco há um pedaço de muro ou uma árvore a mais ou a menos.
- Bateria completa, em Linux, sem placa gráfica e sem as missões: 77 de 80 à primeira. `choques` e `montagem` passaram na repetição (falham às vezes com o computador ocupado ou por acaso). `mota pista` não contava com faixas no mapa; o teste foi corrigido e passou.
- Antes e depois: na Rua Cavadinhas a olhar para a faixa, 2,70 para 3,63 milhões de triângulos, porque antes não havia lá nada; na Rua do Mosteiro igual. Mais 3 MB de memória gráfica. FPS por medir numa placa gráfica a sério.
- Teste novo: `ligacao`.

## Novo na 0.30: moto
- O mapa não mudou: serve o da 0.28. Os jogos gravados antes abrem na mesma e ganham a moto, com o lugar dela na garagem. Não se compra.
- **Causa da roda a abanar:** o modelo original vinha encostado ao descanso, 3,5° deitado e com o guiador torto; as rodas rodavam em volta de um eixo errado e o piso fugia 4 cm para os lados em cada volta. Agora: menos de 1 mm.
- **Causa da má condução:** a moto usava a suspensão de quatro apoios do carro e a inclinação era só desenhada. Tem agora física própria, com duas rodas, em `mota_fisica.gd`. A dos carros não mudou: os mesmos testes, antes e depois, dão os mesmos números em três carros (as diferenças de centésimos aparecem também entre duas corridas da versão antiga).
- Testado, em Linux, sem placa gráfica, com condutor automático: parada, a 7, 28 e 136 km/h sem tremer; curvas de 14 a 118 km/h, com a inclinação que a física pede; ziguezague, travagem a fundo a direito e em curva, lombas, terra, subida de 30 %, queda de 12 m, cavalinho; três percursos nas ruas; rampa da casa 37 a descer, dar a volta e subir; 164 lançamentos contra muros e casas, de 29 a 101 km/h: ficou sempre de pé e nunca atravessou o chão. Ficou presa num deles, e a tecla R resolveu.
- Com todas as melhorias da oficina montadas também passa a pista e os muros.
- Teclado e comando testados com teclas simuladas, não com um comando verdadeiro. Luzes, painel e câmaras vistos em imagens.
- Testes novos: `mota modelo pista mundo jogo`; `mota filme` guarda imagens de uma volta.
- Bateria completa: 75 testes. Falhou `choques` (1 carro batido em 80, com o A 180, como antes) e `montagem`, por o computador estar ocupado; esse passou na repetição. Outros seis contavam só carros e foram adaptados à moto; num deles havia um erro a sério, ver jantes na garagem com a moto, já corrigido. Repetidos, passaram; de `locais`, só as partes ligadas à lista de carros.
- Custo de desenhar, no mesmo sítio e sem placa gráfica: 1,14 s por imagem com a moto, 1,09 a 1,16 com o Civic e 1,18 com o Leon; 3,30 milhões de triângulos contra 3,07 e 3,25; mais 2 MB de memória de vídeo. Arranque (5 s) e memória (cerca de 660 MB) iguais aos da 0.29.
- Por ver: FPS numa placa gráfica a sério, o som ouvido por uma pessoa e um comando verdadeiro. O desenho dos danos no painel ainda é o de um carro, e o crédito do modelo ainda não está no ecrã Créditos: os dois ficheiros estão a ser mexidos no pedido 7.

## Novo na 0.29: telemóvel e entregas do dealer
- O mapa não mudou: serve o da 0.28. Os jogos gravados antes continuam a abrir.
- Telemóvel (Tab, ou B no comando): ecrã inicial, Dealer, Trabalhos, Missões, Corridas, Locais, VilaGram, Fotografias, Banco, Contactos, Mensagens, Mapa e Câmara. O jogo não para. Parte do código da 0.26.7, com desenho novo.
- Entregas do dealer: rápida, ronda, quente e volta grande. Recolha em quatro sítios fora das casas, um a quatro clientes, GPS, tempo, confiança de 0 a 6 e risco de a GNR aparecer. Personagens inventadas.
- Testado, em Linux, sem placa gráfica: as quatro entregas conduzidas do princípio ao fim pelo condutor automático, com a GNR desligada (nas mais compridas foi reposto na estrada uma ou duas vezes, por não saber fazer algumas manobras); à parte, a encomenda quente com a GNR, apanhado e a fugir a conduzir. Também falhar por tempo, desistir, desistir durante a fuga (a GNR continua atrás), gravar e carregar antes da recolha, a meio e durante a fuga.
- Teclado e comando testados com teclas simuladas, não com um comando verdadeiro. Imagens vistas em 1920x1080, 2560x1440 e numa janela de 1280x720.
- Bateria completa, missões antigas e novas: 86 de 88 à primeira. Falharam `choques` (2 carros em 80, como antes) e `transito 60`, por ficar no limite dos 2,5 m; este passou nas três repetições, e também na 0.28, onde dá 2,5 a 2,6 m.
- Antes e depois, sem desenhar: 1,2 ms por quadro nas duas versões, arranque de 5 segundos nas duas e mais 6 MB de memória (528 para 534). Com o telemóvel aberto não custa mais do que fechado. FPS por medir numa placa gráfica a sério.
- Ficou de fora: mudar a matrícula pelo telemóvel e comprar nos pontos de recolha, que existiam na 0.26.7. A tecla Tab está no LEIA-ME mas ainda não no menu Controlos, porque esse ficheiro está a ser mexido noutro pedido.

## Novo na 0.28: Canedo
- **Precisa do mapa da 0.28.** Com o da 0.27 falha o teste `canedo`.
- Posto da GNR na Rua Principal, novo: edifício, escada, vedação verde, portão aberto, letreiro, bandeira, pátio e quatro carros da GNR parados. É só cenário. O pátio desce a 15 % para qualquer carro conseguir voltar a subir.
- Escola refeita: cores, janelas, claraboias, portões, vedação, campos com linhas e cestos, bancos, abrigo de autocarro ondulado, estacionamento com carros e canteiro. Duas passadeiras novas, vistas na fotografia aérea.
- Capelas da Senhora da Piedade, de Santa Ana, da Senhora das Dores e mortuária, e a igreja de Canedo, refeitas com a forma de cada uma. A de Santa Luzia levou alpendre branco, sineta e muro de suporte com guarda.
- Arredores: seis prédios, 16 casas e 10 muros acertados pelo que se vê na rua, com os largos à frente dos prédios abertos.
- Seis sítios novos na lista do mapa.
- Real, visto no Google Maps e no Street View (só para ver, nada foi copiado): sítios, formas e cores. Aproximado: medidas, alturas, interiores, número de carros e nomes das lojas, que são genéricos.
- Teste novo: `canedo`, que conduz nos dois sentidos à frente de cada sítio e entra e sai do pátio da GNR. Ao virar para a igreja, o condutor de teste roça na berma da rua estreita (estrago de 0,001). Já acontecia no mapa da 0.27.
- Bateria completa no mapa final, em Linux, sem placa gráfica: 71 de 72 à primeira, e as nove partes das missões passaram. Falhou `choques`: em três corridas com o mapa da 0.28 passou uma, e com o da 0.27 falhou nas duas. Os piores casos são batidas a 220 km/h em Sandim e na zona de (1457, 530), longe do que mudou. Fica por corrigir.
- Antes e depois, nas mesmas 13 vistas: até 4 % mais triângulos na maioria, 8 % numa vista da escola e 6 a 10 % junto ao posto da GNR; chamadas de desenho até 4 % na maioria e 16 % na vista da rua junto ao posto; 1 a 3 MB a mais de memória gráfica; a mesma memória do computador; arranque de 4,7 para 5,1 segundos, em média de três vezes. FPS por medir numa placa gráfica a sério.
- Por fazer: o resto das ruas de Canedo ainda tem casas sorteadas.

## Novo na 0.27: autoestradas, sítios de Vila Maior e casa 37
- **Precisa do mapa da 0.27.** O da 0.26 ainda tem as estradas retiradas.
- Autoestradas A32 e A41: separador central, guardas dos dois lados e nos ramos, e 18 placas de pré-aviso e de saída. Saíram 22,3 km de estrada: os troços para lá dos nós de Sandim e de Gião/Louredo, as ruas sem ligação e as pontas que passavam do limite do mapa. Cada ponta acaba numa barreira. Os troços retirados não estão em `estradas.json`, que é o que o GPS, o trânsito, as corridas e as missões leem.
- Onde a autoestrada seguinte foi cortada, o painel é amarelo e diz que está cortada. Foi uma escolha, não existe na realidade.
- Sítios: saíram as Bombas de Vila Maior. O Café Papillon, a Saniluz e o pré foram refeitos, e entraram o Bar dos Costinhas (Gião) e as duas lojas Sieta (Canedo).
- Casa 37 da Rua do Marzido refeita, com rampa e pátio. O carro mais baixo entra, desce, dá a volta em três manobras e sobe sem tocar.
- Real, visto no Google Maps, no Street View e nas fotografias do dono: sítios, formas, cores e letreiros. Aproximado: medidas, alturas, interiores e número de lugares.
- Testes novos: `locais marzido` e `tools/confere_cortes.py`. O teste `autoestradas` passou a medir só a largura que continua onde a estrada estreita.
- Carro raro: com menos estradas havia um dia em 30 sem esta missão. Passou a tentar mais sorteios.
- Bateria completa e missões no mapa final, em Linux, sem placa gráfica: 71 de 73 sem falhas à primeira. Falharam `choques`, por acaso como antes (1 de 80 carros batidos subiu demais), e o dia sem carro raro, em `missoes`. Os dois passaram na repetição, `missoes` só na parte `lista`, que é a que falhou.
- Antes e depois, nas mesmas oito vistas: entre -2% e +6% de triângulos, entre 0% e +8% de chamadas de desenho, 10 a 14 MB a mais de memória gráfica (cerca de 1%), a mesma memória do computador e o mesmo tempo de arranque. FPS por medir numa placa gráfica a sério.

## Novo na 0.26: alterações do colega e DirectX 12
- Alterações do colega: Mini Cooper D e Volkswagen Polo 1.4 TDI, câmara que regressa pelo caminho mais curto e com sensibilidade regulável, armazém de Gião com 12 lugares, casas em Praino e São João, cafés e estádio de Lobão, e mapa gerado de novo.
- Paragens do jogo: o relatório do Windows de 27/12, 16:39 (0.25, em Vulkan) mostra o fio principal à espera dentro do `nvoglv64.dll`, o programa da placa NVIDIA. O jogo guardou, reabriu sozinho em DirectX 12 e correu assim 160 minutos, a 100 FPS de média, sem voltar a parar de vez. O DirectX 12 passa a ser o normal; o Vulkan fica como opção. Em DirectX 12 o jogo usa cerca de 1 GB a mais de memória da placa (2,4 GB, com picos de 3,3), e a primeira abertura demora cerca de um minuto.
- Testes em Linux, sem placa gráfica e sem as missões: 94 acabados, 92 sem falhas. Falharam `choques` com o M2 (2 de 80 carros batidos subiram demais, falha já conhecida às vezes) e `montagem` com quatro testes ao mesmo tempo (8,8 ms para um limite de 8). Não foram repetidos nem acabados os restantes, a pedido do dono do projeto. O pacote final não foi aberto aqui nem em Windows antes da entrega.

## Na 0.26, do colega: tudo junto (caminho de terra, Praino e São João, cafés de Lobão, estádio de Lobão, Mini e Polo)
- Mapa gerado de novo com todas as alterações e 61 de 61 testes sem falhas em Linux, sem placa gráfica e sem as missões. `tabuleiros` passou: a falha antiga no caminho de terra só aparece com os dados do mapa 0.25.
- Precisa dos dados do mapa da 0.26 (ramo `dados-do-mapa`, pasta `0.26`): com os da 0.25 o teste `estadio` e os sítios novos não servem.
- Não experimentado em Windows nem numa placa gráfica a sério.

## Na 0.26, do colega: cafés Oliveira e Praça dos Condes, em Lobão
- Condes: as mesas e cadeiras estavam no ar porque usavam a altura da parede numa rua a subir. Agora cada mesa, banco e porta assenta no chão que tem por baixo. Vãos com granito, três toldos com o nome, mesas altas e calçada até à parede.
- Oliveira: havia um pilar pendurado a meio da entrada. Pilares no murete, degraus até à rua, esplanada fechada dos lados, telhado de duas águas, azulejo castanho e bege, passeio na Rua de São João.
- Aspeto visto no Street View (só para ver) e nas capturas; medidas dos vãos estimadas. Testes rápidos e do mapa sem falhas novas, em Linux, sem placa gráfica. Precisa de gerar o mapa.

## Na 0.26, do colega: estádio de Lobão
- Campo de São Tiago refeito em `tools/estadio_lobao.py`: muros com as faixas azuis e as letras do clube, bancada coberta com cadeiras, bancada do topo sul, bar, balneários, bilheteira, abrigos, quatro postes de luz e marcações de onze e de sete. O portão da Rua do Campo de Futebol está aberto e o carro entra até ao relvado. Está em "Sítios para visitar".
- Medido nas ortofotos: posição e tamanho. Aproximado, por fotografias: alturas, cores e pormenores. Os postes de luz não acendem de noite.
- Teste novo `estadio`: o carro entra pelo portão, vai ao meio do campo e sai. 61 testes em Linux sem placa gráfica, sem as missões: falha só `tabuleiros`, como antes; `montagem` falhou com quatro testes ao mesmo tempo (17 ms) e passou três vezes sozinho (1,6 ms). Junto ao estádio há 4 a 7 % mais triângulos. Não experimentado em Windows nem numa placa gráfica a sério.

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
- **A 0.26 nunca foi aberta em Windows**, nem medida numa RTX 3050 ou 4060.
- Teclado, comando, rato e som, que só foram verificados no código.
- **A sensação de condução e da câmara por uma pessoa**: os números estão certos, o gosto não se mede.
- Dificuldade das provas para uma pessoa e ritmo da progressão ao longo de horas.

## Limitações conhecidas
- Relevo a 30 m: taludes, bermas e pequenas lombas não são fiéis. Na 0.4 as estradas ficaram mais lisas: em média, a cota afasta-se 1,3 m dos dados do relevo (0,55 m na 0.3).
- Semáforos só onde os dados abertos os têm: um cruzamento em Lobão e duas passadeiras na Rua Principal; em Vila Maior não há nenhum registado, e a duração das fases é inventada. Os adversários tocam bastante no jogador em ruas estreitas, e com as ruas mais estreitas e os muros da 0.6 o piloto automático acabou várias corridas com o carro muito danificado.
- Sem peões, polícia, chuva ou volante com force feedback.
- Personalização: as peças e as jantes só mudam o aspeto, não a condução. Os rivais e o trânsito continuam com as de origem. Os vidros são opacos: as películas mudam a cor e o reflexo vistos de fora, não a vista de dentro.
- Nem todas as fachadas, muros, árvores e larguras correspondem à realidade; ver `DECISOES_TECNICAS.md`.

