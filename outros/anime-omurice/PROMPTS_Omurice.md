# Omurice em anime: prompts (imagem + vídeo)

Próxima receita da série de culinária em anime, já com as adaptações do nível da referência:
- traço de anime de cinema com sombra dura, não pintado;
- close fechado, com a comida enchendo a tela;
- UMA ação forte por plano, com câmera parada;
- faíscas, vapor e brilho.

**Por que omurice:** é a comida de anime mais famosa. O plano do omelete sendo cortado e se abrindo cremoso sobre o arroz é dos vídeos de comida mais compartilhados, e é o "momento uau" do final.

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
- **Mãos:** pele clara, manga de camisa bege dobrada, sem anel.
- **Frigideira:** de ferro preta, cabo de madeira. Fogão a gás com chama azul.
- **Prato:** oval branco, liso. Tábua de madeira clara. Bancada de madeira com luz de janela.
- **Omurice:**
  - arroz de frango alaranjado (com ketchup), com cubinhos de frango, cebola e ervilha;
  - omelete amarelo-dourado, liso e brilhante, mole por dentro;
  - molho demi-glace marrom brilhante e salsinha picada.

---

## Os 12 planos (gerar cada um: imagem → vídeo de 5 s; uso ~2,5 s de cada)

### 01. Cebola picada
**Imagem:** `[BLOCO] side view close-up of a hand dicing a white onion on a light wooden cutting board with a sharp knife, tiny onion cubes scattered, light particles`
**Vídeo:** `The knife chops quickly up and down, tiny onion cubes pile up and scatter. Static camera, smooth fluid anime animation, no morphing.`

### 02. Frango na manteiga
**Imagem:** `[BLOCO] close-up of small chicken cubes dropping into a black iron pan with sizzling melted butter, oil splatter sparkles, steam, blue gas flame below`
**Vídeo:** `Chicken cubes fall into the bubbling butter, it sizzles and sparkling oil droplets jump, steam rises. Static camera, energetic anime animation, no morphing.`

### 03. Arroz com ketchup
**Imagem:** `[BLOCO] close-up of a bottle squeezing a thick swirl of red ketchup over white rice, chicken, onion and peas in a black iron pan`
**Vídeo:** `Red ketchup squeezes out in a glossy swirl over the rice, then a wooden spatula starts mixing and the rice turns orange. Static camera, smooth anime animation.`

### 04. Arroz saltando na frigideira
**Imagem:** `[BLOCO] close-up of orange chicken rice flying up in the air above a black iron pan being tossed, grains and peas mid-air, sparkles, blue flame`
**Vídeo:** `The pan flicks and the orange rice jumps up in an arc and lands back in the pan, sparkles fly. Static camera, dynamic anime sakuga animation, no morphing.`

### 05. Arroz moldado no prato
**Imagem:** `[BLOCO] top-down close-up of a white oval plate, a small bowl being lifted to reveal a neat oval dome of orange chicken rice, steam`
**Vídeo:** `The bowl lifts up slowly and reveals a perfect oval dome of orange rice, steam rises. Static top-down camera, smooth animation.`

### 06. Ovos quebrados
**Imagem:** `[BLOCO] close-up of one hand cracking an egg over a glass bowl, bright orange yolk falling, two yolks already in the bowl, glossy`
**Vídeo:** `The egg cracks open and the bright orange yolk drops into the bowl with a soft splash. Static camera, smooth anime animation.`

### 07. Ovos batidos
**Imagem:** `[BLOCO] close-up of chopsticks whisking eggs fast in a glass bowl, yellow foam, swirl motion lines`
**Vídeo:** `The chopsticks whisk quickly in circles, the eggs turn smooth and golden with small bubbles. Static camera, fluid anime animation.`

### 08. Ovos na frigideira
**Imagem:** `[BLOCO] close-up of beaten golden eggs pouring into a black iron pan with foaming butter, edges bubbling, steam`
**Vídeo:** `The eggs pour in and spread, edges bubble and set, chopsticks stir gently into soft creamy curds. Static camera, smooth anime animation, no morphing.`

### 09. Omelete enrolado
**Imagem:** `[BLOCO] close-up of a black iron pan tilted, a glossy smooth golden omelette being rolled into an oval football shape with chopsticks, butter shine`
**Vídeo:** `The hand taps the pan handle and the omelette rolls over itself into a smooth shiny oval. Static camera, smooth anime animation, the omelette keeps its shape.`

### 10. Omelete sobre o arroz
**Imagem:** `[BLOCO] close-up of a smooth glossy golden omelette sliding from the pan onto the dome of orange rice on a white oval plate`
**Vídeo:** `The omelette slides off the pan and lands softly on top of the rice, wobbling a little. Static camera, smooth anime animation, no morphing.`

### 11. O corte (momento uau)
**Imagem:** `[BLOCO] close-up of a knife tip touching the top of a glossy golden omelette on orange rice on a white oval plate, warm light, sparkles`
**Vídeo:** `The knife slices along the top of the omelette, it splits open and the soft creamy inside unfolds and drapes over the rice on both sides. Static camera, smooth satisfying anime animation, no morphing.`
> Plano mais importante: gere 2 ou 3 versões.

### 12. Molho e prato pronto
**Imagem:** `[BLOCO] beautiful finished omurice on a white oval plate on a wooden counter, open creamy omelette over orange rice, glossy brown demi-glace sauce poured around, chopped parsley, steam, warm window light rays, sparkles`
**Vídeo:** `Glossy demi-glace sauce flows around the omurice, parsley falls on top, steam curls up, slow gentle push-in. Smooth cinematic anime animation, the food keeps its shape.`

### 13. (opcional) A primeira colherada
**Imagem:** `[BLOCO] close-up of a spoon lifting a scoop of omurice with creamy egg and orange rice toward the camera, steam, sauce dripping`
**Vídeo:** `The spoon lifts the scoop up toward the camera, creamy egg stretches and sauce drips, steam rises. Static camera, smooth anime animation.`

---

## Dicas
1. **Imagem antes do vídeo:** se a imagem sair com cara de pintura, gere de novo. O vídeo copia o estilo.
2. **Uma ação por clipe e câmera parada:** isso evita que o gerador deforme a comida.
3. **Duas versões dos planos difíceis:** gere duas do 04, do 09 e do 11. Eu escolho o melhor trecho.
4. **Gere tudo no plano grátis**, na maior resolução que ele der.
5. **Suba no Drive** numa pasta "omurice", com os nomes 01…13. Se os nomes vierem diferentes, eu identifico pela imagem.

## Na montagem (eu faço)
- **Duração:** cerca de 30 a 35 s, com planos de ~2,5 s que mostram a ação inteira.
- **Trilha:** a mesma linha da v4 do lámen (piano, flauta e cordas), com melodia nova.
- **Imagem:** cor e nitidez no estilo anime, com partículas de luz e vapor por cima.
- **Som:**
  - sons de cozinha sincronizados (faca, chiado da manteiga, ovo quebrando);
  - nenhum som de falha.
- **Final:** o omurice aberto e bonito.
