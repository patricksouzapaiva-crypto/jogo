# Elegia de Outono — música instrumental (estilo "哀歌", dizi)

Referência: vídeo de dizi "哀歌" (@dixiang_dizi). Análise: Mi menor com cores orientais
(Mi frígio/frígio dominante), ~60 BPM, flauta dizi em notas longas com ornamentos.
A música gerada é **original** (só descrição em texto; o áudio de referência não foi usado no modelo).

## Como foi gerada (grátis, local, sem GPU)
- Modelo open-source **ACE-Step 1.5** (licença MIT): DiT turbo + LM 1.7B ("compositor" que planeja a estrutura).
- Rodou no CPU deste container em bf16 (~9 min por faixa de 2:30).
- `gerar_local.py TAG SEEDS DURACAO caption.txt 1 letra.txt` → caption em `capC.txt`, estrutura em `letra.txt`.
- Observação: torchaudio não existe para o torch 2.15 do container; foi usado um shim (soundfile + scipy) no venv.
- Masterização: `master.sh` — EQ (graves −2/−3 dB, ar +2 dB), ganho linear para −14 LUFS, limitador −1 dB,
  preserva a dinâmica (LRA ~16–18 LU).

## Versões
- **principal** = seed 12 (`C_s12`): crescendo gradual, clímax orquestral com taiko, final com a flauta sozinha.
- **alternativa** = seed 11 (`C_s11`): introdução de flauta solo, clímax mais longo e mais cheio.
- Descartadas: A_s7 (bateria o tempo todo), D_s5 (escura, pouca melodia).

Mídia (não vai pro git): `previas/outros/musica-elegia/`.

## ✅ APROVADO pelo usuário (14/12) — "esse é o nível que eu quero manter"
Padrão para as próximas músicas por referência:
1. Analisar a referência (tom, modo, BPM, instrumento líder, arco de volume, espectrograma) — nunca usar o áudio dela no modelo.
2. ACE-Step 1.5 turbo + LM 1.7B local (bf16, CPU), caption descritiva com o instrumento líder "upfront",
   percussão só no clímax, e **tags de estrutura na letra** ([Intro]…[Outro - fade out]) — foi o que deu o salto de qualidade.
3. Gerar 3–4 seeds, avaliar (arco, presença da melodia, graves, espectrograma), descartar as fracas.
4. Masterizar com `master.sh` (ganho linear −14 LUFS, preserva dinâmica). Entregar principal + alternativa.
