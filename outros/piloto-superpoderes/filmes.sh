#!/bin/bash
# Trechos dos filmes em domínio público (só imagem), do Internet Archive.
cd /dev/shm/cin
c(){ ffmpeg -v error -y -ss $2 -i "$1.mp4" -t $3 -an -c:v libx264 -crf 14 -preset veryfast -threads 1 t_$1_$2.mp4 && echo t_$1_$2; }
b(){ curl -sSL --retry 5 -m 900 -C - -o $1.mp4 "https://archive.org/download/$2"; shift 2; }
(b champion "charlie-chaplin-.-the-champion-1915-classic-silent-film-noir-dramady/Charlie%20Chaplin%20.%20The%20Champion%20%281915%20Classic%2C%20Silent%2C%20Film%20noir%2C%20Dramady%29.mp4"; c champion 455 22; c champion 1478 18; c champion 1812 24; rm champion.mp4) &
(b nosferatu "Nosferatu1922_58/Nosferatu-mid-3.mp4"; c nosferatu 2003 18; c nosferatu 2222 20; rm nosferatu.mp4) &
(b steamboat "STEAMBOATBILLJR.1928BusterKeaton/STEAMBOAT%20BILL%2C%20JR.%20%281928%29%20--%20Buster%20Keaton.mp4"; c steamboat 3482 18; rm steamboat.mp4) &
(b eel "TheElectricEel/TheElectricEel.mp4"; c eel 26 48; c eel 312 26; c eel 494 10; c eel 644 48; rm eel.mp4) &
(b lua "le-voyage-dans-la-lune-1902-georges-melies/Le%20Voyage%20Dans%20La%20Lune%20-%20%281902%29%20-%20Georges%20M%C3%A9li%C3%A8s.mp4"; c lua 418 42; rm lua.mp4) &
(ffmpeg -y -v error -ss 3900 -i "https://archive.org/download/safety-last-1923/safety%20last%201923.mp4" -t 420 -c copy -an safety_.mp4; mv safety_.mp4 safety.mp4; echo safety) &
wait; echo FIM
