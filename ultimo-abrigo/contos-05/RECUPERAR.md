# Contos do Abrigo — de onde vem cada peça (para refazer se o contêiner for trocado)

Tudo o que é mídia fica fora do repositório (/tmp/claude-0 e /home/user/jogo/previas). Se sumir, refaça assim.

## Imagens
- **Ilustrações do #5 (K00a…K39, KC1–KC3):** pasta do Drive `1OdOeLsV5PfCkM36riiVkvi6AX-amoeQq`.
  Download público: `https://drive.usercontent.google.com/download?id=ID&export=download&confirm=t`.
  Ampliar com `contos-02/abertura/ampliar.py k_orig/X.png:k/X.png ...` (cerca de 9 min cada uma na CPU).
- **Base da abertura (E01…E07):** geradas no vidIQ em 06/12. Elas voltam com `vidiq_job_poll`, que é grátis.
  Salve em `/tmp/claude-0/contos2/pecas`:

  | arquivo | job vidIQ |
  |---|---|
  | E01_paisagem.jpg | `1ef30ac0…` (job_366f6afc-7306-49a8-af6e-6e2cb7b531ee) |
  | E02_interior.jpg | `6be5be38…` (job_1fc5e9ee-675d-4786-8ef7-da92fc3bca34) |
  | E03_chao.jpg | `b09b8cb2…` (job_81429a5e-50f1-4424-94e3-e8e34ca600bb) |
  | E04_capa.jpg | `6748513a…` (job_ab07cb43-8dd6-491a-8800-1171d6dffa9e) |
  | E05_aberto.jpg | `21276ac5…` (job_f56bf08f-7479-4a05-b2a9-cc0836b8dc0c) |
  | E06_salao.jpg | `3345fea4…` (job_db29b900-62f0-454a-a0fe-88c1a52a823b) |
  | E07_velas.jpg | `032faaab…` (job_1a6c6a65-0878-4c4e-bad9-ee4fc2b05c26) |

  Depois:
  1. `python3 -c "import prep; prep.capa(5); prep.aberto(); prep.velas()"`
  2. `python3 prep.py 5 prof` (precisa de `transformers`)
  3. Ampliar E01, E02, E03, E05, E06 e prep/capa_ep5.png para `hd/` (E01.png, E02.png, E03.png, E05.png, E06.png, capa.png).
  4. `python3 prep.py 5 semchama`
- **Fonte:** `https://raw.githubusercontent.com/google/fonts/main/ofl/shipporimincho/ShipporiMincho-Bold.ttf`
  vai em `/tmp/claude-0/contos2/fontes/`.

## Sons
- **Amostras:** VSCO-2-CE em `~/.cache/vsco`; VCSL em `~/.cache/vcsl`.
- **Chuva e vento (Sonniss, espelho no archive.org; índice em `video/painel/sons/sonniss/indice.json`):**
  - porch = Borg Sound "Rain EXT_Porch, Soft rain"
  - janela = toneglow "Rain, Interior, Window, fat raindrops"
  - floresta = Faunethic "CHIL Forest Rain quiet"
  - cabana = Ivo Vicic "92 Rain_mountain_cabin_porch"
  - fogo = UberDuo "Fire Crackling In A Woodstove"
  - vento_interior = toneglow "Wind, Interior, Rooftop, Soft"
  - vento_pinheiros = Ivo Vicic "58 Wind in pines_mid field"
- **Freesound CC0 (prévia hq):**
  - sino bonsho: 131348
  - shakuhachi: 159550 (12 notas, recortadas e com a altura medida em shaku_<midi>.wav)
- **Efeitos (27/12, gravações reais CC0 do Freesound no lugar dos antigos do ElevenLabs, sem custo).**
  Preparados a −23 LUFS em `previas/biblioteca_sons/prontos_elevenlabs/`:

  | efeito | Freesound | trecho |
  |---|---|---|
  | porta_shoji_deslizando | 843263 | 0,15 s + 3,6 s |
  | chaleira_ferro_fogo | 500545 | 60 s + 10 s, antes do apito |
  | pedra_arrastando_leve | 424169 | 20 s + 4 s |
  | pagina_livro_antigo | 164806 | 1,9 s + 2 s |
  | livro_antigo_fechando | 399669 | 1,1 s + 2 s |
  | vela_apagando_sopro | 204531 | 0 s + 2,5 s |

## Voz
Gemini TTS, voz Algenib: `narrar.py` e depois `fecho/narrar_fecho.py`. A cota grátis é de cerca de 10 pedidos por dia
e volta por volta das 08:00 UTC.
