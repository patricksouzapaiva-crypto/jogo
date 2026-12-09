# Abertura e personagem ("Meganzinha", a fã de K-pop)

## Ideia
Uma mascote chibi (fofa, cabeça grande) inspirada na foto do canal: cabelo rosa/vermelho, franjinha, ar de fã.
Ela aparece no quarto, maratonando K-pop. Duração de 5 a 7 s, com uma versão curta de 2 s para os Shorts.

## Roteiro da abertura (16:9)
1. 0,0–1,2 s: quarto rosinha à noite; a TV/celular brilha. A Meganzinha está no puff, abraçada a um lightstick.
2. 1,2–2,5 s: algo aparece na tela, ela dá um pulinho, os olhos viram coração e o lightstick acende.
3. 2,5–4,0 s: corações, estrelinhas e "꺄아~!" saem dela; zoom suave com câmera 2.5D.
4. 4,0–5,5 s: o logo "Vixi é a Meganzinha" cai quicando com brilho; ela pisca para a câmera.
5. 5,5–6,0 s: transição em coração para o vídeo.
Som: jingle curtinho sintetizado (orquestra.py, sem direitos autorais) + "pop" e brilhos de video/painel/sons.

## Como animar (motor, só leitura)
- Cada parte da personagem em camada separada (corpo, cabeça, olhos abertos/fechados/coração, braço com lightstick)
  → animação de boneco: quicar, respirar, piscar, balançar.
- Fundo do quarto em camadas → câmera 2.5D (multiplano.py).
- Logo e partículas no painel HTML (motor.js/render.js), exportado em vídeo.

## Prompts para gerar as imagens (ChatGPT, Gemini, Leonardo...)
Gerar tudo no MESMO estilo. Se possível com fundo liso branco ou transparente.

1) Folha da personagem
"Cute chibi anime girl mascot, K-pop fan, long pink-red hair with bangs, big sparkly eyes, oversized pastel pink hoodie
with a small heart, holding a glowing heart-shaped lightstick, kawaii style, thick clean outlines, flat soft colors,
character sheet: front view, 3/4 view, happy, excited with heart eyes, winking, full body, plain white background, no text"

2) Expressões (para trocar o rosto)
"Same chibi girl, expression sheet, 6 heads: neutral, smiling, surprised, heart eyes, crying of happiness, winking,
same style, plain white background, no text"

3) Quarto (fundo)
"Cozy kawaii bedroom at night, pastel pink and lilac, K-pop posters on the wall (no real faces, no text),
fairy lights, bean bag in front of a glowing TV, plushies, soft glow, flat illustration, same style as a chibi mascot,
16:9, no characters, no text"
