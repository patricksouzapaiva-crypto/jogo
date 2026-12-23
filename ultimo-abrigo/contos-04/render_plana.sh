#!/bin/sh
# Contos #4 v2 (23/12): cenas refeitas na câmera plana (sem recorte 2.5D: o usuário viu sombras e erros).
# Peças, abertura e som (mix.wav) já prontos e aprovados; refaz só as falas dos contos e junta.
set -e; cd "$(dirname "$0")"
CRF_FALA=20 python3 montar.py secoes 2
python3 montar.py juntar && echo EPISODIO_OK
