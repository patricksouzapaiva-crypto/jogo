#!/bin/bash
# limpa.sh TOMADA — limpeza temporal (firma.py, alcance 2) de uma tomada inteira, em 3 partes paralelas; retoma o que falta
L=/tmp/claude-0/outros/short-rinoceronte; O=$(dirname "$(readlink -f "$0")"); mkdir -p $L/firme
Q=($L/q/$1[0-9]*.png); n=${#Q[@]}; p=$(((n+2)/3))
for i in 0 1 2; do a=$((i*p)); b=$(((i+1)*p)); [ $b -gt $n ] && b=$n; FAIXA=$a-$b nice -n 8 python3 -I $O/firma.py $L/firme 2 "${Q[@]}" > $L/fila/firma_$1_$i.log 2>&1 & done; wait
echo "$1: $(ls $L/firme/$1[0-9]*.png | wc -l) de $n"
