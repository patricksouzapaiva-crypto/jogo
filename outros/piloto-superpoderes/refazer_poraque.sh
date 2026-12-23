#!/bin/bash
# Refaz a animação do poraquê (some quando a máquina reinicia). Uso: refazer_poraque.sh
P=$(cd "$(dirname "$0")"; pwd);cd /dev/shm/pil
fila(){ for c in ecara esobe ebarriga ecansado elado esalto esaltof;do python3 -B $P/ator_poraque.py $c $1 4 1920 5 > e_$c$1.log 2>&1;done; }
fila 0 & fila 1 & fila 2 & fila 3 & wait;bash $P/gravura.sh
