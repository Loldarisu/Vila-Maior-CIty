# Carros
18 carros e duas motos. O índice é o de `--carro N` nos testes (variável `CARRO`), pela ordem de `CARROS` em `jogo/codigo/garagem.gd`:

| Índice | id | Carro | Preço | Nível |
|---|---|---|---|---|
| 0 | `vale` | Mercedes A180 1.5 dCi | 8000 € | 2 |
| 1 | `clio` | Renault Clio 1.2 16V | 1500 € | 1 |
| 2 | `corsaa` | Opel Corsa 1.2i | 900 € | 1 |
| 3 | `punto` | Fiat Grande Punto 1.3 Multijet | 3800 € | 1 |
| 4 | `serie1` | BMW 118d | 6000 € | 2 |
| 5 | `golf` | Volkswagen Golf IV PD150 | 6500 € | 2 |
| 6 | `leon` | Seat Leon FR 2.0 TDI | 7500 € | 2 |
| 7 | `golf3` | Volkswagen Golf 3 GT TDI | 4200 € | 2 |
| 8 | `s2000` | Honda S2000 | 18500 € | 5 |
| 9 | `a45` | Mercedes A45 AMG | 24000 € | 5 |
| 10 | `m2` | BMW M2 | 27000 € | 6 |
| 11 | `r34` | Nissan Skyline GT-R R34 | 29000 € | 6 |
| 12 | `supra` | Toyota Supra Mk4 | 34000 € | 7 |
| 13 | `lancia` | Lancia Delta Rali | 38000 € | 7 |
| 14 | `canidio` | Honda Civic Canidio | 0 € | 1 |
| 15 | `mini` | Mini Cooper D | 6200 € | 2 |
| 16 | `polo` | Volkswagen Polo 1.4 TDI | 3200 € | 1 |
| 17 | `ktm` | KTM 450 EXC | já é de todos | 1 |
| 18 | `xf17` | Famel XF-17 Super | não se compra: está no cais da Ribeirinha | 1 |
| 19 | `f20` | BMW 118d F20 | 9500 € | 3 |

O Mini sai de `tools/build_mini.py modelo.glb jogo/carros/mini/mini.glb` (o modelo do Sketchfab não está no repositório; as riscas são chapa preta e não mudam com a cor). O Polo sai de `tools/build_polo.py jogo/carros/polo/polo.glb`, sem precisar do modelo.

- **Golf IV, Golf 3 e Grande Punto** são feitos de raiz (`build_golf.py`, `build_golf3.py`, `build_punto.py`) com as ferramentas comuns de `carroca.py`, a olhar para fotografias do dono do projeto que não estão no repositório. O interior encolhe sozinho onde furava a chapa.
- **Supra:** `import_car.py` com `carro_supra.json`; o interior é o do Skyline espelhado para volante à esquerda (`supra()` em `interiores.py`). O modelo original não está no repositório.
- **Carros que saíram na 0.37** (`SAIDOS` em `garagem.gd`): Vale Turbo 4 passa a Golf 3 e Estrela GT a Supra, com melhorias, cor e a diferença de preço; Vale Deriva e Estrela Corsa são pagos de volta com as melhorias. Não reutilizes esses ids.
- **Pintura do Civic:** desde 31/12/2026 pode mudar de cor. `origem` em `garagem.gd` é a pintura branca, laranja e verde (cor -1); noutra cor o carro fica todo dessa cor, porque `Carro.pintar` pinta também os materiais `pintura_*`. Num jogo antigo abre com a de origem.
- **Civic Canidio:** é um EG6 1.6 VTi de 1992 a 1995 (`build_canidio.py`). A frente, o lado e a traseira foram acertados por cima de fotografias da Wikimedia, só vistas; o interior é a olho. Só a pintura é nossa: não voltar a pôr letras nem cores do Canidio no interior. A pintura é recortada na chapa por cima da carroçaria, por isso mudar uma janela não mexe nas faixas. `vtec` em `MOTORES` muda a voz do motor às 5400 rpm. `capa lisa dos pilares`, em `interiores.py`, tapa as emendas do forro.
- **Civic e moto fora da garagem:** `fora` no jogo gravado diz quais dos dois este jogo já não tem. Sem isso voltam sempre, porque são de todos. Quem os tem em `fora` vê-os de graça no stand de Canedo; a moto traz o lugar dela. Teste `canidio`.
- **Capota do S2000** (`capota.gd`, tecla P): o vidro de trás faz parte do material `capota`; aberta, somem `capota` e `vidro` e o interior fica à vista também de fora. Fica gravada no carro. Teste `capota`.
- **Som do Golf IV:** `tools/som_golf.py VIDEO` tira os laços da gravação do dono do projeto, que não está no repositório; inclui o corte de rotações (`limitador_golf`). O corte leva `apertar()`, que baixa os picos para poder tocar mais alto: só subir o ganho não chega, porque o limitador da saída geral corta os picos.
- **Fumo preto:** `"fumo_preto"` em `dados.json`: 1 no Golf 3 (26 bolas), 2 no Golf IV (mais escuro, e começa um pouco antes da linha vermelha; 72 bolas parado e 110 a andar, quando duram 3,4 s e alargam para deixar rasto na estrada; ao parar, `_rasto` mantém essa duração até o que ficou para trás desaparecer). As bolas do Golf IV têm material próprio com `billboard_keep_scale`: sem isso o Godot ignora a escala, e é por isso que as dos pneus e do Golf 3 têm todas 1,1 m; as medidas estão em `_nuvem` (`efeitos.gd`). É um só emissor, parado fora da linha vermelha e em qualidade Baixa. Também sai enquanto a tecla F (X no comando) está carregada, se não houver nada para aceitar ali (`ha_que_aceitar`). Teste `fumo`; imagens: `SEM_3D=1 QUAL=0`, `--fixed-fps 20 -- --teste=fumo fotos PASTA`.

