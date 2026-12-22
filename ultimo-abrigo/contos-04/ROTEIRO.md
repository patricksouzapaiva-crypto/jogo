# CONTOS DO ABRIGO #4 — A Última Noite do Ano

**Fontes:** Os Namahage e os 999 degraus (lenda de Oga, Akita, ligada ao santuário Akagami e ao Gosha-dō) · As raposas de Ōji (lenda de Edo; Hiroshige, "Fogos de raposa na noite de Ano-Novo, sob a árvore enoki em Ōji", *Cem Vistas Famosas de Edo*, 1857) · O fogo da última noite (Ōmisoka no hi, conto popular) · O hóspede da última noite (Ōmisoka no kyaku, conto popular) · Os Toshidon (tradição de Shimo-Koshiki, Kagoshima, Patrimônio Imaterial da UNESCO). Todos de tradição popular, em domínio público.
**Títulos (opções):** 1. 5 contos japoneses da última noite do ano para ouvir no escuro | Terror para dormir 2. Os demônios que tinham uma noite para subir mil degraus | Contos do Abrigo #4 3. Contos de Ano-Novo do Japão: kaidan antigos contados baixinho (30 min com sinos)
**Ordem:** os Namahage prendem (o galo cantou antes da hora) · as raposas de Ōji são estranhas e bonitas · o fogo da última noite é o mais assustador (3º: o caixão no celeiro) · o hóspede sujo aquece · os Toshidon fecham com o ano virando e o bolinho de arroz que dá mais um ano de vida.
**Notas:** o ambiente do episódio é a ÚLTIMA NOITE DO ANO (Ōmisoka): frio seco, neve fina, e os sinos dos templos ao longe (as 108 badaladas do joya no kane), sempre bem baixos e espaçados. No conto do caixão, nada de corpo: a tampa só se abre de manhã, e o que está lá dentro brilha. Nos Namahage e nos Toshidon, os demônios assustam, mas ninguém se machuca.

**Peças que continuam (usuário, 22/12):** o CADERNO e a SALA DAS VELAS ficam iguais ao #2/#3.
- Abertura: o livro abre e a primeira gravura do conto 1 aparece impressa na folha, com o título; a câmera dá zoom na folha e entra na cena (`contos-02/abertura/abertura.py`).
- Entre um conto e outro: a última gravura volta para a folha do caderno, a página vira, o próximo conto aparece impresso com o título e a câmera dá zoom de novo (`transicao.py`). O início e o fim de cada história são sempre as folhas do caderno.
- Fim: a última gravura volta para a folha, o caderno fecha e só a vela fica (`encerramento.py`).
- Sala das velas: parada na abertura (85 acesas, 15 frias) e, no fecho, as 5 da noite se apagando até "Restam 80 velas" (`velas.py`, EP=4).

---

## ABERTURA — O VIGIA
`[K00a: a varanda do abrigo na última noite do ano, uma corda de palha sagrada (shimenawa) na porta, ramos de pinheiro e bambu (kadomatsu) dos dois lados, neve fina caindo]`
Entra.
Hoje a porta tem enfeite. Uma corda de palha trançada, ramos de pinheiro, um pouco de bambu.
É assim que se recebe o ano novo: com a casa limpa e a porta enfeitada.
Senta aqui, perto do braseiro.
Tem chá quente. E, nesta noite, uma tigela de soba, macarrão comprido, que é para a vida também ser comprida.
*(pausa)*
Escuta.
Lá longe, um sino.
Na última noite do ano, os templos do Japão tocam o sino grande cento e oito vezes. Devagar. Uma badalada de cada vez.
Dizem que cada uma leva embora um peso que a gente carregou o ano inteiro.
`[SALA DAS VELAS: a sala das cem velas (velas.py, noite 4) parada, com 85 acesas e as 15 da frente apagadas, frias; a câmera passa devagar pelas apagadas e para nas acesas]`
As velas estão acesas outra vez.
Lembra? Na noite das cem histórias, cada história contada apaga uma vela.
Quinze histórias já foram contadas aqui. Quinze velas já se apagaram.
Restam oitenta e cinco chamas.
Esta noite, mais cinco vão se apagar.
As histórias de hoje são todas da mesma noite. A última noite do ano.
A noite em que, no Japão antigo, todo mundo ficava acordado. Em que os mortos visitavam, os deuses desciam, e coisas estranhas batiam na porta.
Tem demônio nessa noite. Tem raposa. Tem um caixão.
E tem, no fim, um presente.
*(pausa)*
Escuta o sino mais uma vez.
Deixa os ombros descerem.
Eu vou contar baixinho.
E você… fecha os olhos, se quiser.

