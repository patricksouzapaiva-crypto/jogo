#!/bin/bash
# Gera todos os quadros finais em blocos, com 2 trabalhadores de 2 núcleos. Pode parar e rodar de novo: o que já existe é pulado. uso: fila.sh savana|tecnica
O=/home/user/jogo/outros/short-rinoceronte; Q=/tmp/claude-0/outros/short-rinoceronte/q; L=/tmp/claude-0/outros/short-rinoceronte/fila; mkdir -p $Q $L; exec 9>$L/$1.trava; flock -n 9 || { echo "já está rodando"; exit; }
[ -f /dev/shm/ob/tec/rino_pose.blend ] || bash $O/monta.sh > $L/monta.log 2>&1
bl(){ for((i=$2;i<=$3;i+=$4)); do j=$((i+$4-1)); ((j>$3)) && j=$3; echo "$1 $i-$j"; done; }
if [ $1 = savana ]; then P=$O/cena.py; A="67 12 2"; LISTA=$( { bl 4 0 224 25; bl 1 20 119 25; bl 3 0 116 24; bl 2 0 122 25; } ); else P=$O/tec.py; A="75 12 2"; LISTA=$( { bl V 0 272 40; bl L 0 260 40; bl R 0 109 40; bl H 0 92 40; bl B 0 87 40; bl N 0 94 40; bl M 0 98 40; } ); fi
echo "$LISTA" | grep . | xargs -P2 -L1 bash -c 'nice -n 5 /dev/shm/th/v/bin/python -I -u '$P' $0 $1 '$Q' '"$A"' > '$L'/$0_$1.log 2>&1'
echo "fim $1 $(date -u +%T) $(ls $Q/*.png | wc -l)" | tee -a $L/fim.txt
