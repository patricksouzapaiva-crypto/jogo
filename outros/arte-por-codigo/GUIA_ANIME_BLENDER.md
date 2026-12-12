# Guia de especialista — personagem anime/cartoon no Blender por código

Este guia junta o que a pesquisa trouxe: cursos do Blender Studio, palestra da GDC sobre Guilty Gear Xrd,
artigos do 80.lv, manuais do Blender e projetos do GitHub. Cada técnica abaixo diz onde está no nosso motor.

## 1. Os princípios (o que separa amador de profissional)

1. **Esconder que é 3D.** A Arc System Works (Guilty Gear Xrd, GDC 2015) parou de usar luz calculada e
   mapas de normal. O artista controla onde cai a sombra, e o rosto tem luz própria para ficar sempre bonito.
   → No motor: luz N·L no próprio material (`cartoon.toon`), rosto com 2 faixas e sem brilho de borda.
2. **Normais simplificadas.** Em *Wing It!* o Blender Studio gera normais de uma versão simplificada da malha.
   Assim a sombra de cel-shading sai em manchas grandes e limpas, sem revelar os polígonos.
   → `costura.normais_lisas` (blusa, mangas, saia) e `cartoon.rosto_limpo` (corpo).
3. **Pouco detalhe, muito gráfico.** No anime, "detalhe" é forma clara, não ruga realista.
   → `costura.anime_ficar` alisa as rugas miúdas da simulação e deixa só as dobras grandes.
4. **Rosto desenhado, não esculpido.** Olhos, cílios, boca e blush são formas 2D coladas na cabeça
   (Shrinkwrap), em camadas e com tinta chapada. → `rosto_cartoon.decalque`.
5. **Linhas em duas camadas.**
   - Contorno de fora: casco invertido (Solidify com normais viradas), com espessura por distância e mais fino em mechas e fitas.
   - Linhas internas: modificador **Line Art** do Grease Pencil (dobras, cruzamento de peças, troca de material).
   → `cartoon.contorno` e `cartoon.linhas_internas`.
6. **Câmera de desenho.** O projeto *Cowboi* do Blender Studio lembra que mover a câmera cria paralaxe e
   denuncia o 3D. Prefira panorâmica e zoom, e anime "em 2s" (12 desenhos/s). → `cartoon.animar_em_2s`.

## 2. Roupas — o processo de estúdio

| Etapa | Como os profissionais fazem | No motor |
|---|---|---|
| Molde | peças 2D com a medida do corpo (Marvelous Designer; GarmentCode/ETH no GitHub) | `costura.saia_franzida`, medidas tiradas do corpo posado em `figurino.hanfu` |
| Costura/caimento | simulação de tecido: pino na costura, gravidade, colisão com o corpo | `costura.tecido` + `costura.simular` (pino `pino`, colisor = cópia do corpo posado sem máscaras, chão) |
| Peças sempre visíveis | o Blender Studio recomenda **modelar as dobras** quando a peça aparece sempre, porque a simulação dá menos controle | mangas largas modeladas (`figurino._manga_larga`), com caimento por gravidade calculado |
| Acabamento | corrigir peças atravessadas, simplificar as dobras | `costura.tirar_de_dentro` (saia saindo de dentro da manga) e `costura.anime_ficar` |
| Normais | normais suaves transferidas (Data Transfer) | `costura.normais_lisas` |
| Detalhes | gola cruzada, faixa, laço, fitas, xale pibo como faixas achatadas | `rosto_cartoon.faixa` (seção elíptica tangente ao corpo) |

Parâmetros de tecido usados (seda encorpada de anime): massa 0,25; tensão 40; dobra 25; qualidade 6; 70 quadros.
Dobra baixa (1–2) dá rugas finas demais. Dobra alta (15–30) dá poucas dobras largas, que é o que o anime quer.

## 3. Cabelo

- Mechas como faixas achatadas que afinam até a ponta. A franja tem comprimentos e curvas variados, como desenho à mão.
- **Anel de anjo** (*tenshi no wa*): faixa de brilho presa à câmera, com a borda em zigue-zague das pontas das mechas.
  O Unity Toon Shader e o Godot fazem o mesmo. → `cartoon.toon(anel=True)`: normal no espaço da câmera e onda dente-de-serra.
- O contorno das mechas tem 45% da espessura, para não fazer "bolinha" na ponta.

## 4. Movimento secundário (próxima fase: animação)

- Fitas, xale e mechas: simulação de tecido no próprio vídeo, ou ossos "jiggle".
- Add-ons livres no GitHub para ossos com mola: **Jiggle Physics** (naelstrof, GPL, Blender 4.2+) e **Wiggle 2** (shteeve3d).
- Piscar, virar a cabeça e respirar com chaves "em 2s".

## 5. Projetos do GitHub avaliados

- **GarmentCode** (maria-korosteleva/GarmentCode): moldes de costura paramétricos em Python, com simulação via NVIDIA Warp.
  Inspirou o nosso molde por código. Não foi instalado, porque depende do corpo SMPL e de Warp.
  Fazer o mesmo dentro do Blender evita a dependência.
- **Jiggle Physics / Wiggle 2**: candidatos para a animação.
- Shaders de anime (RyShade, ZZZ shader para Blender 5, HoyoToon/Genshin para Unity): servem de referência
  de técnica (sombra do rosto por SDF, matcap, anel de anjo). O nosso shader é próprio e simples, pensado para render em CPU.

## 6. Como usar o motor

```bash
# teste rápido só da personagem (≈1 min): rosto | medio | corpo
python3 personagens/teste_cartoon.py --plano=medio --saida=/tmp/x.png
# cena completa no lago
python3 cenas/xishi_lago.py /tmp/cena.png --escala=100 --estilo=cartoon
```

`figurino.hanfu(..., simular=False)` desliga a simulação e usa as formas por código, que é mais rápido.

## Fontes

- GDC 2015, *GuiltyGearXrd's Art Style: The X Factor Between 2D and 3D*: https://gdcvault.com/play/1022031/GuiltyGearXrd-s-Art-Style-The
- Blender Studio, *Shading and rendering of Wing It!*: https://studio.blender.org/blog/shading-and-rendering-of-wing-it
- Blender Studio, *Stylized Character Workflow* (roupas e dobras): https://studio.blender.org/training/stylized-character-workflow/
- Blender Studio, *Toon Character Workflow*: https://studio.blender.org/training/toon-character-workflow/
- Blender Studio, blog *Cowboi*: https://studio.blender.org/blog/cowboi/
- Manual do Blender, Line Art: https://docs.blender.org/manual/en/dev/grease_pencil/modifiers/generate/line_art.html
- Manual do Blender, tecido (pino, costura, encolher): https://www.blender.org/manual/en/physics/cloth/settings/shape.html
- API ClothSettings: https://docs.blender.org/api/4.1/bpy.types.ClothSettings.html
- GarmentCode (ETH Zurich): https://arxiv.org/abs/2306.03642
- Unity Toon Shader, Angel Ring: https://docs.unity3d.com/Packages/com.unity.toonshader@0.13/manual/AngelRing.html
- Blender NPR, recriando o shader de Genshin: https://bjayers.artstation.com/blog/category/5
- Jiggle Physics: https://github.com/naelstrof/blender-jiggle-physics
- Wiggle 2: https://github.com/shteeve3d/blender-wiggle-2
- RyShade: https://github.com/LoganFairbairn/RyShade