## 1. OS NAMAHAGE E OS 999 DEGRAUS — conta: uma velha da península de Oga, no norte do Japão
`[K01: a península de Oga no inverno, falésias escuras sobre o mar cinzento, uma aldeia de pescadores coberta de neve]`
Eu nasci em Oga, uma ponta de terra no norte do Japão, que entra no mar.
O vento lá é tão forte que a neve cai de lado.
Quando eu era pequena, minha avó me contava como tudo começou.
`[K02: cinco demônios enormes chegando do mar numa noite de tempestade, cabelos de palha, olhos vermelhos, as ondas batendo nas pedras]`
Há muito, muito tempo, dizem que um imperador da China veio pelo mar até a nossa costa.
E trouxe com ele cinco demônios. Cinco oni.
Eram enormes. Tinham cabelo de palha, dentes pra fora, e os olhos vermelhos como brasa.
De dia, eles trabalhavam para o imperador.
Mas, uma vez por ano, ganhavam uma folga.
E, nessa folga, eles desciam para as aldeias.
`[K03: os oni andando entre as casas da aldeia à noite, as pessoas espiando assustadas por trás das portas de papel]`
Comiam as plantações. Levavam os animais.
E, às vezes, levavam as moças.
A aldeia vivia com medo.
Então os velhos se juntaram e pensaram num jeito.
*(pausa)*
`[K04: um velho da aldeia, de pé diante dos cinco oni sentados no chão, apontando para a montanha atrás deles]`
Foram falar com os demônios.
E propuseram uma aposta.
— Lá no alto da montanha, tem um santuário. Se vocês construírem uma escada de pedra, com mil degraus, da praia até o santuário… numa noite só… antes do galo cantar…
a aldeia entrega uma moça por ano. Para sempre.
Mas, se o galo cantar antes do último degrau, vocês vão embora. E nunca mais voltam.
Os demônios riram.
Mil degraus? Para eles, era pouco.
`[K05: os oni carregando pedras enormes montanha acima na escuridão, a escada subindo entre os cedros, a lua atrás das nuvens]`
Assim que escureceu, eles começaram.
Arrancavam pedras do mar. Carregavam nas costas. Encaixavam uma na outra.
A aldeia inteira ficou acordada, ouvindo.
Toc. Toc. Toc.
A escada subia rápido. Rápido demais.
Cem degraus. Trezentos. Quinhentos.
Antes da meia-noite, já tinham passado dos oitocentos.
*(pausa)*
`[K06: um homem da aldeia escondido atrás de uma pedra perto do topo da escada, as mãos em volta da boca, o céu ainda escuro]`
Então um homem da aldeia subiu, escondido, até perto do alto.
Ficou atrás de uma pedra, esperando.
Os demônios carregavam a pedra do degrau novecentos e noventa e nove.
Encaixaram.
E, quando foram buscar a última…
o homem encheu o peito e imitou o galo.
— Có-có-ri-cóóó!
`[K07: os cinco oni parados no alto da escada, olhando para o céu ainda escuro, a última pedra caída aos pés deles]`
Os demônios pararam.
Olharam para o céu. Ainda estava escuro.
Mas o galo tinha cantado.
Eles largaram a última pedra. Ficaram um tempo ali, olhando para a aldeia lá embaixo.
E foram embora, montanha adentro.
*(pausa)*
`[K08: a escadaria de pedra antiga coberta de musgo entre cedros altos, subindo até um pequeno santuário de madeira, manhã de neve]`
A escada está lá até hoje.
Novecentos e noventa e nove degraus de pedra, subindo pelo meio dos cedros.
Falta um.
`[K09: uma família sentada no chão da casa na última noite do ano, a porta de correr se abrindo e dois Namahage de máscara vermelha e capa de palha entrando, as crianças agarradas à mãe]`
E todo ano, na última noite do ano, os demônios voltam.
Agora são os homens da aldeia que se vestem de oni. Máscara vermelha, capa de palha, uma faca de madeira na mão.
Eles se chamam Namahage.
Batem na porta e entram gritando:
— Tem criança preguiçosa aqui? Tem criança chorona?
As crianças choram, se escondem atrás da mãe. E o pai serve saquê para os demônios, e promete que os filhos vão se comportar no ano novo.
Aí os Namahage vão embora. E levam com eles a preguiça e as doenças do ano velho.
*(pausa)*
Eu chorei muito quando eles entraram na minha casa, pequena.
Hoje, quando escuto os passos deles na neve, eu deixo a porta destrancada.
E guardo um pouco de saquê.

