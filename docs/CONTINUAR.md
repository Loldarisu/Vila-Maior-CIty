# Continuar o projeto
Guia para quem pega no projeto, com ou sem Claude. Versão descrita: **0.25** (27/12/2026).

## 1. O que instalar
| Programa | Versão | Para quê | Obrigatório |
|---|---|---|---|
| Git | qualquer recente | clonar e enviar alterações | sim |
| Godot | **4.8 estável, versão normal** (não a .NET), godotengine.org ou github.com/godotengine/godot/releases/tag/4.8-stable | abrir, testar e exportar | sim |
| Modelos de exportação do Godot | **4.8, iguais à versão do Godot** | fazer o `.exe` | só para fazer uma versão |
| Python | **3.13** (o usado). Para testar basta 3.9 ou superior, mas o `bpy` só existe para a 3.13 | `tools/testar.py`, `tools/fazer_versao.py` e gerar o mapa | sim |
| `tools/requirements.txt` | os dessa lista | gerar o mapa | só para mexer no mapa |
| `tools/requirements-carros.txt` | traz o Blender como pacote (`bpy`, 430 MB) | construir ou converter carros, jantes e peças | só para carros |
| `tools/requirements-fotografia.txt` | os dessa lista | medir a fotografia aérea (`tools/fotografia/`) | só nesse caso |
| ffmpeg | recente | refazer sons | só para sons |

O Godot tem de responder a `godot --version` com `4.8.stable`. Se não estiver no PATH, põe o caminho completo na variável `GODOT`; os dois guiões de Python leem-na.

Modelos de exportação: no Godot, **Editor > Gerir modelos de exportação > Transferir**. Sem janela, saca `Godot_v4.8-stable_export_templates.tpz` (1,3 GB, é um ZIP) e põe o conteúdo de `templates/` em `%APPDATA%\Godot\export_templates\4.8.stable` (Windows) ou `~/.local/share/godot/export_templates/4.8.stable` (Linux).

Pacotes de Python, num ambiente à parte:

    python -m venv .venv
    .venv\Scripts\activate          (Linux: source .venv/bin/activate)
    pip install -r tools/requirements.txt

### Skills do Claude
Já vêm em `.claude/skills/` e o Claude Code encontra-as sozinho quando é aberto na pasta do projeto. Não há nada a instalar.
- `game-development`: princípios gerais de jogos. Origem em `skills-lock.json` (MIT).
- `godot-gameplay-systems`, `godot-game-ui-designer`, `godot-aaa-graphics-builder`, `godot-debug-profiler`, `godot-qa-release`: Godot (MIT, `LICENSE-godot-ai-skills`). Foram escritas para o Godot 4.6; o projeto usa o 4.8. Onde não concordarem, valem a documentação do 4.8 e este guia.

Não são precisos conectores, chaves nem contas pagas.

### Computador
- Jogar e testar com imagem: placa gráfica dedicada (alvo: RTX 3050 a 1080p).
- Testes sem ecrã: qualquer PC com 8 GB de memória.
- Gerar o mapa: 16 GB de memória (usa 8 a 10) e cerca de 15 minutos.
- Disco: cerca de 2 GB para o projeto com o mapa e as texturas preparadas.

## 2. Pôr a funcionar
1. `git clone https://github.com/Loldarisu/Vila-Maior-CIty.git`
2. **Sacar o mapa.** São mais de 300 MB que mudam inteiros em cada versão, por isso estão noutro ramo:

       git clone --depth 1 -b dados-do-mapa https://github.com/Loldarisu/Vila-Maior-CIty.git dados-do-mapa

   Extrai todos os ZIP da pasta `0.25` para `jogo/mapas/`. Tem de ficar `jogo/mapas/vila_maior/mapa.json`. Os `.png.import` que já lá estão ficam como estão. O mapa tem de ser o da mesma versão do código. Em vez de o sacar podes gerá-lo (ponto 6).
3. `godot --headless --path jogo --import`. A primeira vez demora até alguns minutos.
4. `python tools/testar.py`. Têm de passar todos.
5. Para jogar: abre `jogo/project.godot` no Godot e carrega em F5, ou `godot --path jogo`.

**O que falta de propósito:** `jogo/texturas/placa_casas.png`, a placa da Rua de Gassamar 651 com a fotografia de uma pessoa. Foi autorizada só para o jogo. Sem ela a placa aparece só com letras e tudo o resto funciona. Quem publica a versão oficial tem o ficheiro; não o acrescentes ao repositório.

