#!/bin/bash
# clipes.sh: trechos reais do ep. 6 em 1920x1080, 24 q/s, sem som, sem a tarja das emissoras. Fontes em PESQUISA.md
R=/tmp/claude-0/outros/ep6-presos/real;V=/dev/shm/ep6/v;mkdir -p $V
c(){ [ -s $V/$1.mp4 ]&&return;ffmpeg -nostdin -v error -y -ss $3 -t $4 -i $R/$2.mp4 -vf "${5:+$5,}scale=1920:1080:force_original_aspect_ratio=increase:flags=lanczos,crop=1920:1080,fps=24" -an -c:v libx264 -preset veryfast -crf 15 -g 12 -pix_fmt yuv420p -threads 2 $V/$1.mp4; }
# pombo: Fox News, 4/2/2024, imagens PETA India via Storyful (recorte acima da tarja e à direita do letreiro)
c pombomao pombo 1.05 1.25 "crop=800:450:480:78"
c pombosolto pombo 2.42 6.0 "crop=720:405:400:112"
# vaca Penka: CNN Newsroom, 16/6/2018
c penka1 penka 26.6 4.6 "crop=468:263:104:0"
c penka2 penka 60.6 2.6 "crop=468:263:92:0"
c penkabrinco penka 68.7 2.6 "crop=468:263:100:0"
c loros px379748 0 7
# resto do episódio
c penkadono penka 45.4 3 "crop=468:263:86:0"
c penkapapel penka 54.6 4.2 "crop=440:247:60:20"
c penkatuite penka 77 3 "crop=640:270:0:0"
c penkaue penka 82.2 3.6 "crop=468:263:110:0"
c penkafala penka 86.2 3 "crop=440:247:130:16"
c penkariso penka 95.6 2.3 "crop=400:225:150:30"
c penkapasto penka 98 7.8 "crop=468:263:130:0"
c formcorda px83422 0 8
c forminho px148178 2 10
c formgrade px59699 0 8
c formterra px151881 0 6
# px43109 e px102693 foram cortados e guardados (corte_*.mp4)


c ursomaca px172598 6 8 "crop=1080:608:0:420"
c ursorosto px104041 0 9
c pomborevoada px8623 9.4 3.8
c pomboanda px144680 3 9
for n in ursorio ursomolha ursosai pomboceu;do [ -s $V/$n.mp4 ]||cp $R/corte_$n.mp4 $V/$n.mp4;done