`[VIGIA]` Em Oga, a escada ainda leva ao santuário de Akagami. Dizem que os Namahage nunca conseguiram terminá-la. A próxima história também é de criaturas que aparecem nessa noite… mas essas não batem na porta. Elas acendem luzes.

## 2. AS RAPOSAS DE ŌJI — conta: um lavrador de Ōji, nos arredores de Edo
`[K10: os campos de arroz de Ōji cobertos de geada numa noite sem lua, ao longe as luzes da cidade de Edo, uma árvore enorme e solitária no meio do campo]`
Eu plantava arroz em Ōji, nos arredores de Edo, a cidade que hoje chamam de Tóquio.
Naquele tempo, ali era só campo. Arrozal, bambu e um santuário de raposa no alto do morro.
E, no meio do campo, tinha uma árvore.
Uma árvore enorme, sozinha, de galhos largos. Um enoki.
`[K11: o santuário Inari de Ōji no alto do morro, portais vermelhos e estátuas de raposa de pedra com lenços vermelhos no pescoço]`
O santuário do morro era o santuário de Inari, o deus do arroz.
E as raposas são as mensageiras dele.
Dizem que todas as raposas da região, de todas as províncias em volta, têm que ir até lá uma vez por ano.
Na última noite do ano.
*(pausa)*
`[K12: dezenas de raposas brancas chegando pelo campo escuro de todas as direções, cada uma com uma pequena chama azulada flutuando perto da cabeça]`
Meu pai me levou para ver, quando eu era menino.
Era tarde da noite. Muito frio. A gente ficou escondido atrás de um monte de palha, sem fazer barulho.
E aí elas vieram.
Primeiro uma. Depois três. Depois dezenas.
Raposas. Vindas de todos os lados do campo.
E cada uma trazia, perto da cabeça, uma luzinha.
Uma chama pequena, azulada, que flutuava no ar. Sem fumaça. Sem barulho.
O fogo de raposa. O kitsunebi.
`[K13: as raposas reunidas debaixo da grande árvore enoki, as chamas azuladas iluminando os galhos de baixo para cima, algumas raposas de pé como gente, ajeitando roupas]`
Elas foram todas para debaixo do enoki.
E lá, debaixo da árvore, fizeram uma coisa que eu nunca esqueci.
Se arrumaram.
Como gente que vai a uma festa. Ajeitavam o pelo, umas nas outras. Algumas ficavam de pé. Meu pai jurava que algumas vestiam quimono.
Era ali que elas trocavam de roupa, antes de subir para o santuário.
*(pausa)*
`[K14: a fila de chamas azuladas subindo o morro escuro em direção ao santuário, como uma procissão de lanternas]`
Depois, uma atrás da outra, subiram o morro.
Uma fila comprida de luzinhas azuis, balançando no escuro, subindo devagar até o santuário.
Meu pai cochichou no meu ouvido:
— Conta as luzes.
Eu perguntei por quê.
— Quanto mais fogo de raposa, melhor a colheita do ano que vem.
Eu contei até onde sabia contar. E depois desisti.
Naquele ano, o arroz veio tão alto que dobrava os talos.
`[K15: um lavrador idoso, de manta nas costas, sozinho no campo de geada à noite, olhando para a árvore enorme com uma lanterna apagada na mão]`
Eu já sou velho.
E toda última noite do ano, eu ainda saio de casa, ando até o campo, e fico olhando para a árvore.
Às vezes, eu vejo uma luzinha.
Às vezes, nenhuma.
Mas eu nunca levo lanterna acesa. Não é educado.
Elas estão se arrumando.

`[VIGIA]` Hiroshige pintou essa noite em 1857: as raposas debaixo do enoki, cada uma com a sua chama, e o santuário lá no alto. Ainda hoje, em Ōji, na última noite do ano, as pessoas desfilam de máscara de raposa. A próxima história é sobre um fogo que não podia se apagar.

