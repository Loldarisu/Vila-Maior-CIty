# Trabalhar no projeto
O ramo principal tem sempre a última versão validada. Ninguém faz commits diretamente nele. Como instalar tudo, sacar o mapa e testar: [docs/CONTINUAR.md](docs/CONTINUAR.md).

## Fazer uma alteração
1. Atualiza o ramo principal: `git pull`
2. `git switch -c nome-da-alteracao` (um ramo por assunto, por exemplo `radio-do-carro`)
3. Faz commits pequenos, com uma frase que diga o que muda e porquê.
4. Corre `python tools/testar.py` e os testes da área em que mexeste.
5. `git push -u origin nome-da-alteracao` e abre um pedido de junção (pull request). Sem acesso de escrita ao repositório, faz primeiro um fork.

## Validação
Cada ramo é lido e testado antes de entrar. Verifica-se:
- se o jogo arranca e os testes passam;
- se os jogos gravados antigos continuam a abrir;
- se a licença de cada modelo, som ou imagem nova permite usá-la, com a origem escrita em `docs/LICENCAS.md`;
- se não entram palavras-passe, chaves nem dados pessoais.

O dono do projeto dá o sim final e só depois se junta ao ramo principal.

## Regras do código
- As tarefas em paralelo só fazem contas. Malhas, materiais e colisões criam-se no fio principal.
- Materiais novos entram em `jogo/codigo/aquecer.gd`, para o jogo não parar a prepará-los a meio da condução.
- Os textos do jogo são em português de Portugal.

O jogo não pode ser vendido: há modelos de carros com licença só para uso não comercial.
