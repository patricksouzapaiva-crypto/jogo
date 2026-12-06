"""Registros do Abrigo 01 — falas da prévia, tiradas do roteiro do Claude Docs, com os ajustes que a conferência
dos arquivos pediu (Santa Fé sem "saguão/madrugada", Neverland sem "atravessa a parede", 209 com o vulto depois
do grito). Cada bloco vira um pedido de voz; cada fala tem um id usado pela montagem."""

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
        ("b11", "O próximo registro não veio de hotel nenhum. Foi gravado com celular, de noite, dentro de uma escola "
                "pública no Paraná. E quem estava filmando parecia apavorado."),
    ],
    "caso3": [
        ("c1", "Março de 2017. É noite em Araucária, colada em Curitiba. O complexo do CAIC, que reúne escola e "
               "creche, está vazio. Os alunos foram embora há horas."),
        ("c2", "Quem filma está num corredor de uma antiga unidade de saúde, dentro do complexo."),
        ("c3", "As luzes começam a piscar. E na parede, a portinha de metal da caixa do hidrante abre… e bate. Com "
               "força. De novo. E de novo."),
        ("c4", "Segundo a Gazeta do Povo, o vídeo viralizou numa segunda-feira, 13 de março. E correu o país como o "
               "fantasma de uma escola de Araucária."),
        ("c5", "Uma caixa vermelha de hidrante, igual à de qualquer escola do Brasil. Num corredor igual ao que você "
               "frequentou."),
        ("c6", "Repara de novo na portinha. Ela não abre uma vez só. Ela abre, bate e volta a abrir, como se alguma "
               "coisa lá dentro quisesse sair."),
        ("c7", "Uma porta de metal, pesada, batendo sem parar. E do outro lado do celular, alguém que não parava de "
               "filmar."),
        ("c8", "A pergunta que fica: quantas noites aquela caixa já tinha passado batendo antes de alguém resolver "
               "filmar?"),
        ("c9", "Três lamparinas. Mas eu sei que, pra quem estudou numa escola igual, essa porta pode valer mais. Qual "
               "é a sua nota?"),
        ("c10", "O próximo registro é o mais silencioso desta lista. Não tem grito, não tem porta batendo. Só uma luz "
                "que não deveria estar ali."),
    ],
    "caso4": [
        ("d1", "Junho de 2007. A câmera de segurança do fórum de Santa Fé. Imagem fixa, ninguém por perto, nada se "
               "mexe."),
        ("d2", "Até que uma luz aparece."),
        ("d3", "Ela não anda em linha reta. Flutua, para no ar, muda de direção como se estivesse procurando alguma "
               "coisa. E depois some."),
        ("d4", "O vídeo foi divulgado pelo jornal da cidade e se espalhou pelo mundo. Para muita gente, era a prova "
               "que faltava: um espírito gravado por uma câmera oficial, num prédio do governo, sem ninguém por perto "
               "para armar nada."),
        ("d5", "E o que mais incomoda é o jeito como ela se move. Não cai, não sobe, não segue linha nenhuma. Para no "
               "meio do caminho, como se estivesse olhando em volta."),
        ("d6", "Agora olha de novo. Devagar."),
        ("d7", "Ninguém por perto. Só a câmera estava lá para ver essa luz passear."),
        ("d8", "A pergunta que fica: se ela estava procurando alguma coisa ali, será que encontrou?"),
        ("d9", "Duas lamparinas. É o mais calmo da lista, e mesmo assim eu não queria estar sozinho ali. E você, "
               "quantas daria?"),
        ("d10", "O próximo caso não tem luz flutuando. Tem um vigia de hospital, de carne e osso, atendendo alguém "
                "que a câmera não mostra."),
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
        ("e12", "O último registro de hoje é o mais visto desta lista. Foi gravado por uma equipe de televisão "
                "profissional, dentro da casa de um dos homens mais famosos do planeta, poucas semanas depois da "
                "morte dele."),
    ],
    "caso6": [
        ("f1", "Michael Jackson morreu em 25 de junho de 2009. Algumas semanas depois, uma equipe do programa Larry "
               "King Live, da CNN, entrou em Neverland, o rancho onde ele tinha vivido, para gravar imagens da casa "
               "vazia."),
        ("f2", "Câmera profissional. Equipe experiente. Nada de celular tremendo."),
        ("f3", "Em um dos corredores, lá no fundo, uma sombra aparece. Escura, com forma de gente. E em menos de um "
               "segundo, desaparece."),
        ("f4", "O trecho foi parar na internet e virou um fenômeno. Segundo o site canadense The Tyee, ele passou de "
               "onze milhões de visualizações. Muita gente disse ter reconhecido a silhueta. Muita gente disse que "
               "era ele."),
        ("f5", "Muita gente tentou achar alguém da equipe naquele corredor, na hora da sombra. Até onde eu consegui "
               "verificar, ninguém da equipe veio a público dizer que era a própria sombra. Ela nunca ganhou um nome."),
        ("f6", "E a casa continua lá. Do mesmo jeito."),
        ("f7", "A pergunta que fica: se não era ninguém da equipe, quem ainda andava pelos corredores de Neverland?"),
        ("f8", "Quatro lamparinas. E a sua nota, qual é?"),
    ],
    "fecho": [
        ("z1", "Uma porta corta-fogo. Um corredor de hotel. Uma caixa de hidrante. Uma luz num fórum. Um vigia "
               "atendendo ninguém. Uma sombra numa casa sem dono. Tudo isso fica aqui agora, na estante, junto com o "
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
