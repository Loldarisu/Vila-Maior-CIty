# Medir ruas, telhados, árvores e chão na fotografia aérea
Fonte: serviço WMS público da DGT, Ortofotos 2021, a cores (25 cm por ponto) e em infravermelho (pedido a 50 cm). As imagens não vão no jogo, só as medidas em `dados/medidas/`.
Os guiões servem para qualquer localidade: a zona e o tamanho vêm do ficheiro em `mapas/`. `TRAB` é uma pasta de trabalho, fora do projeto, onde ficam as imagens (cerca de 4 GB para 7 x 7 km).

    LOCAL=mapas/vila_maior.json TRAB=/pasta/de/trabalho python GUIAO.py

Correr por esta ordem, com Python 3 e `tools/requirements.txt` (mais `opencv-python-headless` e `scikit-image`). O primeiro descarrega as imagens que faltarem.

1. `medir.py`: largura, desvio do eixo e dispersão de cada rua, em `ruas.json`.
2. `desvio.py`: quanto cada edifício da fonte está deslocado, em `desvios.json`.
3. `telha.py`: retângulo do telhado junto a cada morada sem edifício, em `telhados.json`.
4. `cores.py`: cor de cada telhado, em `cores.json`.
5. `anexos.py`: telhados de telha sem edifício nem morada, em `anexos.json`.
6. `solo.py`: copas das árvores, piscinas e tipo de chão (relva, terra, pavimento), em `arvores.npz`, `piscinas.json` e `chao.png`.
7. `campos.py`: cor do piso dos campos de jogos, em `campos.json`.
8. `passadeiras.py`: passadeiras pintadas que a fonte não tem, só na zona de detalhe, em `passadeiras.json`. Ver as propostas a olho antes de as usar.
9. `jardins.py`: pátios, relvados, hortas e telhados de anexos nos quintais da zona de detalhe de Vila Maior, em `jardins.json`. Os telhados sem telha (`LISOS`, `ARMAZEM`) foram confirmados a olho. Lido por `tools/jardins.py`.

Depois volta a gerar o mapa com `tools/build_map.py`. Sem estes ficheiros o mapa também se gera, com larguras, casas e árvores estimadas.
