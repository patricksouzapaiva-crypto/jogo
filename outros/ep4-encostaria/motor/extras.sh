#!/bin/bash
# extras.sh: vídeos livres do Pixabay já usados (com crédito) no episódio 3, para o mar, a mata e a praia
V=/dev/shm/ep4/v
p(){ [ -s $V/$4.mp4 ]&&return;t=$(mktemp -d);curl -s --retry 3 -o $t/a.mp4 https://storage.orshot.com/stock/pixabay/video/$1.mp4&&nice ffmpeg -nostdin -threads 1 -v error -y -ss $2 -t $3 -i $t/a.mp4 -vf "scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,fps=24" -c:v libx264 -preset veryfast -an -pix_fmt yuv420p -crf 17 -g 12 $V/$4.mp4;rm -r $t; }
p 71122 0 14 marescuro& p 42894 5 10 coqueiros& p 109726 5 10 riachomata& wait
p 216057 2 12 amazonia& p 143409 2 6 cobrareal& wait
