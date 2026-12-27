#!/bin/bash
# espera a savana acabar e emenda as cenas técnicas
L=/tmp/claude-0/outros/short-rinoceronte/fila; D=$(dirname "$0"); exec 8>$L/segue.trava; flock -n 8 || exit
bash $D/fila.sh savana 8>&-; flock $L/savana.trava true; bash $D/fila.sh tecnica 8>&-
