# Trilha de "Raízes da Memória" (ACE-Step 1.5 local, grátis, MIT)
1. `./instalar.sh`: motor + modelos (~12 GB). CPU em bf16; em float32 estoura 15 GB de memória.
2. `venv/bin/python fila.py 200 1,2 [id ...]`: gera as faixas de `raizes-da-memoria/faixas.py` em `raizes-da-memoria/brutas/`; retomável (pula as prontas).
3. `venv/bin/python avaliar.py arquivo.flac`: volume por trecho, silêncios, tom, pulso, espectrograma.
4. `LOOP=1 SUAVE=10 BRILHO=4 GRAVE=-6 venv/bin/python finalizar.py entrada.flac saida`: masteriza (−18 LUFS), fecha o loop; WAV 48 kHz/24 bits, OGG e MP3.

Plano: aprovar as faixas-base; depois andares 2–5 da caverna e as seis memórias a partir da melodia da base (`task_type="cover"`, ainda não testado).
As músicas (áudio) não estão neste branch.
