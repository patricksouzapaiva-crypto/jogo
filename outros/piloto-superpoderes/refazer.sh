#!/bin/bash
# Refaz a animação da tamarutaca (some quando a máquina reinicia). Uso: refazer.sh  — dois processos, ~15 min.
P=$(cd "$(dirname "$0")"; pwd);cd /dev/shm/pil;mkdir -p /dev/shm/bl/pint;[ -f /dev/shm/bl/pint/mar_largo.png ] || python3 $P/fundo_largo.py
fila(){ [ $1 = 0 ] && python3 -B $P/recife169.py placas > placas.log 2>&1
 for c in vidro guarda inocente encara campeao;do python3 -B $P/ator.py $c $1 2 1920 5 > a_$c$1.log 2>&1;done
 python3 -B $P/recife169.py soco 105 199 1 $1 2 > r$1.log 2>&1;echo fim > fila$1.ok; }
fila 0 & fila 1 & wait