## 3. Onde está o quê
- `jogo/codigo/`: o jogo, em GDScript. `principal.gd` liga tudo; `mundo.gd` carrega o mapa; `carro.gd` é a física; `transito.gd`, `carro_ia.gd` e `rival.gd` os outros carros; `garagem.gd` a lista de carros e melhorias; `locais.gd` oficinas, stands e bombas; `trabalhos.gd`, `provas.gd`, `eventos.gd` e `missoes.gd` o que há para fazer; `menus.gd`, `mapa.gd` e `painel.gd` os ecrãs.
- `jogo/carros/NOME/`: modelo `.glb`, peças e `dados.json` com a física.
- `jogo/testes/`: testes automáticos. Cada `func` de `teste.gd` é um teste.
- `tools/`: Python que gera o mapa, os carros e os sons. `dados/`: dados de origem do mapa. `mapas/vila_maior.json`: a configuração.
- `docs/`: `TESTES_E_LIMITACOES.md` (o que mudou e o que foi testado em cada versão), `DECISOES_TECNICAS.md`, `LICENCAS.md`, `ADICIONAR_LOCALIDADE.md` e `notas/`.

O código tem linhas compridas e poucos comentários, em português. Segue o estilo do ficheiro.

## 4. Ponto de situação
A 0.25 trouxe o Honda Civic Canidio, que passou a ser o carro com que se começa. A 0.24 trouxe a garagem, os stands, o mapa com filtros, os menus e as definições no estilo novo, e menos perda de força com o carro batido. A 0.23 trouxe o ecrã de condução novo, a pausa suave e o nitro mais forte. O mapa é o da 0.22. Nada ficou a meio no código.

**Testado:** em Linux, sem placa gráfica. **Por ver:** a 0.23, a 0.24 e a 0.25 ainda não foram vistas a correr num PC com Windows. A 0.22 foi jogada cerca de 40 minutos numa RTX 3050, sem bloqueios, a 107 FPS de média. Os testes das missões não correm desde a 0.22; os valores esperados foram acertados para o carro inicial novo, mas por confirmar.

**À espera da opinião do dono do projeto:** os ecrãs novos de garagem, mapa e menus, o som de cada carro, e as casas e ruas das versões 0.21 e 0.22.

**Atenção:** há 17 carros para 17 lugares nas garagens. O próximo carro precisa de mais um lugar.

### Erros conhecidos
- **Imagem parada a conduzir, com o som a continuar.** Aconteceu algumas vezes entre a 0.10 e a 0.15, em placas NVIDIA com Vulkan. A causa não está provada. O jogo guarda e reabre sozinho ao fim de uns 15 segundos. Ver `notas/conducao.md` antes de mexer em malhas, materiais ou tarefas paralelas.
- `tabuleiros` falha (o guião escreve JA ERA): 2 pontos sem piso no caminho de terra em (306, -1910), desde a 0.12.
- `choques`: a 220 km/h, 1 ou 2 carros batidos em 80 sobem demais. Visto num dos sítios: é uma encosta a descer.
- Carros do trânsito tocam-se às vezes em cruzamentos apertados.
- Melhorias que dependem de uma placa gráfica a sério (FPS, fluidez da pausa) estão por medir.

## 5. O que o dono do projeto quer
**Ordem de prioridades do jogo:** fidelidade do mapa, gráficos, condução, desempenho, trabalhos e economia, corridas noturnas, personalização, expansão do mapa, extras.

**Agora:** jogabilidade e qualidade do mapa. Trânsito, pessoas na rua e missões ficam para o fim: nesses só se corrigem erros que estraguem o jogo. **Não gastes tempo a testar missões** até ele voltar a elas.

**Já decidido, não voltes a propor:**
- O mapa fica com 7 x 7 km. Melhora-se Vila Maior; Canedo fica com pouco detalhe.
- Sem chuva nem nevoeiro.
- O jogo não fica mais pesado.
- Caminhos sem nome que não existem na realidade foram retirados; não os voltes a pôr.
- Alcatrão gasto só nas ruas rurais (Retorta); as principais têm alcatrão normal; a reta de Gião é em alcatrão.
- Mudar o carro só nas oficinas e stands, gasolina só nas bombas ou por reboque.
- Se ele pedir um sítio, ele existe no mapa: procura-o e só diz se não o encontrares.
- Letreiros de oficinas e stands genéricos, sem marcas nem contactos.
- O jogo não pode ser vendido: os modelos do Mercedes W176 e do Seat Leon são CC BY-NC.

**Forma de trabalhar:** versões pequenas e frequentes, que se possam jogar, e respostas curtas.

**Ideias em aberto:** peões e trânsito mais vivo, compra de garagens pelo mapa, rivais com jantes variadas, mais relevo (precisa do LiDAR da DGT, grátis, com registo pessoal em cdd.dgterritorio.gov.pt), Golf R32 (já previsto no fim de `tools/build_golf.py`).

## 6. Trabalhar
### Uma alteração
Um ramo por assunto, a partir do ramo principal atualizado; commits pequenos; testes; pedido de junção (pull request). Pormenores em `CONTRIBUIR.md`.

### Testes
`python tools/testar.py` corre os rápidos, `completo` corre todos menos as missões. Um só: `python tools/testar.py "rota 60 3"`. Outro carro: `--carro 4`. Diretamente:

    godot --headless --path jogo --fixed-fps 120 -- --teste=NOME ARGUMENTOS

