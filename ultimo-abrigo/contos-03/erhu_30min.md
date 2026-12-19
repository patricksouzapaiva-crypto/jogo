# Contos #3 — trilha de erhu alternando (19/12)

- O usuário recusou o tema feito por código (`tema_erhu.py`): "não parece instrumentos reais nem tem características
  de música asiática e relaxante (...) além de um som estranho o tempo todo".
- Geradas no vidIQ (`vidiq_generate_music`, 25 créditos cada, aprovado: "Pode gerar as 2 versões"):
  - v1 (musicId d69b6263…, 159 s): erhu + guzheng/koto + shakuhachi, ~50 BPM; tom em torno de sol menor.
  - v2 (musicId da743841…, 177 s): erhu + koto + bordão de arco + flauta, ~45 BPM; tom em torno de fá maior.
- Preparo para dormir:
  1. corta o silêncio do começo e do fim e passa um passa-baixa em 9 kHz;
  2. nivela devagar (levanta os trechos que quase somem) e passa duas vezes pelo `amaciar()` de `trilha_fecho.py`;
  3. faz crescer em 1,5 s toda entrada que sobe mais de 10 dB;
  4. ganho fixo para −24 LUFS; entrada e saída sem chegar a zero.
- Usuário: "faça uma junção entre as duas e faça elas ficarem se alternando durante os 30 minutos de vídeo".
  Ordem v1 → v2 → v1 …, com o corpo de cada uma (sem as entradas e saídas) e passagens de 8 s em potência igual.
  São 32 min, aparados depois no tamanho do episódio. Os tons são vizinhos (o mesmo conjunto de notas, menos
  mi/mi♭), por isso as passagens não desafinam.
- Arquivos (fora do repo): `/tmp/claude-0/contos3/erhu_ia/` e `previas/contos03/Erhu_*.mp3`.
