# Lámen em anime: prompts v2 (nível do vídeo de referência)

## O que o vídeo de referência faz que o nosso não fez

| | Referência (lula apimentada) | Nosso v1 |
|---|---|---|
| Traço | Anime de cinema "de verdade": contorno fino e nítido, cor chapada, sombra de borda dura, brilho branco recortado | Ilustração pintada, macia, meio aquarela |
| Enquadramento | Comida enchendo a tela, close bem fechado, câmera de lado ou de cima | Planos mais abertos, muito balcão aparecendo |
| Movimento | Todo plano tem UMA ação forte e gostosa de ver: faca cortando, molho caindo, wok jogando a comida, ingrediente despencando na panela | Vários planos quase parados (tigelas na pia, cesto parado) |
| Efeitos | Faíscas e partículas de luz, vapor, gordura brilhando, fogo azul | Pouco brilho, pouco vapor |
| Ritmo | ~2,5 s por plano, cada plano mostra a ação começar e terminar | 1,3 s por plano, cortes antes da ação acontecer |

A diferença está quase toda na imagem e no clipe gerados, não na montagem. Por isso o caminho é gerar de novo com estes prompts.

---

## Bloco de estilo (cole no começo de TODO prompt de imagem)

```
2D Japanese anime film still, cel-shaded, clean crisp thin line art, flat vivid colors with hard-edged cel shadows, glossy white specular highlights cut as sharp shapes, high-budget anime movie food animation, warm kitchen light, tiny floating light particles and soft bokeh, extreme close-up, food fills the frame, sharp focus, highly detailed, vertical 9:16
```

## Negativo (onde o gerador aceitar)

```
watercolor, painterly, soft blurry brush, 3D render, photorealistic, realistic photo, CGI, plastic look, deformed hands, extra fingers, text, watermark, logo, signature, blurry, low detail, washed out colors
```

## Elementos fixos (iguais em todos os planos)
- Mãos do chef: pele clara, manga branca de dólmã dobrada, sem anel.
- Tigela: branca, funda, com UMA linha azul fina na borda.
- Bancada de aço inox e tábua de madeira clara.
- Lámen shoyu: caldo âmbar transparente, macarrão amarelo ondulado, chashu rosado com borda dourada, ovo com gema laranja mole, menma, cebolinha verde, folha de nori.

---

## Os 12 planos (gerar cada um: imagem → vídeo de 5 s, usaremos ~2,5 s)

### 01. Cebolinha sendo picada
**Imagem:** `[BLOCO] side view close-up of a chef's hand slicing green onions on a light wooden cutting board with a sharp kitchen knife, thin green rings scattered, light particles in the air`
**Vídeo:** `The knife rocks forward quickly, slicing the green onion into thin rings that tumble and scatter across the board. Static camera, smooth fluid anime animation, no morphing.`

### 02. Chashu sendo fatiado
**Imagem:** `[BLOCO] close-up of a rolled braised pork chashu on a wooden board, knife mid-cut, glossy caramelized edge, pink spiral inside, juices glistening`
**Vídeo:** `The knife slices down through the chashu and a thick slice falls over, revealing the pink spiral inside, glossy fat shining. Static camera, smooth anime animation, no morphing.`

### 03. Ovo cortado ao meio
**Imagem:** `[BLOCO] close-up of a marinated soft-boiled egg being cut in half on a board, jammy bright orange yolk, brown marinated white`
**Vídeo:** `The two halves of the egg fall open, revealing the glossy jammy orange yolk that slowly glistens. Static camera, smooth anime animation.`

### 04. Tare e óleo na tigela
**Imagem:** `[BLOCO] top-down view into a white bowl with a thin blue rim, a ladle pouring dark shoyu tare, golden aroma oil drops, light reflections`
**Vídeo:** `Dark tare pours into the bowl and swirls, then golden oil drops in and spreads in shining circles. Static top-down camera, smooth fluid liquid animation.`

