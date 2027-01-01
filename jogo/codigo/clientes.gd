class_name Clientes
## Mais clientes e pedidos para os quatro trabalhos, com os feitios de Carreira.TIPOS. Tudo inventado, so com o nome proprio. Nas falas {o} passa a "o" ou "a" conforme o nome.
## Sitios que so servem estes clientes: juntam-se aos de Turnos.SITIOS
const SITIOS := {talho = ["Talho da Rua do Padrão", -1742, 83], mercado = ["Mercado Inês Reis, Vila Maior", -1962, 434], farm_c = ["Farmácia de Canedo", -123, 293], farm_l = ["Farmácia de Lobão", -1632, 2140], palheira = ["Café Palheira", -883, -1372], mortuaria = ["Capela mortuária de Canedo", 338, 152], piedade = ["Capela da Senhora da Piedade, Canedo", 432, -521], santana = ["Capela de Santa Ana, Sousanil", 1315, -1064], predios_l = ["Prédios de Lobão", -2207, 2748],
	carvoeiro = ["Cais de Porto Carvoeiro", 1721, -4531], ribeirinha = ["Cais da Ribeirinha, Canedo", 2984, -2671], gaeta = ["Gaêta", -3146, 502], livracao = ["Capela da Livração", -3597, 1248], guisande = ["Campo de jogos de Guisande", -255, 3610], bonfim = ["Capelinha do Senhor do Bonfim, Guisande", -605, 3617]}

