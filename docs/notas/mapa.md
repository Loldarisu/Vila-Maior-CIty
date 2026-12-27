# Mapa
Coordenadas em metros, x para nascente e z para sul, no sistema EPSG:3763. Centro do mapa em (0, 0); **Vila Maior está à volta de x = -1536**. Usa `mundo.tam`, nunca números fixos.

## De onde vem
- Ruas, edifícios, sinais e moradas: Overture (OpenStreetMap, Microsoft, INE), em `dados/overture_grande/`. Os contactos dos estabelecimentos foram retirados.
- Relevo: Copernicus de 30 m, em `dados/relevo/`. Melhor só o LiDAR da DGT.
- Larguras, telhados, cores, árvores e chão: medidos nas Ortofotos 2021 da DGT com `tools/fotografia/` (ler o LEIA-ME de lá). Só as medidas estão no projeto, em `dados/medidas/`.
- Real: traçado, nomes, plantas, moradas, larguras. Estimado: alturas de muitos edifícios, fachadas, muros, tons.

## Código
`tools/build_map.py` chama os outros módulos. `bairros.py` liga os sítios feitos à mão (lista `OUTROS`): `centro`, `bar75`, `quinta`, `capelas`, `retorta`, `desporto`, `moradas`, `canedo`, `inha`, `lobao_centro`, `escolas_canedo`, `giao`, `oficinas`, `eleito`, `santarita`, `mato`. Gerais: `ruas`, `fidelidade`, `natureza`, `equipamentos`, `agua`, `ilhas` (rotundas, ilhas e semáforos, tabela `SITIOS`), `jardins`, `passeios`, `folgas` (tira muros e casas da faixa de rodagem), `ordem` (mantém o aspeto das casas quando entram casas novas), `sitios` (lista do teletransporte).

## Mais uma rua com as casas como são
`dados/medidas/vistas.json`, lido por `tools/vistas.py`. Basta juntar linhas e gerar o mapa:
- `casas`: `[x, z, {cor, mat, pisos, garagem, porta, varanda...}]`, com o ponto dentro da casa.
- `muros`: `[[x, z], [x, z], {tipo, h, cor, topo, ferro}]`, dois pontos na frente da rua. Só entra se houver uma frente de terreno a menos de 5 m dos dois; senão o registo diz "muro sem frente". `nada` tira o muro.
- `novas`, `naves`, `recua`, `passeios`, `sem_mata`: explicados no topo de `vistas.py`.
- Cores e materiais aceites: listas `CORES`, `MAT` e `FERRO` em `vistas.py`. `cimento` e `bordeus` ficam muito escuros à sombra: para cinza claro usa `sujo`, para vermelho `rosa`.

Trabalha uma zona de cada vez e junta várias alterações antes de gerar.

**Feito:** todas as ruas principais e travessas de Vila Maior, quase toda Sandim com casas, Gião, Avenida Eleito Local, Santa Rita, Toqueira, Emigrantes, Fagilde. **Por ver, sem pressa:** Praino, São João, centro de Canedo.

## Cuidados
- Não mudes de sítio a ponta de uma rua sem mover as que lá se ligam: o GPS perde a ligação. Teste: `sitios 1`.
- Identificadores de ruas novas começam por carateres hexadecimais.
- Edifícios novos entram no fim da lista `bld`: o aspeto de cada casa depende do índice.
- `m.RALL.buffer(...)` no mapa inteiro demora segundos: usa `ruas.alarga(m, d)`. Regras que comparam cada árvore com todas as ruas precisam de um `STRtree`.
- O plano das janelas existe em dois sítios que têm de mudar juntos: `casa.gdshader` (`vao`) e `ruas.py` (`tipo_vao`).
- `detalhe.gdshader`: alfa 0,3 é folhagem; metal claro usa 0,4.
- Pátios e relvados são uma imagem lida pelo shader do terreno, não malhas: com malhas o jogo ficava 6 a 8 % mais pesado.
- O trânsito só anda em ruas com largura de 4,8 m ou mais; estacionar precisa de 5,9 m.
- As ilhas ficam fora das faixas, porque os carros do trânsito não chocam com lancis. Teste `ilhas`.
- Semáforos só onde os dados abertos os têm: três sítios, 8 postes. A duração das fases é inventada.
- A Avenida Eleito Local ficou 5 a 13 % mais pesada em triângulos: não lhe juntes muito mais.
- Se as ruas mudarem corre `policia lista` (radares) e `locais lista` (oficinas, stands e bombas): dizem se algum lugar ficou tapado.
- Casas de particulares: no código e no jogo só a morada, nunca nomes.
