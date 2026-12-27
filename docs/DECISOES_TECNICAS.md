# Decisões técnicas (fases 1 e 2)

## Motor
| Opção | A favor | Contra neste projeto |
|---|---|---|
| **Godot 4.8 (escolhido)** | Licença MIT, sem custos; Vulkan/D3D12; física Jolt; projeto em texto; compila, testa e exporta para Windows de forma automática no ambiente de desenvolvimento | Sem equivalente ao Nanite e ao Lumen; teto gráfico mais baixo do que o Unreal |
| Unreal Engine 5 | Melhor teto gráfico, Chaos Vehicles, World Partition | Editor muito pesado, sem GPU nem Windows no ambiente de desenvolvimento: não conseguiria compilar nem testar o que entrego (avaliado pelos requisitos, não experimentado) |
| Unity 6 | Maduro, HDRP | Exige conta e ativação de licença; o mesmo problema de ambiente |
| Cesium | Globo inteiro em fluxo | É uma camada de dados, não um motor; os dados 3D da Google não podem ser guardados nem usados offline |
| Blender | Excelente para modelos | Não é motor de jogo; é usado aqui para gerar o carro |

O mapa e o carro são gerados por scripts em formatos simples. Se um dia compensar mudar para o Unreal, o importador geográfico mantém-se.

## Fontes geográficas
| Fonte | Conteúdo | Resolução | Licença e custo | Uso |
|---|---|---|---|---|
| Overture Maps 2026-12-16 (inclui OpenStreetMap e Microsoft ML Buildings) | Estradas, edifícios, uso do solo, sinais, paragens, moradas | Vetorial | ODbL e outras abertas, grátis | **Base do mapa** |
| Copernicus DEM GLO-30 | Relevo (superfície, inclui copas) | 30 m | Grátis com atribuição | **Relevo atual** |
| LiDAR da DGT | Relevo e superfície | 50 cm e 2 m | Grátis, exige registo pessoal; licença por confirmar | **Próximo passo recomendado** |
| Google Maps / Street View / 3D Tiles | Malha fotográfica | Muito alta | Os termos proíbem guardar, extrair e usar offline | Não usado |

## O que é real e o que é reconstruído
**Real:** traçado, nomes e classe das estradas, planta dos edifícios, altura de cerca de 40 % deles, 111 paragens, 30 passadeiras, 32 sinais de STOP e cedência, 218 postes, 57 comércios, 4,6 km de muros, manchas de floresta e campos, relevo a 30 m.

**Estimado ou procedural:** altura dos restantes edifícios, fachadas, cores e telhados, larguras das estradas sem dados, 235,4 km de muros, passeios, candeeiros, cada árvore, marcas e desgaste do pavimento, desenho das igrejas. As matrículas ficam em branco.

## Arquitetura
- Coordenadas EPSG:3763 (a mesma do LiDAR da DGT), 7168 × 7168 m (4096 × 4096 m até à 0.9), blocos de 256 m carregados em segundo plano.
- `tools/`: descarregar dados, construir mapa, texturas e carro. `mapas/*.json`: um ficheiro por localidade.
- `jogo/codigo/`: `mundo` (mapa e vegetação), `carro` (física), `principal` (menu, câmaras, luz), `mostrador`, `minimapa`, `som`.
- Cada carro é uma pasta com um modelo `.glb` e um `dados.json`: um carro novo não exige alterar a física.
- `mapa.json` já traz moradas e pontos de interesse para os trabalhos da fase 4, e `estradas.json` traz o grafo de ruas para percursos, trânsito e corridas.

## Física
Suspensão independente por roda, pneus com aderência combinada, caixa de 6, embraiagem, ABS, controlo de tração e estabilidade, consumo, danos e 7 superfícies. 120 cálculos por segundo, com 4 subpassos nos pneus.

## Carro
"Vale 180": modelo próprio, sem marca nem logótipos, com as proporções e os números aproximados de um compacto de 122 cv de 2013. O nome e o desenho da Mercedes exigiriam licença.

## Versão 0.2
- **Relevo**: os dois ficheiros do Copernicus eram interpolados em separado e ficava um fosso no paralelo 41° N, a atravessar o mapa. Passaram a ser unidos antes da interpolação.
- **Vegetação**: plantas reais digitalizadas, fotografadas em cartões; ao longe, imagens da árvore completa.
- **Reflexos**: uma sonda acompanha o carro e atualiza uma face por fotograma, só na qualidade Alta ou Ultra.
- **Trabalhos e corridas**: os pontos de recolha usam comércio e moradas reais; percursos por A* na rede de estradas. Os adversários seguem o percurso com velocidade limitada pelas curvas; não têm a física completa do jogador e não se desviam dele.
- **Mapa**: desenhado de raiz a partir dos dados do jogo.

