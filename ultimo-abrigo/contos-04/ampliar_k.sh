#!/bin/sh
# amplia 2x só as imagens que ainda faltam em k/ (retomável se o contêiner reiniciar), depois roda o render
cd /tmp/claude-0/contos4
for f in k_orig/K[0-3][0-9].png k_orig/KC*.png; do
  b=$(basename $f)
  [ -s k/$b ] || { echo FALTA $b; exit 1; }
done
echo AMPLIAR_OK
exec /home/user/jogo/ultimo-abrigo/contos-04/render_ep.sh
