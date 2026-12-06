# Arquivos do SNA — som, vozes e erros (estudo + regras) · 06/12/2026

> **A regra que manda em tudo:** nenhum erro é enfeite. Cada falha de som precisa ter **duas causas ao mesmo
> tempo**: uma **física** (o que aquela mídia faz de verdade quando estraga) e uma **da história** (por que ela
> estragou *ali*). Se só tem a física, vira ruído chato. Se só tem a história, vira efeito de filme. Com as duas,
> o público sente que está ouvindo um objeto real que alguém escondeu.

---

## 1. O que o gênero ensina (estudo)

| Série | O que faz no som | O que a gente pega |
|---|---|---|
| **Local 58** (Kris Straub) | Finge ser uma emissora. Tons de teste de 1 kHz, sinal de alerta de emergência, voz de locutor calma demais lendo instruções absurdas. O medo vem da **voz oficial tranquila** dizendo coisa errada. | O **SNA fala como repartição**: calmo, educado, cheio de termo técnico, enquanto descreve o horror. |
| **Gemini Home Entertainment** | Narrador de vídeo educativo dos anos 90, trilha de biblioteca alegre que **vai se degradando** quando o conteúdo piora. | A **trilha institucional do SNA** (jingle de 1971) aparece limpa no começo e gasta no fim, porque a fita foi muito tocada. |
| **The Mandela Catalogue** | Vozes que imitam pessoas conhecidas, quebras de áudio que começam pequenas e tomam conta. | As criaturas **não têm "voz de monstro"**: elas **imitam**, usando pedaços de falas que já ouvimos no próprio episódio. |
| **The Backrooms (Kane Pixels)** | Quase nada de trilha: o zumbido de lâmpada fluorescente, passos, o microfone da câmera. O **ambiente** é o medo. | O Abrigo 7 é **zumbido de 60 Hz** (a rede elétrica do Brasil é 60 Hz), lâmpada, cano pingando, ventilação. |
| **Fitas reais (VHS, K7, rádio)** | Chiado de fita, *wow* e *flutter* (velocidade variando), *dropouts* (falhas curtas), zumbido da troca de cabeça do VHS, ganho automático que sobe o chiado no silêncio. | Cada mídia tem **sua assinatura** (tabela 2) e só erra do jeito que ela erraria. |

Guias de sound design de found footage dizem a mesma coisa que a gente: **erros fortes só nos momentos
dramáticos**, senão o ouvido se acostuma e vira barulho.

---

## 2. Assinatura de cada mídia (o que soa, e o que NÃO soa)

| Mídia | Som de base | Como ela erra | Nunca faz |
|---|---|---|---|
| **Câmera de segurança 1985** | **Não grava som.** Só o zumbido do videocassete gravando, 60 Hz e harmônicos, motor. | Barra de rolagem = estalo seco + zumbido sobe; troca de câmera = clique de relé. | Nunca tem voz nem passos. O que se ouve de fora vem de outra fonte (o rádio do guarda tocando por cima). **Isso é coerente e assusta mais:** a imagem é muda. |
| **Rádio do guarda (VHF)** | Faixa estreita (300–3000 Hz), clique de apertar para falar, **chiado de fim de transmissão** ("kshh") quando solta. | Duas pessoas falando por cima; assobio de interferência; o chiado abre **sem ninguém apertar** (alguém do outro lado segurando o botão, sem falar). | Nunca tem grave. Nunca é limpo. |
| **Fita K7 de depoimento** | Chiado, motor do gravador, mão mexendo no microfone, sala. | **Ganho automático:** quando a pessoa para de falar, o chiado *sobe* sozinho — e no chiado aparece a respiração de outra coisa na sala. Fita amassada = voz tremendo por meio segundo. | Nunca muda o tom da voz do narrador. |
| **VHS** | Chiado de fita, zumbido da troca de cabeça, som abafado (corta acima de ~10 kHz). | Tracking ruim = som oscila + estouro de ruído; trecho gravado por cima deixa vazar a gravação anterior por baixo. | — |
| **Filmadora Hi8** | Microfone da câmera: mão, respiração de quem filma, **motor do zoom** zunindo. | Ganho automático bombando, vento estourando o microfone. | — |
| **Filme 16 mm** | Ou é mudo (som do projetor batendo) ou som óptico com estalos. | Fita queimando no projetor = som some aos poucos e para o projetor. | — |
| **Disco de 1938 (acetato)** | Chiado e estalos de disco, ronco do toca-discos. | **Agulha pulando** e repetindo um trecho — e na repetição aparece uma voz que não estava na primeira volta. | — |
| **Fotos / fichas** | Não têm som: soa a **sala do arquivo** — projetor de slide (clac a cada foto), papel, máquina de escrever, lâmpada. | — | — |

