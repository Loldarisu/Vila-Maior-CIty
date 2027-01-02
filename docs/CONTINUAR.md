# Continuar o projeto
Guia para quem pega no projeto, com ou sem Claude. Versão descrita: **0.43** (01/01/2027).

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
- Gerar o mapa: 16 GB de memória (usa 8 a 10) e 15 a 30 minutos. Para experimentar um só sítio há mapas pequenos de um minuto (`notas/mapa.md`).
- Disco: cerca de 4 GB para o projeto com o mapa e as texturas preparadas.

## 2. Pôr a funcionar
1. `git clone https://github.com/Loldarisu/Vila-Maior-CIty.git`
2. **Sacar o mapa.** São mais de 300 MB que mudam inteiros em cada versão, por isso estão noutro ramo:

       git clone --depth 1 --filter=blob:none --sparse -b dados-do-mapa https://github.com/Loldarisu/Vila-Maior-CIty.git dados-do-mapa
       git -C dados-do-mapa sparse-checkout set 0.43

   Corre-os fora da pasta do projeto, para o mapa não ir parar a um commit. Assim só saca a versão precisa (cerca de 700 MB em disco, em vez de 2 GB com todas). Também podes sacar os quatro ZIP à mão, na página do ramo no GitHub.

   Extrai todos os ZIP da pasta `0.43` para `jogo/mapas/`. Tem de ficar `jogo/mapas/vila_maior/mapa.json`. Os `.png.import` que já lá estão ficam como estão. O mapa tem de ser o da mesma versão do código. Em vez de o sacar podes gerá-lo (ponto 6).
3. `godot --headless --path jogo --import`. A primeira vez demora até alguns minutos.
4. `python tools/testar.py`. Têm de passar todos.
5. Para jogar: abre `jogo/project.godot` no Godot e carrega em F5, ou `godot --path jogo`.

**O que falta de propósito:** `jogo/texturas/placa_casas.png`, a placa da Rua de Gassamar 651 com a fotografia de uma pessoa. Foi autorizada só para o jogo. Sem ela a placa aparece só com letras e tudo o resto funciona. Quem publica a versão oficial tem o ficheiro; não o acrescentes ao repositório.

## 3. Onde está o quê
- `jogo/codigo/`: o jogo, em GDScript. `principal.gd` liga tudo; `mundo.gd` carrega o mapa; `carro.gd` é a física; `mota_fisica.gd` e `mota.gd` a física e o desenho da moto; `transito.gd`, `carro_ia.gd` e `rival.gd` os outros carros; `garagem.gd` a lista de carros e melhorias; `locais.gd` oficinas, stands e bombas; `trabalhos.gd`, `turnos.gd` (os quatro trabalhos), `clientes.gd` (quem aparece neles), `carreira.gd` (avaliação, bónus e níveis), `encomendas.gd` (missões das oficinas), `provas.gd`, `eventos.gd`, `missoes.gd` e `entregas.gd` o que há para fazer; `telemovel.gd` o telemóvel; `menus.gd`, `mapa.gd` e `painel.gd` os ecrãs.
- `jogo/carros/NOME/`: modelo `.glb`, peças e `dados.json` com a física.
- `jogo/testes/`: testes automáticos. Cada `func` de `teste.gd` é um teste.
- `tools/`: Python que gera o mapa, os carros e os sons. `dados/`: dados de origem do mapa. `mapas/vila_maior.json`: a configuração.
- `docs/`: `TESTES_E_LIMITACOES.md` (o que mudou e o que foi testado em cada versão), `DECISOES_TECNICAS.md`, `LICENCAS.md`, `ADICIONAR_LOCALIDADE.md` e `notas/`.

O código tem linhas compridas e poucos comentários, em português. Segue o estilo do ficheiro.