## Versão 0.3
- **Física**: molas mais macias com pré-carga, atraso do turbo, travões que aquecem, travão de mão que desembraia, limite de viragem conforme a velocidade e a aderência, assistência ao drift e contra o pião em três níveis. Cada carro muda só os números que o distinguem (`garagem.gd`).
- **Trânsito** (`transito.gd`, `carro_ia.gd`): distância de segurança pelo modelo IDM, prioridade à direita, ultrapassagem de carros parados e desempate de bloqueios. Os carros seguem o percurso por cinemática e só passam à física quando são embatidos: cerca de 0,05 ms por passo com 20 carros.
- **Adversários** (`rival.gd`): usam a mesma base e agora desviam-se e ultrapassam.
- **Provas** (`provas.gd`): um só ficheiro para os seis tipos, com percursos escolhidos a partir das ruas existentes.
- **Efeitos** (`efeitos.gd`): marcas de pneu num único MultiMesh reciclado, 4 emissores de fumo, mossas calculadas noutra thread.
- **Câmara** (`camara.gd`): molas criticamente amortecidas, em vez de interpolação simples.

## Versão 0.4 (condução)
- Controlo de tração contínuo: calcula o que os pneus aguentam e dá só essa força, filtrada, em vez de cortar e voltar a dar. O ESC reduz o gás de forma gradual.
- Caixa: a relação passa de uma mudança para a outra em cerca de 0,2 s com 85% da força; histerese no pedal e tempo mínimo em cada mudança.
- Suspensão: chão lido como média de cinco pontos ao longo da marcha, amortecedor digressivo, batente que absorve, e uma força para baixo quando o carro fica leve. É um apoio de jogo, não física real.
- Relevo das estradas (`build_map.py`): a inclinação continua de um troço para o seguinte, cada cruzamento é um plano comum às suas ruas, e um alisamento curto limpa o resto. Antes, cada cruzamento em ladeira era um patamar que fazia o carro saltar. Os blocos do mapa foram gerados de novo.
- Queimar pneu: acelerador e travão juntos com o carro parado. O eixo sem motor segura o carro e a borracha quente agarra menos. Ao largar o travão, o controlo de tração fica suspenso 2,6 s.
- Controlo de tração desligado (tecla K): sem TC nem ESC, com menos ajuda no contrabrecar; na tração integral vai mais força para trás.
- Carregamento: colisões e árvores preparadas fora do fio principal e montadas em três fases.
- Procurou-se código de terceiros para a física. Não foi incluído nenhum: seguiram-se só princípios gerais de projetos e manuais públicos.

## Versão 0.5 (conjunta)
- Junta a condução da 0.4 com os edifícios, ruas e sinais novos (`tools/ruas.py`, `casa.gdshader`) e os sons novos (`som.gd`, `ambiente.gd`, `tools/build_sounds.py`).
- O relevo e a rede de estradas são os da 0.4, byte a byte: a condução não muda.
- Os pormenores das ruas só se desenham até 300 m e são preparados fora do fio principal.

## Casas em falta, larguras e muros (`tools/fidelidade.py`)
- **Causa das casas em falta:** a fonte aberta de edifícios tem um buraco sobre o centro de Vila Maior e partes de Lobão e Canedo. As moradas oficiais do INE (CC BY 4.0) cobrem essas zonas.
- **Solução:** cada morada a mais de 5 m de qualquer edifício recebe uma casa. O sítio é real; a planta é copiada de uma casa verdadeira próxima, com recuo parecido em relação à rua. Altura, forma e anexos são estimados. Uma morada pode ser de um terreno sem casa, ou de uma casa já demolida. Contagem em `estatisticas.json`.
- **Larguras:** só 2 dos 1334 troços têm largura medida. Antes, cada classe tinha uma largura única. Agora usa-se o número da estrada (EN, ER, EM), o tipo no nome (Avenida, Travessa, Viela...) e a distância real entre fachadas. Continuam estimadas. Para voltar ao antigo: `"larguras_estimadas": false` no ficheiro do mapa.
- **Avenidas com duas faixas:** o arredondamento das esquinas tapava o separador central; agora fica aberto e com lancil.
- **Muros:** à volta do terreno provável de cada casa, com portões para a rua. Posição, altura e material são estimados; os reais do OpenStreetMap mantêm-se.
- **Para ter medidas reais:** LiDAR da DGT (CC BY 4.0, registo grátis em cdd.dgterritorio.gov.pt), com casas, muros e bermas a 30 cm.

