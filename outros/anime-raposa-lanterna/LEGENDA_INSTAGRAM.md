# Reels: A Raposa e a Lanterna (canal Ame no Daidokoro, 雨の台所)

- **Vídeo:** `previas/outros/anime-raposa-lanterna/A_Raposa_e_a_Lanterna_AmeNoDaidokoro.mp4` (43 s, 1080×1920, marca d'água 雨の台所 @amenodaidokoro).
- **Capa:** `previas/outros/anime-raposa-lanterna/capa_instagram.jpg` → ao postar: "Editar capa" → "Adicionar da galeria".

## Som
Diferente das receitas, **esta história já vem com a trilha própria** (composta sob medida para os cortes; o clímax cai quando a kitsune aparece, e o sininho toca de verdade no toque do dedo).
Poste com o **som original** e **não** adicione música do app — a música é parte da história.

## Legenda (copie e cole)

```
Ele dividiu o arroz com uma raposinha ferida numa noite de neve.
Anos depois, foi ela quem voltou para buscá-lo. 🦊🏮

Uma história sem palavras.
Assista até o sininho. 🔔

雨の台所 · a cozinha da chuva

#kitsune #anime #folclorejapones #historiaemanime #emocionante
```

## Ao postar
- **Primeiro comentário (fixe):** `Querem mais histórias de animais míticos? Qual seria o próximo: dragão, fênix ou tanuki? 👇`
- **Selo de IA:** se o Instagram perguntar, marque que foi feito com IA.
- **Compartilhar também no Feed:** deixe ativado.

## Trilha nivelada (17/12)
O usuário reclamou que a música "abaixa e aumenta sem sentido". A faixa original (RapF_master) tinha LRA 16 LU, com quedas de
até −44 dB e um golpe de +29 dB aos 19 s. Correção: `nivelar_trilha.py` (curva de ganho lenta 5:1, rampa leve no clímax) +
`acompressor` 3:1 (limiar 0,08, ataque 8 ms, release 450 ms) + ganho para −14 LUFS + limitador → LRA 2,2 LU. Remontado com `montar.py`.
