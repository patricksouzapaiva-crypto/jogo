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
[ -s $R/eternity.mp4 ]||curl -sSL --retry 5 -C - -o $R/eternity.mp4 https://archive.org/download/IntoEternity2010/IntoEternity2010.mp4
[ -s $V/tunel.mp4 ]||c tunel 90.6 3.2 "crop=626:352:7:0" eternity
cat <<'L' | xargs -P3 -I{} bash -c 'c {} crop=626:352:7:0 eternity'
nbosque 14 2.8
nobra 34 4.6
nacima 43.6 3
nluva 46.6 4.6
ncorredor 56 5.4
nrena 66.6 2.8
nrochafria 69.4 2
nentrada 74 2.8
nmaquina 81.6 2.6
nperfura 86.6 4.6
L
# caverna de Movile: "The Secret Underworld", Union Pictures / Channel 4, 1997 (archive.org/details/MovileCave)
[ -s $R/movile.mp4 ]||curl -sSL --retry 5 -C - -o $R/movile.mp4 "https://archive.org/download/MovileCave/Movile%20Cave.mp4"
cat <<'L' | xargs -P3 -I{} bash -c 'c {} crop=606:341:17:70 movile'
mtampa 102 4
mdescida 147 14
mpoco 160 12
mtunel 176.6 4
mrasteja 183.5 5
mapertado 203 7
mmergulho 846 8
magua 866 6
mcorredor 934 14
mlago 9.8 6
mborbulha 890 8
mnata 1072 6
mnatapega 1081 10
mnatadedo 1636 8
mfilamento 1099 5
mtransp 1143 6
mbranco 43 3
maranha 1166 7
maranha2 918 5
maranhasem 1180 4
mescorp 1227 6
mescorpnada 17 3.6
mcentopeia 29.4 6
mcentopeia2 1191 9
mcentopeia3 245 9
mtatu 1234 9
mcaracol 958 8
mcapacete 1111 5
L
# vídeos livres (Pixabay): NÚMERO nome início duração
mkdir -p $R/px
while read i n a d;do [ -s $R/px/$i.mp4 ]||curl -sS --fail --retry 3 -o $R/px/$i.mp4 https://storage.orshot.com/stock/pixabay/video/$i.mp4
 [ -s $V/$n.mp4 ]||nice ffmpeg -nostdin -v error -y -ss $a -t $d -i $R/px/$i.mp4 -vf "scale=1920:1080:force_original_aspect_ratio=increase:flags=lanczos,crop=1920:1080,fps=24" -an -c:v libx264 -preset veryfast -crf 16 -g 12 -pix_fmt yuv420p -threads 2 $V/$n.mp4
done <<'L'
238435 finlago 0 12
238433 finmata 0 12
262458 piramides 0 10
94323 gatocara 0 12
65439 gatoolho 0 12
182083 redemar 0 14
182082 redemar2 0 12
211661 barcos 0 14
112873 araras 0 13
46026 arara 0 14
130539 mamoeiro 0 10
80623 pasto 0 11
342815 recife 0 14
35427 tartaruga 0 6
164976 yakushima 0 18
214942 tempestade 0 18
29413 usina 0 6
L
# caso 1 (Pixabay): amanhece = 210305 (haruudu) 1-8 s; mataverde = 76937 (Kililla) 3-10 s; riachomata = o mesmo do ep. 4