## 3. O FOGO DA ÚLTIMA NOITE (Ōmisoka no hi) — conta: a moça que tinha acabado de casar
`[K16: uma casa de fazenda grande e antiga no inverno, de telhado de palha grosso coberto de neve, fumaça saindo pela cumeeira]`
Eu tinha acabado de casar.
Vim morar na casa da família do meu marido. Uma casa grande, antiga, de telhado de palha.
E, no meu primeiro fim de ano, a minha sogra me chamou.
`[K17: a sogra idosa ajoelhada diante do fogo aceso no chão da casa (irori), entregando à jovem nora uma pinça de ferro, o rosto sério]`
Ela me levou até o fogo do meio da casa. O irori, o buraco no chão onde a brasa fica acesa.
E disse:
— Esse fogo está aceso há muitas gerações. Ele nunca se apagou.
Na última noite do ano, quem cuida dele é a noiva nova.
Se ele apagar… a sorte da casa vai embora com ele.
Eu disse que sim. Que eu ia cuidar.
*(pausa)*
`[K18: a jovem sozinha sentada ao lado do fogo à noite, cochilando, a cabeça caindo, as brasas ficando escuras]`
Todos foram dormir.
Eu fiquei sentada ao lado do fogo, com a pinça na mão.
Pus lenha. Esperei. Pus mais lenha.
Lá fora, o sino do templo tocava. Devagar.
E o calor do fogo… e o silêncio… e o sino…
Eu fechei os olhos só um pouquinho.
`[K19: o irori apagado, só cinza cinzenta, sem nenhuma brasa, a jovem acordando assustada com as mãos sobre a boca]`
Quando abri, o fogo estava apagado.
Nem uma brasa. Só cinza fria.
Eu soprei. Mexi na cinza. Nada.
Na nossa aldeia, não tinha como acender fogo de novo sem pedir aos vizinhos. E pedir fogo na última noite do ano… era chamar a desgraça para a casa deles.
Eu calcei as sandálias e saí correndo pela neve, sem saber para onde.
*(pausa)*
`[K20: uma estrada de neve à noite, ao longe uma luz vermelha se aproximando: um homem estranho segurando uma tocha, com uma grande caixa de madeira nas costas]`
Na estrada, vi uma luz vindo.
Uma tocha.
Era um homem. Alto, de chapéu de palha que escondia o rosto.
E, nas costas, ele carregava uma caixa comprida de madeira.
Um caixão.
Eu tremi inteira. Mas ele tinha fogo.
`[K21: o homem estranho e a moça frente a frente na neve, a tocha entre os dois, o caixão encostado numa árvore]`
Eu pedi, chorando, um pouco do fogo dele.
Ele ficou um tempo calado.
Depois disse, com uma voz baixa e calma:
— Eu te dou o fogo.
Mas você guarda esse caixão até o ano novo passar.
Eu não tinha escolha.
Disse que sim.
*(pausa)*
`[K22: a moça escondendo o caixão no fundo do celeiro escuro, debaixo de fardos de palha, a tocha acesa na outra mão]`
Ele me ajudou a levar o caixão até a casa.
Eu escondi no fundo do celeiro, debaixo da palha.
Acendi o irori de novo com a tocha dele. A brasa pegou.
Quando eu virei para agradecer… o homem não estava mais lá.
Não tinha nem pegada na neve.
Eu passei o resto da noite sentada ao lado do fogo, sem fechar os olhos.
E pensando no que tinha lá dentro.
`[K23: manhã clara do primeiro dia do ano, a família inteira no celeiro em volta do caixão, o sogro abrindo a tampa, uma luz dourada saindo lá de dentro]`
De manhã, eu contei tudo.
Meu sogro ficou branco. Pegou uma lanterna e foi até o celeiro. A família inteira atrás.
Tiraram a palha.
Abriram a tampa.
*(pausa)*
E o caixão estava cheio de ouro.
Moedas de ouro, até a borda. Brilhando com o sol da manhã.
Ninguém soube quem era aquele homem.
Mas a minha sogra me abraçou. E disse que o fogo tinha escolhido bem.
`[K24: anos depois, a mulher já madura ajoelhada diante do irori aceso, ensinando uma moça jovem a segurar a pinça de ferro]`
Hoje eu sou a sogra.
E toda última noite do ano, eu entrego a pinça para a noiva nova.
E conto essa história.
E digo para ela não dormir.
Mas, se dormir… e se alguém aparecer na estrada…
que diga sim.

`[VIGIA]` Esse conto é contado em várias regiões do Japão. Às vezes o caixão vira ouro, às vezes o morto vira ouro. Mas é sempre na última noite do ano, e sempre por causa de um fogo que não podia apagar. A próxima história também começa com uma batida na porta.

