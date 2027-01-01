# Jogo: trabalhos, provas, oficinas, menus e sons
Nomes, preços, prémios, falas e percursos são inventados e podem ser afinados. As decisões do dono do projeto estão assinaladas.

## Oficinas, stands e gasolina (`locais.gd`)
Decidido: não se altera o carro no meio da estrada, cada oficina tem a sua especialidade, gasolina só nas bombas ou por reboque quando acaba.
- Vila Maior (Simão) e Lobão (Socipais): pinturas, ailerons, para-choques e saias. Larvão (Tino): centralina, nitro, detetor de radares e vidros escuros. Fornos (Carlos): motor, travões, suspensão. Canedo (Zé MecânicoMunito), ao fundo da Rua de Caracas (identificador `of_fonte`, por ter estado no Alto da Fonte): o mesmo que Larvão e Fornos juntos. Pneus e jantes: Cardoso (`of_giao`, atrás da Helar) e Jaimito (`pj_jaimito`, Rua da Zona Industrial). Nomes dados pelo dono do projeto em 31/12/2026. Stands: Canedo (dia a dia) e Gião (desportivos).
- A gasolina gasta 4 vezes mais do que na realidade; o reboque custa 40 € mais 10 €/km, a crédito se faltar dinheiro.
- As posições em `locais_jogo` do `mapa.json` ganham às da tabela de `locais.gd`. `locais lista` diz se um lugar ficou tapado; `locais procura` propõe outros. Vê sempre uma imagem de cima: um lugar livre pode ser um quintal.

## Horários (`horarios.gd`)
- Único sítio com horas de abertura e com o movimento de pessoas por hora. Luzes, pessoas, cafés e trabalhos leem daqui: `Horarios.aberto(nome, hora)`, `texto`, `luz`, `movimento`. Um sítio novo só precisa de uma palavra em `PALAVRAS` ou de horas próprias em `PROPRIAS`.
- As oficinas, garagens e stands continuam a servir o jogador a qualquer hora. Nos três cafés onde ele se senta, fechado quer dizer fechado.

## Pessoas (`pessoas.gd`, `gente.gd`, `tools/build_gente.py`)
Pedidas pelo dono do projeto em 01/01/2027: rotinas diárias, lojas e cafés com clientes e trabalhadores, ninguém parado sem função.
- Nada é guardado nem escrito no mapa. Cada quadrado de 128 m gera sempre as mesmas pessoas (semente), com casa e agenda do dia; a hora diz onde estão. Só se mexem e desenham as mais próximas: 10, 18, 28 ou 36 conforme a qualidade, e menos nas horas mortas.
- Lojas vêm dos letreiros, casas das moradas. As pessoas entram pelas portas que o mapa já tem (`portas.bin`, feito por `python tools/portas.py`, que `build_map.py` chama no fim); só levam porta nova as paredes sem nenhuma por perto, e uma casa sem entrada é trocada pela vizinha. O caminho da rua até à porta das lojas vem de `entradas.json` (123 de 143 letreiros). **Depois de gerar o mapa, refazê-lo:** `--teste=pessoas lojas 0 3 /tmp/e0.json` (e 1 3, 2 3) e `python tools/juntar_entradas.py /tmp/e*.json`. As lojas que lá faltam procuram-se ao chegar ou ficam sem pessoas. Quantos clientes: `CLIENTES`.
- Uma hora do jogo são dois minutos: a pé fazem-se cerca de 160 m, por isso casa, café e trabalho ficam a menos de 105 m uns dos outros.
- Nas esplanadas onde o jogador se senta fica sempre uma mesa livre. Não têm corpo físico: fogem do carro e são empurradas para fora dele. `a_atravessar` diz ao trânsito quem está na estrada.
- Modelos próprios, feitos por `python tools/build_gente.py` (precisa de numpy, scikit-image e fast-simplification); a animação é toda em `gente.gdshader`, com um desenho por corpo. Material novo entra em `Pessoas.amostras()`.
- Peso medido na nuvem, OpenGL sem placa gráfica, centro de Vila Maior às 8:36 com 16 pessoas: mais 54 mil triângulos (2,7 %) e 18 chamadas de desenho; 0,3 a 0,6 ms de processador por imagem. Três malhas por corpo (até 14 m, até 38 m e daí em diante); a sombra usa sempre a mais leve e acaba aos 60 m. FPS no PC por medir.
- Ver: `--teste=pessoas fotos PASTA Ritual 10.5 2 senta` (com ecrã); contar: `--teste=pessoas conta Docinho`.