## 4. Ponto de situação
**A 0.44 (02/01/2027)** traz pessoas com rotinas e horários nas lojas e cafés (`pessoas.gd`, `gente.gd`, `horarios.gd`), 15 modelos novos no trânsito (`frota.gd`), trânsito que respeita STOP, prioridades e cruzamentos, carro de cantos redondos que já não fica preso em toques de raspão, níveis e estrelas nos trabalhos (`carreira.gd`, `clientes.gd`), candeeiros em todo o mapa (`noite.gd`) e carros parados, sinais e contentores nas ruas (`recheio.gd`, `tools/povoar.py`). **O mapa é novo**, na pasta `0.44` do ramo `dados-do-mapa`.
**A 0.43 (01/01/2027)** é uma revisão da 0.42, sem recomeçar nada: a casa do taxista no sítio certo, com um táxi dentro do portão, e táxi a qualquer hora; a Graça a servir no Ritual e o Fernando Chivinha no Docinho; muros direitos e ligados, larguras das ruas sem saltos, entroncamentos sem barriga e paragens livres (`tools/muros.py`, `alinha.py`, `paragens.py`); fachadas de casas, pavilhões e lojas melhores; a saída do estádio de Lobão sem degrau. Teste novo `percorre`: o carro faz todas as ruas do mapa. **O mapa é novo** e vai para a pasta `0.43` do ramo `dados-do-mapa`; o da `0.42` não serve.
**A 0.42 (31/12/2026)** traz as missões das oficinas, quatro trabalhos novos, nomes das bombas, stands e oficinas, dois radares noutro sítio, o Civic com pintura à escolha, o BMW 118d F20, muitos sítios refeitos, o Jardim Bar com finos e operação stop, e passeios e entradas ligados à rua (`tools/assenta.py`). **O mapa é novo** e está na pasta `0.42` do ramo `dados-do-mapa`; o da `0.41` não serve. Pormenores no topo de `docs/TESTES_E_LIMITACOES.md`.
A 0.41 traz o Canidio como Honda Civic EG6, gravações reais no motor de doze veículos, o travão de estacionamento, o fumo dos Golf, o café no Ritual e no Docinho, as bombas da Avenida do Eleito Local, as autoestradas com as faixas certas e divisória de betão, as grades azuis nas pontes, a zona da rotunda do barco com a Doce Alvorada, a ligação entre estrada, passeio e entradas, e a terra fora das pontes. O mapa é novo e está na pasta `0.41` do ramo `dados-do-mapa`; o da `0.40` não serve.
A 0.40.1 junta à 0.40 a pausa no Jardim Bar (pedido 7) e arruma as teclas; o mapa é o da 0.40.
A 0.40 traz o condutor refeito, o volante do S2000 direito e a correção das paragens na primeira abertura. O mapa é o mesmo desde a 0.38 e está na pasta `0.40` do ramo `dados-do-mapa`. As versões 0.35 a 0.39 foram só de ensaio e não têm pasta.
A 0.39 traz o condutor dentro dos carros, o piloto das motas com movimento, a égua, o Grande Punto redesenhado, o fumo do Golf IV na tecla F e o aviso das paragens (causa por provar).
A 0.38 traz a Famel XF-17 no cais da Rua da Ribeirinha, mais ruas pequenas de Vila Maior, o cruzeiro à escala, a matrícula portuguesa e o rádio sem emissoras incluídas.

A 0.37 refaz mais ruas a partir dos vídeos (Fonte Fria, Avenida do Padrão, Doutor Ferreira Pinto, Lobel, Cedofeita, Cruz, a estrada da outra ponte da A32, Agras, Quintã, Fontenário, Serrão e Marzido), traz o Golf IV PD150, o Golf 3, o Grande Punto e o Supra no lugar de quatro carros antigos, menus novos, o verde à volta do mapa e um limite de FPS que volta a subir.

A 0.36 melhora o aspeto das ruas a partir dos vídeos do dono do projeto, a começar pela Rua do Larvão. O mapa mudou.

A 0.35 refez a casa 74 e a Travessa do Larvão e trouxe as matrículas no telemóvel, duas lombas em Lobão, uma oficina nova, outra que mudou de sítio, as bombas de Gião refeitas, um desenho mais leve do mapa e um rádio à experiência; o mapa mudou. A 0.34 trouxe Guisande, com o Campo de Jogos "Oliveira e Santos" e a Capelinha do Senhor do Bonfim; o mapa mudou. A 0.33 trouxe Porto Carvoeiro, com a descida até ao Douro, o cais e a marina; o mapa mudou. A 0.32 trouxe Gaêta, com o trajeto pela Castanheira, a ponte e a casa em castelo; o mapa mudou. A 0.31 trouxe a ligação Cavadinhas–Mosteiro, em Sandim. A 0.30 trouxe a moto, com física e piloto próprios. A 0.29 trouxe o telemóvel (tecla Tab) e as entregas do dealer, aceites por ele. O mapa é o mesmo da 0.28 nas duas. A 0.28 trouxe a escola de Canedo refeita, o posto da GNR, as cinco capelas e a igreja de Canedo com a forma real, e fachadas e muros do centro. A 0.27 trouxe o separador, as guardas e as placas das autoestradas, os cortes das estradas sem saída, o Papillon, a Saniluz e o pré refeitos, as lojas Sieta, o Bar dos Costinhas e a casa 37 com rampa e pátio. A 0.26 trouxe o Mini Cooper D, o Volkswagen Polo 1.4 TDI, as casas do Praino e de São João, os cafés e o estádio de Lobão, a sensibilidade da câmara, e passou a abrir em DirectX 12. A 0.25 trouxe o Honda Civic Canidio, que passou a ser o carro com que se começa. A 0.24 trouxe a garagem, os stands, o mapa com filtros, os menus e as definições no estilo novo, e menos perda de força com o carro batido. A 0.23 trouxe o ecrã de condução novo, a pausa suave e o nitro mais forte. O mapa foi gerado de novo na 0.28. Nada ficou a meio no código.

