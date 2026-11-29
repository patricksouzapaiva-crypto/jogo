# Pesquisa do motor (29/11): o que saiu de novo no GitHub e serve pra nós

Máquina da sessão: 4 CPUs, 15 GB, **sem GPU**. Já temos: paralaxe 3D (Depth Anything V2 Small, `camera3d.py`),
RIFE 4.25 (`interpolar.py`), faster-whisper, narração ElevenLabs, orquestra VSCO2.

| O quê | Pra que serviria | Roda aqui? | Veredito |
|---|---|---|---|
| Depth Anything 3 (ByteDance, nov/25; small/base/mono Apache 2.0) | profundidade mais limpa nas bordas → paralaxe da `camera3d` sem "borracha" no contorno | sim (small/mono, CPU) | **testar primeiro**: troca direta do V2 |
| VoxCPM2 (OpenBMB, abr/26; 30 línguas com PT, design de voz, clonagem) | vozes de personagens/vítimas sem gastar ElevenLabs; voz desenhada por texto | lento na CPU (2B) | testar 1 fala; se ficar bom, usar só em falas curtas |
| Qwen3-TTS (jan/26, 0.6B, Apache 2.0, PT) | mesma ideia, mais leve | sim (0.6B) | alternativa ao VoxCPM2 |
| LTX-2 (Lightricks, aberto em jan/26: vídeo + áudio juntos) / Wan 2.2 TI2V-5B | animar ilustrações (imagem → vídeo curto) | **não** (precisa GPU 8 GB+) | só via serviço com GPU |
| MMAudio / foley vídeo→som | som sincronizado com o que acontece na cena | não (GPU) | idem |
| Wan-Alpha (vídeo com fundo transparente) | fumaça/vultos/fogo pra sobrepor | não (GPU) | idem |

## Testes feitos (29/11)
- **Depth Anything 3 Small (ONNX, onnx-community/depth-anything-v3-small)**: mais rápido (0,3–1 s vs 1–6 s), mas PIOR nas
  nossas ilustrações: borrado nos contornos e, no Juiz, pôs a aba do chapéu atrás do rosto (paralaxe errada). V2 mantido.
- **Qwen3-TTS**: não instala aqui (torchaudio sem versão para o torch 2.15 da máquina). Não forçado pra não quebrar o motor.
