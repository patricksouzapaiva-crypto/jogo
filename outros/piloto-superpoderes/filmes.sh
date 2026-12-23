#!/bin/bash
# Trechos dos filmes em domínio público (só imagem), cortados direto do Internet Archive sem baixar o filme inteiro.
cd /dev/shm/cin;A=https://archive.org/download
c(){ [ -f t_$1_$3.mp4 ] || ffmpeg -v error -y -ss $3 -i "$2" -t $4 -an -c:v libx264 -crf 14 -preset veryfast -threads 1 t_$1_$3.mp4; }
L="$A/le-voyage-dans-la-lune-1902-georges-melies/Le%20Voyage%20Dans%20La%20Lune%20-%20%281902%29%20-%20Georges%20M%C3%A9li%C3%A8s.mp4"
C="$A/charlie-chaplin-.-the-champion-1915-classic-silent-film-noir-dramady/Charlie%20Chaplin%20.%20The%20Champion%20%281915%20Classic%2C%20Silent%2C%20Film%20noir%2C%20Dramady%29.mp4"
N="$A/Nosferatu1922_58/Nosferatu-mid-3.mp4";B="$A/STEAMBOATBILLJR.1928BusterKeaton/STEAMBOAT%20BILL%2C%20JR.%20%281928%29%20--%20Buster%20Keaton.mp4";E="$A/TheElectricEel/TheElectricEel.mp4"
X="$A/342USAF33041HighAltitudeBaloon/342_USAF_33041_HighAltitudeBaloon.mp4";G="$A/the-general-keaton-and-bruckman-1926-high-quality-1080p-t-o-p-swu-fc/The_General_Keaton_and_Bruckman_1926_High_Quality_1080p-T_O-pSwu-fc.mp4"
V="$A/the-adventurer-1917-tmdb31819/The%20Adventurer%20%281917%29.mp4"
(c adv "$V" 40 38;c adv "$V" 234 14)&
(c adv "$V" 268 28)&
(c exc "$X" 640 28;c exc "$X" 1788 40)&
(c gen "$G" 1722 16;c gen "$G" 3155 12)&
(c lua "$L" 440 16;c steamboat "$B" 3482 18)&
(c champion "$C" 455 22;c champion "$C" 1478 18;c champion "$C" 1812 24)&
(c nosferatu "$N" 2003 18;c nosferatu "$N" 2222 20)&
(c eel "$E" 26 48;c eel "$E" 312 26;c eel "$E" 494 10;c eel "$E" 644 48)&
[ -f safety.mp4 ]||[ -f t_safety_60.mp4 ]||ffmpeg -y -v error -ss 3900 -i "$A/safety-last-1923/safety%20last%201923.mp4" -t 420 -c copy -an safety.mp4 &
wait;echo filmes ok