## Missões das oficinas (`encomendas.gd`)
Pedidas pelo dono do projeto em 31/12/2026. No início as cinco oficinas com nome só reparam; o resto abre com missões: ir buscar uma peça à loja mais próxima por estrada e trazê-la.
- Missões e falas em `GRUPOS`: Simão e Socipais 4 no total (a 3.ª abre as pinturas e a 4.ª as peças, em `etapas`), Carlos 3, Tino 5, Zé 5. O segundo pedido do dono do projeto (documento de 31/12/2026) substitui o "3 + 4" do primeiro. As de uma oficina não contam para outra e, depois de feitas, não voltam. São escritas uma a uma e saem sempre pela mesma ordem; não as sorteies nem repitas textos.
- Objetivos progressivos (pedidos em 01/01/2027, sem mudar o número de missões): `obj` são bónus de `OBJ` (não bater, a tempo, sem solavancos, sem multas), 1 na primeira missão e mais nas seguintes; falhar um só tira o bónus. `desvio` é uma paragem a mais antes da oficina, noutra loja de peças ou em casa de um cliente. Cada missão paga mais 15 € do que a anterior.
- `fragil`: um embate com a peça no carro (dano a mais que `ESTRAGA`) parte-a e a missão repete-se. `urgente`: menos tempo para a gorjeta.
- `menus.por_local` tira de `faz` o que está fechado, por isso o resto dos menus não sabe das missões. O separador Missões mostra os cadeados. As casas de pneus e as oficinas que só reparam não têm missões.
- Num jogo antigo o carro mantém o que tem montado, mas as oficinas começam fechadas.

## Os quatro trabalhos (`turnos.gd`)
Taxista, refeições (Uber Eats), encomendas (Amazon Prime) e cartas (CTT). Substituem os trabalhos simples, e as missões das oficinas substituem o "levar peças". Podem repetir-se: há sempre um de cada e ao acabar nasce outro. As missões das oficinas são as especiais, feitas uma só vez. Os quatro avisam no telemóvel; as refeições são três pedidos, cada um do seu restaurante quando há outros perto.
- Horas em `HORAS`: táxi a qualquer hora, todos os dias (pedido do dono do projeto), encomendas 09-20 (a hora a que abrem as três lojas, em `horarios.gd`), refeições 19-02 (passa da meia-noite), cartas 08-17. A hora só conta para começar: quem já começou acaba o turno.
- De noite (20:30 às 6:30) o táxi tem outros clientes: `NOITE` em vez de `VIAGENS`. `_troca_clientes` muda o turno oferecido quando o período muda e nunca mexe no que está em curso.
- O táxi parado em casa do Jorge é o W176 do jogo com `taxi.gdshader` (preto, tejadilho verde) e uma lanterna que acende à noite. Não se conduz: o turno faz-se com o carro do jogador, por decisão do dono do projeto.
- O táxi começa em casa do Jorge e as cartas no Ponto CTT. As refeições e as encomendas chegam por mensagem e aceitam-se no telemóvel (página `servico`) ou à porta da loja.
- Cada paragem traz `passo` (objetivo no ecrã), `quem`, `fala`, `tempo` e, se conta como entrega, `fecha`. `Trabalhos.iniciar_trabalho` e `_passo_trabalho` servem os turnos e as missões das oficinas.
- Clientes e pedidos: os primeiros em `turnos.gd`, os outros em `clientes.gd`. `tipo` é o feitio (`Carreira.TIPOS`: com pressa, com calma, frágil, com paragem, viagem longa, exigente) e decide o tempo, o preço e o que o cliente tolera. `meio` é uma paragem pelo caminho; `surpresa` é uma porta que só se descobre ao chegar e não aparece no telemóvel antes. Os habituais (`HABITUAIS`) têm uma história em quatro episódios, cada um uma só vez.
- `vistos` guarda os últimos 16 clientes de cada trabalho, para não se repetirem logo.
- Nas falas `{o}` passa a "o" ou "a" conforme o nome (`HOMENS`). Clientes inventados, só nome próprio.
- Um turno ou missão a meio fica gravado (`curso`). Testes: `turnos` (`textos horarios oficinas trabalhos variedade contas gravar antigo telemovel civic`); imagens com ecrã: `--fixed-fps 60` e `turnos fotos PASTA` (só os ecrãs; com `COM_3D=1` também a rua).
- Lojas e restaurantes em `Locais.LOJAS`; a posição certa vem do mapa (`tools/negocios.py`).

