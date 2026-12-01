# Motor de animação — pesquisa e o que entrou (01/12)

Pedido do usuário: "não posso assinar mais nada… busque repositórios grátis, modelos inteiros grátis que rodem aqui…
personagens parados, luzes piscando ou acendendo, personagens andando devagar".

## A máquina
4 núcleos, 15 GB de memória, **sem placa de vídeo**. Hugging Face acessível; GitHub (API) bloqueado pelo proxy.

## O que entrou (grátis, roda no processador) — `painel/ferramentas/animar.py`
| Efeito | Como | Modelo |
|---|---|---|
| personagem parado (respira, balança de leve) | recorta o personagem, refaz o fundo atrás dele, anima a camada | rembg isnet-general-use (~180 MB) + LaMa ONNX (~200 MB, Carve/LaMa-ONNX) |
| personagem andando devagar | idem + deslocamento, passo (sobe/desce) e balanço | idem |
| luzes que falham / ACENDEM | acha sozinho os pontos de luz (lâmpada, janela, fresta) e o halo em volta | — (OpenCV) |
| cabelo/fumaça/água escorrendo, espiral, parede esticando, respirar, neblina, tremor | deformação local por ruído, só na região | — |
| câmera 3D (já existia) | profundidade da imagem | Depth Anything V2 (camera3d.py) |
Cada imagem leva ~1 min para 7 s em 1080p (+ ~20 s na primeira vez, para recortar e refazer o fundo).

## O que foi descartado (e por quê)
- Modelos de vídeo por difusão (LTX-Video 2B, Wan 2.1 1.3B, CogVideoX): sem placa de vídeo, um clipe de 5 s levaria
  de 30 min a horas e o codificador de texto (T5) não cabe folgado em 15 GB. Fica como experimento para a madrugada.
- Manymotions (Kling, Hailuo, Wan, Veo): conectado, mas pede plano pago — o usuário não pode assinar.
- LivePortrait / animação de rosto: o canal não usa rosto de IA.

## O pacote SKILLS (Drive)
~40 skills de vídeo (HTML + Chromium/Playwright, que já existe aqui). Úteis para o canal: video-dossie-investigativo
(xerox, grão, tarjas), video-colagem-parallax (2.5D), video-pintura-em-camadas, video-mapa-documental,
video-texto-grifado, video-efeitos-sonoros (SFX sintetizados), video-compositor (mix −14 LUFS), video-legendas,
video-cortes-verticais, video-retencao-e-introducao, video-checagem. Os recortes delas usam o Vision do Mac
(cutout.swift); aqui trocamos pelo rembg.
