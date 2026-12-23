#!/bin/sh
# Contos do Abrigo #4 — render do episódio inteiro (23/12), depois que as imagens forem ampliadas (k/).
# Peças (livro com a K01 real, 4 transições, encerramento, sala das velas 85 → 80) → falas (cenas 2.5D) → mix → juntar.
set -e
AB=/home/user/jogo/ultimo-abrigo/contos-02/abertura; O=/tmp/claude-0/contos4/pecas; AQUI=$(cd "$(dirname "$0")" && pwd)
export CONTOS_K=/tmp/claude-0/contos4/k CONTOS_EP=4 CONTOS_CONTO1="K01|Os Namahage e os 999 Degraus"
cd $AB
[ -s $O/Contos04_abertura.mp4.ok ] || { python3 abertura.py $O/Contos04_abertura.mp4; touch $O/Contos04_abertura.mp4.ok; }
p() { [ -s $O/$5 ] || python3 transicao.py $1 $2 $3 "$4" $O/$5; }
p K09 K10 2 "As Raposas de Ōji" Contos04_transicao_conto1_2.mp4
p K15 K16 3 "O Fogo da Última Noite" Contos04_transicao_conto2_3.mp4
p K24 K25 4 "O Hóspede da Última Noite" Contos04_transicao_conto3_4.mp4
p K31 K32 5 "Os Toshidon" Contos04_transicao_conto4_5.mp4
[ -s $O/Contos04_encerramento_conto5.mp4 ] || python3 encerramento.py K38 $O/Contos04_encerramento_conto5.mp4
[ -s $O/Contos04_fecho.mp4 ] || python3 velas.py 4 $O/Contos04_fecho.mp4 127.5 56.2
echo PECAS_OK
cd $AQUI && python3 voz.py && rm -f /tmp/claude-0/contos4/ep/mix.wav
CRF_FALA=20 python3 montar.py secoes 2
python3 montar.py audio && python3 montar.py juntar && echo EPISODIO_OK