## Dificuldade, avaliação e carreira (`carreira.gd`)
Pedido pelo dono do projeto em 01/01/2027: pagar conforme a dificuldade, bónus, penalizações, estatísticas e uma pequena progressão.
- Cada entrega tem `vale` (euros) e recebe de 1 a 5 estrelas: atraso, embate, condução brusca e multa tiram; mercadoria partida fica com 1 e não se paga. Quem não fica contente diz porquê (`QUEIXA`).
- Bónus no fim: sem riscos 5 %, sempre a horas 5 %, todos com 5 estrelas 10 %, série de bons serviços 3 % por cada um até 15 %. Largar a meio, já com alguém no carro, acaba a série e custa um ponto, sem descer de nível.
- Cinco níveis em cada um dos quatro trabalhos (`PONTOS`): cada um paga mais 4 % e abre clientes novos (`NOVO`). Vê-se em Telemóvel > Trabalhos > A tua carreira.
- Brusco é só na horizontal, e conta em relação ao tempo da viagem (`ABALO`). Foi acertado com `turnos conduzir TIPO`, que faz um turno a conduzir pelo GPS: variáveis `PTS`, `VMAX`, `TRAVA`, `FEITIO` e `ATE`.
- Gravação: `carreira` no trabalho, `vistos` e `historias` em `turnos`. Um jogo antigo começa no nível 1 e um turno antigo a meio acaba-se como cliente normal.
- Testes: `turnos variedade` (24 turnos de cada trabalho em três níveis) e `turnos contas`.

## Provas e eventos (`provas.gd`, `eventos.gd`, `copiloto.gd`, `fantasma.gd`)
- Partidas a mais de 25 m dos radares e a mais de 24 m de outras marcas e garagens, senão a tecla F abre a errada.
- Num arranque o percurso continua depois da meta, senão o adversário para em cima dela.
- O tema da noite conta a partir do meio-dia, para não mudar à meia-noite.
- O condutor automático só vai limpo em terra com `RITMO=.68` a `.8`.
- Nas corridas, R procura um sítio sem carros (`_sitio_livre`).

## Missões e GNR (`missoes.gd`, `perseguicao.gd`, `rebocado.gd`)
Em pausa por decisão do dono do projeto. Sete missões; as do Mário das Casas dão a segunda garagem. Do Mário só se usa o nome próprio: nada de telefone, apelido ou empresa. Os carros da GNR têm de nascer separados, travar antes do jogador e voltar à rua se escorregarem.

## Pausa para café (`esplanada.gd`)
Pedida pelo dono do projeto: sair do carro, entrar a pé na esplanada, sentar, expresso e cigarro. Só pelo momento: sem prémio nem castigo. A pé só até 35 m da esplanada. Há três: Jardim Bar (Canedo), Ritual (Lobão) e Docinho (Vila Maior, ao lado da Lilistore, mesas no separador).
- Um café novo é mais uma entrada em `_sitios()`: placa, mesas e, se houver, piso levantado. Fica ativo o mais perto do carro. O teste `esplanada cafes` confirma que se chega a pé a todas as cadeiras.
- O sítio vem da placa do `mapa.json`; mesas, cadeiras e guarda repetem as medidas de `_jardim` em `tools/canedo.py`, de `exteriores` em `tools/lobao.py` e da esplanada em `tools/locais.py`. Se mudares lá, muda aqui. O Docinho procura a placa pelo nome ou, num mapa antigo, pelo sítio.
- As mesas e a guarda não têm colisão no mapa: são os retângulos `tapos`. O resto vem das colisões do mapa.
- `principal._estado(false)` acaba sempre a pausa, para nenhum salto de sítio deixar a câmara na esplanada.
- A senhora que traz o café (`senhora.gd`, modelo de `tools/build_senhora.py`) foi pedida pelo dono do projeto. É inventada e não tem nome. Sai pela porta de fitas, que é feita em `senhora.gd` e não está no mapa, e anda por pontos fixos entre as cadeiras (`caminho`). Se mudares as mesas, corre o teste.
- No Ritual serve a Graça e no Docinho o Fernando Chivinha (`empregado.gd`, que estende `senhora.gd`; modelos de `tools/build_empregados.py`). Medidas, falas e porta de cada um em `GENTE`. A porta é feita no jogo por cima do vidro do mapa. O caminho procura-se em cada pedido, à volta das mesas e do que estiver estacionado; se não houver, a bebida aparece na mesa como antes.
- Um café novo precisa também de quem sirva: uma entrada em `GENTE` com o mesmo nome do sítio.
- O fino (`fino.gd`, `cerveja.gdshader`, `copo.gdshader`) volta à base de cartão depois de cada gole: pedido do dono do projeto. O shader corta a cerveja por um plano horizontal, por isso ela fica direita com o copo inclinado. A espuma baixa com o tempo e deixa restos no vidro.
- Sentado: F café, E fino, R levanta. Um pedido novo só sai quando a senhora volta a entrar, e ela leva o vazio do mesmo tipo.
- `carro.esvaziar()` esconde o condutor ou o piloto enquanto se anda a pé. `principal.comando` diz se o último aparelho usado foi o comando; `principal.dica()` troca "F para" por "X para".
- Uma tecla nova entra em `_teclas()` (`principal.gd`), nunca lida à parte: assim o telemóvel cala-a quando se escreve e o teste `teclas` vê repetições.
- Sons: `tools/build_cafe.py`, sintetizados, sem pacotes. Teste: `esplanada`; imagens com ecrã: `--teste=esplanada fotos PASTA` e, para a Graça e o Fernando, `fotos_gente PASTA`.