---

## 3. A gramática dos erros (cada um com sentido fixo na série)

O público aprende o "idioma" depois de dois episódios e começa a ler os erros sozinho.

| Erro | Causa física | O que ele **significa** na série | Quando usar |
|---|---|---|---|
| **Bipe de 1 kHz + corte seco** | Censura de fita | **O SNA apagou isso.** Sempre sobre um nome, um lugar ou um número. | Toda vez que a informação é proibida. Nunca sobre a fala mais importante da cena: o público tem que entender o resto. |
| **Tracking rolando** (som oscila + ruído) | Fita esticada de tanto rebobinar | **Esse trecho foi assistido muitas vezes.** Alguém do SNA voltou aqui de novo e de novo. | Um pouco antes de algo importante aparecer: é um aviso, não um susto. |
| **Gravação de baixo vazando** | Fita reaproveitada | O SNA gravou por cima de outra coisa. Por baixo vaza a fita antiga: um programa infantil, uma reza, **outro interrogatório**. | 1 ou 2 vezes por episódio; é onde mora a segunda história. |
| **Zumbido de presença** (os 60 Hz sobem e pulsam) | Interferência eletromagnética | **Uma criatura está perto do equipamento.** Quanto mais perto, mais alto e mais rápido o pulso. | Regra fixa da série. O público aprende e passa a temer o zumbido. |
| **Ganho automático subindo o chiado** | AGC do gravador | **Tem alguém na sala que não fala.** | Nos silêncios dos depoimentos. |
| **Dropout curto** (50–200 ms) | Fita com defeito | Desgaste normal. Dá vida. Não significa nada. | Poucos, aleatórios, baixos. É o "chão" de realismo. |
| **Gravação reproduzida devagar** | O técnico do SNA reduz a velocidade para analisar | Revela um som escondido. O SNA avisa: *"reproduzido a um quarto da velocidade"*. | Só em sons de criatura ou de ambiente, **nunca na voz do narrador**. |

---

## 4. Vozes

**SNA (voz institucional).** Calma, seca, lê como funcionário: números de processo, siglas, eufemismos
(*espécime*, *ajuste*, *ocorrência*, *abrigar*). Referência de tom: o locutor oficial de rádio dos anos 70, sem
emoção. Nunca dramatiza. O medo vem do contraste entre a voz tranquila e o que ela diz. Gravada limpa e depois
passada pela mídia (faixa de rádio, alto-falante de projeção) **sem mudar o tom**.

**Testemunhas.** Falam como gente de verdade: começam frase e desistem, repetem, respiram, se afastam do
microfone, alguém fala por cima. No roteiro escrevo as hesitações ("é… não, espera") para a voz já sair assim.