**Testado:** em Linux, sem placa gráfica. A 0.34, que junta tudo desde a 0.27, foi experimentada pelo Fábio num PC com Windows e funcionou bem. **Por ver:** os FPS da 0.34 não foram medidos. A 0.25 parou uma vez em Vulkan, reabriu sozinha em DirectX 12 e correu assim 160 minutos, a 100 FPS de média. Os testes das missões voltaram a correr na 0.27 e passam.

**À espera da opinião do dono do projeto:** os ecrãs novos de garagem, mapa e menus, o som de cada carro, e as casas e ruas das versões 0.21 e 0.22.

**Atenção:** há 20 carros para 20 lugares nas garagens (a moto traz o lugar dela). O próximo carro precisa de mais um lugar.

### Erros conhecidos
- **Imagem parada a conduzir, com o som a continuar.** Aconteceu algumas vezes entre a 0.10 e a 0.15, em placas NVIDIA com Vulkan. Voltou a acontecer na 0.25: o relatório do Windows mostra o fio principal preso dentro do `nvoglv64.dll`, o programa da placa NVIDIA. Por isso, desde a 0.26 o jogo abre em DirectX 12 e o Vulkan fica como opção nas Definições. O jogo guarda e reabre sozinho ao fim de uns 15 segundos. Ver `notas/conducao.md` antes de mexer em malhas, materiais ou tarefas paralelas.
- `choques`: a 220 km/h, 1 ou 2 carros batidos em 80 sobem demais. Visto num dos sítios: é uma encosta a descer. Não aconteceu na 0.44.
- `mota mundo xf17`: a mota fica às vezes presa em 2 das 40 quedas ao acaso (o limite do teste é 1).
- `percorre`: 21 sítios onde o carro toca ou fica preso, 16 deles em caminhos de terra. Repetir um: `percorre 0 1 perto X,Z`. O mapa inteiro em 48 partes demora uma hora com 4 processos.
- Carros do trânsito tocam-se às vezes em cruzamentos apertados.
- Melhorias que dependem de uma placa gráfica a sério (FPS, fluidez da pausa) estão por medir.

## 5. O que o dono do projeto quer
**Ordem de prioridades do jogo:** fidelidade do mapa, gráficos, condução, desempenho, trabalhos e economia, corridas noturnas, personalização, expansão do mapa, extras.

**Agora:** jogabilidade e qualidade do mapa. Desde 01/01/2027 também as pessoas com rotinas, o trânsito, os trabalhos e a noite. As missões antigas (`missoes.gd`) ficam para o fim: nessas só se corrigem erros que estraguem o jogo. Exceções pedidas por ele, que se fazem e testam: o telemóvel e as entregas do dealer (28/12/2026), as missões das oficinas e os quatro trabalhos (31/12/2026).

**Já decidido, não voltes a propor:**
- O mapa fica com 7 x 7 km, sem crescer nem mudar de sítio. O que fica logo a seguir ao limite entra em faixas estreitas coladas (`tools/faixas.py`), aprovadas uma a uma pelo dono do projeto. Melhora-se Vila Maior e, desde 28/12/2026, também Canedo.
- Sem chuva nem nevoeiro.
- O jogo não fica mais pesado.
- Caminhos sem nome que não existem na realidade foram retirados; não os voltes a pôr.
- Alcatrão gasto só nas ruas rurais (Retorta); as principais têm alcatrão normal; a reta de Gião é em alcatrão.
- Mudar o carro só nas oficinas e stands, gasolina só nas bombas ou por reboque.
- Se ele pedir um sítio, ele existe no mapa: procura-o e só diz se não o encontrares.
- Letreiros com os nomes dados pelo dono do projeto em 31/12/2026, só em texto: sem logótipos, imagens nem contactos. Os que ele não nomeou continuam genéricos.
- Simão, Carlos, Tino, Zé e Jorge entram no jogo porque ele pediu. Só o nome próprio.
- Missões das oficinas: 4 no total no Simão e no Socipais, 3 no Carlos, 5 no Tino e no Zé. As de uma não contam para outra.
- O jogo não pode ser vendido: os modelos do Mercedes W176, do Seat Leon e do Volkswagen Polo são CC BY-NC.

**Forma de trabalhar:** versões pequenas e frequentes, que se possam jogar, e respostas curtas.

**Ideias em aberto:** compra de garagens pelo mapa, rivais com jantes variadas, mais relevo (precisa do LiDAR da DGT, grátis, com registo pessoal em cdd.dgterritorio.gov.pt).

## 6. Trabalhar
### Uma alteração
Um ramo por assunto, a partir do ramo principal (`main`) atualizado; commits pequenos; testes; pedido de junção (pull request). Pormenores em `CONTRIBUIR.md`.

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
