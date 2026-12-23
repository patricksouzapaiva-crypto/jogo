#!/bin/bash
# Remonta o capítulo do poraquê inteiro (atores já feitos por refazer_poraque.sh) -> /dev/shm/pil/poraque_v.mp4
cd "$(dirname "$0")";CORTE=corte_poraque python3 montar_video.py /dev/shm/pil/vz/v2.json /dev/shm/pil/poraque_v.mp4