## A moto
- `tools/build_mota.py modelo.bin jogo/carros/ktm/ktm.glb` endireita o modelo do Sketchfab, separa as peças e junta o piloto de `tools/piloto_motocross.py`. O modelo original e os dados do MakeHuman não estão no repositório; o cabeçalho do guião diz onde os ir buscar.
- O original vinha encostado ao descanso, 3,5° deitado e com o guiador virado. Era por isso que as rodas abanavam: rodavam em volta de um eixo que não era o delas. O guião para com erro se uma roda ficar descentrada.
- O piloto tem 11 poses que se somam: `parado`, `guia_*` (guiador), `tronco_*` (para dentro da curva), `frente`, `tras`, `de_pe` e `deitado` (sobre o depósito; `deita` no `dados.json` diz entre que velocidades: 100 a 112 km/h na KTM, 76 a 86 na Famel, que mal passa dos 90). Os cotovelos apontam para baixo (`COTOVELO` e `cot`): virados para fora e para cima pareciam braços partidos. A bacia (`ANCA`) fica atrás o bastante para os braços irem quase esticados, mas se recuar demais as mãos já não chegam ao guiador virado e o guião para com "maos fora dos punhos". O capacete é o do condutor dos carros: o `.glb` da mota só traz o nó `casco`, que diz onde ele fica, e `mota.gd` põe lá a mesma malha. As mãos e os pés estão no mesmo sítio em todas, por isso qualquer mistura fica agarrada à mota. Quem as pesa é `_corpo` em `mota.gd`: três molas simples, sem corpos de física. O que cada pose faz ao capacete está em `cabeca_mexe`, no `dados.json`; os guiões escrevem esses números no fim. O `modelo.bin` que serve de entrada está na pasta do projeto, em `piloto-moto/`. Na primeira pessoa só se veem os braços e as pernas (`membros`).
- `"mota": true` em `dados.json` liga a física própria. `olhos`, `olhar` e `camara` afinam as câmaras. Não leva jantes, peças nem pintura.
- **Famel XF-17 Super:** `tools/build_xf17.py jogo/carros/xf17/xf17.glb` desenha-a toda de raiz, com o piloto de `piloto_motocross.py` em roupa de rua (precisa da pasta do MakeHuman em `MH`). O guião escreve no fim os números que vão para `dados.json`. Tem mais três peças que a KTM não tem: `amortecedor` (encolhe com o braço), `descanso` (só se vê com ela estacionada) e `ponteiro` (o conta-quilómetros é de agulha; `sem_quadrante` apaga o digital).
- **Diferenças de condução por moto**, em `dados.json`, com o valor da KTM quando faltam: `pega` (rotação do arranque), `pes` (empurrão com os pés até aos 2 m/s, em newtons), `caixa_desce`, `trava_motor` e `empina` (velocidade até à qual levanta a roda, em m/s).
- **Som a dois tempos:** `motor2t` em `build_sounds.py`, ligado por `tempos=2`. Com gás explode em todas as voltas; sem gás só uma em cada cinco arde bem, com um estalo seco. `tubo` são as notas fixas do escape e `EQ_XF17` o timbre, acertados por medição contra um vídeo público de uma XF-17. A gravação não está no jogo nem no repositório. `"fumo_azul"` liga o fumo claro.
- **`Garagem.e_mota(id)`** diz se é moto; cada uma traz o seu lugar na garagem.

