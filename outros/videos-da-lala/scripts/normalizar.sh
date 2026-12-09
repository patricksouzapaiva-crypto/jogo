#!/bin/bash
# Recorta as bordas/telas de celular das gravações e padroniza em 1920x1080, 30 fps, AAC 48 kHz.
SRC=/tmp/claude-0/outros/videos-da-lala/drive
OUT=/tmp/claude-0/outros/videos-da-lala/norm
mkdir -p $OUT
V="-c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p -r 30 -c:a aac -b:a 192k -ar 48000 -ac 2"
for f in $SRC/screen-*.mp4; do
  n=$(basename $f .mp4); ini=0
  case $n in
    screen-20261209-140310) vf="crop=864:486:0:776" ;;          # vertical com player: só a imagem, sem os botões
    screen-20261209-142339) vf="crop=692:389:86:765"; ini=5 ;;  # começa no app; usa a partir da tela cheia
    *) vf="crop=1536:864:192:0" ;;                               # horizontais: tira as laterais escuras
  esac
  [ -f $OUT/$n.mp4 ] || ffmpeg -v error -y -ss $ini -i $f -vf "$vf,scale=1920:1080:flags=lanczos,setsar=1" $V $OUT/$n.mp4
  echo "$n ok"
done
