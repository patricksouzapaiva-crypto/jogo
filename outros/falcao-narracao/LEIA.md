# Falcão — Voo (narração e sons refeitos)

Vídeo do usuário (43 s, 1080×1920, 60 fps, explicativo com texto na tela). Áudio todo refeito, sem o som original.

- **Narração:** `gerar_narracao.py` — 9 frases (uma por cena), voz Sadaltager, modelo principal do Gemini TTS
  com direção de atuação numa chamada só (o modelo alternativo soa robótico: não usar na versão final).
- **Música:** ACE-Step `capMusica.txt`/`letraMusica.txt` (orquestral documental, 80 BPM, Ré maior), seeds 1–4 de 48 s;
  escolhida **FA_s3**: cresce no mergulho (8–10 s), pico em "volta a subir" (35–36 s), resolve aos ~41 s.
- **Sons (Sonniss, royalty-free):** `baixar_efeitos.py` — vento de montanha ao pôr do sol, grito real de falcão
  (Saker Falcon), vento de queda livre no mergulho, vento forte baixinho nas pranchas de aerodinâmica.
  Nada de whoosh, chiado ou glitch.
- **Montagem:** `python3 montar.py VIDEO NARRACAO.wav /tmp/claude-0/outros/falcao-narracao/mus/FA_s3.flac SAIDA.mp4`
  (ducking ~8 dB da música sob a voz, efeitos cedem 35%, −14 LUFS).
- Teste de encaixe (21/12) com voz provisória: todas as frases cabem; −14,1 LUFS, LRA 3,7.

## Versão final (21/12)
- Narração no modelo principal (voz humana). **Atenção:** hoje o modelo leu a direção de atuação em voz alta antes
  do texto; a narração depois de "Texto:" sai natural e na voz certa, então ela foi recortada no silêncio antes de
  "Como" (`narracao_cortada.wav`). Duas tomadas; escolhida a 1ª (fiel ao roteiro, nenhuma frase esticada).
- −14,3 LUFS, LRA 3,4. Vídeo em `previas/outros/falcao-narracao/Falcao_Voo_narrado.mp4` (fora do git).
