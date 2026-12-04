# Trailers de estreia — Junji Ito (15/12), Sorria (18/12), Krampus (25/12), Palhaços (29/12) e Skinwalker (01/01) — plano de 04/12

As prévias de tratamento aprovadas (sem narração) viram trailers que chamam o público para o dia e a hora do episódio.
Ferramenta: `painel/ferramentas/trailers.py` (gera tudo a partir de `/tmp/claude-0/{pa,sk}/previa_tratamento_v*.mp4`).
Nada é publicado sem o "pode" do usuário.

## Junji Ito e Krampus (episódios já prontos)
O vídeo final no Drive é grande demais para baixar aqui (Junji 3,4 GB), então `painel/ferramentas/trailer_episodio.py`
renderiza os trailers direto do `montar.py` de cada episódio: os quadros reais dos melhores trechos + só a música e os
efeitos do episódio nos mesmos tempos (sem a voz), cartelas digitadas curtas entre os trechos e a mesma cartela de data.

| Peça | Arquivo | Formato |
|---|---|---|
| Trailer Junji Ito | `junji_trailer_16x9.mp4` (55 s) | casa que estica → mãos na janela → o olho → buracos com formato de gente → Tomie; "15 DE DEZEMBRO · TERÇA 18H" |
| Short Junji Ito | `junji_short_trailer.mp4` (34 s) | gancho "SE ACHAR UM BURACO COM O SEU FORMATO, NÃO ENTRE." + "15/12 · 18H" |
| Trailer Krampus | `krampus_trailer_16x9.mp4` (56 s) | a caixa de cartões → o Krampus → os sinos chegando → três batidas → a cama vazia; "25 DE DEZEMBRO · SEXTA 18H" |
| Short Krampus | `krampus_short_trailer.mp4` (38 s) | gancho "SE CHEGAR UM CARTÃO DE NATAL SEM REMETENTE, NÃO ABRA A PORTA." + "25/12 · 18H" |

Títulos dos Shorts: **Se achar um buraco com o formato do seu corpo, não entre #shorts #terror** ·
**Se chegar um cartão de Natal sem remetente, não abra a porta #shorts #terror**.
Como os dois episódios já estão prontos, as estreias podem ser agendadas JÁ (com o trailer de estreia) e os Shorts
levam o link desde o primeiro dia.

## Sorria (episódio pronto, formato cinema)
O Sorria usa trechos do filme, então o trailer usa SÓ os clipes próprios do episódio (C02 polaroids, C04 corredor,
C09 bocas, C08 espelho, C12 parede…), sem nenhum trecho do filme. Assim o Short não corre risco de Content ID.
Por cima: grão e vinheta, a música do episódio (tema_v2), golpes de susto nos cortes e cartelas digitadas.
Ferramenta: `painel/ferramentas/trailer_clipes.py sorria` (já sai normalizado a -14 LUFS).

| Peça | Arquivo | Formato |
|---|---|---|
| Trailer Sorria | `sorria_trailer_16x9.mp4` (52 s) | consultório vazio → polaroids riscadas → a figura no corredor → as bocas → o palco → o sorriso de sangue; "18 DE DEZEMBRO · SEXTA 18H" |
| Short Sorria | `sorria_short_trailer.mp4` (33 s) | gancho "SE ALGUÉM SORRIR PRA VOCÊ SEM MOTIVO, NÃO SORRIA DE VOLTA." + "18/12 · 18H" |

Título do Short: **Se alguém sorrir pra você sem motivo, não sorria de volta #shorts #terror**.
O episódio já está pronto, então a estreia pode ser agendada já.

## Peças (Palhaços e Skinwalker)

