"""Registros do Abrigo 02 — falas da prévia. Formato pedido em 07/12: cada registro chega ao Abrigo (ficha 02-X),
o Vigia apresenta e dá o contexto, o vídeo RODA INTEIRO sem narração, depois volta, repete as partes sinistras
devagar e comenta em cima; no fim, a pergunta para o público e o veredito de 1 a 5 lamparinas, e ARQUIVADO.
Olegário saiu (a própria TV mostrou que era o seu Gaspar, 76 anos, na caminhada) e entrou Icoaraci.
Fatos conferidos nas próprias fontes (quadros e legendas); o que não deu para confirmar ficou de fora."""

BLOCOS = {
    "abertura": [
        ("ab1", "Esse rosto estava na janela de um porão. A pessoa que filmou passou a lanterna por ele… e não viu."),
        ("ab2", "Hoje chegaram sete registros ao Último Abrigo. Em quase todos, quem gravou só percebeu depois."),
        ("ab3", "O combinado é o de sempre. Você vê cada gravação inteira, do jeito que ela chegou. Sem corte, sem "
                "lupa. Tenta achar sozinho."),
        ("ab4", "Depois a gente volta a fita, olha de perto, e cada registro recebe de uma a cinco lamparinas, pelo "
                "quanto ele perturba. No fim, ele é arquivado."),
        ("ab5", "Eu sou o Vigia. Estes são os Registros do Abrigo, número dois."),
    ],
    "caso1": [
        ("a1", "O primeiro chegou do Pará. Icoaraci, em Belém, outubro de 2022. É noite. Alguém está de moto, "
               "filmando a pista vazia, e passa em frente ao Cemitério Público do bairro."),
        ("a2", "São só nove segundos. Olha a beira da pista."),
        ("a3", "Viu? Volta comigo."),
        ("a4", "Lá no fundo, do lado direito da pista. Uma mancha branca. Parada."),
        ("a5", "A moto chega mais perto. E ela não se mexe."),
        ("a6", "Vestido branco, comprido. Cabelo preto, volumoso, caído pra frente. Parada na beira da pista, em "
               "frente ao cemitério, no meio da noite."),
        ("a7", "O vídeo viralizou na mesma semana, e o jornal O Liberal publicou. Em Belém, muita gente lembrou da "
               "mesma lenda: a Mulher do Táxi, a moça que pega uma corrida e desce no cemitério. Um internauta já "
               "deu outro apelido: a moça do uber moto."),
        ("a8", "Os céticos dizem que é alguém fantasiado, parado ali pra assustar quem passa. Até onde eu achei, "
               "ninguém apareceu dizendo que era ela."),
        ("a9", "Visagem ou pegadinha? E você, parava a moto?"),
        ("a10", "Na Escala do Abrigo, esse registro fica com três lamparinas. Arquivado."),
    ],
    "caso2": [
        ("b1", "O segundo é de 2011, também do Brasil. Fim de festa em família. Um rapaz pega a câmera e sai "
               "filmando os primos: uma rindo no sofá, outro dormindo de cansado."),
        ("b2", "Ele vira pra porta da cozinha. Assiste inteiro. Não pisca."),
        ("b3", "Na hora, ninguém viu nada. Ele só foi olhar depois."),
        ("b4", "Volta. Olha a porta da cozinha. O tio, de camisa listrada, se abaixa."),
        ("b5", "Agora atrás dele. Na janelinha da cozinha."),
        ("b6", "Uma pessoa. De perfil. Parada no escuro da cozinha. Um segundo antes, não tinha ninguém ali."),
        ("b7", "E aí ele vai até a cozinha. Passa pelo corredor escuro. Abre o banheiro."),
        ("b8", "Ninguém."),
        ("b9", "Uma criança escondida? Mais um convidado que ninguém lembra? Quantas pessoas tinha nessa casa? "
               "Conta pra mim."),
        ("b10", "Quatro lamparinas. Arquivado."),
    ],
    "caso3": [
        ("c1", "O terceiro veio da Califórnia. Fresno, 2019. Vivian Gomez tem uma câmera na entrada da garagem. "
               "Uma noite, ela grava uma coisa que a família até hoje não sabe explicar."),
        ("c2", "Primeiro, de longe. Depois, de perto."),
        ("c3", "Volta. Olha as pernas. Finas demais. Olha o tamanho da cabeça."),
        ("c4", "E o jeito de andar. Duro. Balançando. Como se alguém tivesse ensinado a andar e não tivesse dado "
               "certo."),
        ("c5", "A internet deu um apelido: Dobby. A família mostrou a gravação para a TV americana e disse que não "
               "tem explicação. Os céticos falam em um boneco puxado por um fio."),
        ("c6", "Boneco no fio ou outra coisa? E se fosse a sua garagem, você ia lá conferir?"),
        ("c7", "Três lamparinas. Arquivado."),
    ],
    "caso4": [
        ("d1", "O quarto registro é de janeiro de 2021, da Inglaterra. Uma jovem, sozinha em casa, grava uma dancinha "
               "pro TikTok. Na legenda, ela escreve: olha atrás de mim, na escada. Eu tô sozinha em casa."),
        ("d2", "Quinze segundos. Não olha pra ela. Olha a escada."),
        ("d3", "Volta. No alto da escada, no vidro do corrimão."),
        ("d4", "Quando ela levanta os braços, o vidro escurece. Como se alguém passasse descendo do outro lado."),
        ("d5", "Muita gente disse que era o cachorro. Ela respondeu com outro vídeo, mostrando os cachorros e o "
               "portãozinho que impede eles de subir. Outros dizem que é só a luz mudando quando ela mexe os braços."),
        ("d6", "Cachorro, luz, ou ela não estava sozinha? Comenta."),
        ("d7", "Duas lamparinas. Arquivado."),
        ("d8", "E se você chegou até aqui, se inscreve no canal. Toda semana chega mais uma caixa de fitas no Abrigo."),
    ],
    "caso5": [
        ("e1", "O quinto veio do Canadá. Quinte West, Ontário, março de 2022. Kathy Gallinger diz que a casa dela tem "
               "um poltergeist, e posta tudo o que as câmeras pegam."),
        ("e2", "No canto, umas bonecas antigas. No chão, o gato dela, o Salem. Olha o gato."),
        ("e3", "Volta. O gato está olhando fixo para um lugar só. As bonecas."),
        ("e4", "Repara como ele não tira o olho de lá. Como se tivesse alguma coisa ali que a câmera não pega."),
        ("e5", "E ele não espera pra descobrir o que é."),
        ("e6", "Kathy diz que o Salem vai atrás dela pra todo canto, que ele nunca tem medo. Tem gente que diz que "
               "gato é assim mesmo, que ele se assusta com nada. Ela diz que, desde aquela noite, evita ficar "
               "sozinha naquele cômodo."),
        ("e7", "Você ficaria com essas bonecas em casa?"),
        ("e8", "Três lamparinas. Arquivado."),
    ],
    "caso6": [
        ("f1", "O sexto ninguém sabe quem filmou primeiro. Chegou de repost em repost. Alguém desce no porão com a "
               "lanterna do celular e grava pro Snapchat. Bagunça, caixas, ferramenta."),
        ("f2", "Assiste com atenção. Quase ninguém vê de primeira."),
        ("f3", "Volta. Bem no fim. Do lado do fogão velho, na janela do fundo."),
        ("f4", "Um rosto. Careca. Pálido. Colado no vidro."),
        ("f5", "A lanterna passa por ele e segue. A pessoa nunca voltou a câmera pra lá."),
        ("f6", "Não tem nome, não tem data, não tem endereço. Tem quem diga que é o reflexo de quem estava filmando, "
               "no vidro da janela. Tem quem diga que é montagem. E tem quem diga que é alguém lá fora, olhando pra "
               "dentro."),
        ("f7", "Reflexo, montagem ou alguém lá fora? Fala nos comentários. E hoje à noite, você desce no porão?"),
        ("f8", "Quatro lamparinas. Arquivado."),
    ],
    "caso7": [
        ("g1", "O último chegou de Nevada, nos Estados Unidos. A neta de Tori McKenzie, de dois anos, começou a "
               "falar com alguém no meio da noite. Alguém que ninguém via."),
        ("g2", "Tori pôs uma câmera com sensor de movimento no quarto das crianças. Dias depois, ela abriu o "
               "aplicativo da câmera. E achou isso."),
        ("g3", "Do lado do berço. Em pé. Curvado sobre as crianças dormindo."),
        ("g4", "Tori diz que viu um chifre na cabeça, e garras compridas. A foto é de pouco antes das três da manhã."),
        ("g5", "Ela tentou limpar a casa queimando óleos. Diz que, depois disso, armários e cortinas começaram a abrir "
               "e fechar sozinhos, e uma música começou a tocar."),
        ("g6", "Os céticos dizem que é uma pessoa. Uma pessoa. No quarto de duas crianças. De madrugada."),
        ("g7", "Não sei qual das duas respostas é pior. E você, ia querer saber quem era?"),
        ("g8", "Cinco lamparinas. Arquivado."),
    ],
    "fecho": [
        ("z1", "Uma moça de branco na frente de um cemitério. Uma pessoa numa festa. Uma coisa magra numa garagem. Uma escada. Um gato. "
               "Um porão. Um quarto de bebê. Tudo isso fica aqui agora, na estante do Abrigo."),
        ("z2", "Quase todos foram vistos só depois. Então hoje, antes de dormir, abre a galeria do seu celular e olha "
               "os vídeos que você gravou no escuro. Com calma. No fundo."),
        ("z3", "E se achar alguma coisa, manda pro Abrigo, no e-mail da descrição. Me conta também qual desses te "
               "deu mais medo, e se a sua nota bate com a minha."),
        ("z4", "Até lá, deixe a luz do corredor acesa."),
        ("z5", "Os trechos usados aqui pertencem a quem os gravou ou publicou, e aparecem para análise e comentário. "
               "Se você é dono de algum desses vídeos e não quer que ele apareça, entre em contato conosco pelo "
               "e-mail que está na descrição."),
    ],
}
