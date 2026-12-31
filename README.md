# Real World Drive: Vila Maior

Jogo de condução em mundo aberto para Windows, passado nas ruas reais de Vila Maior, em Santa Maria da Feira. De dia fazes trabalhos, à noite há corridas de rua. É gratuito, em português, e depois de sacado não precisa de internet.

### [⬇ Sacar o jogo](https://github.com/Loldarisu/Vila-Maior-CIty/releases/latest)

Na página que abre, saca o ficheiro ZIP do jogo, o primeiro da lista. Se lá dentro vier outro ZIP, extrai também esse. O botão verde **Code** desta página não traz o jogo.

![Um carro azul numa rua com muros e casas](imagens/carro.jpg)

| | |
|---|---|
| ![Rua com passeio, muros e casas](imagens/rua.jpg) | ![A conduzir numa estrada junto ao campo](imagens/conduzir.jpg) |

## Instalar e jogar

1. Saca o ZIP e extrai-o inteiro para uma pasta. Não abras o jogo de dentro do ZIP.
2. Faz duplo clique em `VilaMaior.exe`. O ficheiro `VilaMaior.pck` tem de ficar ao lado.
3. O programa não está assinado, por isso o Windows pode mostrar um aviso azul. Se quiseres continuar, escolhe **Mais informações** e **Executar mesmo assim**.

Não há instalação. Para remover o jogo, apaga a pasta.

## O que há para fazer

- Mapa de 7 × 7 km (Vila Maior, Sandim, Gião, Lobão, Canedo e Guisande), com faixas até Gaêta e Porto Carvoeiro, com ruas, casas e relevo feitos a partir de dados reais
- Semáforos, rotundas, radares e multas (as multas podem desligar-se)
- Dezoito carros, cada um com o seu som, uma moto de enduro e uma Famel para encontrares no mapa
- Oficinas com pinturas, peças, jantes, melhorias e nitro
- Missões, incluindo uma fuga à GNR e 21 encomendas que abrem as funções das oficinas
- Quatro trabalhos, de dia e à noite: táxi, refeições, encomendas e cartas
- Corridas noturnas das 21:00 às 05:00
- Corridas, circuitos, ralis, eliminações, arranques, taças, contrarrelógios, drift e estacionamento, com medalhas
- Quatro espaços para gravar o jogo

## Requisitos

- Windows de 64 bits
- Placa gráfica dedicada recomendada. Os requisitos mínimos ainda não foram medidos: o jogo está a ser feito a pensar numa RTX 3050 ou RTX 4060 a 1080p
- Cerca de 1,5 GB livres para sacar e extrair
- Teclado e rato ou comando

Se correr lento, escolhe uma qualidade mais baixa em **Definições**. Num portátil, liga o carregador e escolhe a placa gráfica dedicada nas definições de gráficos do Windows.

## Controlos

| Tecla | Ação |
|---|---|
| W A S D ou setas | Acelerar, travar, virar |
| Espaço | Travão de mão |
| Z | Travão de estacionamento; no comando, segura o A com o veículo parado |
| E / Q | Subir / descer mudança |
| G | Caixa automática ou manual |
| C / V | Mudar de câmara / olhar para trás |
| L, vírgula, ponto, H | Luzes, piscas, quatro piscas |
| B / I | Buzina / motor |
| P | Abrir e fechar a capota do Honda S2000, parado ou devagar |
| F | Aceitar trabalho, prova ou serviço. Sem nada para aceitar, deita fumo preto no Golf 3 e no Golf IV |
| M | Mapa |
| R | Repor o carro na estrada |
| K | Controlo de tração |
| N | Nitro, se o carro tiver |
| T / F5 | Avançar a hora / gravar |
| F3 / Esc | Desempenho / menu |

Com comando, os gatilhos aceleram e travam e o analógico esquerdo vira. A lista completa está no `LEIA-ME.txt` que vem com o jogo.

## Estado do jogo

É um protótipo em desenvolvimento. Ainda não há peões, e nem todas as casas, muros e larguras de rua correspondem à realidade.

**Problema conhecido:** em versões anteriores, o jogo ficou parado algumas vezes a conduzir, sempre com o Vulkan. A 0.26 passa a usar o DirectX 12, mas ainda não está provado que isso resolva tudo. Se acontecer, espera uns 15 segundos: o jogo deve guardar e abrir outra vez. Grava com F5 de vez em quando.