## Achados
`achados.gd`: carros e motos que não se compram e estão parados num sítio do mapa. Quem lá chega e aceita fica com eles, e o carro em que veio vai para a garagem com a gasolina e os danos que tinha. Precisa de `achado = true` em `CARROS` e de uma linha em `LISTA`; o sítio pode vir do mapa, em `locais_jogo`. Teste `mota achado`; com ecrã, `mota parada` tira imagens.

## Juntar um carro
1. **Licença primeiro.** Confirma a licença, a descrição, a página do autor e os comentários do modelo, e vê se não foi tirado de outro jogo. Foram recusados modelos de Ddiaz Design, Merc_TV, szymonpasterczyk, niev, lsshikoku, DRIVER-FIRE e SidewalkNZ; Max-7215 pede autorização por escrito.
2. Modelo de outra pessoa: `tools/import_car.py modelo.glb tools/carro_X.json jogo/carros/X/X.glb` (copia um `carro_*.json`). De raiz: copia `build_serie1.py` (5 portas) ou `build_canidio.py` ou `build_corsaa.py` (3 portas) e a função do carro em `interiores.py`. Precisam de `bpy`.
3. `dados.json` com a física: copia o de um carro parecido e muda os números, com a fonte em `_fontes`. `terra` dá aderência fora do asfalto, `solta` regula como a traseira se solta.
4. Linha em `CARROS` do `tools/build_pecas.py` e corre-o, para as peças da garagem. Vê imagens de frente, de trás e das pontas das saias: os testes não apanham peças soltas.
5. Linha em `CARROS` de `jogo/codigo/garagem.gd` e no stand certo em `locais.gd`. O segundo carro da lista do stand é o que o teste compra: não pode ser o Clio.
6. Lugares nas garagens (`GARAGENS`) têm de dar para todos os carros.
7. Motor próprio: `MOTORES` em `tools/build_sounds.py` e `python tools/motor.py NOME`, `TIPOS` em `som.gd` e a chave `som` em `dados.json`. O teste `som` falha se dois carros partilharem motor.
8. Limites do carro em `LIM`, em `teste.gd`; `docs/LICENCAS.md`; e `CREDITOS` em `menus.gd` se for de outra pessoa.

