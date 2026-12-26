#!/bin/bash
# clipes.sh: trechos curtos em 1920x1080, 24 q/s, sem som, sem as bordas pretas. Filme: "Surtur fer sunnan", Ósvaldur Knudsen, 1964 (archive.org/details/surtsey_202405)
R=/dev/shm/ep5/ref;V=/dev/shm/ep5/v;mkdir -p $V $R
[ -s $R/surtsey.mp4 ]||curl -sSL --retry 5 -C - -o $R/surtsey.mp4 https://archive.org/download/surtsey_202405/Surtsey.mp4
c(){ [ -s $V/$1.mp4 ]&&return;nice ffmpeg -nostdin -v error -y -ss $2 -t $3 -i $R/${5:-surtsey}.mp4 -vf "${4:-crop=506:285:16:36},scale=1920:1080:flags=lanczos,fps=24" -an -c:v libx264 -preset veryfast -crf 15 -g 12 -pix_fmt yuv420p -threads 1 $V/$1.mp4; }
export -f c;export R V
cat <<'L' | xargs -P3 -I{} bash -c 'c {}'
lavamar 1216 9
lavario 1138 9
lavafonte 570 9
lava4 996 9
lava5 958 9
porto 64 6
coluna 82 8
fundo1 98 12
fundo2 118 7
aviao 152 10
aviao2 178 8
jato 186 9
espia 196 7
bote 288 7
bote2 585 7
praia 596 8
cone 308 9
jato2 376 9
jato3 410 9
negra 527 6
duna 616 9
sozinho 632 8
paredao 645 8
areia 656 9
ilha 916 9
vapor 1196 9
mar 1256 9
aerea 208 7
L
ls $V|wc -l
# portas do gancho
[ -s $R/amaz.mp4 ]||curl -sS --fail -o $R/amaz.mp4 https://storage.orshot.com/stock/pixabay/video/216057.mp4
ffmpeg -nostdin -v error -y -i $R/amaz.mp4 -t 7 -vf "crop=1060:596:0:484,scale=1920:1080:flags=lanczos,colorbalance=rm=.10:gm=.10:bm=-.22:rs=.03:gs=.04:bs=-.10,eq=saturation=.95:contrast=1.08:brightness=.05,fps=24" -an -c:v libx264 -preset veryfast -crf 15 -g 12 -pix_fmt yuv420p $V/mata.mp4
# túnel do Onkalo: "Into Eternity", Michael Madsen, 2010 (trailer em archive.org), sem as cartelas
[ -s $V/tunel.mp4 ]||c tunel 90.6 3.2 "crop=626:352:7:0" eternity
