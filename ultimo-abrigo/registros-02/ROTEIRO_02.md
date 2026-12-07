# Registros do Abrigo #2 — roteiro (v2, 07/12)

**Formato aprovado:** cada registro CHEGA ao Abrigo (ficha 02-X datilografada na mesa) → o Vigia apresenta e dá o
contexto → o vídeo **RODA INTEIRO**, com o som original e sem narração (tarja "1ª PASSADA · SEM CORTES") → a fita
volta, as partes sinistras repetem devagar com UMA marcação por vez → **pergunta pro público** (tarja na tela) →
**veredito de 1 a 5 lamparinas** na ficha → carimbo **ARQUIVADO**. As falas exatas estão em `previa/falas.py`.

| Registro | Caso | Lamparinas | Pergunta na tela |
|---|---|---|---|
| 02-A | Icoaraci, Belém (PA), 17/10/2022 — moça de branco em frente ao cemitério, filmada de moto (5–8,5 s) | 3 | VISAGEM OU PEGADINHA? |
| 02-B | Fim da festa, 2011 — pessoa na janelinha da cozinha (15,4–16,7 s) | 4 | QUANTAS PESSOAS TINHA NA CASA? |
| 02-C | Fresno, 2019 — "Dobby" na garagem | 3 | BONECO NO FIO? |
| 02-D | Escada do TikTok, 2021 — vidro do corrimão escurece | 2 | CACHORRO, LUZ OU NÃO ESTAVA SOZINHA? |
| 02-E | Kathy Gallinger, 2022 — o gato e as bonecas | 3 | VOCÊ FICARIA COM ELAS? |
| 02-F | Porão do Snapchat — rosto no canto da janela (17,6–18 s) | 4 | REFLEXO, MONTAGEM OU ALGUÉM? |
| 02-G | Nevada, 2021 — vulto sobre o berço | 5 | VOCÊ IA QUERER SABER QUEM ERA? |

**Som das passadas (07/12, pedido do usuário: "o silêncio total incomodou"):** cada passada tem agora o ambiente
da cena (moto, rua à noite, casa, porão, quarto com babá eletrônica; `previa/sons02.py`) e o leito da série subindo
até o momento em que a coisa aparece, sem pancada. O som original continua por cima onde existe.

