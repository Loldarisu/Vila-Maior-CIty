# Jogo: trabalhos, provas, oficinas, menus e sons
Nomes, preços, prémios, falas e percursos são inventados e podem ser afinados. As decisões do dono do projeto estão assinaladas.

## Oficinas, stands e gasolina (`locais.gd`)
Decidido: não se altera o carro no meio da estrada, cada oficina tem a sua especialidade, gasolina só nas bombas ou por reboque quando acaba.
- Vila Maior: pinturas, vistas no carro antes de comprar. Larvão: centralina, nitro, detetor de radares e vidros escuros. Fornos: motor, travões, suspensão. Alto da Fonte: ailerons, para-choques, saias, jantes, pneus. Stands: Canedo (dia a dia) e Gião (desportivos).
- A gasolina gasta 4 vezes mais do que na realidade; o reboque custa 40 € mais 10 €/km, a crédito se faltar dinheiro.
- As posições em `locais_jogo` do `mapa.json` ganham às da tabela de `locais.gd`. `locais lista` diz se um lugar ficou tapado; `locais procura` propõe outros. Vê sempre uma imagem de cima: um lugar livre pode ser um quintal.

## Provas e eventos (`provas.gd`, `eventos.gd`, `copiloto.gd`, `fantasma.gd`)
- Partidas a mais de 25 m dos radares e a mais de 24 m de outras marcas e garagens, senão a tecla F abre a errada.
- Num arranque o percurso continua depois da meta, senão o adversário para em cima dela.
- O tema da noite conta a partir do meio-dia, para não mudar à meia-noite.
- O condutor automático só vai limpo em terra com `RITMO=.68` a `.8`.
- Nas corridas, R procura um sítio sem carros (`_sitio_livre`).

## Missões e GNR (`missoes.gd`, `perseguicao.gd`, `rebocado.gd`)
Em pausa por decisão do dono do projeto. Sete missões; as do Mário das Casas dão a segunda garagem. Do Mário só se usa o nome próprio: nada de telefone, apelido ou empresa. Os carros da GNR têm de nascer separados, travar antes do jogador e voltar à rua se escorregarem.

## Multas (`policia.gd`)
Cinco radares, 30 a 200 €; vermelho, 60 €. Sem multas em provas nem na fuga. Desliga-se em Definições.

## Ecrãs (`menus.gd`, `mapa.gd`, `painel.gd`, `velocimetro.gd`, `minimapa.gd`, `guia.gd`)
- Estilo aprovado: caixas escuras (`Painel.CAIXA`), laranja `Tema.REALCE`, letra Barlow por `Tema.letra()`, botões em cartão (`Cartao`), barras de antes e depois (`FichaCarro`). Mantém-no.
- Pausa suave, pedida: Esc e mapa abrandam o tempo até parar. Suspenso quer dizer `time_scale` 0 e física desligada; o Godot continua a chamar `_physics_process` com dt 0, por isso não dividas por ele. Tempo real em `principal.dt_real`. `parado()` diz se o jogo está mesmo parado. Abre e fecha ecrãs com `_ecra()`.
- O texto dos cartões fica em `.text`: é o que os testes procuram.
- `ecras` confirma que os menus cabem.

## Sons (`som.gd` do carro, `ambiente.gd` da rua)
- `tools/build_sounds.py` gera quase tudo; `tools/extrair_motor.py` tira laços de motor de uma gravação. Os motores são sintetizados, menos o V8, que é uma gravação CC BY 4.0 com crédito obrigatório.
- Derrapar: o dono do projeto pediu "mais arrastar e menos agudo".
- Fontes CC0 usadas em `docs/LICENCAS.md`. Não uses archive.org/details/car-engines: diz CC0, mas são clips sem autor nem origem.
- Falta uma gravação livre de um motor de 4 cilindros. Serve uma gravação própria, de telemóvel.
