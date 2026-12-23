#!/bin/bash
# Se a máquina reiniciou, /dev/shm fica vazio: este script baixa e devolve tudo (~3 min). Uso: bash preparar.sh
P=$(cd "$(dirname "$0")";pwd);G=/tmp/claude-0/outros/piloto-superpoderes
mkdir -p /dev/shm/{pil/{geo,s,vz,sfx,a,r,c,g,qs},cin,real,bl/pint}
(cd /dev/shm/pil/geo;npm pack world-atlas@2 d3-geo@3 topojson-client@3 d3-array@3 --silent;tar xzf world-atlas*.tgz;mkdir -p d3 topo arr;tar xzf d3-geo*.tgz -C d3;tar xzf topojson*.tgz -C topo;tar xzf d3-array*.tgz -C arr;echo mapa ok) &
(sh $P/../estudio/instalar.sh;python3 $P/../estudio/baixar.py;echo blender ok) &
(python3 $P/sons_piloto.py >/dev/null;python3 $P/sons_poraque.py;echo sons ok) &
(cd /dev/shm/real;printf '%s\n' 216290 334008 93235 146879 165947 1198 205346 386858 30968 151031 6681 278893 91698 3127 169027 144680 134476 139660 65809 4431 66410 80290 138891 126669 7018 39988 134791 113228 429 148288 142647 283395 310715 152482 142888 29983 271 8662 200439 223666 223667 83830 28067 215919 | xargs -P5 -I{} curl -sS --fail --retry 3 -m 200 -o {}.mp4 https://storage.orshot.com/stock/pixabay/video/{}.mp4;echo videos ok) &
if [ -f $G/guardado.ok ];then cp $G/cin/*.mp4 /dev/shm/cin/;python3 $P/guardar.py restaurar;bash $P/filmes.sh;else bash $P/filmes.sh;fi &
bash $P/baixar_besouro.sh &
wait;[ -f $G/voz.json ] && cp $G/voz.json /dev/shm/pil/;cp $G/v[2345BF].json $G/voz-c*.wav /dev/shm/pil/vz/;echo "pronto (se faltar animação: refazer.sh)"
