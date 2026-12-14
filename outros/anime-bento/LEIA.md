# O Bentô do Papai (Ame no Daidokoro, história sem narração)

Trilha: ACE-Step local, `capBento.txt` + `letraBento.txt`, 72 BPM, Ré maior, 150 s, seeds 31–33.
Escolhida: **seed 32** (intro quieta, vale no meio, ápice limpo).

Edição para os 56 s do vídeo:
1. `editar_trilha.py Bento_s32.wav BentoF_edit.wav 56 "0:0:37,72.5:37:11,135:48:8" 1.5`
   (0–37 s contínuo; ápice a partir de 37 s, quando o bentô da filha abre; final calmo de 48 s).
2. Ganho no intro (+8 dB em 0–15,5 s) e no vazio da mesa (+5 dB em 33–36 s) para não sumir no celular.
3. `GRAVE=-3 FADE=4 master.sh` → −14 LUFS; `python3 montar.py BentoF_master2.wav.wav`.

## v2 (14/12) — usuário achou a v1 "muito simples"; quer o nível da Elegia/Lua Silenciosa
Receitas no padrão aprovado: `capBentoDizi.txt` (+ `musica-elegia/letra.txt`, 66 BPM, Sol maior, seeds 41–42)
e `capBentoErhu.txt` (+ `musica-lua-silenciosa/letraLua.txt`, 68 BPM, Ré maior, seeds 43–44).
- **DIZI** = seed 42: `"5:0:26,31:26:4,62:30:6,108:36:12,132:48:8"` (ápice com taiko/orquestra a partir de 36 s).
- **ERHU** = seed 43: `"0:0:33,76:33:4,112:37:11,129:48:8"` + 5 dB em 23–31 s (ápice a partir de 37 s).
Ambas: `editar_trilha.py ... 56 "<segmentos>" 1.5` → `GRAVE=-3 FADE=4 master.sh` → `montar.py`.

## ✅ ESCOLHIDA pelo usuário (14/12): versão **DIZI** (seed 42).
