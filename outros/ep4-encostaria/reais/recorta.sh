#!/bin/bash
# recorta.sh ORIGEM SAIDA ini dur ... : corta trechos curtos (sem som) de um documentário para doc/
D=/tmp/claude-0/ep4-cache/doc;O=$1;shift
while [ $# -ge 3 ];do [ -s $D/$1.mp4 ]||nice ffmpeg -nostdin -v error -y -ss $2 -i $O -t $3 -an -vf "scale=1920:1080:flags=lanczos,fps=30000/1001" -c:v libx264 -preset veryfast -crf 15 -pix_fmt yuv420p -threads 1 $D/$1.mp4;shift 3;done
