#!/bin/bash
# codifica os textos, troca a metade do modelo e gera o lote (fila_imagens.sh PASTA_DOS_PEDIDOS)
cd "$(dirname "$0")/../../estudio/imagem"; P=$1
if ls $P/*.txt | grep -v lote >/dev/null; then bash instala.sh texto && python3 klein.py texto $(for a in $(cut -d' ' -f1 $P/lote.txt);do [ -s $a ]||echo ${a%.pt}.txt;done) || exit 1; fi
bash instala.sh imagem && python3 klein.py lote $P/lote.txt
