#!/bin/bash
# restaura.sh [clipes|sons|imagens] — refaz em /dev/shm tudo que se perde quando a máquina reinicia (originais no disco ou na internet)
M=$(cd "$(dirname "$0")" && pwd);D=/tmp/claude-0/ep3-cache/doc;E=/tmp/claude-0/ep3-cache/est;V=/dev/shm/ep3/v;mkdir -p /dev/shm/ep3/{v,c,sfx,est,cenas} /dev/shm/ep2/sfx /dev/shm/pil/sfx /dev/shm/g/f;cp -n /tmp/claude-0/ep2-cache/f/* /dev/shm/g/f/
FF="nice ffmpeg -nostdin -threads 1 -v error -y";X="-c:v libx264 -preset veryfast -an -pix_fmt yuv420p"
c(){ [ -s $V/$5.mp4 ]||$FF -ss $2 -t $3 -i $D/$1 -vf "$4,scale=1920:1080:flags=lanczos,fps=24" $X -crf 16 -g 12 $V/$5.mp4; }
p(){ [ -s $V/$4.mp4 ]&&return;curl -s --retry 3 -o /dev/shm/ep3/est/$1.mp4 https://storage.orshot.com/stock/pixabay/video/$1.mp4&&$FF -ss $2 -t $3 -i /dev/shm/ep3/est/$1.mp4 -vf "scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,fps=24" $X -crf 17 -g 12 $V/$4.mp4&&rm /dev/shm/ep3/est/$1.mp4; }
B="crop=640:360:107:12";W="crop=960:540:0:80"
if [ "$1" = clipes ];then
( while read i s t n;do p $i $s $t $n;done <<'L'
36084 5 10 tromso
105123 2 10 lofoten
186843 0 12 esqui
269564 2 10 riachogelo
313422 0 12 heliamarelo
378726 0 12 cirurgia
216057 2 12 amazonia
109726 5 10 riachomata
251961 0 10 tartaruga
129181 5 10 navioreal
71122 0 14 marescuro
201766 0 12 temporal
42894 5 10 coqueiros
143409 2 10 cobrareal
310399 0 9 rebocador
248 10 20 mergulhoreal
7418 0 12 neve
L
)&
( c tev.mp4 12.3 4 "crop=640:360:0:90" acel1;c tev.mp4 19.6 4.4 "crop=640:360:0:70" acel2;c tev.mp4 50.2 2 "crop=640:360:0:60" acel3;c tev.mp4 69 13 "crop=640:360:0:70" acel4;c brook.mp4 359 5 "$B" lab1;c brook.mp4 438.6 7 "$B" anelanim;c brook.mp4 596.5 3 "$B" tracos;c brook.mp4 653 9 "$B" medidor;c brook.mp4 721 5 "$B" sala;c brook.mp4 1278 8 "$B" pacientelab;c brook.mp4 1300 6 "$B" exame
  for n in 222308 283426 218910 211302 235177 930 283428;do [ -s $V/$n.mp4 ]||$FF -t 14 -i $E/$n.mp4 -vf "fps=24,scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080" $X -crf 17 -g 6 $V/$n.mp4;done
  c mae.mp4 37 5 null lancha;c mae.mp4 47 4 null fotojovem;c mae.mp4 57 5 null maepraia;c bbc.mp4 5 14 "crop=900:506:470:200" chegada;c bbc.mp4 102.5 5 "crop=1720:968:200:112" barcosmex;c bbc.mp4 53.5 3 "crop=1500:844:250:0" joseconves
  $FF -ss 96 -t 5.5 -i $D/bbc.mp4 -filter_complex "[0:v]crop=796:1080:566:0,split[a][b];[a]scale=1920:-1,crop=1920:1080,gblur=40,eq=brightness=-.12[f];[f][b]overlay=562:0,fps=24" $X -crf 16 -g 12 $V/jose.mp4
  c disrupt.mp4 63 5 "crop=854:480" reboc3d;c disrupt.mp4 53 5 null casco3d;c disrupt.mp4 294.6 8 null harrisonagua;c disrupt.mp4 334.5 4 "crop=760:428:47:0" arnes
  [ -s $V/okene.mp4 ]||$FF -ss 336 -t 40 -i $D/okene.mp4 -c:v libx264 -crf 12 -g 12 -an $V/okene.mp4 )&
( while read a t n;do c wings.mp4 $a $t "$W" $n;done <<'L'
803 6 voo
778 6 copareal
1084 5 mata1
1158 5 mata2
1194 6 painel
1498 5 poltrona
1638 5 familia
2040 6 rio1
2186 6 copa3
2376 5 anda1
2402 6 anda2
2818 5 riacho
3820 6 fuselagem
3730 6 barcoreal
3528 4 volta2r
3604 4 homemreal
L
)&
wait;ls $V|wc -l
fi
if [ "$1" = sons ];then O=$M/../..;(python3 $O/piloto-superpoderes/sons_piloto.py;python3 $O/piloto-superpoderes/sons_poraque.py)& python3 $O/ep2-humanos/motor/sons.py& (python3 $M/sons.py;python3 $M/sons2.py)& wait;fi
# ampliador de desenho (BSD) e contornos do mapa: pequenos, sempre conferidos
mkdir -p /dev/shm/g/m/av3 /dev/shm/ep2/geo;[ -s /dev/shm/g/m/av3/animevideov3.pth ]||curl -sL --fail --retry 4 -o /dev/shm/g/m/av3/animevideov3.pth https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.5.0/realesr-animevideov3.pth
[ -d /dev/shm/ep2/geo/package ]||curl -s --retry 4 https://registry.npmjs.org/world-atlas/-/world-atlas-2.0.2.tgz|tar xz -C /dev/shm/ep2/geo
if [ "$1" = imagens ];then shift;for n in "$@";do [ -e /dev/shm/ep3/c/$n.npy -o -e /dev/shm/ep3/c/$n.rgba.npy ]||F="$F $n";done;echo $F|xargs -n5 nice python3 $M/prepara.py;rm -f /dev/shm/ep3/c/*.4.png;fi
