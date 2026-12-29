#!/bin/bash
# clipes.sh: trechos reais do ep. 7 em 1920x1080, 24 q/s, sem som, sem tarja nem logotipo
R=/tmp/claude-0/outros/ep7-empregos/real;V=/dev/shm/ep7/v;mkdir -p $V
c(){ [ -s $V/$1.mp4 ]&&return;ffmpeg -nostdin -v error -y -ss $3 -t $4 -i $R/$2.mp4 -vf "${5:+$5,}scale=1920:1080:force_original_aspect_ratio=increase:flags=lanczos,crop=1920:1080,fps=24" -an -c:v libx264 -preset veryfast -crf 15 -g 12 -pix_fmt yuv420p -threads 2 $V/$1.mp4; }
c rato1 rfa 0.2 3.6 "crop=1240:698:440:330"
c furaoreal px303254 0 9
c laguna bbc0 31.6 5
# o recorte vem em fração: x y lado (16:9)
k(){ c $1 $2 $3 $4 "crop=trunc(iw*$7/2)*2:trunc(ih*$7/2)*2:iw*$5:ih*$6"; }
# DW Focus on Europe : a reserva de verdade (logotipo em cima à esquerda, faixa embaixo). cada trecho cabe dentro de um plano só
D(){ k $1 $2 $3 $4 .16 .02 .84; }
D dwbar dw0 3.1 3;D dwaer dw0 24.2 4.1;D dwcastor dw0 33.7 1.55;D dwcome dw0 35.4 3;D dwbarr dw0 38.64 2.1;D dwbarr2 dw0 40.9 2.3;D dwriacho dw0 43.4 2.8;D dwnada dw0 46.36 2.3
D dwdique dw0 48.85 2.5;D dwtronco dw0 51.56 2.8;D dwcaido dw0 54.53 2.7;D dwvale dw0 57.45 2.5;D dwprojeto dw1 6 5;D dwagua dw1 39.41 2.9;D dwroi dw1 42.56 3.4;D dwroi2 dw1 46.13 2.6;D dwcorte dw1 48.93 1.8
k dwplano dw0 0.2 2.75 .14 .10 .79;k dwbrejo dw1 26.75 3.2 .16 .02 .84
# Larry : LRT (logotipo em cima à direita, tarja embaixo) e TVP Info (faixa embaixo, quadro vermelho)
k larporta lar1 0 3.4 .20 .16 .66;k larpasso lar1 10 7 .30 .16 .66;k larsenta lar1 17.4 3.6 .30 .16 .66;k larfoto lar1 21.2 4 .32 .20 .60;k larpreta lar1 25.45 4.1 .09 .12 .61;k lartapete lar1 29.8 2.8 .21 .03 .54;k larcara lar1 32.85 2.6 .12 .08 .64
k larmuro lar4 24.6 2.4 .18 .01 .79;k lardez lar4 27.24 3.7 .20 .01 .79;k larsono lar4 31.16 5.6 .18 .01 .79;k larpol lar4 40.9 5.2 .18 .01 .79;k larfach lar4 46.6 3.9 .18 .01 .79;k larnoite lar4 50.75 4.4 .18 .01 .79;k laranda lar4 55.4 3.1 .18 .01 .79
# Radio Free Asia
k rfabraco rfa 9.2 6 .10 .01 .74;k rfadet rfa 17.15 5.8 .47 .0 .53;k rfaplaca rfa 73.6 5.8 .0 .0 .82;k rfalinha rfa 86.7 5.6 .42 .04 .58;k rfaarr rfa 94 5.5 .20 .08 .62;k rfabota rfa 46.6 6.4 .12 .26 .74
# BBC The Travel Show (faixa vermelha embaixo; legendas acima dela)
b(){ k $1 bbc$2 $3 $4 ${5:-.1} ${6:-.01} ${7:-.79}; }
b bsobe 60 24.98 2.1 .3 .22 .58;b baerea 60 28.36 2.3;b bpulo 60 34.16 2.9 .32 .18 .55;b baves 120 10.4 1.8;b bave 120 12.32 2.15;b baer1 120 14.64 2.5;b baer2 120 17.32 2.2;b bfin 120 19.7 2 .0 .18 .60;b bhom 120 45.42 3.2;b bhom2 120 48.86 4.1;b bprep 120 53.12 2.6 .36 .0 .64
b bbot 180 7.86 4.7 .16 .14 .64;b blinha 180 22.95 3.7;b bperto 180 33.5 4.5;b blin2 240 13.3 2.3;b brosto 240 15.8 2.3;b bbelo 240 18.3 1.7;b bsalto 240 24.55 3.9 .30 .16 .56;b bfin3 240 49.6 1.9;b bsplash 240 53.95 1.6
b baer3 300 2.6 3.4;b bpuxa 300 6.3 2.8;b banda 300 11.25 9.6;b baer4 300 31.35 3.2;b baer5 300 38.5 6;b babre 360 7.7 5.2;b bdin 360 50.95 4.6 .13 .170 .695;b baer6 360 55.5 2.8;b banel 420 4.9 5.6;b bjoga 420 24.35 3.5 .02 .20 .58;b brede 420 44.2 6.7;b bfin5 420 51.2 1.8 .0 .14 .60;b baer7 420 55.15 3.6;b bsonar 180 3.00 1.66 .24 .20 .66
# Pixabay
c mexmar px153849 0 6;c varsovia px91060 0 6;c vistula px90062 0 6;c castorag px47602 0 6;c castorneve px161299 0 6;c tremalto px262334 0 9;c tremverde px163900 0 9;c babreal px174260 0 6