## Formato
- Roda: nó `roda/roda_malha`, face de fora em +X, centro na origem; materiais `pneu*` e `jante*`; nó `travao` à parte.
- O jogo só mostra a frente das faces. Frinchas no forro resolvem-se com o avesso da chapa (material `fundo_chapa`). Quadrante transparente quer dizer normais ao contrário.
- Jantes: 9 modelos de `tools/build_jantes.py`, o tamanho mede-se sozinho. Índices de modelos, cores e acabamentos ficam gravados nos jogos: acrescenta só no fim.
- Peças, películas e jantes são só aspeto.
- BMW 118d (`build_serie1.py`): a traseira segue fotografias da Wikimedia do 116d, 118d e 120d, só vistas. Degrau do para-choques a z = .59, matrícula a .38, tampa até .62, uma só ponteira. As matérias `farolim` e `faixa_clara` não acendem; só as `luz_*`. Não chames `refletor` a uma matéria do para-choques: `build_pecas.py` deixa-a à vista e abre um buraco nos para-choques da garagem.
- **Condutor dos carros:** `MH=<makehuman/data> python tools/build_condutor.py jogo/carros/condutor/condutor.glb` senta o piloto da Famel (`piloto_motocross.py`), reduz a malha e faz a imagem da roupa (`condutor_roupa.jpg`; esta e as do capacete, o Godot tira-as do `.glb` ao importar), com 27 ossos sem rotação na pose de base. `condutor.gd` prende-o ao interior e calcula braços, pernas e corpo para o volante de cada carro, a partir de `olhos` e do nó `volante`. Em `dados.json` pode acertar-se com `assento` (bacia: [0, y, z]), `volante_raio`, `alavanca` (sem ela, a mão não sai do volante nas mudanças) e `olhar` (inclinação da câmara de dentro). `malha_membros` vai do cotovelo às mãos e das coxas aos pés, com a manga fechada; `malha_tronco` e `malha_capacete` somem na primeira pessoa: no Leon a parte de cima do braço atravessava a imagem. O capacete é só do condutor e sai de `tools/capacete.py`, desenhado de raiz: `python tools/capacete.py preto ver.png` mostra-o sozinho, e `PINTURA=branco` no `build_condutor.py` faz a versão branca. `condutor_relevo.jpg.import` tem `compress/normal_map=1`, posto à mão. O da Famel fica como estava. Malha e osso não podem ter o mesmo nome, porque o Godot muda o do osso. Num carro novo corre `testar.py condutor` e vê `--teste=condutor fotos ID` e `filme ID 2`. Várias corridas ao mesmo tempo precisam cada uma do seu `XDG_DATA_HOME`, senão baralham a gravação.
- **BMW 118d F20** (`build_f20.py`, cerca de 1 minuto; `SEM=1` salta o habitáculo): é o carro do dono do projeto, medido em duas fotografias dele e seis da Wikimedia. Os mesmos pontos marcados em todas deram a posição das câmaras e a forma da carroçaria, com cerca de 5 mm de erro. As medidas do guião estão na altura de série; `H` é o quanto está rebaixado (38 mm). `obliquo` e `pousa` recortam e pousam peças vistas de um ângulo, para os faróis e farolins que dobram a esquina. `_acha`, `_lado` e `_cima` são próprios: os de `carroca.py` só procuram até aos 2,10 m e este chega aos 2,20. As jantes de origem são as BBS LM de 18 com pneu 225/40; o disco e a pinça ficam mais para dentro do que nos outros carros, porque os raios são fundos. Os anéis dos faróis são `luz_dia`, sempre acesos. O habitáculo é o do `serie1` com o ecrã solto e costuras escuras (`_f20` em `interiores.py`). A matrícula verdadeira não entra em lado nenhum.
- A cor "Cinzento mineral" (índice 13) é a de origem do F20.

## Carros do trânsito e estacionados (a frota)
15 modelos reais em versão leve, todos no mesmo material e em duas imagens: Clio, Punto, Golf, Golf 3, Corsa, Polo, Leon, BMW 118d e F20, Classe A, Mini, Qashqai, Mégane Break, Berlingo e Transit. O código está em `jogo/codigo/frota.gd`, o aspeto em `jogo/shaders/frota.gdshader`.
- **Peso:** cerca de 5000 triângulos mais 4 rodas de 234 até aos 65 m; cerca de 1000 com as rodas incluídas daí para a frente. Estacionado é uma malha só. Bancos e condutor são contas no vidro, não há malha. Teste: `frota`.
- **Vestir um corpo:** `transito.vestir(corpo, n)`: `n` é o número do mapa (3 é carrinha, o resto ligeiros). O modelo, a cor e a matrícula saem do sítio, por isso um carro estacionado é sempre o mesmo. `vestir(corpo, 0, "leon")` escolhe o modelo; `Frota.pintar(corpo, cor)` muda a cor.
- **Cores e frequência:** `CORES` em `frota.gd` (branco, cinzentos e preto são quase oito em cada dez) e `peso` em `tools/frota.json`.
- **Matrículas:** séries com K, W e Y que nunca foram dadas a ninguém. Não pôr matrículas verdadeiras.
- **Luzes:** médios, travão e pisca na própria imagem; `frota_brilho.gdshader` faz o clarão visto de longe, só de noite. A luz no chão continua nos três carros mais próximos.
- **Juntar um modelo** (15 é o máximo sem aumentar a imagem): linha em `tools/frota.json`, `python tools/build_frota.py carro ID modelo.glb PASTA` (cerca de 30 s) para cada carro, `python tools/build_frota.py juntar PASTA jogo/carros/transito` e importar. Precisa de bpy, scikit-image e scipy. Os quatro sem modelo no jogo saem primeiro de `tools/build_frota_novos.py ID saida.glb`.
