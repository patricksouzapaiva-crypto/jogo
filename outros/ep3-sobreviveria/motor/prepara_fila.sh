#!/bin/bash
# prepara, sem atrapalhar o gerador, cada ilustração assim que ela aparece (e as que forem refeitas: mais novas que o preparo)
I=/tmp/claude-0/outros/ep3-sobreviveria/imagens;C=/dev/shm/ep3/c;cd "$(dirname "$0")";mkdir -p $C
while true;do L="";for f in $(ls -tr $I/*.png);do n=$(basename $f .png);case $n in mao_*)continue;;esac;s=$C/$n.d.npy;[ $n = luva -o $n = camc -o $n = nuvemc ]&&s=$C/$n.rgba.npy;if [ ! -s $s -o $f -nt $s ];then L="$L $n";fi;done
if [ -n "$L" ]&&[ $(awk '/MemAvail/{print int($2/1024)}' /proc/meminfo) -gt 2600 ];then nice -n 15 python3 prepara.py $(echo $L|cut -d' ' -f1-4);rm -f /dev/shm/ep3/c/*.4.png;fi
[ -e $C/.pare ]&&break;[ -z "$L" ]&&sleep 8;sleep 1;done
