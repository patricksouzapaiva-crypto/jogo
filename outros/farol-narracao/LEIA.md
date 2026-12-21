# Farol — Vista do Convés (narração por cima)

Vídeo do usuário (30 s, 1080×1920, explicativo com textos na tela e som de fundo, sem voz). Cenas: 0 | 3,47 | 8,57 | 13,10 | 17,47 | 24,97 | 30.

- `gerar_narracao.py`: roteiro (uma frase por cena, seguindo o texto da tela) e voz do Gemini TTS (gratuito, pelo proxy).
  Com qualquer instrução junto do texto o modelo lê a instrução em voz alta, então vai **só o texto**, numa chamada.
- `montar.py VIDEO NARRACAO SAIDA`: separa a fala em frases pelo Whisper, põe cada frase no começo da cena, abaixa ~9 dB
  o som original sob a voz e normaliza para −14 LUFS. Voz escolhida: Charon (Enceladus também gerada).
- Saída: `previas/outros/farol-narracao/Farol_Vista_do_Conves_narrado.mp4` (fora do git).

## v2 (20/12)
O usuário não gostou da voz (Charon) e pediu música de fundo própria + efeitos do banco de qualidade, e **nunca** o som de
rádio falhando (estava no áudio original do vídeo) → o áudio original sai inteiro.
- Voz: **Sadaltager** (escolhida entre 5 amostras: Algieba, Sadaltager, Achird, Iapetus, Sulafat; em `previas/.../vozes/`).
- Música: ACE-Step `capMusica.txt`/`letraMusica.txt` (piano, celesta, cordas, 84 BPM, Ré maior), seed 4 de 40 s; a 1ª rodada
  de 32 s (seeds 1–3) saiu com silêncios no meio. Ducking de ~8 dB sob a voz.
- Efeitos: Sonniss (`baixar_efeitos.py`): ondas, corda/madeira do barco, engrenagem das lentes, whooshes com o pico no corte,
  brilho quando a lâmpada acende, sininhos nos clarões. `montar_v2.py VIDEO VOZ MUSICA SAIDA`. Fundo ~14 dB abaixo da voz, −14 LUFS.

## v3 (20/12): voz "de dentro de um copo"
Causa: `librosa.effects.time_stretch` (phase vocoder) para caber nas cenas deixava a voz oca/metálica. Correção: as falas foram
deslocadas até 0,35 s dos cortes e todas cabem na **velocidade natural** (zero esticamento); se um dia precisar, só rubberband
com formantes preservados (≤ 8 %), nunca phase vocoder. Voz reamostrada com soxr_vhq e tratada (corte em 320 Hz, presença em
4,2 kHz, de-esser, compressão leve). Regra: **nunca** esticar voz com phase vocoder.

## v4 (20/12): sem "som de falha" no fim + encerramento
- Removidos os sininhos (Helinä: papel/alumínio, cheio de microtoques que soavam como chiado/falha) e o whoosh "Buffet"
  (tremulado). Trocas de cena só com o whoosh limpo (Airy Forceful Soft). Regra: em efeitos, evitar texturas granuladas/tremuladas.
- Encerramento: o quadro calmo de 28,7 s segura 7,5 s com zoom lento (+6 %) e escurece; frase final
  "Da próxima vez que você vir um farol piscando… lembre: ele nunca apagou." (Sadaltager; saiu do gemini-2.5 porque o 3.8
  estourou o limite diário → EQ de brilho para casar). Mar e música vão até o fim. Total 37,5 s.

## v5 (20/12)
- Frase final agora é a 8ª linha de `LINHAS`, gravada **na mesma chamada** da narração (mesmo modelo e voz
  Sadaltager): timbre idêntico do começo ao fim. Hoje o modelo principal estourou o limite diário, então a narração
  inteira saiu do modelo alternativo (`MODELO_TTS=gemini-2.5-flash-preview-tts`), tudo numa gravação só.
- Removidos todos os whooshes e o "brilho": caíam exatamente na troca das falas e soavam como falha.
  Proibidos em todos os projetos (ver `outros/REGRAS_SHORTS_ULTIMO_ABRIGO.md`).
- Encerramento no estilo do vídeo: `quadro_final.py` apaga a legenda da última cena, mantém céu e ornamento e
  escreve a frase final com a mesma tipografia (Fraunces creme + dourado itálico). A legenda antiga some antes
  (quadro `_limpo`) e a nova aparece depois, sem as duas se sobreporem; fade para o preto no fim.

## v6 (21/12)
- A v5 (modelo de voz alternativo) soou robótica. Voltou a narração **aprovada** (modelo principal, Sadaltager,
  `previas/.../vozes/voz_Sadaltager.mp3`). O modelo principal está sem cota até ~08h UTC, então o encerramento
  ficou **sem voz**: quadro final com a frase escrita + música resolvendo (`SEM_FECHO=1 EXTRA=5.0`).
- Quando o modelo principal liberar: `gerar_narracao.py` grava as 8 frases numa chamada só, com direção de atuação
  (`falar_dirigido`, igual Kuchisake/Yuki-onna), para a frase final sair falada na mesma voz humana.
- `/dev/shm` foi apagado de novo: tudo do projeto agora fica em `/tmp/claude-0/outros/farol-narracao/`.
  A música foi regerada (seed 9 de 44 s; a nova seed 4 terminava em silêncio aos 28 s).

## v7 (21/12) — frase final falada
- Narração inteira (8 frases) regravada numa chamada só no modelo principal com direção; o modelo leu a direção em voz
  alta antes do texto, então a gravação foi recortada no silêncio antes de "Como um farol" (2ª tomada, `voz7b`).
- `EXTRA=8.0` (vídeo de 38 s), música FM_s9; a fala final termina em 36,5 s e o fade vai até 38 s.
  −14,1 LUFS, LRA 4,0. Só a 1ª frase foi esticada (8%, rubberband com formantes preservados).