## 4. O HÓSPEDE DA ÚLTIMA NOITE (Ōmisoka no kyaku) — conta: um velho que fazia sandálias de palha
`[K25: uma casinha muito pobre na montanha, de paredes finas, um velho e uma velha sentados junto a um fogo pequeno, uma panela quase vazia]`
Eu e a minha velha éramos muito pobres.
Eu trançava sandálias de palha. Ela costurava para fora.
Naquele fim de ano, a gente não tinha nada. Nem arroz para o bolinho de Ano-Novo.
Só um pouco de soba, um punhado de lenha, e uma vela.
Mas a casa estava limpa. E a gente estava junto.
*(pausa)*
`[K26: a porta de correr entreaberta, um viajante na neve, sujo, de roupas rasgadas, a barba cheia de gelo, curvado de frio]`
Era quase meia-noite, quando bateram na porta.
Era um viajante.
Mais sujo do que eu já tinha visto alguém. A roupa rasgada, os pés enrolados em pano, a barba cheia de gelo.
Ele pediu só um canto para passar a noite.
Antes dele, ele já tinha batido na casa grande do vizinho rico, lá embaixo. E o vizinho tinha soltado os cachorros.
`[K27: o velho casal colocando o viajante sujo perto do fogo, a velha servindo a única tigela de soba]`
A gente olhou um para o outro.
Não tinha lugar. Não tinha comida.
Mas era a última noite do ano.
Eu abri a porta.
Pus ele do lado do fogo. A minha velha esquentou a soba e deu para ele a única tigela que tinha.
A gente comeu o caldo.
Ele não falou quase nada. Só agradeceu, deitou do lado do fogo e dormiu.
*(pausa)*
`[K28: o casal dormindo encostado na parede, cobertos com um pano fino, o fogo baixo, o viajante deitado de costas para eles, imóvel]`
A gente dormiu encostado na parede, enrolado no mesmo pano.
E eu lembro de ter pensado: pelo menos ninguém passou o ano sozinho na neve.
`[K29: o amanhecer do Ano-Novo entrando pela janela de papel, o velho casal acordando e olhando para o lugar onde o viajante dormia, uma luz dourada saindo dali]`
Quando acordei, a casa estava cheia de luz.
Uma luz amarela, quente, que não vinha da janela.
Vinha do lado do fogo. De onde o viajante tinha dormido.
Eu cheguei perto.
O viajante não estava mais lá.
No lugar dele, deitado no chão, tinha um homem de ouro.
Do tamanho dele, com o mesmo rosto. Ouro puro.
*(pausa)*
`[K30: o velho casal ajoelhado com as mãos juntas diante da figura dourada deitada no tatame, sem tocar nela]`
A gente não teve coragem de tocar.
Ficamos ajoelhados ali, com as mãos juntas, o primeiro sol do ano entrando pela porta.
Depois, eu entendi.
Na última noite do ano, os deuses do ano novo andam pelas estradas.
E às vezes, eles batem na porta de roupa rasgada. Só para ver quem abre.
`[K31: a casinha da montanha, anos depois, com telhado novo e um pequeno santuário na entrada, a porta aberta e uma tigela de soba no degrau]`
Com aquele ouro, a gente consertou o telhado. Comprou arroz. Ajudou a aldeia inteira no inverno seguinte.
O vizinho rico também veio pedir. A gente deu.
*(pausa)*
E, desde aquele ano, na última noite, eu nunca tranco a porta.
E sempre deixo uma tigela de soba a mais no fogo.
Vai que alguém bate.

`[VIGIA]` Essa história tem dezenas de versões pelo Japão, e o hóspede quase sempre é sujo, quase sempre é recusado pelo rico, e quase sempre vira ouro na casa do pobre. A última história desta noite é de quem desce do céu… para visitar as crianças.