**Gravações automáticas da base.** Uma voz feminina pré-gravada de alarme ("Atenção. Nível quatro. Dirigir-se ao
ponto de contagem.") que continua tocando em **loop** depois que todo mundo já foi embora. Ela é a voz do ep. 1.

**As criaturas não têm voz de monstro.** Sem grave demoníaco, sem rosnado. Cada uma "fala" do seu jeito:

| Criatura | Assinatura sonora (sempre a mesma) |
|---|---|
| **Encourado** | Couro rangendo, bota em terra seca (mesmo na chuva), e no rádio um pelotão respondendo à chamada — "presente" — com nomes de quem morreu em 1979. |
| **Capelobo** | Respiração úmida, curta, **cheirando**: fareja pelos dutos de ventilação. Unhas em azulejo. |
| **A Perna** | Um passo só, pesado, com pausa irregular: bum… … bum. Nunca dois pés. |
| **Pisadeira** | O som **fica espremido**: a gravação vai sendo comprimida e abafada como se apertassem o peito do microfone; uma risada sem ar, baixa, colada no ouvido. |
| **Labatut** | O vento para. Os pássaros e insetos da caatinga **somem todos de uma vez**. Depois, muito longe, um urro grave que o microfone mal pega. |
| **Ipupiara** | Água pingando, sal estalando, e um gemido longo que viaja pelos canos da base como canto de baleia. |
| **Inquilino** | Ele **conta**. Usa as vozes da família, recortadas das falas que ouvimos antes no episódio, e monta frases novas com elas. A emenda se ouve. |

---

## 5. Trilha

- **Só sons que existem no mundo da fita:** o jingle do SNA, o rádio da guarita tocando a programação da noite, a
  música de espera do telefone da base. Nada de orquestra de filme.
- Embaixo de tudo, um **drone grave e constante**, afinado no zumbido de 60 Hz da base (para parecer parte do
  prédio, não música).
- **Sem sustos, sem pancadas, sem percussão** (regra do canal). A tensão sobe por **camadas**, não por volume.

---

## 6. Regras de mixagem

1. **Nunca silêncio.** Sempre há o chiado da mídia ou a sala. O "silêncio" é o chiado sozinho.
2. **Nenhum erro passa do pico da voz.** Glitch nunca estoura no ouvido. Cada corte tem fade de 10 ms para não
   estalar.
3. **4 camadas em toda cena:** (1) a mídia, (2) o ambiente, (3) a voz, (4) o evento (criatura). Cada uma numa
   faixa separada, para eu controlar.
4. **A voz da narração nunca muda de tom.** Efeitos na voz só de filtro, ruído e cortes.
5. Volume final: **−15,5 LUFS**, pico −1 dB (igual ao último gancho).

---

## 7. Exemplo: a abertura do ep. 1 em som

1. Projetor de slide: clac. Foto aérea da serra. O som da sala do arquivo e o zumbido da lâmpada.
2. **Jingle do SNA de 1971**, alegre, gasto, com *wow* de fita velha. A voz institucional apresenta o Serviço.
3. Corte para a câmera de segurança: **imagem muda**, só o zumbido do videocassete. Corredor vazio.
4. Entra por cima o **rádio do guarda**, 14 de março de 1985: no rádio da guarita, a notícia da internação do
   presidente eleito, na véspera da posse (fato real da noite).
5. A energia cai. O zumbido de 60 Hz **para** — e por 2 segundos só fica o chiado. Depois a luz de emergência, e o
   zumbido volta **mais alto e pulsando**. Quem já viu um episódio sabe o que isso quer dizer.
6. A gravação automática: *"Atenção. Nível quatro. Dirigir-se ao ponto de contagem."* Ela vai repetir o episódio
   inteiro.

---

Fontes: [Dread Central — Local 58 e o nascimento do analog horror](https://www.dreadcentral.com/editorials/534205/local58-and-the-birth-of-analog-horror) ·
[Dread Central — blueprints do analog horror](https://dreadcentral.com/editorials/439064/analog-horror-and-its-blueprints-for-horrors-future) ·
[Art+ — Horrors in Distortion](https://artplus.ph/features/horrors-in-distortion) ·
[Baby Audio — segredos do áudio VHS](https://babyaud.io/blog/vhs-audio) ·
[Splice — como fitas moldam o som lo-fi](https://splice.com/blog/how-tape-machines-shaped-lo-fi-sound/) ·
[media.io — sons de VHS: transporte, tracking e desgaste](https://www.media.io/audio-effects/vhs-sound-effects.html) ·
[TV Tropes — Deliberate VHS Quality](https://tvtropes.org/pmwiki/pmwiki.php/Main/DeliberateVHSQuality)