## Bombas
Uma bomba nova é uma linha em `BOMBAS` (`locais.gd`); sem `desenho` conta com a que o mapa já tem. As da Avenida do Eleito Local são `po_eleito`, debaixo da cobertura de `_posto` em `tools/eleito.py`.

## Operação stop (`operacao.gd`, `agente.gd`)
Pedida pelo dono do projeto. Só depois de beber finos: 6 a 35 s de condução, ao acaso. Quem para é abordado por um agente em cuecas (`tools/build_agente.py`), com um palhaço no distintivo; quem não para em 13 s com a GNR perto leva com o dedo do meio. No fim o carro da GNR faz marcha atrás a queimar pneu. Sem multa. O agente é inventado.

## Multas (`policia.gd`)
Cinco radares, 30 a 200 €. Em 31/12/2026 dois mudaram de sítio: Rua do Padrão, em frente à escola, e Rua Principal de Sousanil (N222), no ponto marcado pelo dono do projeto. `_seguida` junta os troços curtos da rua para a placa ficar 110 m antes; vermelho, 60 €. Sem multas em provas nem na fuga. Desliga-se em Definições.

## Telemóvel e entregas do dealer (`telemovel.gd`, `entregas.gd`)
Pedidos pelo dono do projeto. Personagens, alcunhas e falas inventadas; desenho original, sem imagens de fora.
- O telemóvel é desenhado por código, sem escala e com contornos de um píxel do ecrã, para ficar nítido em qualquer resolução. Não lhe ponhas `scale`.
- Aberto, tira as setas e o A do comando das ações de conduzir, e devolve-os ao fechar. A pausa, o mapa e a esplanada fecham-no ou não o deixam abrir (`pode_abrir`).
- Matrícula: guarda-se em `meus[carro].matricula` (`garagem.gd`, que recusa texto estragado) com traços, e escreve-se nas `chapas` de `carro.gd`. A chapa é `chapa.gd`: a imagem vazia vem de `tools/build_matricula.py`, as letras vão por cima e os traços aparecem como pontos. O telemóvel desenha-a com `Chapa.desenhar`. Enquanto se escreve, `_teclas_de_escrever` tira todas as teclas das ações do jogo: uma tecla nova tem de ser uma ação do `InputMap`, senão dispara a meio de uma palavra. Teste: `missoes matricula`; imagens: `missoes matricula_fotos`.
- `entregas.gd` usa o trabalho ativo de `trabalhos.gd` com `t = "dealer"`. O tempo só conta depois da recolha e para durante a fuga. A GNR é a mesma `Perseguicao` das missões; o fim passa por `missoes.fim_fuga`.
- Os quatro pontos de recolha estão em `Entregas.PONTOS`, longe das casas e na rede do GPS. `locais.zonas_livres` tira de lá as árvores. Se o mapa mudar, corre `missoes dealer_lista`.
- A entrega a meio fica gravada. Se gravares durante a fuga, a GNR volta 6 segundos depois de carregar.
- Testes: `missoes dealer_lista`, `dealer_a`, `dealer_b`, `dealer_falhar`, `dealer_gnr`, `dealer_gravar`, `telemovel` e `telemovel_peso`, cada um com `missoes` antes. Imagens, com ecrã: `missoes telemovel_fotos` e `missoes dealer_fotos`.

