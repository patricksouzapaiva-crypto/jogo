# Pesquisa do motor (29/12): o que deixa todo vídeo melhor

Pedido do usuário: "busque melhorias pro nosso motor… repositórios e ferramentas… deixando ainda melhor todo vídeo";
e "você não consegue usar uma placa de vídeo virtual?".
Máquina: 4 núcleos, 15 GB, sem placa de vídeo. Só ferramentas grátis. Antes desta, ver PESQUISA_MOTOR*.md e MOTOR_VIVO.md.

## Testado aqui e PRONTO para entrar
| # | Melhoria | Teste | Ganho |
|---|---|---|---|
| 1 | **Fim das faixas nas cenas escuras** (banding): dither + grão fino antes dos 8 bits, `-tune grain` | degradê escuro 1080p: os patamares planos caíram de **83 px (hoje) para 3 px** (`previas/vigia22/banding_comparacao.png`) | fundo escuro liso em vez de "anéis", e o grão sobrevive melhor à recompressão do YouTube. Custo: arquivo maior |
| 2 | **pedalboard** (Spotify, GPL-3, `pip install pedalboard`, instalado) | carrega | efeitos de estúdio em Python: reverb por convolução (sala real), compressor, limiter, distorção leve. Fita do Afton, telefone e salas muito mais realistas que o `aecho` do ffmpeg |
| 3 | **Matchering 2** (GPL-3, instalado) | carrega | masteriza cada episódio igual a uma referência aprovada (ex.: Contos #5): mesmo volume, brilho e corpo em todos os vídeos |

## Testado e NÃO serve ainda
| # | O quê | Resultado |
|---|---|---|
| 4 | **Chatterbox Multilingual** (MIT, português, clona a voz, sem cota) | roda no processador (ONNX q4), mas: 3 min para 30 s, pulou 1 frase, trocou "tá" por "tem", longos silêncios. Amostra: `previas/vigia22/teste_voz/teste_chatterbox_gratis.mp3`. Na GPU (versão completa) deve ficar estável: **acabaria com o limite de 10 gravações/dia** |
| 5 | **ntsc-rs** (VHS que simula o sinal analógico de verdade) | bloqueado aqui (GitHub e crates.io dão 403). Seguimos com o `vhs.py` |
| 6 | **OpenAIR** (respostas de salas reais) | site não responde daqui; usar respostas de sala CC0 do Freesound no lugar |

## Para testar nas próximas semanas
| # | O quê | Pra quê |
|---|---|---|
| 7 | **SAM 3** (Meta, nov/25: máscara por texto, "fogo", "chuva", "olho") | o motor vivo acharia sozinho onde está cada material. Modelo fechado por termos no Hugging Face (o usuário precisa aceitar na conta) |
| 8 | **4x IllustrationJaNai** (OpenModelDB, via `spandrel`) | ampliador feito para ilustração; comparar com o ESRGAN atual nas gravuras |
| 9 | **agx-emulsion / spektrafilm** | simulação física de filme (grão, halação, cor) virando LUT: cor igual entre imagens de IA, fotos e trechos de filme |
| 10 | Stable Audio Open Small (efeitos gerados no processador) | baixa prioridade: o canal usa gravações reais; licença comunitária a conferir |

## Placa de vídeo virtual (GPU grátis)
- **Kaggle** (GPU grátis ~30 h/semana): a conta já está ligada e a API funciona daqui. Problema: nos testes de 26/12
  o notebook rodou **sem internet** (não acha pypi.org nem huggingface.co), então não baixa modelo nem biblioteca.
  Novo teste em 29/12 (`abrigo-net-teste2`) deu erro; o log ficou preso no limite de consultas do Kaggle. Conferir.
  A internet do notebook depende do telefone verificado na conta e da opção "Internet" ligada.
- Alternativas: Modal (crédito grátis mensal; precisa conta e chave), Lightning AI (créditos grátis; conta),
  Google Colab (grátis, mas só pelo navegador do usuário, não dá para automatizar daqui).
- Com GPU entram: animação de imagem em vídeo (Wan 2.2), voz Chatterbox completa, SAM 3 rápido, som sincronizado
  com a cena (MMAudio), profundidade estável em vídeo (Video Depth Anything).

## Fontes
ntsc.rs · spotify.github.io/pedalboard · pypi.org/project/matchering · huggingface.co/BricksDisplay/chatterbox-multilingual-ONNX ·
huggingface.co/docs/transformers/model_doc/sam3 · openmodeldb.info · discuss.pixls.us (agx-emulsion) ·
huggingface.co/stabilityai/stable-audio-open-small · support.google.com/youtube/answer/1722171
