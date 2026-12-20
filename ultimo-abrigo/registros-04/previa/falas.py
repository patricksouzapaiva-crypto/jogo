"""Registros do Abrigo 04 — falas (roteiro aprovado em 20/12, ROTEIRO_04.md, já com a conferência quadro a quadro).
Contagem regressiva 7 → 1. Só o que aparece nos quadros ou nas fontes; citações não confirmadas ficaram de fora."""

BLOCOS = {
    "abertura": [
        ("ab1", "Um vigia faz a ronda sozinho, num prédio da prefeitura, às onze da noite. Um clarão. E ele está no chão."),
        ("ab2", "Um corredor de hospital, vazio. Lá no fundo, uma maca começa a vir na direção de quem está filmando."),
        ("ab3", "Hoje são sete gravações, de lugares diferentes do mundo, da mais fácil de explicar até a que nem o "
                "prefeito da cidade conseguiu explicar."),
        ("ab4", "Você vai ver cada uma inteira primeiro. Depois a gente volta e olha de perto."),
        ("ab5", "Eu sou o Vigia. Estes são os Registros do Abrigo, número quatro."),
    ],
    "caso7": [
        ("s1", "Número sete. Santa Luzia, na região metropolitana de Belo Horizonte. Rua Santa Luzia, bairro Conjunto "
               "Cristina. Uma rua de casas de muro baixo, portão de garagem, poste na calçada."),
        ("s2", "Sete de maio de 2020, seis e quarenta da noite. Era o começo da pandemia. A rua estava completamente "
               "vazia. A câmera é da casa da dona Maria Salete."),
        ("s3", "Volta comigo."),
        ("s4", "Repara embaixo, no meio da rua. Uma forma escura, baixa, que entra no quadro. Ela não anda reto. Vai "
               "em zigue-zague, rápido."),
        ("s5", "E vai pro lado do poste. E some. Do outro lado do poste, não sai nada."),
        ("s6", "A dona Maria Salete viu as imagens e disse que ficou apavorada. Pra ela, aquilo é coisa de outro "
               "mundo. O vídeo foi parar na televisão."),
        ("s7", "Quem duvida diz: é um gato, ou um cachorro pequeno, passando muito perto da lente. Ou uma sacola "
               "levada pelo vento. A câmera é velha, a luz é amarela, e qualquer coisa perto do vidro vira um borrão "
               "grande. Só que gato não some atrás de poste. E sacola não muda de direção três vezes."),
        ("s8", "Bicho, sacola, ou outra coisa? Você passaria nessa rua às seis e quarenta?"),
        ("s9", "Duas lamparinas. Arquivado."),
    ],
    "caso6": [
        ("m1", "Número seis. Uma casa no interior do México. A câmera de segurança aponta pros fundos: uma cerca, um "
               "terreno de mato alto. Ninguém mora do outro lado da cerca."),
        ("m2", "Vinte e dois de agosto de 2024. Quatro e vinte e seis da manhã. O dono da casa estava revendo as "
               "gravações da noite quando parou nesta parte. Ele filmou a tela com o celular."),
        ("m3", "Volta comigo."),
        ("m4", "Primeiro, o dedo dele aponta pro meio do terreno. Um pontinho de luz, parado em cima do mato."),
        ("m5", "Agora o mesmo lugar, mais perto. Onde estava a luz, tem uma criança andando."),
        ("m6", "E repara nas cabeças. Em vários quadros, são duas, uma colada na outra. Pequenas, do tamanho de "
               "criança, andando juntas no meio do mato, às quatro da manhã."),
        ("m7", "E depois, o dedo volta pro mesmo lugar. O terreno vazio. A luz não volta."),
        ("m8", "O vídeo foi visto quase cinco milhões de vezes, e virou notícia fora do México."),
        ("m9", "O cético diz: são crianças de verdade, da vizinhança, e a luz é o reflexo do infravermelho no olho de "
               "um bicho, ou uma lanterna. O celular filmando a tela deixa tudo mais borrado e mais estranho do que é. "
               "Mas aí fica a pergunta: o que duas crianças estariam fazendo sozinhas, no mato, às quatro e vinte e "
               "seis da manhã?"),
        ("m10", "Quem são essas crianças? E de onde veio aquela luz?"),
        ("m11", "Três lamparinas. Arquivado."),
    ],
    "caso5": [
        ("t1", "Número cinco. Tennessee, nos Estados Unidos. Uma mulher pediu comida e mandaram esperar vinte e cinco "
               "minutos. Ela não quis voltar pra casa. Parou o carro numa rua atrás do parque, perto do restaurante, e "
               "ficou esperando. Era noite. A rua estava vazia."),
        ("t2", "Ela conta que, do nada, apareceu uma senhora de roupa antiga, andando pela calçada, sozinha. E ela "
               "começou a gravar."),
        ("t3", "Volta comigo."),
        ("t4", "Repara no jeito que ela anda. Vestido comprido, até os pés. Um braço só balançando, pra frente e pra "
               "trás, rápido, sempre no mesmo ritmo. O outro parado."),
        ("t5", "A câmera treme, volta, e ela está chegando perto da placa de pare, debaixo das árvores."),
        ("t6", "E aqui, olha bem. Ela vai ficando cinza, transparente. E some. A calçada continua. Vazia."),
        ("t7", "Ela postou o vídeo, e mais de dois milhões de pessoas viram."),
        ("t8", "O cético diz: é a câmera do celular. No escuro, ela perde o foco, a pessoa entra na sombra das "
               "árvores e o aparelho não consegue mais enxergar. Ela continuou andando, só que no preto. Pode ser. Mas "
               "a câmera fica parada naquela calçada, iluminada, por mais de dez segundos. E ninguém aparece."),
        ("t9", "Pra onde ela foi? E você ia descer do carro pra olhar?"),
        ("t10", "Três lamparinas. Arquivado."),
    ],
    "caso4": [
        ("q1", "Número quatro. Este é o único registro de hoje que ninguém sabe de onde veio. Uma câmera de segurança "
               "num quintal. Folhas secas no chão, uma mesa de jardim, árvores no fundo. Madrugada."),
        ("q2", "O vídeo apareceu no fim de agosto de 2025, com uma frase só: já reparou na forma dos pés?"),
        ("q3", "Volta comigo. Devagar."),
        ("q4", "No fundo, entre as árvores, uma figura clara, pálida. Ela vem andando, devagar, da esquerda pra "
               "direita."),
        ("q5", "Agora, procura a cabeça. Tem ombros. Tem as pernas indo pra frente. Em cima dos ombros, não tem nada."),
        ("q6", "E as pernas. Repara como elas dobram. Não é o jeito de gente andar."),
        ("q7", "E ela continua, sem pressa, até sair do quadro."),
        ("q8", "Ninguém disse de onde é a câmera. Nem de quem é o quintal."),
        ("q9", "O cético diz: é uma pessoa de casaco claro, com capuz, curvada, e a câmera de visão noturna estoura o "
               "branco. A cabeça some porque está abaixada e escura. As pernas estranhas são o borrão do movimento. "
               "Pode ser. Mas presta atenção no ritmo. Ela não para, não olha, não vira. Anda como se soubesse "
               "exatamente pra onde está indo."),
        ("q10", "Você sairia nesse quintal de madrugada?"),
        ("q11", "Quatro lamparinas. Arquivado."),
    ],
    "caso3": [
        ("p1", "Número três. Santa Cruz de Mompox, no norte da Colômbia. Uma cidade colonial, à beira do rio "
               "Magdalena, com casarões de mais de quatrocentos anos. Mompox tem fama de cidade de assombração. Tem "
               "até uma casa que o povo chama de Casa do Diabo. Mas este registro não é de noite."),
        ("p2", "Três de março de 2021. Quatro e meia da tarde, sol forte. Um casarão da cidade, com câmeras dentro e "
               "fora. O dono, Andrés Jiménez, postou assim: na nossa casa de Mompox tem um fantasma. O descarado já "
               "não se importa de aprontar de dia ou de noite. Hoje ele se deixou pegar pelas câmeras."),
        ("p3", "Volta comigo."),
        ("p4", "Pessoas passam de bicicleta. Rua normal, sol forte."),
        ("p5", "E agora, repara na porta da casa. Uma vitrine de vidro, dessas de balcão, sai lá de dentro. Ela tomba "
               "pra frente e cai na calçada. Na porta, não tem ninguém."),
        ("p6", "Agora, a câmera de dentro. O mesmo minuto, a mesma porta, vista do corredor."),
        ("p7", "A vitrine está parada na entrada, de pé. Uma pessoa está sentada numa cadeira, do outro lado da porta."),
        ("p8", "E a vitrine inclina. E cai pra rua. A pessoa estava sentada. Ninguém encostou."),
        ("p9", "Só então ela se levanta e vai até a porta olhar."),
        ("p10", "Os vizinhos de Mompox não se assustaram tanto. Na cidade, quase toda casa velha tem uma história. Os "
                "que não são de lá ficaram com uma dúvida só: por que um fantasma ia aparecer às quatro da tarde?"),
        ("p11", "O cético diz: a vitrine estava mal apoiada, o piso da entrada desce pra rua, e um vento ou um caminhão "
                "passando bastou pra ela tombar. Ou uma brincadeira de família pra viralizar: o dono é muito tranquilo "
                "pra quem acabou de ver um fantasma. Pode ser. Mas a vitrine estava ali parada. E caiu justo quando "
                "não tinha ninguém perto."),
        ("p12", "Vento, piso torto, ou alguém que ninguém vê? Você moraria nesse casarão?"),
        ("p13", "Quatro lamparinas. Arquivado."),
    ],
    "caso2": [
        ("h1", "Número dois. La Plata, Argentina. O Hospital San Martín é um dos maiores e mais antigos da província "
               "de Buenos Aires. Embaixo dele tem corredores compridos, de azulejo, que ligam um prédio ao outro. Por "
               "eles passam macas, roupa suja e material, de um prédio pro outro."),
        ("h2", "Terça-feira, dezesseis de janeiro de 2024. Alguém da equipe ia passando por um desses corredores. O "
               "corredor estava vazio. A pessoa pegou o celular."),
        ("h3", "Volta comigo."),
        ("h4", "O corredor. Luz branca, fria. Lá no fundo, bem longe, tem uma maca encostada."),
        ("h5", "Agora repara. A maca está vindo. Devagar, sem ninguém empurrando, ela vai descendo o corredor, na "
               "direção de quem está filmando."),
        ("h6", "Cada vez mais perto. Ninguém atrás dela. Ninguém na frente."),
        ("h7", "Quem filma vai até ela. Em cima, panos brancos, amassados. E a maca, parada de novo, encostada na "
               "parede."),
        ("h8", "O vídeo correu as redes da Argentina. Os funcionários confirmaram duas coisas. A primeira: aquele "
               "corredor não tem descida. O piso é reto. A segunda: de noite, ali embaixo, se ouvem barulhos que "
               "ninguém sabe explicar."),
        ("h9", "O cético diz: piso de hospital velho sempre tem um desnível que não se vê. Uma corrente de ar nos "
               "túneis basta pra pôr uma maca de rodinhas em movimento. Pode ser. Mas pensa nisso: quem trabalha lá "
               "passa por esse corredor todo dia. E foram eles que disseram que o chão é reto."),
        ("h10", "Você andaria nesse corredor sozinho, de noite?"),
        ("h11", "Cinco lamparinas. Arquivado."),
    ],
    "caso1": [
        ("a1", "Número um. Armênia, no centro da Colômbia, a capital do Quindío. O CAM é o prédio da prefeitura: "
               "escritórios, arquivos, corredores. De noite, só ficam os vigias."),
        ("a2", "Fazia tempo que os funcionários e os próprios vigias comentavam: tinha uma presença naquele prédio. "
               "Alguma coisa que se sentia, mas que nunca ninguém tinha visto."),
        ("a3", "Segunda-feira, dois de agosto de 2021. Onze e vinte e três da noite. Um vigia faz a ronda de rotina, "
               "sozinho, num pátio do térreo. A câmera oito está gravando."),
        ("a4", "Volta comigo."),
        ("a5", "O vigia anda pelo pátio, de um lado pro outro. Repara: não tem ninguém com ele."),
        ("a6", "Ele volta pro meio do pátio."),
        ("a7", "E aqui. Um clarão branco toma a imagem inteira. Quando a imagem volta, ele já está no chão, perto da "
               "parede. Não tem mais ninguém no quadro."),
        ("a8", "Ele fica no chão. Tenta levantar. Se arrasta."),
        ("a9", "Os colegas chegam correndo, por causa do barulho."),
        ("a10", "Quem divulgou o vídeo não foi um anônimo. Foi o próprio prefeito de Armênia, José Manuel Ríos."),
        ("a11", "Ele disse que o vídeo estava à disposição de quem quisesse investigar. E que o bispo da cidade, "
                "monsenhor Carlos Arturo Quintero, já conhecia o caso. O prédio da prefeitura foi abençoado."),
        ("a12", "O cético diz: o vigia teve um desmaio, uma tontura, um ataque. Ou escorregou, e o susto fez o resto. "
                "Teve até quem dissesse que era tudo combinado. Mas foi o próprio prefeito quem pôs esse vídeo na "
                "internet. E chamou o bispo."),
        ("a13", "O que derrubou esse homem? Você faria a ronda dele amanhã?"),
        ("a14", "Cinco lamparinas. Arquivado."),
    ],
    "final": [
        ("f1", "Sete gravações. Uma rua, um terreno, uma calçada, um quintal, um casarão, um corredor e uma prefeitura."),
        ("f2", "Quase todas no escuro. Uma à tarde, com sol. E nenhuma com explicação que feche."),
        ("f3", "Se você trabalha de noite, sozinho, num prédio grande, presta atenção nas câmeras."),
        ("f4", "E se um dia elas pegarem alguma coisa, manda pro Abrigo: ultimo abrigo o f c, arroba gmail ponto com."),
        ("f5", "Arquivado."),
    ],
}