## Ecrãs (`menus.gd`, `mapa.gd`, `painel.gd`, `velocimetro.gd`, `minimapa.gd`, `guia.gd`)
- Estilo aprovado pelo dono do projeto (30/12/2026), mantém-no: fim de tarde, roxo escuro com degradê cor-de-rosa a laranja (`Tema.REALCE`, `Tema.SOL`, `Tema.NOITE`, `Tema.faixa()`), letra Barlow por `Tema.letra()`, linhas soltas com sinal no menu inicial e na pausa (`Cartao.linha()`), cartões no resto, barras de antes e depois (`FichaCarro`). O ambiente é o do GTA 6; nada de lá é copiado (logótipo, letra, imagens).
- O ecrã de carregamento (`paisagem.gd`) é desenhado por código uma só vez. O quadro da pausa (`ficha_pausa.gd`) só se desenha quando a página muda. Não ponhas desfoques nem animações permanentes nos menus: o jogo não pode ficar mais pesado.
- Pausa suave, pedida: Esc e mapa abrandam o tempo até parar. Suspenso quer dizer `time_scale` 0 e física desligada; o Godot continua a chamar `_physics_process` com dt 0, por isso não dividas por ele. Tempo real em `principal.dt_real`. `parado()` diz se o jogo está mesmo parado. Abre e fecha ecrãs com `_ecra()`.
- O texto dos cartões fica em `.text`: é o que os testes procuram.
- `ecras` confirma que os menus cabem.
- Réguas das definições: `guardar_def()` fica antes do `if f.is_valid(): f.call()`. Depois dele só corria na régua do volume geral, e as outras não ficavam gravadas.

## Sons (`som.gd` do carro, `ambiente.gd` da rua)
- `tools/build_sounds.py` gera quase tudo; `tools/extrair_motor.py` tira laços de motor de uma gravação. Doze motores vêm de gravações do Freesound escolhidas pelo dono do projeto, por `tools/som_gravacoes.py PASTA`: onde a gravação não chega (Golf 3 e Famel só têm ralenti; o VTEC do Canidio) entra o modelo de `build_sounds.py`. Correr `build_sounds.py` ou `motor.py` nesses carros apaga a gravação: volta a correr `som_gravacoes.py`. O freesound.org não aceita robôs: os ficheiros são sacados à mão. Os outros motores são sintetizados, menos o Golf IV e o V8, que é uma gravação CC BY 4.0 com crédito obrigatório.
- Rádio do carro (`radio.gd`), pedido pelo dono do projeto, que o quer fácil de retirar: apaga `radio.gd`, `testes/teste_radio.gd` e `testes/radio_teste.bin`, a linha dele em `Som.preparar`, a função `radio` em `testes/teste.gd` e o nome em `tools/testar.py`. Só toca MP3. Acerta o volume de cada emissora (`NIVEL`) e baixa o motor e a rua com um amplificador nos canais deles (`BAIXA`) enquanto toca. Lê e descodifica num fio à parte; quem toca é o fio principal. O `HTTPClient` do Godot não serve: dá por vazias as respostas sem "Connection: close". Testes: `radio` (sem internet) e `radio real` (com internet).
- Derrapar: o dono do projeto pediu "mais arrastar e menos agudo".
- Fontes CC0 usadas em `docs/LICENCAS.md`. Não uses archive.org/details/car-engines: diz CC0, mas são clips sem autor nem origem.
- Portagens (`portagens.gd`): `medir` corre antes de a rede de ruas ser feita (descobre as vias e baixa-lhes o limite para o GPS); `preparar` constrói; `passo` trata de barreiras, pagamento e multa. O trânsito para com `distancia`. Depois de começar a pagar, mexer um pouco o carro não recomeça a contagem. Teste: `portagens` (`lista`, `verde`, `paga`, `fura`, `isento`, `transito`).