# ------------------------------------------------------------------ taxi. meio: paragem pelo caminho, com 'pare' (o objetivo) e 'volta' (o que diz ao voltar ao carro)
const DIA := [
	{tipo = "calma", de = "", para = "centro", pede = "Levo o bolo de anos ao colo: três andares e uma bailarina no topo. Devagar nas curvas.", fim = "A bailarina ainda está de pé. Obrigad{o}!"},
	{tipo = "calma", de = "centro", para = "", pede = "Fui operad{o} ao joelho e cada buraco é uma facada. Vá com jeitinho.", fim = "Nem dei pelas lombas. Deus lhe pague."},
	{tipo = "calma", de = "", para = "farm_c", pede = "Levo o gato na caixa. Ele enjoa nas curvas, e eu enjoo quando ele enjoa.", fim = "Nem um miado. Devia conduzir ambulâncias."},
	{tipo = "calma", de = "igreja_l", para = "", pede = "Comprei doze ovos caseiros à saída da missa e vão soltos no saco. Não me faça uma omelete.", fim = "Doze! Contei duas vezes."},
	{tipo = "calma", de = "", para = "mercado", pede = "Não durmo há dois dias, tenho gémeos em casa. Se travar com cuidado, aproveito.", fim = "Já chegámos? Foi a melhor sesta do mês."},
	{tipo = "pressa", de = "", para = "talho", pede = "O talho está a fechar e o cabrito é para hoje. Se eu chego sem ele, mais vale não chegar.", fim = "Ainda tem a luz acesa! Salvou o almoço de domingo."},
	{tipo = "pressa", de = "", para = "igreja_l", pede = "A excursão sai da igreja de Lobão e eu adormeci. O motorista dá-me uns minutos, mais não.", fim = "Está lá a camioneta! Trago-lhe um íman para o frigorífico."},
	{tipo = "pressa", de = "", para = "industrial", pede = "Tenho uma entrevista na Zona Industrial e já gastei a desculpa do trânsito na semana passada.", fim = "Dois minutos adiantad{o}. Deseje-me sorte!"},
	{tipo = "pressa", de = "", para = "escola_vm", pede = "Ligaram da escola: o meu filho meteu uma ervilha no nariz. Depressa, antes que meta outra.", fim = "É aquela porta. Obrigad{o}, e guarde bem as suas ervilhas."},
	{tipo = "pressa", de = "", para = "gnr", pede = "Encontraram o meu carro! Está no posto da GNR e o guarda que o achou sai daqui a pouco.", fim = "É aquele, sem jantes. Mas é o meu!"},
	{tipo = "normal", de = "palheira", para = "", pede = "Apostei que vinha a pé ao Café Palheira. Ninguém apostou que eu voltava a pé.", fim = "Ganhei um café e gastei-o dez vezes. Valeu."},
	{tipo = "normal", de = "", para = "mortuaria", pede = "Vou despedir-me de um amigo. Se não se importa, hoje vou calad{o}.", fim = "Obrigad{o} pelo silêncio."},
	{tipo = "normal", de = "", para = "piedade", pede = "Sou eu que toco o sino na Senhora da Piedade. Se não chego, ninguém sabe que horas são.", fim = "Daqui a nada já me ouve."},
	{tipo = "desvio", de = "", meio = "farm_c", para = "", pare = "paragem na farmácia", pede = "Antes de irmos para casa da minha irmã, pare na farmácia. Ela diz que não está doente, mas tosse.", volta = "Já tenho o xarope. Ela vai dizer que não o quer.", fim = "Ouve-a tossir? Eu bem dizia."},
	{tipo = "desvio", de = "escola_vm", meio = "mercado", para = "", pare = "paragem no mercado", pede = "Dou aulas aqui e não tenho nada para o jantar. Pare um instante no mercado, sim?", volta = "Entrei para comprar arroz e saí com dois sacos. É sempre assim.", fim = "Esqueci-me do arroz! Deixe, janto sandes."},
	{tipo = "desvio", de = "", meio = "talho", para = "centro", pare = "paragem no talho", pede = "Há almoço no centro social e as febras são comigo. Paramos no talho pelo caminho.", volta = "Cinco quilos. Se sobrar, leva uma para si.", fim = "Já sinto o cheiro do carvão. Obrigad{o}!"},
	{tipo = "desvio", de = "", meio = "farm_l", para = "igreja_l", pare = "paragem na farmácia", pede = "Tenho de cantar na missa e estou sem voz. Passe pela farmácia, que me salvam com umas pastilhas.", volta = "Hum... lá, lá... Já sai qualquer coisa.", fim = "Se ouvir desafinar, não fui eu."},
	{tipo = "longe", de = "", para = "carvoeiro", pede = "Nasci em Porto Carvoeiro e há dez anos que não vejo o rio. É longe, eu sei. Leve-me lá.", fim = "Está igual. Eu é que não. Obrigad{o}, do coração."},
	{tipo = "longe", de = "", para = "gaeta", pede = "Para Gaêta, ao pé da casa que parece um castelo. Os meus netos juram que mora lá um rei.", fim = "Ali está ele, à janela e de pijama. Obrigad{o}!"},
	{tipo = "longe", de = "", para = "ribeirinha", pede = "Tenho o barco no Cais da Ribeirinha e o carro na oficina. Hoje os peixes vão dar luta.", fim = "Se pescar alguma coisa, não lhe digo. Dá azar."},
	{tipo = "longe", de = "", para = "guisande", pede = "Jogo por Guisande e o autocarro da equipa partiu sem o guarda-redes. Sou eu.", fim = "Ainda estão no aquecimento! Hoje não entra nenhuma."},
	{tipo = "longe", de = "", para = "bonfim", pede = "Prometi uma vela ao Senhor do Bonfim, em Guisande, se o rapaz acabasse a escola. Acabou!", fim = "Vou acender duas. A outra é por si."},
	{tipo = "exigente", de = "", para = "igreja_c", pede = "Sou eu que fotografo o casamento. Levo três máquinas abertas no banco e a noiva está a sair de casa.", fim = "Lentes inteiras, noiva ainda a sorrir. Trabalha muito bem."},
	{tipo = "exigente", de = "", para = "casal", pede = "Escrevo sobre restaurantes e dou nota a tudo. Sim, também ao táxi.", fim = "Pontual, suave, sem conversa a mais. Nota máxima, e sou difícil."},
	{tipo = "exigente", de = "", para = "valadas", pede = "Levo a taça do torneio ao colo. É de vidro e a final está a acabar. Nem um risco!", fim = "Ouve o apito? Mesmo a tempo de a entregar. Parabéns aos dois."}]