- Que testes correr: física ou carro novo, `fisica visual arranque balanco solta viragem tracao choques nitro` em cada carro mexido; mapa novo, `"faixas 0 4"` a `"faixas 3 4"`, `obstaculos ilhas pontes semaforos "sitios 0" "sitios 1" "acessos 0" "visitar 0 3 1" locais policia` e `rota`; menus, `ecras fluxo garagem ficha pausa`; gravações, `gravacao_antiga`.
- `pausa` e `som` correm em tempo real, sem `--fixed-fps`. O guião já faz isso.
- Um teste cortado a meio parece ter passado se só procurares falhas. O guião confirma que chegou ao fim.
- `pancada credivel` e os choques do trânsito falham às vezes por acaso: repete antes de concluir.
- Imagens, com ecrã: `godot --path jogo --windowed -- --teste=fotos "em,-1500,300,0,11"` (x, z, câmara, hora). Vão para `/tmp/foto_N.jpg`; em Windows cria primeiro a pasta `\tmp` na raiz da unidade (não experimentado). Sem placa gráfica dá para usar xvfb e lavapipe, muito mais devagar.

### Alterar cada parte do jogo
Tudo o que é preciso está no repositório, menos o que a tabela diz.
| Para mudar | Mexe em | Depois |
|---|---|---|
| Condução, trânsito, provas, menus, preços | `jogo/codigo/` e `dados.json` de cada carro | `testar.py` |
| Textos do jogo | `jogo/codigo/` (procura a frase) | `testar.py ecras` |
| Cores, pisos, varandas e muros das casas | `dados/medidas/vistas.json`; confere com `python tools/conferir_vistas.py` | gerar o mapa |
| Um sítio feito à mão, uma rua, uma rotunda | o módulo certo de `tools/` (ver `notas/mapa.md`) | gerar o mapa |
| Dados de ruas e edifícios mais recentes | `tools/fetch_overture.py` (sem conta) | gerar o mapa |
| Larguras, telhados e árvores medidos | `tools/fotografia/`; descarrega as ortofotos da DGT (sem conta, cerca de 4 GB) | gerar o mapa |
| Um carro feito de raiz, por exemplo o Civic | `python tools/build_canidio.py jogo/carros/canidio/canidio.glb`, menos de 1 minuto | `build_pecas.py`, `--import` |
| Um carro de outro autor | abre o `.glb` do jogo no Blender, ou saca o original no endereço de `LICENCAS.md` (o Sketchfab pede conta grátis) e passa-o por `import_car.py` com o `carro_*.json` dele | `build_pecas.py`, `--import` |
| Jantes | `python tools/build_jantes.py jogo/carros/jantes/jantes.glb` | `--import` |
| O som de um motor | `MOTORES` em `build_sounds.py`, depois `python tools/motor.py NOME`. Não precisa de mais nada | `--import`, `testar.py som` |
| Outros sons (pneus, embates, ambiente) | `build_sounds.py`; as gravações CC0 de origem não estão no repositório, os endereços estão no topo do ficheiro. Precisa de ffmpeg | `--import`, `testar.py som` |
| Texturas do chão e das paredes | substitui o PNG em `jogo/texturas/`, ou refá-las com `fetch_polyhaven.py` e `build_photo_textures.py` (sem conta) | `--import` |
| Sinais e placas de velocidade | `ruas.py` e `build_radar.py`; as letras estão em `tools/letras/` | gerar o mapa ou `--import` |

**Em Windows**, antes de usar os guiões de `tools/`, corre `setx PYTHONUTF8 1` e abre uma janela nova: sem isso o Python pode estragar os acentos dos ficheiros. Os guiões foram usados sempre em Linux; se algum falhar em Windows (os de `tools/fotografia/` são os mais prováveis), usa o WSL.

### Gerar o mapa
    python tools/build_map.py mapas/vila_maior.json
    godot --headless --path jogo --import

Escreve em `jogo/mapas/vila_maior/`. Com os mesmos dados dá o mesmo mapa. Nunca faças `git add` à força aos ficheiros gerados.

### Fazer uma versão
1. Sobe `config/version` em `jogo/project.godot`, a primeira linha do `LEIA-ME.txt` e a secção nova no topo de `docs/TESTES_E_LIMITACOES.md` (o que mudou, o que foi testado, o que não foi).
2. `python tools/testar.py completo`
3. `python tools/fazer_versao.py` faz `dist/VilaMaior-X-Windows.zip`.
4. Atualiza este guia: versão, ponto de situação e erros conhecidos.
5. Se o mapa mudou, os dados têm de ir para uma pasta nova no ramo `dados-do-mapa`, em ZIP de menos de 100 MB: a licença ODbL obriga a que fiquem disponíveis ao lado do jogo.
6. Publicar no GitHub é decisão do dono do projeto.

Registos de quem joga em Windows: `%APPDATA%\Godot\app_userdata\Real World Drive — Vila Maior\logs`. Pede-os quando alguém disser que o jogo parou ou ficou lento.
