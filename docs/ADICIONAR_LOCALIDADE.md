# Adicionar uma localidade
Precisas de Python 3.11 ou superior e do Godot 4.8 (com os modelos de exportação).

1. `pip install -r tools/requirements.txt`
2. Dados vetoriais, com margem de 1 a 2 km (oeste sul este norte):
   `python tools/fetch_overture.py -8.55 40.955 -8.415 41.055 dados/overture_NOME`
3. Relevo: GeoTIFF do Copernicus GLO-30 (bucket público `copernicus-dem-30m`) ou, melhor, do LiDAR da DGT, em `dados/relevo/`.
4. Copia `mapas/vila_maior.json`, muda `nome`, `centro_lonlat`, `partida_lonlat`, `dados`, `relevo` e `saida`. Com um modelo de terreno puro (MDT) põe `relevo_inclui_copas` a `false`.
   `tamanho_m` tem de ser múltiplo de 512 (até 8192). `locais_centro_m` só faz falta se os locais feitos à mão não estiverem no centro do mapa. `detalhe_zona` (`[x, z, raio]`) é opcional. Para medir ruas, telhados e árvores na fotografia, vê `tools/fotografia/LEIA-ME.md`.
5. `python tools/build_map.py mapas/NOME.json` (7 x 7 km demora cerca de 11 minutos e usa até 8 GB de memória)
6. Muda `MAPA` em `jogo/codigo/principal.gd`. Escolher o mapa no menu fica para a fase 6.
7. `godot --headless --path jogo --import` e depois
   `godot --headless --path jogo --export-release Windows ../dist/win/VilaMaior.exe`

O construtor só foi usado com Vila Maior. O EPSG:3763 serve Portugal continental.

## Testes
`godot --headless --path jogo --fixed-fps 120 -- --teste=fisica`
`godot --headless --path jogo --fixed-fps 120 -- --teste=rota 120 SEMENTE X Z`

`godot --headless --path jogo --fixed-fps 120 -- --teste=jogo` percorre trabalhos, corridas e gravação. `CARRO=1` antes do comando testa o Estrela GT.

## Plantas e texturas fotográficas
1. `python tools/fetch_polyhaven.py PASTA RES tex:... mod:...`
2. `python tools/build_nature.py PASTA CARTOES` (fotografa as plantas com o Cycles; demora)
3. `python tools/build_vegetation.py CARTOES PASTA jogo` e `python tools/build_photo_textures.py PASTA jogo`

## Juntar um modelo de carro
`python tools/import_car.py modelo.glb tools/carro_estrela.json jogo/carros/NOME/NOME.glb`. Copia primeiro o JSON e indica que peças são roda, travão, volante e interior, e que materiais são pintura, vidro e luzes. Depois cria `dados.json` com a física e junta o carro a `CARROS` em `principal.gd`. Confirma sempre a licença do modelo.

## Texturas e carro
`python tools/build_textures.py jogo PASTA_AMBIENTCG` (Ground037 e Rock023) e `python tools/build_car.py jogo/carros/vale180/vale180.glb`. Os resultados já vêm no projeto.

Percursos usados (semente X Z): 1 · 2 634 552 · 3 1500 270 · 4 -300 -900 · 5 -1500 1200 · 6 -900 -1700 · 7 1700 1500 · 8 700 -1500

`--teste=acessos` vai de Vila Maior aos nós de Sandim e de Gião pelo percurso do GPS e volta.
