"""Registros do Abrigo 01 — falas da prévia, tiradas do roteiro do Claude Docs, com os ajustes que a conferência
dos arquivos pediu (Santa Fé sem "saguão/madrugada", Neverland sem "atravessa a parede", 209 com o vulto depois
do grito). Na v2, os casos fracos (CAIC, Santa Fé, Neverland) saíram para dar lugar a três vídeos virais mais fortes:
a escola de Cork, a criatura de Kentucky e o poltergeist de Manchester. Cada bloco vira um pedido de voz; cada fala tem um id usado pela montagem."""

BLOCOS = {
    "abertura": [
        ("ab1", "Seis gravações. Milhões de pessoas juraram que eram reais."),
        ("ab2", "Quem filmou, quem postou, quem estava lá: cada um conta uma história. E quanto mais de perto a gente "
                "olha, mais difícil fica tirar os olhos da tela."),
        ("ab3", "Tudo o que chega até o Último Abrigo passa por aqui antes de ser guardado. Cada registro é olhado de "
                "perto, quadro por quadro. A gente procura a origem, quem filmou, o que contaram depois."),
        ("ab4", "E quando não sobra mais nada para olhar, ele é arquivado. Mas arquivar não é esquecer."),
        ("ab5", "Você vai ver as imagens originais. E no fim de cada uma, ela recebe de uma a cinco lamparinas, pelo "
                "quanto ela perturba. Quero saber se você daria a mesma nota."),
        ("ab6", "A primeira veio de um palácio com quase quinhentos anos."),
    ],
    "caso1": [
        ("a1", "Inverno de 2003. O Palácio de Hampton Court, na beira do rio Tâmisa, já estava fechado para visitantes."),
        ("a2", "Segundo o próprio palácio, durante três dias seguidos, os funcionários foram chamados para fechar a "
               "mesma porta corta-fogo, perto do Pátio do Relógio. Uma porta dupla, pesada, que não deveria estar aberta."),
        ("a3", "E uma câmera estava apontada para ela."),
        ("a4", "No primeiro dia, segundo o palácio, as portas simplesmente se abriram. Com força."),
        ("a5", "No dia seguinte, elas se abriram de novo. Só que, dessa vez, alguém apareceu no meio delas."),
        ("a6", "Uma figura de casaco comprido, pesado, que lembra roupa de séculos atrás. Olha o rosto. Pálido demais "
               "para a pouca luz daquele corredor."),
        ("a7", "Ela segura as portas, olha para o lado… e fecha tudo de novo."),
        ("a8", "No terceiro dia, as portas voltaram a abrir. E, segundo o palácio, uma visitante deixou escrito no "
               "livro de visitas que achava ter visto um fantasma por ali."),
        ("a9", "Quando as imagens foram divulgadas, a imprensa do mundo inteiro deu um apelido à figura: Skeletor."),
        ("a10", "Agora, o contexto que pesa aqui. Hampton Court é dito um dos lugares mais assombrados da Inglaterra. "
                "A lenda mais famosa é a de Catarina Howard, quinta esposa do rei Henrique Oitavo, presa no palácio "
                "antes de ser executada em 1542. Dizem que ela correu por um corredor tentando chegar até o rei para "
                "pedir perdão, e que até hoje há quem ouça gritos nessa galeria."),
        ("a11", "Mas vamos com calma. A explicação mais citada é simples: um funcionário ou visitante fantasiado. O "
                "palácio recebe gente vestida com roupas de época. Só que, até onde eu consegui verificar, ninguém "
                "nunca apareceu dizendo: era eu. Nenhum nome, nenhuma confissão, mais de vinte anos depois."),
        ("a12", "A pergunta que fica: quem abriu aquelas portas nos dias em que ninguém aparece na imagem?"),
        ("a13", "Na Escala do Abrigo, esse registro fica com quatro lamparinas. E pra você? Quantas ele merece? "
                "Deixa a sua nota nos comentários."),
        ("a14", "A próxima gravação também tem uma porta. Só que essa fica num corredor de hotel. E o que sai dela "
                "não fecha nada. Grita."),
    ],
    "caso2": [
        ("b1", "Olha esse corredor."),
        ("b2", "Segundo a descrição do vídeo, essa gravação foi enviada pelo gerente de segurança de um hotel em "
               "Illinois. O hotel teria umas oitenta câmeras nos corredores. E os hóspedes estariam reclamando de "
               "gritos vindos de um quarto. O 209."),
        ("b3", "Fique olhando para essa porta."),
        ("b4", "A porta continua fechada. Ninguém no corredor. Mas quase um minuto depois, ela mostra outra coisa."),
        ("b5", "Esse é o quadro que fez o vídeo rodar o mundo."),
        ("b6", "O vídeo foi postado em 2012 e ficou conhecido como o fantasma que grita do quarto 209. Mas a parte "
               "estranha da história não é o grito. É o que aconteceu nove anos depois."),
        ("b7", "Em maio de 2021, alguém repostou o vídeo no TikTok como se fosse novo. Segundo o site de checagem "
               "Snopes, ele passou de dois milhões de visualizações em vinte e quatro horas. Os comentários estavam "
               "cheios de gente pedindo o endereço do hotel. Gente jurando que tinha ficado naquele quarto."),
        ("b8", "Nove anos. A mesma gravação, o mesmo corredor, o mesmo grito. E de repente, milhares de desconhecidos "
               "dizendo que já tinham dormido atrás daquela porta."),
        ("b9", "A pergunta que fica: se o hotel tinha mesmo oitenta câmeras, o que as outras setenta e nove gravaram "
               "naquela noite?"),
        ("b10", "Cinco lamparinas. Por causa desse grito, e por causa de todo mundo que jurou ter dormido naquele "
                "quarto. Você daria menos?"),
        ("b11", "O próximo registro também é de uma câmera de segurança. Só que ela fica dentro de uma escola, às "
                "três da manhã. E ela pegou alguma coisa se mexendo sozinha."),
    ],
    "caso3": [
        ("c1", "Domingo, primeiro de outubro de 2017. Três da manhã. Uma escola em Cork, no sul da Irlanda, a "
               "Deerpark. Prédio trancado, alarme ligado, nenhum aluno, nenhum funcionário."),
        ("c2", "A câmera de segurança olha para um corredor. Armários, uma estante, e no meio do chão, uma placa "
               "amarela de piso molhado."),
        ("c3", "Fica de olho na placa."),
        ("c4", "Durante mais de um minuto, nada acontece. E então…"),
        ("c5", "A placa é arrancada do lugar. Ela atravessa o corredor deslizando, como se alguém tivesse chutado, "
               "e sai do quadro. E não tem ninguém ali."),
        ("c6", "No dia seguinte, a própria escola postou o vídeo, com uma pergunta: pegadinha ou poltergeist? Segundo "
               "o diretor, foram os sensores de movimento que dispararam naquela madrugada. Foi assim que eles foram "
               "olhar a gravação."),
        ("c7", "O vídeo correu a Irlanda e depois o mundo. E aí vieram os céticos. Sites de checagem apontaram sinais "
               "de que a imagem podia ter sido editada. E lembraram que a escola preparava um evento de Halloween "
               "naquele mês."),
        ("c8", "Talvez seja isso. Mas os sensores dispararam. E a placa não está mais no lugar onde estava."),
        ("c9", "A pergunta que fica: se foi montagem, por que tanta gente que estudou ali jura que aquele corredor "
               "sempre foi estranho de noite?"),
        ("c10", "Três lamparinas. Pode ser brincadeira, mas eu não ia querer passar por esse corredor às três da "
                "manhã. E você, quantas daria?"),
        ("c11", "O próximo registro não tem corredor nenhum. É uma rua, de noite, nos Estados Unidos. E o que "
                "aparece nela anda de um jeito que nenhuma pessoa anda."),
    ],
    "caso4": [
        ("d1", "Julho de 2022. Morehead, uma cidade pequena no estado de Kentucky. Um homem da região posta no "
               "Facebook a imagem de uma câmera de segurança, gravada de noite, na frente de uma cabana."),
        ("d2", "Olha para o meio da rua."),
        ("d3", "Tem alguma coisa ali. Branca, pálida, sem roupa nenhuma. Agachada, com as pernas dobradas de um jeito "
               "errado."),
        ("d4", "E ela anda. Torta. Devagar. Em direção ao carro."),
        ("d5", "Quando a imagem chega mais perto, dá pra ver melhor. Os braços compridos demais. A cabeça baixa. O "
               "corpo inteiro torto, como se não soubesse ficar de pé."),
        ("d6", "A gravação foi compartilhada por páginas de mistério e se espalhou rápido. Nos comentários, muita "
               "gente lembrou de uma lenda antiga das montanhas americanas: criaturas pálidas, magras, que andam "
               "abaixadas. Gente que jurou já ter visto uma na beira da estrada."),
        ("d7", "Os céticos têm a sua resposta. A imagem treme demais para uma câmera fixa, o que sugere que alguém "
               "filmou a tela com o celular. E aquilo poderia ser uma pessoa com uma roupa colada, fazendo uma "
               "brincadeira de mau gosto."),
        ("d8", "Pode ser. Mas até onde eu consegui verificar, ninguém nunca apareceu dizendo: era eu, naquela rua, "
               "naquela noite."),
        ("d9", "A pergunta que fica: se era uma pessoa, por que ela não andava como uma?"),
        ("d10", "Quatro lamparinas. É a imagem desta lista que eu menos queria ver de novo antes de dormir. E pra "
                "você?"),
        ("d11", "O próximo caso também tem alguém que a câmera não explica. Só que, dessa vez, quem está na imagem é "
                "um vigia de hospital. E a pessoa que ele atende… não aparece."),
    ],
    "caso5": [
        ("e1", "Novembro de 2022. Um hospital particular em Buenos Aires. Três da manhã de um sábado."),
        ("e2", "Segundo a TN, foi nessa hora que a porta automática da entrada se abriu."),
        ("e3", "Na imagem, a gente vê o vigia. Ele se levanta, afasta a fita de segurança… e parece atender alguém."),
        ("e4", "Segundo a TN, ele anota o nome e o documento dessa pessoa. E oferece uma cadeira de rodas."),
        ("e5", "E é aí que a história pesa. Na gravação que viralizou, ninguém aparece na frente dele."),
        ("e6", "Segundo a TN, os médicos disseram depois que nenhum paciente tinha chegado. E o nome e o documento "
               "que o vigia anotou seriam de uma pessoa que tinha morrido naquele mesmo sanatório na sexta de manhã. "
               "Um dia antes."),
        ("e7", "O vídeo explodiu nas redes da Argentina e logo chegou aqui."),
        ("e8", "Segundo o site Portal 6, o próprio hospital confirmou que as imagens são verdadeiras. Foram gravadas "
               "ali, naquela entrada, naquela madrugada."),
        ("e9", "E é isso que pesa nesse caso. As imagens existem. Um vigia, sozinho, atendendo alguém. Anotando um "
               "nome. Oferecendo uma cadeira de rodas. Para um espaço onde a câmera não mostra ninguém."),
        ("e10", "A pergunta que fica: se ninguém chegou ao hospital naquela madrugada, de quem era o nome que o vigia "
                "anotou?"),
        ("e11", "Cinco lamparinas. Escreve nos comentários se você concorda, ou se pra você esse é o pior de todos."),
        ("e12", "O último registro de hoje também é de madrugada, num prédio vazio. Só que lá não foi uma câmera. "
                "Foram várias. E todas viram a mesma coisa acontecer."),
    ],
    "caso6": [
        ("f1", "Madrugada de primeiro de novembro de 2012. Manchester, na Inglaterra. Um prédio comercial na Liverpool "
               "Road, onde funciona o escritório de uma empresa. Todo mundo já foi para casa."),
        ("f2", "As câmeras de visão noturna continuam ligadas. Uma em cada sala. Corredores vazios, mesas vazias, "
               "cadeiras no lugar."),
        ("f3", "Mas olha o chão da recepção. Tem papel espalhado. E ninguém entrou ali."),
        ("f4", "E então…"),
        ("f5", "Os papéis explodem no ar. Voam de cima do balcão, rodopiam, se espalham pela sala inteira. Sem vento, "
               "sem janela aberta, sem ninguém."),
        ("f6", "O vídeo foi parar na internet com o nome de poltergeist de Manchester e passou de milhões de "
               "visualizações. Ele é montado com várias câmeras, uma depois da outra, como uma ronda pelo escritório "
               "vazio."),
        ("f7", "Os céticos desconfiaram na hora. O escritório era de uma empresa, e as paredes estavam cheias de "
               "cartazes com a marca dela. Para muita gente, aquilo tinha cara de propaganda. Mas ninguém nunca "
               "mostrou como os papéis foram jogados."),
        ("f8", "A pergunta que fica: se foi uma brincadeira, quem ficou escondido a noite inteira naquele "
               "escritório, esperando a câmera certa?"),
        ("f9", "Quatro lamparinas. E a sua nota, qual é?"),
    ],
    "fecho": [
        ("z1", "Uma porta corta-fogo. Um corredor de hotel. Uma placa atravessando uma escola vazia. Uma coisa "
               "pálida numa rua de Kentucky. Um vigia atendendo ninguém. Papéis voando num escritório sem ninguém. Tudo isso fica aqui agora, na estante, junto com o "
               "resto."),
        ("z2", "Agora é com você. Qual desses casos não vai te deixar dormir hoje? Me conta nos comentários. E se "
               "tiver um que você acha que devia estar nessa estante, conta também."),
        ("z3", "E se você já filmou alguma coisa que não sai da sua cabeça, manda para o e-mail na descrição. Talvez "
               "ela entre na próxima pilha de fitas."),
        ("z4", "Até lá, deixe a luz do corredor acesa."),
        ("z5", "Os trechos usados aqui pertencem a quem os gravou ou publicou, e aparecem para análise e comentário. "
               "Se você é dono de algum desses vídeos e não quer que ele apareça, entre em contato conosco pelo "
               "e-mail que está na descrição."),
    ],
}
