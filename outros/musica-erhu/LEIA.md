# Músicas no estilo das 2 referências de erhu

Referências do usuário (16/12), covers de erhu de trilhas de anime (com direitos autorais: copiamos só o **estilo**,
melodia **original** criada pelo modelo a partir do texto; o áudio da referência não entra no modelo):

| Ref | Título no vídeo | Análise |
|---|---|---|
| A | 悲運の巫女 (74 s) | **Si menor**, ~62 BPM, erhu **sozinho** nos primeiros ~25 s, depois acompanhamento suave (graves entram ~29 s), sem bateria |
| B | 時代を越える想い (141 s) | **Sol menor**, ~62 BPM, piano/cordas e graves do começo ao fim, crescendo épico |

Método aprovado (ACE-Step 1.5 turbo + LM 1.7B local, CPU, grátis): `capA.txt`/`letraA.txt` (75 s) e `capB.txt`/`letraB.txt` (120 s),
3 seeds cada, avaliar arco e presença do erhu, master −14 LUFS.

## Resultado (17/12)
Masters −14 LUFS MP3 320k em `previas/outros/musica-erhu/` (fora do git).
- **Ref. 1:** principal = EA_s2 (erhu quase sozinho no começo, acompanhamento entra aos poucos, clímax na 2ª metade);
  alternativa = EA_s1 (pausa íntima quase silenciosa no meio). EA_s3 descartada (acompanhamento desde o início, sem o solo).
- **Ref. 2:** principal = EB_s3 (62 BPM, Sol menor, cresce, ponte calma 30–50 s, clímax grande 80–115 s).
  Descartadas: EB_s1 (quase silêncio de 35 a 50 s) e EB_s2 (12 s de silêncio total aos 90 s, soaria como falha).