const NOITE := [
	{tipo = "calma", de = "casal", para = "", pede = "Comi cabidela por três. Se fizer uma curva apertada, não me responsabilizo.", fim = "Chegámos os dois inteiros, eu e a cabidela."},
	{tipo = "calma", de = "", para = "bar", pede = "Levo o acordeão no colo e ele queixa-se a cada solavanco. Ouviu? Foi ele.", fim = "Afinado! Entre, que a primeira é para si."},
	{tipo = "calma", de = "centro", para = "", pede = "Saí agora de doze horas de turno. Conduza como se levasse um bebé a dormir.", fim = "Dormi mesmo. Que vergonha! Boa noite."},
	{tipo = "pressa", de = "", para = "industrial", pede = "O meu colega só sai quando eu entrar, e ele faz anos hoje. Carregue nisso!", fim = "Ainda apanha o bolo. Ele agradece mais do que eu."},
	{tipo = "pressa", de = "", para = "gnr", pede = "A minha filha fechou-se fora de casa e foi para o posto da GNR, de pantufas. Depressa!", fim = "Lá está ela, com um casaco da Guarda. Obrigad{o}!"},
	{tipo = "pressa", de = "papillon", para = "", pede = "Deixei uma panela ao lume! Lembrei-me agora, a meio de um fino.", fim = "Não vejo fumo. Não vejo fumo! Boa noite!"},
	{tipo = "desvio", de = "casal", meio = "bar", para = "", pare = "paragem no Jardim Bar", pede = "Deixei o casaco no Jardim Bar ao fim da tarde. Passamos por lá antes de ir para casa?", volta = "Cá está. Tinha uma nota de cinco no bolso que eu já nem sabia.", fim = "A nota fica para si. Boa noite!"},
	{tipo = "desvio", de = "", meio = "papillon", para = "industrial", pare = "paragem no Café Papillon", pede = "Entro à noite na fábrica e sem café não sou ninguém. Pare um minuto no Papillon.", volta = "Duplo. Já vejo as duas faixas da estrada.", fim = "Até às seis. Reze pelas minhas máquinas."},
	{tipo = "longe", de = "", para = "carvoeiro", pede = "Hoje há chuva de estrelas e em Porto Carvoeiro não há luzes. Vou deitar-me no cais a contá-las.", fim = "Olhe para cima! Já vou em três. Boa noite."},
	{tipo = "longe", de = "", para = "gaeta", pede = "Faço de vigia numa obra em Gaêta. Eu, um cão e o rádio. Hoje o cão tem folga.", fim = "Agora é só esperar pelo sol. Obrigad{o}!"},
	{tipo = "longe", de = "", para = "ribeirinha", pede = "As enguias só pegam de noite. Cais da Ribeirinha, e não diga o sítio a ninguém.", fim = "Apague os faróis, que elas assustam-se."},
	{tipo = "exigente", de = "", para = "bar", pede = "Toco contrabaixo, ele vai deitado atrás e o concerto devia ter começado. Não o acorde!", fim = "Nem uma corda desafinada. Esta música é para si."},
	{tipo = "exigente", de = "", para = "casal", pede = "Vou pedir alguém em casamento. Levo as alianças, as flores e pouco tempo. Não me despenteie.", fim = "Cabelo no sítio, flores direitas. Agora é comigo!"}]
## clientes habituais: uma historia de cada, por ordem. So aparecem a partir do nivel 2 e cada episodio acontece uma vez
const HABITUAIS := [
	{nome = "Celeste", noite = false, ep = [
		{tipo = "normal", de = "", para = "escola_vm", pede = "Sou a Celeste. Ando a tirar a carta, mas até lá ando consigo. O código é hoje!", fim = "Passei no código com uma errada. Era a dos táxis."},
		{tipo = "calma", de = "", para = "igreja_vm", pede = "Chumbei na condução. Bati num pino, e o pino estava parado. Vá devagar, que ainda estou sensível.", fim = "O senhor padre diz que o pino me perdoa. Até à próxima!"},
		{tipo = "pressa", de = "", para = "industrial", pede = "Segundo exame, e é daqui a nada! Não fale comigo, estou a repetir: espelho, pisca, ombro.", fim = "Espelho, pisca, ombro... Deseje-me sorte!"},
		{tipo = "normal", de = "industrial", para = "", pede = "Passei! Tenho a carta no bolso. Hoje ainda vou atrás, mas só porque não tenho carro.", fim = "Foi a minha última viagem no banco de trás. Vemo-nos na estrada!"}]},
	{nome = "Abílio", noite = false, ep = [
		{tipo = "normal", de = "", para = "gnr", pede = "Sou o Abílio. Vou fazer queixa do galo do vizinho. Canta às quatro. Às quatro!", fim = "Trouxe uma gravação. Vão ter de a ouvir até ao fim."},
		{tipo = "normal", de = "", para = "farm_c", pede = "Lembra-se do galo? A Guarda diz que galos não são com eles. Vou comprar tampões para os ouvidos.", fim = "Levo duas caixas. Uma é para a minha mulher, que já não me pode ouvir falar do galo."},
		{tipo = "pressa", de = "", para = "igreja_l", pede = "O galo entrou no concurso da feira, em Lobão, e quero lá estar para o ver perder. Depressa!", fim = "Já ouço cantar. É ele. Conheço aquela voz."},
		{tipo = "calma", de = "", para = "mercado", pede = "O galo ganhou e o vizinho convidou-me para almoçar. Levo um vinho bom. E não, não é cabidela.", fim = "Afinal é bom homem. O galo, ainda estou a decidir."}]},
	{nome = "Vítor", noite = true, ep = [
		{tipo = "calma", de = "", para = "bar", pede = "Sou o Vítor. Hoje canto pela primeira vez no Jardim Bar. Levo a guitarra e as pernas a tremer.", fim = "Estão três pessoas lá dentro. Uma é a minha mãe. Lá vou eu."},
		{tipo = "normal", de = "", para = "bar", pede = "Lembra-se de mim? Da outra vez eram três pessoas. Hoje disseram-me onze. Oito são primos meus.", fim = "Onze, contei pela janela. Se aplaudirem, ouve-se na rua."},
		{tipo = "pressa", de = "", para = "bar", pede = "Casa cheia, e sem um único primo! Rebentou-me uma corda e estou atrasado. Carregue!", fim = "Ouve? Estão a chamar por mim. Por mim!"},
		{tipo = "calma", de = "bar", para = "", pede = "Último concerto antes de ir tocar para o Porto. Fiz uma música sobre um táxi. Quer adivinhar qual?", fim = "Chama-se \"Leve-me devagar\". Obrigado por tudo."}]}]

