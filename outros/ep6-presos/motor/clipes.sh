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
