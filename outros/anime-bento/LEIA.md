# O Bentô do Papai (Ame no Daidokoro, história sem narração)

Trilha: ACE-Step local, `capBento.txt` + `letraBento.txt`, 72 BPM, Ré maior, 150 s, seeds 31–33.
Escolhida: **seed 32** (intro quieta, vale no meio, ápice limpo).

Edição para os 56 s do vídeo:
1. `editar_trilha.py Bento_s32.wav BentoF_edit.wav 56 "0:0:37,72.5:37:11,135:48:8" 1.5`
   (0–37 s contínuo; ápice a partir de 37 s, quando o bentô da filha abre; final calmo de 48 s).
2. Ganho no intro (+8 dB em 0–15,5 s) e no vazio da mesa (+5 dB em 33–36 s) para não sumir no celular.
3. `GRAVE=-3 FADE=4 master.sh` → −14 LUFS; `python3 montar.py BentoF_master2.wav.wav`.