| Peça | Arquivo (fora do git, em `previas/`) | Formato | Uso |
|---|---|---|---|
| Trailer Palhaços | `palhacos_trailer_16x9.mp4` (55 s) | 16:9, prévia + cartela "29 DE DEZEMBRO · TERÇA 18H" | trailer da Estreia no YouTube; fim do vigia16 (22/12) |
| Trailer Skinwalker | `skinwalker_trailer_16x9.mp4` (58 s) | 16:9, prévia + cartela "1º DE JANEIRO · SEXTA 18H" | trailer da Estreia; fim do Palhaços (29/12) |
| Short Palhaços | `palhacos_short_trailer.mp4` (31 s) | 9:16, gancho em cima, vídeo no meio, "29/12 · 18H" embaixo | Short de chamada |
| Short Skinwalker | `skinwalker_short_trailer.mp4` (34 s) | 9:16, idem, "01/01 · 18H" | Short de chamada |

Os Shorts seguem `REGRAS_SHORTS.md`: 30–40 s; como não têm narração, a regra/perigo escrita em cima, desde o 1º quadro,
faz o papel da 1ª frase; feitos do zero a partir dos melhores sustos (não são cortes do episódio); o final fica no ar.

## Como funciona (o funil)

1. **Estreia agendada (Premiere)**: assim que cada episódio estiver montado, subir e agendar como Estreia
   (Palhaços ter 29/12 18h; Skinwalker sex 01/01 18h). O trailer 16:9 vai como "trailer da estreia" (o YouTube
   toca ele na página de espera, onde o público clica em "Lembrar"). A página da estreia já fica pública: é o link
   de todas as outras peças.
2. **Shorts de chamada** com o "vídeo relacionado" apontando para a página da estreia (quem assiste o Short cai
   direto no botão de lembrete):
   - **Palhaços: qui 24/12, 21h** (véspera de Natal — o Short abre no café de Natal de 1978 com as canecas).
   - **Skinwalker: qua 30/12, 18h** (entre os dois episódios, a dois dias da virada).
3. **Fim do episódio anterior**: o trailer entra como "próximo episódio" nos últimos ~55 s, com tela final
   apontando para a estreia:
   - vigia16 Analog Horror (ter 22/12) → termina com o trailer do Palhaços;
   - vigia17 Palhaços (ter 29/12) → termina com o trailer do Skinwalker.
   Assim quem termina um episódio já sai com o lembrete do próximo.
4. **Comunidade + comentário fixado**: post com a capa escolhida e a data ("Terça, 18h. Ele está sorrindo?" /
   "Sexta, 18h. Não diga o nome.") e o link da estreia; o mesmo texto fixado no Short.

## Títulos dos Shorts (regra/perigo concreto + #shorts #terror)
- Palhaços: **Se as canecas de Natal começarem a sorrir, saia da cozinha #shorts #terror**
- Skinwalker: **Se a câmera de caça disparar sozinha, não olhe a foto #shorts #terror**

Descrição: "Episódio completo: terça, 29/12, às 18h — ative o lembrete: [link da estreia]" (Skinwalker: sexta, 01/01).

## Calendário resumido
| Data | O quê |
|---|---|
| sáb 12/12 18h | Short trailer Junji Ito (o link leva à estreia de 15/12) |
| ter 15/12 18h | Junji Ito (estreia) |
| qua 16/12 12h | Short trailer Sorria (o link leva à estreia de 18/12) |
| sex 18/12 18h | Sorria (estreia) |
| ter 22/12 18h | vigia16 sai, terminando com o trailer do Palhaços |
| qua 23/12 21h | Short trailer Krampus (antevéspera de Natal) |
| qui 24/12 21h | Short trailer Palhaços |
| sex 25/12 18h | Krampus (estreia, no dia de Natal) |
| ter 29/12 18h | Palhaços (estreia), terminando com o trailer do Skinwalker |
| qua 30/12 18h | Short trailer Skinwalker |
| sex 01/01 18h | Skinwalker (estreia) |

Risco: a estreia só pode ser agendada com o vídeo final pronto (depende da narração da fila de vozes). Se o episódio
não estiver pronto até o dia do Short, o Short sai mesmo assim com a data na tela e o link entra depois.
