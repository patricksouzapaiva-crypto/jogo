# Coruja — voo silencioso (narração, música e sons)

Vídeo do usuário (48 s, chegou em 478×850, 60 fps; explicativo no estilo do farol/falcão). Áudio todo refeito.

- **Narração:** `gerar_narracao.py` — 10 frases, voz Sadaltager, modelo principal com direção; o modelo lê a direção
  em voz alta, então `recortar_direcao.py` corta tudo até depois de "Texto:". Escolhida a 2ª tomada (`vozb`):
  fiel ao roteiro, nenhuma frase esticada.
- **Música:** ACE-Step `capMusica.txt`/`letraMusica.txt` (noturna: celesta, harpa, pizzicato, flauta; 76 BPM, Fá maior),
  seeds 1–4 de 54 s; escolhida **CO_s3** (contínua até ~47 s). Nivelador lento na música (compressor 3:1, release 1,5 s).
- **Sons (Sonniss):** `baixar_efeitos.py` — mata à noite com corujas ao longe, capim, passinhos do rato. O voo da
  coruja fica **sem som de asa** de propósito (é o assunto do vídeo); na "visão da coruja" o rato soa perto e nítido.
- `python3 montar.py VIDEO NARRACAO.wav MUSICA.flac SAIDA.mp4` → −14,4 LUFS, LRA 4,7.
- Vídeo em `previas/outros/coruja-narracao/Coruja_Voo_Silencioso_narrado.mp4` (fora do git).