# ------------------------------------------------------------------ refeicoes: o que o restaurante avisa e o que diz quem recebe
const MOLHO := ["cozido", "cabidela", "sopa", "arroz de marisco", "molho"]      # pratos que entornam: se um dos pedidos for destes, pode pedir calma
const ENTORNA := "Vai cheio até cima. Se fizeres as curvas a fundo, chega vazio."
const ESPECIAL := [
	{tipo = "pressa", da = "Este é para quem vai ver o jogo. Querem comer antes do apito.", fim = "Ainda estão a tocar o hino. Perfeito!"},
	{tipo = "pressa", da = "O cliente entra ao serviço daqui a pouco e ainda não jantou. Voa!", fim = "Como em cinco minutos e saio a correr. Obrigad{o}!"},
	{tipo = "pressa", da = "É o segundo que lhe mandamos: o primeiro enganou-se na porta. Não o faças esperar mais.", fim = "Este chegou, e quente. Está tudo perdoado."},
	{tipo = "calma", da = "Leva um bolo de anos por cima. Se travares a fundo, cantam os parabéns a uma papa.", fim = "O bolo está inteiro! Já se pode apagar a luz."},
	{tipo = "calma", da = "A sobremesa é leite-creme, queimado agora mesmo. Ao mínimo salto estala todo.", fim = "Nem uma racha no açúcar. Que maravilha!"},
	{tipo = "pressa", da = "Ligou a dizer que tem oito amigos à mesa e só um pão. Vai depressa.", fim = "Salvou-me! Já estavam a olhar para o pão."},
	{tipo = "pressa", da = "É para uma grávida com desejos. Não perguntes, vai.", fim = "Já ia a comer o pano da loiça. Obrigad{o}!"},
	{tipo = "calma", da = "Vão quatro caldos verdes em taças. A tampa é de papel, não abuses dela.", fim = "As quatro taças cheias! Como é que fez isso?"},
	{tipo = "calma", da = "Leva uma torre de filhoses que o cozinheiro fez para a mãe. Se cair, não voltes cá hoje.", fim = "A torre chegou de pé! Diga-lhe que a mãe chorou."},
	{tipo = "normal", da = "Ele pede sempre o mesmo e diz sempre que é a primeira vez. Alinha na conversa.", fim = "Nunca tinha pedido isto! É bom? Aconselha?"},
	{tipo = "exigente", da = "É um jantar de noivado. Quente, direito e a horas: o cozinheiro diz que o casamento depende de ti.", fim = "Ela disse que sim! A si e ao cozinheiro, obrigad{o}!"},
	{tipo = "exigente", da = "É para a sogra dele, que nunca gostou de nada. Hoje tem de gostar. Não falhes em nada.", fim = "Comeu tudo e pediu o nome do restaurante. Isto nunca aconteceu."}]