### 05. Macarrão caindo na água fervendo
**Imagem:** `[BLOCO] close-up of fresh wavy yellow ramen noodles dropping from a hand into a big pot of rolling boiling water, bubbles, splashes, thick steam`
**Vídeo:** `The noodles drop into the boiling water with a splash, bubbles burst and steam rises in thick white puffs. Static camera, energetic anime animation, no morphing.`

### 06. Escorrer o macarrão (a "batida" do cesto)
**Imagem:** `[BLOCO] close-up of a chef's hand holding a steel mesh noodle strainer full of noodles above a pot, water droplets flying, steam, sparkling droplets`
**Vídeo:** `The chef snaps the strainer down hard twice, water droplets fly out in a sparkling spray, steam bursts. Static camera, dynamic anime sakuga animation, no morphing.`

### 07. Caldo dourado na tigela
**Imagem:** `[BLOCO] close-up side view of a ladle pouring clear golden-amber broth into a white bowl with a thin blue rim, steam rising, glossy liquid highlights`
**Vídeo:** `The golden broth pours in a smooth glossy stream and fills the bowl, steam rises and curls. Static camera, smooth liquid animation.`

### 08. Macarrão entrando no caldo
**Imagem:** `[BLOCO] close-up of noodles sliding from a strainer into amber broth in a white bowl, chopsticks ready, steam`
**Vídeo:** `The noodles slide into the broth with a gentle splash and the chopsticks fold them into a neat wave. Static camera, smooth anime animation, no morphing.`

### 09. Coberturas montadas
**Imagem:** `[BLOCO] top-down close-up of a ramen bowl, chopsticks placing a chashu slice on top, egg halves and menma already placed, glossy broth`
**Vídeo:** `Chopsticks lay the chashu slice down, then a sheet of nori slides in at the back of the bowl. Static top-down camera, smooth animation, ingredients keep their shape.`

### 10. Cebolinha caindo
**Imagem:** `[BLOCO] close-up of fingers sprinkling green onion rings over a finished ramen bowl, green rings in mid-air, sparkling light particles`
**Vídeo:** `Green onion rings fall in slow motion and land on the ramen, tiny light particles drift. Static camera, smooth slow-motion anime animation.`

### 11. A tigela pronta (plano de herói)
**Imagem:** `[BLOCO] beautiful finished shoyu ramen in a white bowl with a thin blue rim on a wooden counter, chashu, jammy egg halves, menma, nori, green onion, rising steam, warm window light rays, sparkles`
**Vídeo:** `Slow gentle push-in on the bowl, steam curls upward, the broth surface shimmers, light particles float. Smooth cinematic anime animation, ingredients do not change.`

### 12. O macarrão levantado (final)
**Imagem:** `[BLOCO] close-up of chopsticks lifting glossy wavy noodles out of the ramen bowl toward the camera, steam, broth dripping, sparkles`
**Vídeo:** `The chopsticks lift the noodles up toward the camera, broth drips down shining, steam rises. Static camera, smooth anime animation, no morphing.`

---

## Dicas para chegar no nível da referência
1. **Gere a imagem primeiro e só anime as boas.** Se a imagem sair "pintada", gere de novo antes de fazer o vídeo: o vídeo copia o estilo da imagem.
2. **Uma ação por clipe.** Se pedir duas coisas, o gerador mistura e deforma.
3. **Câmera parada** ("static camera") nos planos de ação: deixa o movimento da comida limpo, como na referência.
4. **Gere 2 versões dos planos mais difíceis** (02, 06, 08, 12) e eu escolho o melhor trecho na montagem.
5. **Resolução:** use a maior do plano grátis. Na montagem eu aumento a nitidez e acerto a cor.

## Na montagem (eu faço)
- Planos de ~2,5 s mostrando a ação inteira, cortando na batida da trilha.
- Acerto de cor no estilo anime: mais saturação e contraste, preto limpo, nitidez nas linhas.
- Partículas de luz e vapor por cima nos planos 06, 10, 11 e 12.
- Sons de cozinha sincronizados (faca, fervura, água caindo), sem nenhum som de falha.