## 5. OS TOSHIDON — conta: uma mãe da ilha de Shimo-Koshiki, no sul do Japão
`[K32: a ilha de Shimo-Koshiki no mar do sul, colinas verdes e escuras, uma aldeia de casas baixas na beira da praia, céu estrelado e frio]`
Eu moro numa ilha pequena, lá no sul do Japão.
Aqui quase não neva. O mar é escuro e o vento é salgado.
Mas, na última noite do ano, a gente também recebe visita.
`[K33: figuras altas descendo do céu estrelado sobre a ilha, montadas num cavalo sem cabeça, de máscaras enormes de nariz comprido e capas de folhas de palmeira]`
Dizem que eles moram no céu.
E que, na última noite do ano, descem até a ilha montados num cavalo sem cabeça.
Eles se chamam Toshidon. Os senhores do ano.
Têm o nariz comprido, comprido. Os dentes grandes. Uma capa de folhas de palmeira que faz um barulho de chuva quando eles andam.
Eles ficam o ano inteiro lá em cima, olhando as crianças da ilha.
E sabem de tudo.
*(pausa)*
`[K34: dentro de uma casa à noite, três crianças pequenas sentadas no tatame em fila, de mãos nos joelhos, olhando a porta; a mãe atrás delas, sorrindo escondido]`
Naquela noite, as crianças ficam sentadas, quietas, esperando.
Lá fora, começa um barulho.
Passos. Um sino. O chiado das folhas de palmeira.
E uma voz grossa, no lado de fora da janela:
— Tem criança aqui?
`[K35: dois Toshidon de máscara enorme entrando de joelhos na sala, se inclinando sobre as crianças, uma das crianças cobrindo os olhos com as mãos]`
Eles entram. De joelhos, porque são grandes demais para a porta.
E falam com cada criança pelo nome.
— Você não ajudou a sua mãe a carregar água.
— Você brigou com o seu irmão.
— E você… você chorou para não tomar banho.
As crianças arregalam os olhos. Como é que eles sabem?
Eu sei como. Mas não conto.
*(pausa)*
— Prometem melhorar no ano novo?
— Prometo…
— Então repete. Mais alto.
— Prometo!
`[K36: o Toshidon colocando um grande bolinho redondo de arroz (toshimochi) nas costas de uma criança curvada, as outras esperando a vez, a luz da lamparina]`
E aí vem o presente.
O Toshidon pede para a criança ficar de quatro, de costas.
E coloca nas costas dela um bolinho de arroz grande e redondo. O toshimochi.
Quem recebe o bolinho, ganha mais um ano.
Mais um ano de vida. Mais um ano para crescer.
*(pausa)*
Eles vão embora de costas, sem virar, pela porta.
E as crianças correm para a janela para ver o cavalo sem cabeça subindo.
Nunca ninguém viu.
`[K37: as crianças dormindo juntas debaixo do mesmo cobertor, o bolinho de arroz na mesa ao lado, a mãe olhando da porta, as estrelas na janela]`
Depois, elas dormem cedo. Cansadas de tanto medo e de tanta promessa.
E eu fico olhando para elas.
Eu também recebi o meu bolinho, quando era pequena.
E a minha mãe. E a mãe dela.
`[K38: o primeiro nascer do sol do ano sobre o mar da ilha, o céu laranja e rosa, uma criança na praia segurando o bolinho de arroz com as duas mãos]`
De manhã, o ano é novo.
O mar está igual. O vento está igual.
Mas as crianças acordam um ano mais velhas.
E eu agradeço baixinho, lá para cima, para quem desceu do céu e voltou.
Mais um ano.

## FECHO — O VIGIA
Igual ao #3: o fim do conto 5 volta ao livro, a capa fecha, só a vela fica e escurece. Depois entra a SALA DAS VELAS
(velas.py, noite 4): começa com 85 acesas e as 5 desta noite se apagam uma a uma, com sopro e fumaça. A voz entra
depois, bem calma. Na frase "Restam oitenta velas" aparece "百物語 · 第四夜 / Restam 80 velas." No fim, tela escura e
20 s de vento baixo e um último sino, bem longe, para quem dorme.

`[SALA DAS VELAS: as 5 velas desta noite se apagam, uma a uma; fumaça subindo; neve fina na janela]`
Cinco velas se apagaram esta noite.
Os demônios da escada… as raposas debaixo da árvore… o fogo e o caixão… o hóspede sujo… e os senhores do ano.
Todos eles chegaram na mesma noite.
A noite em que o ano velho vai embora, e alguma coisa bate na porta para ver quem abre.
Vinte histórias já foram contadas nesta casa.
Restam oitenta velas.
*(pausa)*
Lá fora, o sino do templo está terminando. Cento e seis. Cento e sete.
Falta uma.
Se essas histórias te fizeram companhia, se inscreve no Último Abrigo. Sem pressa.
Domingo que vem, mais cinco velas.
Deixa a porta destrancada esta noite. Só por garantia.
O abrigo está quieto. O ano está virando.
E, se você já dormiu…
boa noite. E feliz ano novo.
