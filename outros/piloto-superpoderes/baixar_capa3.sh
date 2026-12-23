#!/bin/bash
# Fotos da capa da tamarutaca (dedo x vidro) -> /dev/shm/k
mkdir -p /dev/shm/k;cd /dev/shm/k;U=https://images.unsplash.com;S=https://storage.orshot.com/stock/pixabay/photo
b(){ [ -s $1 ]||curl -sS --fail -m 100 -o $1 "$2"; }
q(){ b $1 "$U/photo-$2?fm=jpg&q=92&w=${3:-4000}" & }
q w1.jpg 1703868673316-794132e810b4;q w2.jpg 1704174801090-23c639be7133;q w3.jpg 1704026438180-5589421a96bb;q w4.jpg 1789247458761-91f3b070177f 6000;q w5.jpg 1704112746011-322ee9d1d3e3 5000;q w6.jpg 1689448245002-fb63467921ef
q d6.jpg 1774554185459-a108e75ad98f;q trinca.jpg 1767044202331-c3a0a7cbdf43;q furo.jpg 1759153024412-3a8bbbc7a446
b d1.png $S/1923005.png & b d2.jpg $S/944306.jpg & b d3.jpg $S/3065664.jpg & b d4.jpg $S/427537.jpg & b d5.png $S/3259573.png & b cacos.jpg $S/3061610.jpg &
wait
