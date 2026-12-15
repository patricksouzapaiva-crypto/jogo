# Estudo: sons dos objetos nos vídeos (foley / ASMR de cozinha)

## 1. Por que o som atual ficou ruim (diagnóstico do sons_cozinha.py)
Testamos 3 versões, todas montadas "à mão" com bibliotecas de gravações:
v1 Sonniss GDC, v2 Mixkit, v3 FSD50K (CC0) + Mixkit. Os problemas são de método, não só de amostra:

1. **O som não é do objeto da tela.** A faca do vídeo é uma faca desenhada em tábua desenhada; a gravação
   é outra faca, outra tábua, outra sala. O ouvido percebe na hora ("som colado").
2. **Sincronia aproximada.** Os golpes foram posicionados por tempos fixos medidos a olho
   (0,30 · 0,70 · 1,08 ...). Em anime/IA o movimento não é regular; 2–3 quadros de erro já soam falsos.
3. **Salas diferentes em cada amostra.** FSD50K são gravações amadoras, cada uma com seu eco e ruído de fundo.
   Misturadas, viram uma colagem de ambientes.
4. **Tratamento que deixa fino e "de lata".** Passa-altas de 150–400 Hz em tudo tira o corpo
   (tábua, frigideira de ferro, omelete pousando). Depois compressor + loudnorm a −18 LUFS sobe o ruído
   e os chiados das gravações.
5. **Fritura em loop por baixo de tudo.** O mesmo trecho repetido com crossfade vira um "chiado" constante,
   que lembra ruído e não fritura.
6. **Sons que não existem na cena** (gota, colher) e falta dos que existem (o ovo na frigideira tem
   textura diferente da manteiga; o molho espesso tem som grave e lento).

Conclusão: com biblioteca + posicionamento manual o teto é baixo. O padrão dos canais de ASMR de comida
animada hoje é **gerar o som a partir do próprio vídeo** (vídeo → áudio / "foley por IA"), que vê o movimento
e produz o som no quadro certo, na mesma "sala" para o vídeo todo.

## 2. Opções avaliadas

| Opção | Sincronia com a imagem | Qualidade | Uso comercial (canal monetizado) | Custo |
|---|---|---|---|---|
| **HunyuanVideo-Foley** (Tencent, vídeo + texto → áudio 48 kHz) | a melhor nos testes independentes (menor DeSync) | alta | sim, licença Tencent Hunyuan Community (vale no Brasil; não vale na UE, Reino Unido e Coreia do Sul) | grátis no Space do HF (cota diária ZeroGPU) |
| MMAudio | muito boa | alta, a mais equilibrada | **não**: pesos CC BY-NC 4.0 (não comercial) | grátis no HF |
| ThinkSound | média | média, segue bem o texto | Apache-2.0 | Space pausado |
| Vídeo já gerado com áudio (Veo 3.1, Hailuo/MiniMax, Seedance) | nativa | boa | sim | pago (créditos) |
| ElevenLabs efeitos sonoros (texto → som) | nenhuma (posicionar à mão) | boa | sim | conta sem créditos (plano vencido) |
| Bibliotecas (Sonniss, Mixkit, Freesound CC0) — método atual | manual | depende | sim | grátis |

**Escolha: HunyuanVideo-Foley**, porque é a única opção ao mesmo tempo boa, sincronizada, grátis e
liberada para uso comercial no Brasil.

## 3. Como usar (receita de trabalho)
1. Cortar o short sem som em trechos de 5–8 s que mudam de cena (o modelo trabalha melhor em trechos curtos).
2. Para cada trecho: prompt em inglês descrevendo **objeto + material + ação + "close-up ASMR"**
   (ex.: "chef knife chopping onion on a wooden cutting board") e negativo
   "music, speech, voice, background noise, hum, rumble, glitch, distortion".
3. Gerar 2 amostras por trecho e escolher a melhor (script `hunyuan.py`).
4. Juntar os trechos com crossfade de 0,15 s, **sem passa-altas forte e sem loudnorm agressivo**:
   só um limitador leve e −16 LUFS. Fade no começo/fim de cada trecho (regra: nada de som de falha).
5. Biblioteca só para **reforçar** um golpe específico, nunca como base.

## 4. Dicas de mixagem ASMR (vale para qualquer método)
- Perto e seco: sem reverb, sem ambiente de sala.
- Graves curtos são bem-vindos (tábua, ferro, pousar o prato); corte só abaixo de ~60 Hz.
- Picos claros, fundo baixo: o silêncio entre os sons faz parte do ASMR. Não preencher com chiado.
- Um "som herói" por plano (faca, fritura, batedor) e no máximo um de apoio.

## 5. Decisão
Aprovado pelo usuário (15/12/2026): "muito melhor essa versão de sons com a IA assistindo o vídeo".
Vira o padrão para os sons de objetos dos vídeos.

## 6. Como preparar a máquina (o /dev/shm some quando o contêiner reinicia)
- `git clone --depth 1 https://github.com/Tencent-Hunyuan/HunyuanVideo-Foley /dev/shm/hvf` e aplicar os ajustes:
  feature_utils.py sem `.cuda()` fixo (usa o device do Synchformer, autocast só em GPU);
  synchformer.py com a anotação `mel: "torchaudio.transforms.MelSpectrogram"` entre aspas.
- Pacotes extras em /dev/shm/pylib (pip --target --no-deps): timm easydict omegaconf sentencepiece av
  descript-audiotools flatten-dict julius ffmpy tensorboard absl-py randomname; e o sitecustomize.py que
  faz todo torch.load usar mmap. Python/torch: o venv de /tmp/claude-0/outros/musica-elegia.
- Pesos em /dev/shm/w (tencent/HunyuanVideo-Foley: hunyuanvideo_foley_xl.pth, vae_128d_48k.pth,
  synchformer_state_dict.pth) e em HF_HOME=/dev/shm/hfhome (google/siglip2-base-patch16-512,
  laion/larger_clap_general com pytorch_model.bin).
- RAM real ~12 GB: na etapa feat tirar o hunyuanvideo_foley_xl.pth do /dev/shm; na etapa gen tirar
  synchformer, siglip2 e clap e baixar o XL de novo.

## 7. Estado do teste
Sem esperar a cota do Hugging Face: o código aberto do GitHub (Tencent-Hunyuan/HunyuanVideo-Foley, modelo XL)
roda aqui no contêiner, só com CPU, ~3 s por passo (50 passos = ~2 min por trecho de 5–8 s).
Truques para caber na RAM (pesos ficam em /dev/shm): `foley_cpu.py` em duas etapas
(1: codificadores SigLIP2/CLAP/Synchformer -> características; 2: modelo principal por mmap, sem cópia, + DAC).
Primeiro teste: omurice, 5 trechos × 2 sementes; os golpes de faca saíram em 0,36/0,76/1,15/1,82 s,
batendo com a lâmina do vídeo. `montar_foley.py` junta os trechos e põe no vídeo
(previas/outros/ame-no-daidokoro/Omurice_som_ANTES_x_DEPOIS.mp4).

Fontes: HunyuanVideo-Foley (arXiv 2508.16930), PhyAVBench (arXiv 2512.23994),
ControlFoley (arXiv 2604.15086), cartões dos modelos no Hugging Face (licenças).