## Medidas tiradas das fotografias aéreas (`tools/fotografia/`, `dados/medidas/`)
- **Fonte:** Ortofotos 2021 da DGT, 25 cm por ponto. Substitui as estimativas da secção "Casas em falta, larguras e muros" sempre que há medida.
- **Larguras e eixos:** 104,8 km de ruas têm largura medida. O eixo do OpenStreetMap foi deslocado para o meio da faixa (0,6 m em média, até 2,4 m).
- **Casas que já existiam:** a fonte de edifícios está desviada, até cerca de 7 m do lado de Lobão. Cada edifício foi deslocado até coincidir com as bordas do telhado na fotografia, com apoio dos 40 vizinhos.
- **Casas em falta:** 830 têm agora o retângulo do telhado medido. Um retângulo pode apanhar um pouco do quintal; não é a planta exata. Só 11 ficaram estimadas. 14 moradas não têm casa na fotografia e ficaram vazias. Foram ainda medidos 88 anexos sem morada.
- **Cor dos telhados:** 4573 casas têm a cor mediana do telhado na fotografia; o shader `simples` (`cor_real`) tira o brilho do sol.
- **Continua estimado:** muros (posição, altura e material), alturas da maior parte das casas e fachadas. Ruas tapadas por árvores ou sombra mantêm a largura estimada.
- **Casas junto à rua:** `_via` impede que o retângulo do telhado volte a ocupar a faixa depois do recorte.

## Locais feitos à mão (`tools/locais.py`, `"locais_a_mao": true`)
- **Avenida da Igreja, Vila Maior:** rua em paralelos com lomba de 13 cm à entrada (feita no relevo, por isso sente-se no carro), separador com árvores, esplanada, adro, praceta e degraus de relva, prédio do café e da loja.
- **Casa na Rua do Marzido, junto à Travessa do Ribeiro:** alpendre de arcos, portão de ripas, muros, pátio e palmeiras.
- **Medido na ortofoto da DGT:** posição e tamanho de edifícios, ruas, muros e árvores. **Aproximado, modelado de raiz:** alturas, janelas, portas, cores das fachadas, espécie das árvores e altura da lomba. Não há texturas nem medidas tiradas do Google.
- **No jogo:** árvores de tipo 12 têm folha roxa (tipo 2 com cor); uma loja pode trazer o texto (`tx`) e a cor (`cor`) da placa no `mapa.json`.

## Mapa de 7 x 7 km e detalhe em Vila Maior (depois da 0.9)
- **Centro do mapa:** 1536 m a nascente do centro antigo, para apanhar a Inha até à foz, além de Sandim (A41) e Gião (A32). As posições mudaram todas: `principal.gd` converte os jogos gravados até à 0.9 (`ORIGEM_08`), e os locais feitos à mão usam `locais_centro_m`.
- **Trabalhos e provas** começam a menos de 2,2 km da partida; as entregas podem ir mais longe (`na_zona` em mundo.gd).
- **Água** (`tools/agua.py`): contorno real do Rio Inha e da albufeira de Crestuma-Lever (OpenStreetMap). Nível lido no modelo de relevo e profundidade estimada. As margens são um talude estimado.
- **Ao longe:** o relevo distante aparece também dentro do mapa, para lá dos blocos carregados.
- **Área:** apanha o nó de Sandim (A41, cerca de -2786 -2200), o nó de Gião (A32, cerca de 164 2200), a ligação entre as duas autoestradas e a Inha (cerca de 2866 -1170). O lado pode ser qualquer múltiplo de 512 m.
- **Zona de detalhe:** `detalhe_zona` no ficheiro da localidade é `[x, z, raio]`. Fora dela as casas não têm peitoris, algerozes nem varandas, e os muros não têm capeamento. As posições e medidas são iguais em todo o mapa.
- **Árvores (`tools/natureza.py`):** a posição e o tamanho das copas vêm das ortofotos a cores e infravermelho. A espécie e a altura são estimadas. Na mata cerrada, onde as copas não se separam, o resto é preenchido.
- **Chão:** relva, terra e pavimento vêm da mesma fotografia, com 2 m por ponto. O azul do `coberto.png` passou a significar 0 vegetação, 0,5 terra e 1 pavimento.
- **Piscinas:** posição e retângulo medidos; numa amostra de 60 recortes, 1 não era piscina. A borda e a profundidade são estimadas.
- **Vila Maior (`tools/equipamentos.py`):** Campo do Padrão com as linhas, balizas e postes nos sítios da fotografia; cemitério com os muros reais e campas de posição estimada, sem nomes; parque infantil; portal da igreja, estimado; 11 passadeiras vistas na fotografia e confirmadas a olho.
- **Letreiros:** nome público do estabelecimento (Overture Maps). A placa fica na casa mais próxima do ponto, que pode não ser a exata.
- **Portagens:** a cobertura está no sítio real, sem cabinas nem cancelas para não travar o jogo.
