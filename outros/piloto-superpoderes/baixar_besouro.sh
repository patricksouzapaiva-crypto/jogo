#!/bin/bash
# Material real do bônus (besouro-bombardeiro) e da capa -> /dev/shm/bes, /dev/shm/capa2, /dev/shm/real
P=$(cd "$(dirname "$0")";pwd);mkdir -p /dev/shm/bes /dev/shm/capa2 /dev/shm/real /dev/shm/pil/r /dev/shm/pil/a/fb5 /dev/shm/pil/a/fb42
cd /dev/shm/bes;for a in 5844900:s2.mov 5844915:s3.mov;do [ -s ${a#*:} ]||{ u=$(curl -sS https://api.figshare.com/v2/articles/${a%:*}|python3 -Ic "import json,sys;print(json.load(sys.stdin)['files'][0]['download_url'])");curl -sSL --fail -o ${a#*:} "$u"; } & done
cd /dev/shm/capa2;I=https://inaturalist-open-data.s3.amazonaws.com/photos;b(){ [ -s $1 ]||curl -sS --fail -o $1 "$2"; }
b ra.jpg "https://images.unsplash.com/photo-1496070242169-b672c576566b?fm=jpg&q=92&w=4000" & b b3.jpg $I/346377772/original.jpeg & b b4.jpg $I/346377773/original.jpeg & b b42.jpg $I/293180200/original.jpg & b b5.jpg $I/73267799/original.jpg &
for i in 397 120232 46680 105688;do [ -s /dev/shm/real/$i.mp4 ]||curl -sS --fail -o /dev/shm/real/$i.mp4 https://storage.orshot.com/stock/pixabay/video/$i.mp4 & done;wait
python3 $P/recorta_fotos.py;python3 $P/fotos_besouro.py;echo besouro ok
