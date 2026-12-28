#!/bin/bash
# clipes.sh: trechos reais do ep. 7 em 1920x1080, 24 q/s, sem som, sem tarja nem logotipo
R=/tmp/claude-0/outros/ep7-empregos/real;V=/dev/shm/ep7/v;mkdir -p $V
c(){ [ -s $V/$1.mp4 ]&&return;ffmpeg -nostdin -v error -y -ss $3 -t $4 -i $R/$2.mp4 -vf "${5:+$5,}scale=1920:1080:force_original_aspect_ratio=increase:flags=lanczos,crop=1920:1080,fps=24" -an -c:v libx264 -preset veryfast -crf 15 -g 12 -pix_fmt yuv420p -threads 2 $V/$1.mp4; }
c rato1 rfa 0.2 3.6 "crop=1240:698:440:330"
c furaoreal px303254 0 9
c laguna bbc0 31.6 5