## quem abre manda ir a outra porta ali perto: [o que diz na primeira, o que diz quem recebe]
const VIZINHO := [["Ah, fui jantar a casa da vizinha! É já ali. Traga para cá, que há lugar.", "É aqui, entre! Já lhe íamos pôr um prato."], ["Enganei-me na morada, desculpe. Pus a casa antiga. Estou mesmo ao fundo.", "Mudei-me há um mês e ainda não me habituei. Obrigad{o}!"], ["Estamos todos em casa do meu irmão a ver o jogo. É perto, prometo.", "Golo! Digo, obrigad{o}! Ponha aí em cima."]]

# ------------------------------------------------------------------ encomendas: coisas que se partem ou que tem hora, por loja
const FRAGIL := {co_lili = [["um espelho de pé", "O espelho! Sete anos de sorte, portanto."], ["brincos numa caixa de vidro", "Que lindos. E a caixa também chegou inteira."]], co_super = [["três dúzias de ovos", "Trinta e seis, todos inteiros. Vou fazer pão de ló."], ["azeite em garrafas de vidro", "É do novo! Nem uma gota fora."], ["copos para uma festa", "Vinte copos, zero cacos. Muito bem!"]], co_asia = [["um candeeiro de vidro", "Acende! O último nem com lâmpada nova."], ["um serviço de chá", "Seis chávenas e seis pires. Fica já para o lanche."], ["um vaso de barro", "É para a minha mãe. Ela ia dar pela mais pequena racha."]]}
const PRESSA := {co_lili = [["o vestido de um batizado", "O batizado é agora! O padre já está a olhar para o relógio."], ["um fato para uma entrevista", "Visto-o no elevador. Obrigad{o}!"]], co_super = [["gelados para uns anos", "Ainda estão duros! Os miúdos já vêm a correr."], ["fraldas, e é urgente", "Não queira saber. Obrigad{o}, obrigad{o}!"]], co_asia = [["balões para uma surpresa", "Ela chega daqui a nada. Ajude-me a soprar! Não? Está bem."], ["uma ratoeira, e depressa", "Está em cima da mesa a olhar para mim. Dê cá isso!"]]}
const VALIOSA := [["um relógio de família", "Era do meu avô. Ouça: ainda trabalha."], ["uma televisão enorme", "Sem um risco! Hoje já ninguém me tira do sofá."], ["um violino", "Tem cento e vinte anos e chegou inteiro. Toco-lhe qualquer coisa?"]]
const AUSENTE := [["Não estou em casa! Deixe na vizinha, é já ali. Ela sabe tudo da minha vida, mais vale saber desta.", "É para quem? Ah, já imaginava. Eu entrego, e pergunto o que é."], ["Estou a trabalhar. O meu cunhado recebe, mora mesmo ao lado.", "Mais uma encomenda? Isto aqui parece um armazém."], ["Fui levar o cão ao veterinário. Pode deixar em casa dos meus pais?", "Dê cá, que eu guardo. O cão está bem, não está?"]]
const TROCA := [["Já que aqui está: isto não me serve. Leva de volta à loja?", "Uma devolução? Outra vez? Dê cá, obrigado."], ["Encomendei isto duas vezes, foi o telemóvel. Pode devolver um?", "Mais um que carregou duas vezes. Fica tratado."], ["Afinal o meu marido já tinha comprado um igual. Leve este, por favor.", "É a terceira deste casal. Está devolvido."]]

# ------------------------------------------------------------------ cartas
const REGISTADA := [["uma carta do tribunal, registada", "É para ser testemunha! Só vi um gato a passar."], ["um telegrama", "Um telegrama? Ainda existem? \"Chego hoje.\" Ai, é hoje!"], ["um bilhete para um concerto, registado", "É hoje à noite! Já me via à porta a ouvir de fora."], ["as chaves de uma casa, registadas", "A minha casa nova! Posso entrar hoje."]]
const POSTAL := [["um frasco de mel de França", "É da minha tia. Nem uma gota fora do frasco!"], ["uma garrafa de vinho do Porto", "Inteira! Esta só se abre no Natal. Ou hoje."], ["um presépio de barro", "Até o burro tem as duas orelhas. Obrigad{o}!"]]
const MUDOU := [["Essa pessoa já não mora aqui, mudou-se para mais abaixo. Leva-lhe a carta?", "Ainda escrevem para lá? Obrigad{o} por ter vindo até aqui."], ["Isso é para o antigo inquilino. Deixou a morada nova, é perto.", "Encontrou-me! Nem as Finanças conseguiram."]]
