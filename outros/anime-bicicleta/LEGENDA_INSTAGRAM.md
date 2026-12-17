# A Bicicleta do Vovô — legenda (Ame no Daidokoro)

**Vídeo:** `previas/outros/anime-bicicleta/A_Bicicleta_do_Vovo_AmeNoDaidokoro.mp4` (44,5 s, 1080×1920, trilha de erhu própria contínua, sem emendas + marca d'água)
**Capa:** `capa_reels_9x16_1080x1920.jpg` (grade: `capa_instagram_3x4_1080x1440.jpg`) → ao postar: "Editar capa" → "Adicionar da galeria".
**Som:** poste com o **som original** do vídeo; a música faz parte da história.

## Título (YouTube Shorts / TikTok)

```
Ele soltou a bicicleta sem ela perceber… 8 anos depois, foi a vez dela 🚲
```

Alternativas:
- `O dia em que o vovô soltou a bicicleta 🚲`
- `Ela aprendeu a pedalar com o avô… e nunca esqueceu 🚲`

No YouTube, troque `#japao` por `#shorts` (continuam 5 hashtags).

## Legenda (copiar e colar)

```
Ele correu segurando o banco… e soltou sem ela perceber. Oito anos depois, foi ela quem levou o vovô na garupa. 🚲💛

Uma história sem palavras. Assista até o fim.

雨の台所 · a cozinha da chuva

#anime #bicicleta #vovo #historiaemanime #japao
```

## Primeiro comentário (fixar)

```
Quem te ensinou a andar de bicicleta? 🚲👇
```

- Se o Instagram perguntar, marque que foi feito com IA.
- Deixe "Compartilhar também no Feed" ativado.

## Trilha (v2, 17/12)
O usuário pediu sem corte seco nem junção. A v1 emendava 6 trechos da faixa de 90 s; a v2 usa **uma faixa contínua de 45 s**
gerada no mesmo estilo (ACE-Step, `letra_trilha45.txt`, seed 1: intro de koto 0–10,5 s, refrão 10,52–28 s, respiro e parte suave
até o fim natural), e os **cortes das cenas foram encaixados na música**: refrão entra na fita (cena 05), "oito anos depois" (cena 11)
cai no respiro de 28 s. Trilha: `previas/outros/anime-bicicleta/Trilha_Bicicleta_45s.mp3`.

## Trilha (v3, 17/12): erhu
O usuário aprovou as músicas de erhu e pediu a do estilo da referência 2 neste vídeo. Faixa contínua de 44,5 s gerada para o
vídeo (`capErhu45.txt` + `letraErhu45.txt`, seed 3; as seeds 1 e 2 tinham silêncios no meio): introdução calma até 16 s, refrão
explode em 16,2 s quando a mão do avô solta (cena 07), desce a partir de ~30 s (oito anos depois), última nota do erhu no pôr do sol.
Nivelada de leve (compressor 3:1, LRA 8,6) para o volume não subir e descer. `python3 montar.py erhu` (a de koto: `montar.py koto`).
Trilha: `previas/outros/anime-bicicleta/Trilha_Bicicleta_erhu.mp3`.