**Olegário saiu (07/12):** a própria matéria da TV Paranaíba (KAm_OnfAt7c, 5:43–10:40) resolve o caso: era o seu
Gaspar, 76 anos, na caminhada noturna; outra câmera mostra ele passando. Entrou no lugar Icoaraci (do #3), com o vídeo
original do tweet de O Liberal (twitter.com/i/status/1582266882228629505, 9 s, sem som).

**v3 (07/12) — depois da 2ª prévia:**
- Imagem: nas repetições e pausas o quadro passa a ser TRATADO (menos ruído, contraste local, nitidez; selo "IMAGEM
  TRATADA"). Quando o círculo marca algo pequeno, abre uma LUPA com a região ampliada e tratada, ligada ao círculo por um
  fio vermelho (nos verticais ela fica na faixa escura ao lado; nos horizontais, no canto oposto). A 1ª passada segue crua.
- Porão: o rosto está em 16,7 s, no vidro de baixo à esquerda da janela quadriculada (x 56,4 %, y 21,3 %), não em
  17,9 s. Teaser, repetições, pergunta e fecho apontam agora para 16,7 s. A fala f3 perdeu "do lado do fogão velho".
- Icoaraci: caixas remedidas quadro a quadro (em 7,0 s ela vai de 45 % a 84 % da altura; a caixa antiga cortava a
  cabeça) e o rastreio vai até 8,5 s.
- Narração: falas recortadas nas pausas reais do áudio (`recortar.py`), porque o corte pelo Whisper engolia sílabas
  ("Reflexo" → "flexo", "Tori pôs" → "pôs"). "Araquivado" (02-E) e "Parquevado" (02-G) trocados pelo "Arquivado" do 02-D
  (`emendar_arquivado.py`). ab1 regravada sozinha (`refalar.py`).

**Correções da conferência quadro a quadro (07/12):**
- Olegário: `olegario_cam.mp4` é só a repórter; a câmera está dentro da matéria (`olegario_tv.mp4`, 501,5–531 s, tarja
  da TV recortada). O vulto aparece atrás do portão em 509 s, anda rente ao muro e some em 523 s. Cemitério saiu (não
  confirmado nas imagens).
- Festa: não é alguém "agachado no vão"; é uma pessoa de perfil na janelinha da cozinha, atrás do tio.
- Fresno: passadas da câmera em 22–30,3 s (de longe) e 36,5–41,3 s (de perto).
- Escada: o que muda é o vidro do corrimão, no alto da escada, quando ela levanta os braços (≈12–13 s).
- Gallinger: sem a "sombra" (não dá para ver); fica o gato encarando as bonecas e fugindo (≈11,5 s). Círculo amarelo
  de quem repostou (5,3–6,8 s) cortado.
- Porão: a passada crua vai até 17,98 s (as setas entram em 18,2 s). O próprio repost mostra, ampliado, um homem com
  celular na janela; por isso a pergunta inclui a hipótese de reflexo de quem filmava.
- Nevada: sem "vai embora" e sem "irmão de sete meses" (não aparecem nas fontes); fica o que a Sky News legendou
  (neta de dois anos falando com algo invisível, câmera de movimento, chifre e garras, pouco antes das 3h, óleos,
  armários e cortinas, música).

---

# Rascunho anterior (v1, mantido para referência)

Formato pedido pelo usuário (07/12): "a gente apresenta o vídeo, explica o contexto, ele roda inteiro e depois a gente
destaca as coisas e comenta em cima, repetindo as partes sinistras se necessário pra funcionar bem".

Marcações:
- **[RODA]** o vídeo inteiro, com o som original, sem narração e sem zoom. A trilha baixa ou some.
- **[REPETE a–b ×v]** repete o trecho, na velocidade v (0.5 = metade). Só onde a coisa passa rápido.
- **[DESTAQUE]** zoom ou círculo. No máximo em 2 ou 3 casos do episódio inteiro.
- **[PERGUNTA]** a pergunta pro público que fecha o caso (gera comentário).
Fontes em `previas/registros02/fontes/` (fora do git). Ordem: rua → festa → garagem → escada → porão → porão de novo → quarto do bebê.

---

## Abertura (~0:25)
[Imagem: 2 s do rosto na janela do porão (caso 6), corte seco pro preto.]

Imagina gravar o seu próprio porão com uma lanterna. Você não vê nada. Você posta.
E aí alguém nos comentários pergunta: quem é esse na janela?

Hoje são sete gravações. Em algumas, a pessoa que filmou nem percebeu o que estava ali.
Você vai ver cada uma inteira primeiro. Depois a gente volta e olha de perto.

Eu sou o Vigia. Estes são os Registros do Abrigo, número dois.

---

## Caso 1 — Presidente Olegário, Minas Gerais (2025) · câmera (~1:50)
Fonte: `olegario_cam.mp4` (73 s) + 2 trechos curtos de `olegario_tv.mp4` (TV Paranaíba).

Presidente Olegário, interior de Minas. Uma câmera de segurança vigia o portão de uma casa,
pertinho do cemitério da cidade. É madrugada. Não passa ninguém.
Até passar.

**[RODA]** olegario_cam inteiro.

Viu? Volta comigo.

**[REPETE no momento em que o vulto cruza o portão ×0.5]**
Repara: ele não abre o portão. Ele não pula. Ele atravessa.
E logo depois, a parede.

A história rodou tanto que a TV Paranaíba foi até lá.
**[TV Paranaíba, 8–10 s: o local de dia]**
De dia, é só um portão, um muro e um cemitério do outro lado da rua.

Os céticos falam em inseto na frente da lente, ou reflexo do infravermelho.
Quem mora ali não quer saber de explicação.

**[PERGUNTA]** Inseto na lente ou alguém voltando pra casa? Comenta aí.

---

## Caso 2 — Fim da festa, Brasil (2011) · gravado por gente (~1:40)
Fonte: `fim_da_festa.mp4` (34 s). Canal betouchoa.

2011. Fim de festa em família. Um rapaz pega a câmera e sai filmando os primos:
uma rindo no sofá, outro desmaiado de sono. Coisa de fim de noite.
Ele vira pra porta da cozinha.

**[RODA]** fim_da_festa inteiro.

Na hora, ninguém viu nada. Ele só foi olhar o vídeo depois.

**[REPETE 0:09–0:17 ×0.5]**
Olha a porta. Primeiro, o tio de camisa listrada, normal.
Agora repara mais embaixo, no vão da porta, entre o segundo 13 e o 16.
Tem alguém ali. Agachado. Olhando pra câmera.
**[DESTAQUE: círculo no vão da porta, 0:13–0:16]**

E aí ele vai até a cozinha. Passa pela cozinha, pelo corredor escuro, abre o banheiro.
**[REPETE 0:21–0:34 ×1]**
Ninguém.

O vídeo foi parar até num programa do Discovery, e o autor deu entrevista sobre ele anos depois.

**[PERGUNTA]** Uma criança escondida ou mais um convidado na festa? Você contaria quantas pessoas tinha na casa?

---

## Caso 3 — Fresno, Califórnia (2019) · câmera (~1:50)
Fonte: `fresno.mp4` (Inside Edition, 2:04). Usar só a câmera; a matéria entra em 1 frase.

Fresno, Califórnia, 2019. Vivian Gomez tem câmera na entrada da garagem.
Num vídeo, aparece uma coisa pálida, magrinha, que anda de um jeito que gente não anda.

**[RODA]** só os takes da câmera, inteiros, sem a narração da reportagem.

**[REPETE a passada da figura ×0.5]**
Olha as pernas. Olha o tamanho da cabeça.
A internet deu um apelido: Dobby.

Os céticos falam em um boneco puxado por fio, alguém fazendo pegadinha.
A família mostrou a gravação pra TV e disse que não tem explicação.

**[PERGUNTA]** Boneco no fio ou outra coisa? Se fosse a sua garagem, você ia lá conferir?

---

## Caso 4 — A escada atrás da dança (TikTok, 2021) · gravado por gente (~1:30)
Fonte: `escada_tiktok.mp4` (15 s). ORIGINAL: @chlohartx, 06/01/2021.

Janeiro de 2021. Uma jovem inglesa, sozinha em casa, grava uma dancinha pro TikTok.
Ela posta com uma legenda: "olha atrás de mim, na escada. EU TÔ SOZINHA EM CASA."

**[RODA]** inteiro.

**[REPETE do momento em que ela levanta os braços até o fim ×0.5]**
No alto da escada. Quando ela levanta os braços, alguma coisa desce.
Alta. Comprida. Some na parede.

Vinte e cinco milhões de pessoas viram. Metade disse: é o cachorro.
Ela respondeu com outro vídeo: mostrou os cachorros e o portãozinho que impede eles de subir.
A outra metade disse: é a luz mudando quando ela mexe os braços.

**[PERGUNTA]** Cachorro, luz ou ela não estava sozinha? Comenta.

[Pedido de inscrição, UMA vez, aqui no meio: "Se você chegou até aqui, se inscreve. Toda semana o Vigia abre mais uma caixa de fitas."]

---

## Caso 5 — Kathy Gallinger, Ontário (2022) · câmera (~1:40)
Fonte: `gallinger.mp4` (15 s, câmera de 24/03/2022 01:07). Cortar os 2 s com o círculo amarelo de quem repostou.

Quinte West, Canadá. Kathy Gallinger diz que a casa tem um poltergeist e vinha postando tudo há meses.
No porão ficam umas bonecas antigas, dos anos 50. Uma noite, a câmera pega o gato dela, o Salem.

**[RODA]** inteiro (versão sem o círculo).

**[REPETE os 4 s antes do gato fugir ×0.5]**
Primeiro, o gato encara as bonecas. Fixo.
Agora olha a sombra que sai de perto delas e vai na direção dele.
E ele não espera pra descobrir o que é.

Kathy diz que o gato vai atrás dela pra todo canto. Que ele nunca tem medo.
Tem gente que diz que é edição. Ela diz que, desde aquela noite, tem medo de descer no porão.

**[PERGUNTA]** Você ficaria com essas bonecas em casa?

---

## Caso 6 — O rosto na janela do porão (Snapchat) · gravado por gente (~1:40)
Fonte: `porao_snapchat.mp4`. Usar a passada crua (0:00–0:18, sem as setas de quem repostou). Origem não confirmada.

Esse aqui ninguém sabe quem filmou primeiro. Rodou de repost em repost.
Alguém desce no porão com a lanterna do celular e grava pro Snapchat.
Bagunça, ferramenta, caixas. Nada de mais.

**[RODA]** passada crua inteira.

Você viu? Quase ninguém vê de primeira.

**[REPETE o trecho da janela ×0.5]**
**[DESTAQUE: círculo na janelinha do fundo]**
Na janela do fundo. Um rosto. Careca, pálido, olhando pra dentro.
A lanterna passa por ele e segue. A pessoa nunca voltou a câmera pra lá.

Não tem nome, não tem data, não tem endereço. Pode ser montagem. Pode ser um vizinho.
Pode ser alguém que mora no seu porão e você ainda não sabe.

**[PERGUNTA]** Montagem ou não? Fala nos comentários. E hoje à noite, você desce no porão?

---

## Caso 7 — Nevada, o vulto no quarto do bebê (2021) · câmera (~1:50) [FECHO]
Fonte: `nevada.mp4` (Sky News, fotos da Kennedy News). Usar só os quadros da câmera, sem a apresentadora.

Las Vegas, 2021. A neta de dois anos de Tory McKenzie começou a falar com alguém de madrugada.
Falava "vai embora". Pra ninguém.
Tory pôs uma câmera de movimento no quarto. A neta e o irmão de sete meses dormindo.
Ela só foi revisar as fotos dias depois.

**[RODA]** os quadros da câmera, em sequência, sem cortes, 1,5 s cada, em silêncio.

**[REPETE o quadro mais nítido, parado, 4 s]**
Do lado do berço. Em pé. Debruçado sobre as crianças.
Tory diz que viu chifres. E garras compridas.

Ela tentou limpar a casa com óleos. Diz que depois disso armários abriram sozinhos, e uma música começou a tocar.
Os céticos dizem que é uma pessoa de óculos: o infravermelho reflete na lente e parece olho brilhando.
Uma pessoa. No quarto de duas crianças. De madrugada.
Não sei qual das duas respostas é pior.

**[PERGUNTA]** Você ia querer saber quem era?

---

## Arquivado (~0:40)
Escala do Abrigo, uma linha por caso (lamparinas de 1 a 5), na tela.
Sete gravações. Em quase todas, a pessoa que filmou só viu depois.
Então, hoje, antes de dormir, faz uma coisa: abre a galeria do seu celular e olha os vídeos que você gravou no escuro.
Com calma. No fundo.
E se achar alguma coisa, manda pro Abrigo: ultimoabrigoofc@gmail.com.
Arquivado.
