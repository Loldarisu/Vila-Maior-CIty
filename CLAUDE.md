# Real World Drive: Vila Maior
Jogo de condução em mundo aberto para Windows, em Godot 4.8, nas ruas reais de Vila Maior (Santa Maria da Feira). Gratuito e não comercial.

**Antes de começar lê `docs/CONTINUAR.md`**: o que instalar, ponto de situação, prioridades, como testar e como fazer uma versão. Depois lê só a nota da área em que vais mexer:

| Vais mexer em | Lê |
|---|---|
| Ruas, casas, muros, relevo, semáforos, ilhas | `docs/notas/mapa.md` |
| Modelos de carros, jantes, peças | `docs/notas/carros.md` |
| Física, tração, choques, trânsito, bloqueios da imagem | `docs/notas/conducao.md` |
| Trabalhos, provas, missões, oficinas, multas, menus, sons | `docs/notas/jogo.md` |

## Regras que não mudam
- Fala com o dono do projeto e escreve os textos do jogo em português de Portugal, com linguagem simples: explica resultados, não código.
- Nas pequenas decisões técnicas escolhe, documenta e avança. Pergunta só o que muda o objetivo do jogo, gasta dinheiro ou não se pode desfazer.
- Não digas que algo foi testado se não foi. Diz também onde: em Linux sem placa gráfica não é o mesmo que no PC dele.
- Não tornes o jogo mais pesado: alvo de 60 FPS a 1080p numa RTX 3050.
- Só entram recursos com licença que o permita, com a origem em `docs/LICENCAS.md` e, se a licença pedir crédito, em `CREDITOS` (`jogo/codigo/menus.gd`).
- Google Maps, Street View e mapas da Apple servem só para ver. Nada de lá é copiado, guardado ou extraído.
- Nomes de pessoas, telefones, matrículas, palavras-passe e chaves nunca entram no repositório, que é público.
- Trabalha num ramo por assunto. O ramo principal só recebe o que o dono do projeto aprovou.
- Não mudes `config/name` em `jogo/project.godot`: dá nome à pasta das gravações dos jogadores.

## Comandos
    godot --headless --path jogo --import      depois de clonar, sacar o mapa ou juntar texturas, sons e modelos
    python tools/testar.py                     testes rápidos, cerca de 1 minuto
    python tools/testar.py completo            todos menos as missões
    python tools/fazer_versao.py               exporta para Windows e faz o ZIP em dist/
