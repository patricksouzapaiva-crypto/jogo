#!/bin/bash
# clipes.sh: dos trechos guardados em disco para 1920x1080, 24 q/s, sem som, sem a tarja preta do original
D=/tmp/claude-0/ep4-cache/doc;V=/dev/shm/ep4/v;mkdir -p $V
f(){ n=$1;[ -s $V/$n.mp4 ]&&exit;case $n in or_antigo*|or_filhote*) c=crop=1800:1012:56:34;; or_colo*|lo_*|pescador|rio_au) c=null;; or_*) c=crop=1860:1046:30:17;; *) c=null;; esac
nice ffmpeg -nostdin -v error -y -i $D/$n.mp4 -vf "$c,scale=1920:1080:flags=lanczos,fps=24" -an -c:v libx264 -preset veryfast -crf 16 -g 12 -pix_fmt yuv420p -threads 1 $V/$n.mp4; }
export -f f;export D V;ls $D|sed 's/.mp4//'|xargs -P3 -I{} bash -c 'f {}';ls $V|wc -l