Encontraste um erro? [Conta aqui](https://github.com/Loldarisu/Vila-Maior-CIty/issues) o que aconteceu e que placa gráfica tens.

## Código do jogo

O projeto completo está neste repositório, em Godot 4.8. O mapa gerado saca-se à parte, do ramo `dados-do-mapa`.

- Instalar, testar e continuar: [docs/CONTINUAR.md](docs/CONTINUAR.md)
- Regras para contribuir: [CONTRIBUIR.md](CONTRIBUIR.md)
- Para o Claude Code: [CLAUDE.md](CLAUDE.md), lido sozinho ao abrir a pasta

O código está à vista para quem ajuda no projeto, mas ainda não tem uma licença própria. Os modelos, sons e dados têm as suas, em [docs/LICENCAS.md](docs/LICENCAS.md).

## Licenças e créditos

**O jogo é gratuito e só para uso não comercial.** Os modelos dos Mercedes, do Toyota Supra, do Seat Leon e do Volkswagen Polo têm licença CC BY-NC 4.0, por isso não o vendas nem o uses para ganhar dinheiro. É um projeto de fãs, sem ligação às marcas dos carros.

**Mapa:** © colaboradores do [OpenStreetMap](https://www.openstreetmap.org/copyright), via Overture Maps, com edifícios da Microsoft ML Buildings, sob a licença [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Os dados do mapa podem ser [sacados à parte](https://github.com/Loldarisu/Vila-Maior-CIty/tree/dados-do-mapa), no ramo `dados-do-mapa`. Medidas de ruas e telhados: Ortofotos 2021 da Direção-Geral do Território. Moradas: INE, via OpenAddresses (CC BY 4.0). Coberto do solo: ESA WorldCover (CC BY 4.0). Relevo: Copernicus DEM GLO-30, © DLR e.V. 2010-2014 e © Airbus Defence and Space GmbH 2014-2018, fornecido ao abrigo do programa COPERNICUS pela União Europeia e ESA; todos os direitos reservados.

**Modelos e sons com crédito obrigatório,** todos alterados para o jogo:

| Recurso | Autor | Licença |
|---|---|---|
| [Mercedes-Benz A45 AMG 2018](https://sketchfab.com/3d-models/mercedes-benz-a45-amg-2018-9482f251f9c34a6e91d7777db5934cfc) | Lexyc16 | [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/) |
| [2012-2016 Seat Leon (5F)](https://sketchfab.com/3d-models/2012-2016-seat-leon-5f-db2739136a3040e8b888ef2568daf16f) | BloxBloger | [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/) |
| [Nissan Skyline R34 GTR](https://sketchfab.com/3d-models/nissan-skyline-r34-gtr-6835b16977154068a5adb5445cd74ce6) | Blue3D (Blueberry12) | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) |
| [Free Lancia Delta HF Integrale Evo 2](https://sketchfab.com/3d-models/free-lancia-delta-hf-integrale-evo-2-85614131e0dc4613a948472aaa935fc7) | TARANTULA | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) |
| [BMW M2](https://sketchfab.com/3d-models/bmw-m2-394feedd0a0742c595917c7b0f6edcad) | Manuel Contento | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) |
| [1999 Honda S2000 AP1](https://sketchfab.com/3d-models/1999-honda-s2000-ap1-737fd0a261fd4f32b431c838dcc57c0f) | mc010699 | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) |
| [Mini Cooper S](https://sketchfab.com/3d-models/mini-cooper-s-b262744901a04cda823f17289d1a4847) | cenobyte | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) |
| [VW Polo 9N3 Facelift](https://sketchfab.com/3d-models/vw-polo-9n3-facelift-ec5c198cb59445329783559d8bdb3ba1) | Starchy | [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/) |
| [Toyota Supra (A80) 1993](https://sketchfab.com/3d-models/toyota-supra-a80-1993-dd897d7823784bc5893c183c1328e8cb) | Lexyc16 | [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/) |
| [KTM 450 EXC](https://sketchfab.com/3d-models/ktm-450-exc-d4a99a39c0ff48378ba47af8f8b74dea) | Motocross 3D | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) |
| [Som do A180](https://freesound.org/people/Soundholder/sounds/425845/) | Soundholder | [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/) |
| [Som do BMW 118d E87](https://freesound.org/people/Soundholder/sounds/425394/) | Soundholder | [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/) |
| [Som do Golf 3](https://freesound.org/people/Soundholder/sounds/425862/) | Soundholder | [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/) |
| [Som do Leon](https://freesound.org/people/Soundholder/sounds/425397/) | Soundholder | [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/) |
| [Som do A45 AMG](https://freesound.org/people/Soundholder/sounds/425384/) | Soundholder | [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/) |
| [Som do Grande Punto](https://freesound.org/people/dobroide/sounds/17592/) | dobroide | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) |
| [Som do M2](https://freesound.org/people/ikbenraar/sounds/415275/) | ikbenraar | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) |
| [Som da Famel](https://freesound.org/people/JustinBW/sounds/78651/) | JustinBW | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) |

Letra dos ecrãs: Barlow, The Barlow Project Authors ([SIL OFL 1.1](https://openfontlicense.org/)). Feito com o motor [Godot](https://godotengine.org) (MIT). O inventário completo está em [licencas/LICENCAS.md](licencas/LICENCAS.md).
