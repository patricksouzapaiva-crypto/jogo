# Motor vivo: como animar gravuras paradas (pesquisa de 26/12)

Objetivo: animar qualquer imagem dos nossos canais sem ferramenta externa, de graça, no processador,
sem recortar o desenho (os recortes 2.5D davam "sombras e erros").
Arquivos: `vivo.py` (motor), `chuva_pintada.py` (chuva da própria gravura), config por episódio
(ex.: `ultimo-abrigo/contos-05/vivo_c5.json`). Saída: `anim/<k>.mp4` + `anim/<k>.vivo`, um laço perfeito;
o `montar.py` só repete o clipe.

## Regras que aprendemos com o usuário
- A chuva animada tem que ser **a mesma da pintura**: mesmo ângulo, traço, cor e brilho. Nunca desenhar uma chuva
  diferente por cima.
- Nada pode ficar invisível: cada efeito precisa ser percebido, mas sem exagero.
- O fogo precisa mudar de forma (línguas subindo), não só piscar ou escorregar.

## Técnicas (o que cada uma resolve)

| Material | Técnica | Fonte |
|---|---|---|
| Água corrente, fumaça, nuvem, névoa que escorre | **Fluxo euleriano em laço**: campo de direção parado; duas cópias empurradas e misturadas, mais um segundo ciclo defasado | [Holynski et al. 2021](https://arxiv.org/html/2011.15128.pdf), [Mahapatra 2022](https://openaccess.thecvf.com/content/CVPR2022/papers/Mahapatra_Controllable_Animation_of_Fluid_Elements_in_Still_Images_CVPR_2022_paper.pdf) |
| Fogo | **Ruído que sobe usado como deslocamento**, preso à forma da chama, mais forte nas pontas; pontos quentes subindo; luz no entorno; ar quente tremendo acima | [Synfig](https://wiki.synfig.org/Doc:Realistic_Fire_Animation), [Shader Lab](https://easymaking-site.pages.dev/shader-lab/31-fire.html) |
| Chuva pintada | Medir o ângulo pelo **tensor de estrutura** (ignorando o pico vertical da arquitetura); separar os traços (top-hat + filtro de linha no ângulo); apagar com inpaint + grão do papel; fazer a **própria camada de traços cair** no ângulo dela, com duas cópias alternadas | método nosso (`chuva_pintada.py`) |
| Poças | Anéis que abrem com fase por gota (flipbook procedural) | [Godot Rain Puddles](https://godotshaders.com/shader/rain-puddles-v1/), [Unity weather](https://docs.unity3d.com/Packages/com.unity.shadergraph@17.0/manual/Shader-Graph-Sample-Production-Ready-Weather.html) |
| Tremor, calor, reflexo | Ruído fractal **periódico** (o Turbulent Displace do After Effects, com ciclo) | [ProVideo Coalition](https://www.provideocoalition.com/fractal-noise-in-after-effects) |
| Lanterna, vela | Brilho pulsando só nos pixels quentes + halo | — |
| Folhas, galhos, capim, cabelo, tecido ao vento | **Balanço por altura**: deslocamento por ruído que cresce do pé para a ponta, com máscara pintada do material | [Godot wind sway](https://godotshaders.com/shader/2d-wind-sway-tree-grass-motion-shader/), [Unity Shader Graph](https://unity.com/blog/engine-platform/creating-animated-materials-with-shader-graph) |
| Personagem: respirar, piscar, inclinar a cabeça, pular | **Malha com pinos ARAP** (as-rigid-as-possible), deformando o desenho no lugar, sem recorte | [Igarashi 2009](https://www-ui.is.s.u-tokyo.ac.jp/~takeo/papers/takeo_jgt09_arapFlattening.pdf), [AnimatedDrawings (MIT)](https://github.com/facebookresearch/animateddrawings), [puppet-warp](https://libraries.io/pypi/puppet-warp) |
| Personagem com partes (braços, pernas) | Esqueleto + ARAP; molas para cabelo e mangas | [img2rig](https://github.com/SSnemo/img2rig), [Stretchy Studio](https://github.com/MangoLion/stretchystudio) |
| Rosto (olhar, boca, expressão) | LivePortrait, que tem versão para processador; testar em ukiyo-e | [LivePortrait](https://huggingface.co/KwaiVGI/LivePortrait) |
| Fundo atrás de algo que se move muito | Máscara SAM dilatada + **LaMa** (roda em CPU) só na área revelada | [LaMa](https://research.samsung.com/blog/LaMa-New-Photo-Editing-Technology-that-Helps-Removing-Objects-from-Images-Seamlessly) |
| Movimento grande e criativo (objeto andando, barco saindo) | Modelo de vídeo (Wan 2.2) na GPU grátis do Kaggle: `kaggle_anima/` | [Kaggle API](https://raw.githubusercontent.com/Kaggle/kaggle-api/main/docs/kernels.md) |

## Princípios do motor
1. **Câmera travada** nos clipes vivos: só o material se mexe.
2. **Máscara por material** (fogo, fumaça, reflexo, água, luz), sempre dentro de uma caixa. Um efeito nunca mexe no resto.
3. **Laço perfeito**: todo ruído é periódico e todo ciclo divide a duração, então o clipe repete sem dissolve.
4. **Conferir pelo mapa de diferença** entre dois quadros (o que acende é o que mexe) e por zoom lado a lado com a original.

## Roteiro do motor
- Feito: fluxo euleriano, fogo v2, chuva pintada, poças, goteira, faíscas, chamas, brilho, névoa por cima, poeira na luz.
- Próximo: balanço ao vento (galhos, capim, cabelo, mangas), com máscara SAM do material.
- Depois: personagens por malha ARAP (respiração, piscada, cabeça, pulinho); só com LaMa onde abrir buraco.
- Grande: cenas de ação vão para o Kaggle (Wan 2.2) quando a conta liberar.

## Regra do usuário (29/12): moderação
Animação na GPU do Kaggle só em 2 a 4 momentos-chave por episódio, onde faz diferença. Nada de pacotes de efeitos
que mudem o visual inteiro. Cada clipe é conferido quadro a quadro; se deformar, não entra.
