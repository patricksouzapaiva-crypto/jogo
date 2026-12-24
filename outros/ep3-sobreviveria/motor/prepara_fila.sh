#!/bin/bash
# prepara, sem atrapalhar o gerador, cada ilustração assim que ela aparece (e as que forem refeitas: mais novas que o preparo)
I=/tmp/claude-0/outros/ep3-sobreviveria/imagens;C=/dev/shm/ep3/c;cd "$(dirname "$0")";mkdir -p $C
while true;do L="";for f in $(ls -tr $I/*.png);do n=$(basename $f .png);case $n in mao_*)continue;;esac;s=$C/$n.d.npy;[ $n = luva -o $n = camc -o $n = nuvemc ]&&s=$C/$n.rgba.npy;if [ ! -s $s -o $f -nt $s ];then rm -f $C/$n.4.png;L="$L $n";fi;done
[ -n "$L" ]&&nice -n 12 python3 prepara.py $(echo $L|cut -d' ' -f1-6);[ -e $C/.pare ]&&break;[ -z "$L" ]&&sleep 4;done
